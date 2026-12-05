"""Agent of the copilot (plan step H2, FR-AGT-02; ADR-0002, ADR-0017).

ReAct loop: the model reads the question, calls the deterministic tools of `core.tools`, reads their results
and answers. The loop itself is run by the model provider (the GitHub Copilot SDK in live mode); the agent
gives it the tools, runs every call through `core.tools.call`, and keeps each call and its result as the
evidence of the answer, for the guardrail of step H3 and for the evaluation.

One setting, `DTC_CONFIGURATION`, switches between the copilot and the baseline "LLM only" (plan step H6,
configuration R1 of docs/evaluation-protocol.md): the same model, provider, parameters and SDK, given the
question alone, with no tool and no graph.
"""

import os
import re
from collections.abc import Mapping
from typing import Any

from digital_thread_copilot.copilot.ports import Answer, Model, ToolCall, ToolSpec
from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools import TOOLS, ToolError, call

NO_SUPPORTING_ARTIFACT = "No supporting artifact found."

SYSTEM_MESSAGE = (
    "You are an engineering assistant for a digital thread made of requirements, model elements and test "
    "cases. Answer only from the results of the tools you are given: call a tool before answering and never "
    "answer from memory. Cite identifiers exactly as the tools return them. If no tool result supports an "
    f"answer, reply exactly: {NO_SUPPORTING_ARTIFACT} Do not modify files and do not run commands."
)
"""Replaces the system message of the SDK, written for a coding agent (ADR-0002, spike H0)."""

LLM_ONLY_SYSTEM_MESSAGE = (
    "You are an engineering assistant for a digital thread made of requirements, model elements and test "
    "cases. You have no tool and no access to the artifacts: answer from the question alone. Cite identifiers "
    "exactly as they are written, for example GPCA-R01, GPCA-ME01 or GPCA-T01. If you cannot support an "
    f"answer, reply exactly: {NO_SUPPORTING_ARTIFACT} Do not modify files and do not run commands."
)
"""System message of the baseline: the copilot one without the instruction to call tools."""

COPILOT = "copilot"
LLM_ONLY = "llm-only"
CONFIGURATIONS = (COPILOT, LLM_ONLY)
"""Values of the setting `DTC_CONFIGURATION` (plan step H6); the default is `copilot`."""


def configuration_from_environment(environ: Mapping[str, str] | None = None) -> str:
    """Return the configuration named by `DTC_CONFIGURATION`: `copilot` (default) or `llm-only`."""
    env = os.environ if environ is None else environ
    configuration = env.get("DTC_CONFIGURATION", COPILOT)
    if configuration not in CONFIGURATIONS:
        raise ValueError(f"DTC_CONFIGURATION must be copilot or llm-only, not {configuration!r}")
    return configuration


IDENTIFIER = re.compile(r"\bGPCA-(?:R|ME|T)\d+(?:-RES)?\b")
"""Identifiers of the case study as the tools return them (`dcterms:identifier`)."""


def cited_identifiers(text: str) -> tuple[str, ...]:
    """Identifiers cited in `text`, in order of first appearance, without repetition."""
    return tuple(dict.fromkeys(IDENTIFIER.findall(text)))


def tool_specs() -> tuple[ToolSpec, ...]:
    """The tools of `core.tools` as the model sees them."""
    return tuple(ToolSpec(tool.name, tool.description, tool.input_schema) for tool in TOOLS.values())


class Agent:
    """Answers one question on the digital thread with the tools of `core.tools`, or with no tool at all."""

    def __init__(
        self,
        repository: GraphRepository,
        model: Model,
        system_message: str | None = None,
        configuration: str = COPILOT,
    ) -> None:
        if configuration not in CONFIGURATIONS:
            raise ValueError(f"configuration must be copilot or llm-only, not {configuration!r}")
        copilot = configuration == COPILOT
        self._repository = repository
        self._model = model
        self.configuration = configuration
        self.system_message = system_message or (SYSTEM_MESSAGE if copilot else LLM_ONLY_SYSTEM_MESSAGE)
        self.tools = tool_specs() if copilot else ()

    @property
    def model(self) -> Model:
        """The model of the agent (read by the recording of the smoke test)."""
        return self._model

    async def answer(self, question: str) -> Answer:
        """Run one turn and return the answer with the tool calls of the turn."""
        calls: list[ToolCall] = []

        def invoke(name: str, arguments: Mapping[str, Any]) -> Mapping[str, Any]:
            try:
                result = call(self._repository, name, arguments)
            except ToolError as error:
                calls.append(ToolCall(name, _plain(arguments), error=str(error)))
                return {"error": str(error)}
            calls.append(ToolCall(name, _plain(arguments), result=result))
            return result

        text = (await self._model.run(question, self.system_message, self.tools, invoke)).strip()
        text = text or NO_SUPPORTING_ARTIFACT
        return Answer(question, text, cited_identifiers(text), tuple(calls))


def _plain(arguments: Any) -> Any:
    return dict(arguments) if isinstance(arguments, Mapping) else arguments
