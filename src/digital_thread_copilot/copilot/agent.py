"""Agent of the copilot (plan step H2, FR-AGT-02; ADR-0002, ADR-0017).

ReAct loop: the model reads the question, calls the deterministic tools of `core.tools`, reads their results
and answers. The loop itself is run by the model provider (the GitHub Copilot SDK in live mode); the agent
gives it the tools, runs every call through `core.tools.call`, and keeps each call and its result as the
evidence of the answer, for the guardrail of step H3 and for the evaluation.

One setting, `DTC_CONFIGURATION`, switches between the copilot and the baseline "LLM only" (plan step H6,
configuration R1 of docs/evaluation-protocol.md): the same model, provider, parameters and SDK, given the
question alone, with no tool and no graph.

Since plan step X7 (version 2, round 2) there is one agent: one system message says when to answer, when to
draft a test case and when to propose an architecture, and the agent chooses its tools itself. Without a
profile it has the reading tools of `core.tools.TOOLS` and `traceability_report`. A `Profile` binds it to the
files of a case study: the profile `copilot` of `copilot.proposals` adds `draft_test_case` and
`propose_architecture` and turns the accepted drafts of the turn into proposals that the engineer confirms.
Another profile (the review of `copilot.review`) gives other tools and its own system message.

Since plan step X17 the identifiers cited in an answer may belong to several case studies; since plan step V3-2
their prefixes are read from the graph that the agent is given, next to those of `CASE_STUDY_PREFIXES`, so a new
case study needs no change here. The tools and the system message do not depend on the case study.
"""

import os
import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from digital_thread_copilot.copilot.commands import Command
from digital_thread_copilot.copilot.ports import Answer, Model, ToolCall, ToolSpec
from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools import Tool, ToolError, agent_tools, call
from digital_thread_copilot.core.tools.artifacts import identifiers

NO_SUPPORTING_ARTIFACT = "No supporting artifact found."
EMPTY_ANSWER = "The model returned an empty answer."
"""Text of the turn when the model returns no text (plan step X13): shown as such, not as the fixed reply."""

SYSTEM_MESSAGE = (
    "You are an engineering assistant for a digital thread made of requirements, model elements and test "
    "cases. Answer only from the results of the tools you are given: call a tool before answering and never "
    "answer from memory. Cite identifiers exactly as the tools return them. If no tool result supports an "
    f"answer, reply exactly: {NO_SUPPORTING_ARTIFACT} Do not modify files and do not run commands."
    " "
    + " ".join(
        (
            "A question about several artifacts, a count or a comparison needs several tool calls, or one call "
            "that covers them all: make every call the question needs before answering, then combine the "
            "results, counting each artifact once. coverage_matrix gives the test cases of many requirements and "
            "their recorded results in one call; test_results runs the test cases.",
            "The three examples below only show how to combine calls. Their identifiers (GPCA-R91, GPCA-ME91, "
            "GPCA-T91 and the like) are fictional: never call a tool with them and never cite them.",
            "Example 1. Question: which requirement satisfied by GPCA-ME91 has the most test cases? Calls: "
            'trace {"id": "GPCA-ME91"} returns the requirements it satisfies, GPCA-R91 and GPCA-R92; '
            'coverage_matrix {"ids": ["GPCA-R91", "GPCA-R92"]} returns a count of 2 for GPCA-R91 (GPCA-T91, '
            "GPCA-T92) and 1 for GPCA-R92 (GPCA-T93). Answer: GPCA-R91, verified by GPCA-T91 and GPCA-T92, "
            "against one test case, GPCA-T93, for GPCA-R92.",
            "Example 2. Question: which test cases must be re-run if GPCA-ME92 and GPCA-ME93 both change? Calls: "
            'impact {"id": "GPCA-ME92", "kinds": ["test_case"]} returns the test cases GPCA-T94 and GPCA-T95; '
            'impact {"id": "GPCA-ME93", "kinds": ["test_case"]} returns GPCA-T95 and GPCA-T96. '
            "Answer: three test cases: GPCA-T94 and GPCA-T95 for GPCA-ME92, "
            "GPCA-T95 and GPCA-T96 for GPCA-ME93; GPCA-T95 is counted once.",
            "Example 3. Question: how many requirements have no test case, and which have a failed one? Calls: "
            "coverage_matrix {} returns every requirement with its count and results, for example GPCA-R93 with "
            "count 0 and GPCA-R94 with GPCA-T97 failed. Answer: from that one call, the requirements with count "
            "0 (here GPCA-R93) and those with a failed test case (here GPCA-R94, by GPCA-T97), each listed once.",
            "list_artifacts lists the requirements, model elements or test cases that match a condition, with "
            "their count, in one call; query_graph runs one read-only SPARQL SELECT query, only when no other "
            "tool answers.",
        )
    )
    + "\n"
    + " ".join(
        (
            "When to answer, draft or propose. A question about the artifacts is answered from the reading "
            "tools; it never needs a draft.",
            "Call draft_test_case only when the engineer asks for a test case of a requirement that has none.",
            "Call propose_architecture only when the engineer asks for an architecture or for parts that satisfy "
            "requirements: read each requirement with trace, then call propose_architecture once per part, with "
            "the name of the part in UpperCamelCase, a description in one sentence from the requirement texts, "
            "and the identifiers of the requirements it satisfies separated by commas, so that every requirement "
            'is satisfied by at least one part. Example of arguments: {"name": "DeliveryInterlock", '
            '"description": "Stops the delivery unless the pump is in therapy.", "requirements": "GPCA-R91, '
            'GPCA-R92"}. If the tool returns errors, correct that part and call it again with the same name. '
            "Answer with a short summary of the proposed parts, by their names, and the requirements they "
            "satisfy; the identifiers of the new parts are given to the engineer with the proposal.",
            "Call traceability_report only when the engineer asks for a traceability report.",
            "A draft, a part or a report is never written by you: the engineer confirms each proposal. If the "
            "tool a request needs is not among your tools, reply exactly: " + NO_SUPPORTING_ARTIFACT,
        )
    )
)
"""Replaces the system message of the SDK, written for a coding agent (ADR-0002, spike H0).

Version 2 (plan step A3) keeps the text of v1.0.0 as its start and adds when to make several tool calls, with
three worked examples. Round 2 (plan step X7) adds the reading tools `list_artifacts` and `query_graph`, then,
on a new line, when to answer, when to draft a test case and when to propose an architecture: the single agent
chooses its generation tools itself. Their identifiers are fictional on purpose: they exist in no artifact of the
case study, so the examples give the model no fact of the graph and cannot overlap with any question of the evaluation
(checked by tests/unit/test_copilot_agent.py); an answer that copies one is rejected by the guardrail."""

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


CASE_STUDY_PREFIXES = ("GPCA", "SVM")
"""Prefixes recognised with any graph: GPCA, and SVM for the Simple Vehicle Model (plan step X17).

GPCA is needed on every case study: the examples of the system message use it, and an answer that copies one of
their fictional identifiers must be rejected. The prefix of another case study is read from its graph
(`repository_pattern`): do not add it here."""

ANY_IDENTIFIER = re.compile(r"([A-Z][A-Z0-9]*)-(?:R|ME|T)\d+(?:-RES)?")
"""Shape of an identifier of any case study; group 1 is its prefix. For whole values only, never to search a text,
where it would also find other references (ISO-R01)."""


def identifier_pattern(prefixes: Sequence[str] = CASE_STUDY_PREFIXES) -> re.Pattern[str]:
    """Identifiers with one of `prefixes` as the tools return them: `<prefix>-R01`, `-ME01`, `-T01`, `-T01-RES`."""
    if not prefixes or not all(re.fullmatch(r"[A-Z][A-Z0-9]*", prefix) for prefix in prefixes):
        raise ValueError(f"identifier prefixes must be upper-case words, not {tuple(prefixes)!r}")
    alternatives = "|".join(prefixes)
    return re.compile(rf"\b(?:{alternatives})-(?:R|ME|T)\d+(?:-RES)?\b")


IDENTIFIER = identifier_pattern()
"""Identifiers of the case studies as the tools return them (`dcterms:identifier`), checked by the guardrail."""


def repository_pattern(repository: GraphRepository) -> re.Pattern[str]:
    """Identifiers of the case study of `repository` and of `CASE_STUDY_PREFIXES` (plan step V3-2)."""
    matches = map(ANY_IDENTIFIER.fullmatch, identifiers(repository).values())
    found = {match[1] for match in matches if match}
    return identifier_pattern((*CASE_STUDY_PREFIXES, *sorted(found - set(CASE_STUDY_PREFIXES))))


def cited_identifiers(text: str, pattern: re.Pattern[str] = IDENTIFIER) -> tuple[str, ...]:
    """Identifiers cited in `text`, in order of first appearance, without repetition."""
    return tuple(dict.fromkeys(pattern.findall(text)))


DEFAULT_TOOLS: Mapping[str, Tool] = agent_tools()
"""Tools of the agent without a profile (plan step X7): the reading tools of `TOOLS` and `traceability_report`.

`draft_test_case` and `propose_architecture` need the files of a case study: the profile `copilot` of
`copilot.proposals` adds them."""


def tool_specs(tools: Mapping[str, Tool] = DEFAULT_TOOLS) -> tuple[ToolSpec, ...]:
    """The tools of `core.tools` as the model sees them."""
    return tuple(ToolSpec(tool.name, tool.description, tool.input_schema) for tool in tools.values())


def no_proposal(tool_call: ToolCall) -> Command | None:
    """The default: no tool call of the turn becomes a proposal."""
    return None


def no_assembly(calls: Sequence[ToolCall]) -> tuple[Command, ...]:
    """The default: no proposal is made of several tool calls of the turn."""
    return ()


@dataclass(frozen=True)
class Profile:
    """Tools and system message of the copilot, and how the tool calls of a turn become proposals.

    `proposal` turns one tool call into a proposal; `assemble` joins several calls of the turn into proposals
    (the parts of an architecture, plan step X13), given after those of the single calls.
    """

    name: str
    system_message: str
    tools: Mapping[str, Tool]
    proposal: Callable[[ToolCall], Command | None] = field(default=no_proposal)
    assemble: Callable[[Sequence[ToolCall]], tuple[Command, ...]] = field(default=no_assembly)


class Agent:
    """Answers one question on the digital thread with the tools of `core.tools`, or with no tool at all."""

    def __init__(
        self,
        repository: GraphRepository,
        model: Model,
        system_message: str | None = None,
        configuration: str = COPILOT,
        profile: Profile | None = None,
    ) -> None:
        if configuration not in CONFIGURATIONS:
            raise ValueError(f"configuration must be copilot or llm-only, not {configuration!r}")
        copilot = configuration == COPILOT
        if profile is not None and not copilot:
            raise ValueError("a profile gives tools: it is for the copilot configuration only")
        self._repository = repository
        self.identifiers = repository_pattern(repository)
        self._model = model
        self.configuration = configuration
        self.profile = profile
        self._tools = profile.tools if profile is not None else DEFAULT_TOOLS
        default_message = profile.system_message if profile is not None else SYSTEM_MESSAGE
        self.system_message = system_message or (default_message if copilot else LLM_ONLY_SYSTEM_MESSAGE)
        self.tools = tool_specs(self._tools) if copilot else ()

    @property
    def model(self) -> Model:
        """The model of the agent (read by the recording of the smoke test)."""
        return self._model

    async def answer(self, question: str) -> Answer:
        """Run one turn and return the answer with the tool calls of the turn."""
        calls: list[ToolCall] = []

        def invoke(name: str, arguments: Mapping[str, Any]) -> Mapping[str, Any]:
            try:
                result = call(self._repository, name, arguments, self._tools)
            except ToolError as error:
                calls.append(ToolCall(name, _plain(arguments), error=str(error)))
                return {"error": str(error)}
            calls.append(ToolCall(name, _plain(arguments), result=result))
            return result

        text = (await self._model.run(question, self.system_message, self.tools, invoke)).strip()
        text = text or EMPTY_ANSWER  # cites nothing: the guardrail rejects it like any answer without evidence
        proposals = self._proposals(calls)
        if self.profile is not None:  # proposals made of several calls of the turn (plan step X13)
            proposals += tuple(self.profile.assemble(tuple(calls)))
        return Answer(question, text, cited_identifiers(text, self.identifiers), tuple(calls), proposals)

    def _proposals(self, calls: list[ToolCall]) -> tuple[Command, ...]:
        """One proposal per new identifier of the turn: a later draft with the same first identifier replaces it."""
        if self.profile is None:
            return ()
        proposals: dict[tuple[str, str], Command] = {}
        for tool_call in calls:
            proposal = self.profile.proposal(tool_call)
            if proposal is not None:
                key = (proposal.action, proposal.artifact.split(",")[0])
                proposals.pop(key, None)
                proposals[key] = proposal
        return tuple(proposals.values())


def _plain(arguments: Any) -> Any:
    return dict(arguments) if isinstance(arguments, Mapping) else arguments
