"""Agent of the copilot (plan step H2, FR-AGT-02; ADR-0002, ADR-0017).

ReAct loop: the model reads the question, calls the deterministic tools of `core.tools`, reads their results
and answers. The loop itself is run by the model provider (the GitHub Copilot SDK in live mode); the agent
gives it the tools, runs every call through `core.tools.call`, and keeps each call and its result as the
evidence of the answer, for the guardrail of step H3 and for the evaluation.
"""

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

IDENTIFIER = re.compile(r"\bGPCA-(?:R|ME|T)\d+(?:-RES)?\b")
"""Identifiers of the case study as the tools return them (`dcterms:identifier`)."""


def cited_identifiers(text: str) -> tuple[str, ...]:
    """Identifiers cited in `text`, in order of first appearance, without repetition."""
    return tuple(dict.fromkeys(IDENTIFIER.findall(text)))


def tool_specs() -> tuple[ToolSpec, ...]:
    """The tools of `core.tools` as the model sees them."""
    return tuple(ToolSpec(tool.name, tool.description, tool.input_schema) for tool in TOOLS.values())


class Agent:
    """Answers one question on the digital thread with the tools of `core.tools`."""

    def __init__(self, repository: GraphRepository, model: Model, system_message: str = SYSTEM_MESSAGE) -> None:
        self._repository = repository
        self._model = model
        self._system_message = system_message
        self.tools = tool_specs()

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

        text = (await self._model.run(question, self._system_message, self.tools, invoke)).strip()
        text = text or NO_SUPPORTING_ARTIFACT
        return Answer(question, text, cited_identifiers(text), tuple(calls))


def _plain(arguments: Any) -> Any:
    return dict(arguments) if isinstance(arguments, Mapping) else arguments
