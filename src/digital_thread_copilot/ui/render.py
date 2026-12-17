"""What the web chat shows for one answer of the copilot, as plain data (plan step H8, FR-UI-01).

No Chainlit here, so that the presentation can be tested without a server. Nothing is decided here: the answer,
its cited identifiers, the tool calls of each turn and the rejections all come from the guardrail
(`copilot.guardrail.GuardedAnswer`). Each identifier is linked to its section of the page "Case study artifacts"
of the published documentation (`docs/case-study.md`, generated from the same graph by
`scripts/case_study_page.py`). A proposal to confirm (decision H8-W2) is written as its draft, then the outcome.
"""

import json
import re
from collections.abc import Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any, Protocol

from digital_thread_copilot.copilot.agent import IDENTIFIER
from digital_thread_copilot.copilot.commands import Command
from digital_thread_copilot.copilot.guardrail import GuardedAnswer
from digital_thread_copilot.copilot.ports import ToolCall
from digital_thread_copilot.copilot.proposals import ProposalError, ToolError
from digital_thread_copilot.copilot.review import WorkingCopyChanges
from digital_thread_copilot.ui import picture, subgraph

Ask = Callable[[str], Awaitable[GuardedAnswer]]
"""The question callable given by the composition root: the agent behind the guardrail."""

ARTIFACTS_PAGE = "https://tsp-uc3m.github.io/digital-thread-copilot/case-study/"
"""Page of the case study artifacts on the published site; one section per identifier, anchored in lower case."""

MAX_CHAINS = 12
"""Chains written under an answer at most; the others are counted."""

_CODE = re.compile(r"(```.*?```|`[^`\n]*`)", re.DOTALL)
"""A fenced code block or a code span: its text is shown as is, so no link is written inside it."""

_LINKABLE = re.compile(rf"(?<![\[\w/#`-])({IDENTIFIER.pattern})(?![\]\w-])")
"""An identifier outside code that is not already the text or the address of a link."""

_CODE_IDENTIFIER = re.compile(rf"`({IDENTIFIER.pattern})`")
"""A code span that holds one identifier and nothing else: the whole span becomes the text of the link."""


@dataclass(frozen=True)
class ToolStep:
    """One tool call of the agent, as a step of the chat."""

    name: str
    input: str
    output: str
    is_error: bool
    language: str
    """How the chat shows the output: `json` for a result, `text` for the error message of a refused call."""
    summary: str = ""
    """What the call asked and found, in a few words (`trace GPCA-ME09: 3 linked artifacts`): the step title."""


STARTER_LENGTH = 70
"""Characters of a suggested question shown on its button at most; the whole question is still sent."""


def starter_label(question: str) -> str:
    """Text of the button of a suggested question: the question, cut at a word when it is too long for one line."""
    if len(question) <= STARTER_LENGTH:
        return question
    return question[: STARTER_LENGTH - 3].rsplit(" ", 1)[0].rstrip(",.:;?") + "..."


def artifact_url(identifier: str) -> str:
    """Address of the section of `identifier` on the page of the case study artifacts."""
    return f"{ARTIFACTS_PAGE}#{identifier.lower()}"


def linked(text: str) -> str:
    """`text` with each identifier of the case study written as a link to its section of the artifacts page.

    A code span that holds one identifier only is linked whole; an identifier inside a longer code span or a fenced
    code block is left as is, since a link there would show as raw text.
    """
    parts = _CODE.split(text)
    for number, part in enumerate(parts):
        if number % 2 == 0:
            parts[number] = _LINKABLE.sub(lambda match: f"[{match[1]}]({artifact_url(match[1])})", part)
        elif (code := _CODE_IDENTIFIER.fullmatch(part)) and not parts[number - 1].endswith("["):
            parts[number] = f"[{part}]({artifact_url(code[1])})"
    return "".join(parts)


def _json(value: Mapping[str, Any] | None) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, default=str)


def _count(number: int, singular: str, plural: str | None = None) -> str:
    return f"{number} {singular if number == 1 else plural or singular + 's'}"


def _statuses(results: list[Mapping[str, Any]]) -> str:
    counts: dict[str, int] = {}
    for row in results:
        counts[row.get("status", "")] = counts.get(row.get("status", ""), 0) + 1
    return ", ".join(f"{number} {status}" for status, number in sorted(counts.items()))


def found(call: ToolCall) -> str:
    """What a successful tool call found, in a few words, read from its result."""
    result = call.result or {}
    if call.name == "trace":
        return _count(len(result.get("links", ())), "linked artifact")
    if call.name == "impact":
        # A list left out of the result (input `kinds`, plan step X1) was not asked for: it is not counted as 0.
        parts = [
            _count(len(result[key]), words)
            for key, words in (
                ("model_elements", "model element"),
                ("requirements", "requirement"),
                ("test_cases", "test case"),
            )
            if key in result
        ]
        return f"{', '.join(parts)} affected" if parts else "no affected list asked for"
    if call.name == "test_results":
        results = list(result.get("results", ()))
        return _count(len(results), "test case") + (f" ({_statuses(results)})" if results else "")
    if call.name == "coverage_gaps":
        return _count(len(result.get("requirements", ())), "requirement") + " without test case"
    if call.name == "search":
        return _count(len(result.get("results", ())), "matching artifact")
    if call.name == "change_review":
        return (
            f"{_count(len(result.get('test_cases_to_rerun', ())), 'test case')} to re-run, "
            f"{_count(len(result.get('requirements_without_test', ())), 'requirement')} without test"
        )
    return "done"


def _subject(arguments: Mapping[str, Any]) -> str:
    for key in ("id", "satisfied_by", "query", "changed"):
        value = arguments.get(key) if isinstance(arguments, Mapping) else None
        if value:
            if key == "changed" and isinstance(value, list):
                return ", ".join(str(item) for item in value)
            return f'"{value}"' if key == "query" else str(value)
    return ""


def tool_steps(answer: GuardedAnswer) -> list[ToolStep]:
    """Every tool call of every turn, in order; a refused call shows its error message."""
    steps = []
    for number, turn in enumerate(answer.turns, start=1):
        for call in turn.tool_calls:
            name = call.name if len(answer.turns) == 1 else f"{call.name} (try {number})"
            title = " ".join(part for part in (name, _subject(call.arguments)) if part)
            if call.error is not None:
                steps.append(ToolStep(name, _json(call.arguments), call.error, True, "text", f"{title}: refused"))
            else:
                output = _json(call.result)
                steps.append(ToolStep(name, _json(call.arguments), output, False, "json", f"{title}: {found(call)}"))
    return steps


def _chain_text(graph: subgraph.Subgraph, chain: list[subgraph.Step]) -> str:
    parts = []
    for words, ends in chain:
        artifacts = ", ".join(
            identifier + (f" ({graph.node(identifier).status})" if graph.node(identifier).status else "")
            for identifier in ends
        )
        parts.append(f"-{words}-> {artifacts}" if words else artifacts)
    return " ".join(parts)


def trace_lines(answer: GuardedAnswer) -> list[str]:
    """The links returned by the tools of the accepted turn, written as chains (model element to result)."""
    graph = subgraph.subgraph(answer)
    if not graph.edges:
        return []
    chains = subgraph.chains(graph)
    lines = [_chain_text(graph, chain) for chain in chains[:MAX_CHAINS]]
    if len(chains) > MAX_CHAINS:
        lines.append(f"and {_count(len(chains) - MAX_CHAINS, 'more chain')} in the tool steps")
    return lines


def answer_text(answer: GuardedAnswer) -> str:
    """The answer given to the user, the trace it rests on, the artifacts it cites and what the guardrail did."""
    lines = [linked(answer.text.strip())]
    trace = trace_lines(answer)
    if trace:
        lines += ["", "**Trace** (links returned by the tools):", ""]
        lines += [f"- {linked(line)}" for line in trace]
    if answer.cited:
        cited = ", ".join(linked(f"`{identifier}`") for identifier in answer.cited)
        lines += ["", "**Cited artifacts:** " + cited]
    if answer.rejections:
        reasons = " ".join(rejection.reason for rejection in answer.rejections)
        action = "replaced the answer by the fixed reply" if answer.replaced else "asked the model once more"
        lines += ["", f"_Guardrail: {action} ({reasons})_"]
    return "\n".join(lines)


PICTURE_NAME = "subgraph.svg"
"""Name of the picture of the subgraph attached to an answer (plan step H9)."""


def subgraph_picture(answer: GuardedAnswer) -> str:
    """SVG picture of the artifacts and links returned by the tools of the answer; empty when there are none."""
    return picture.svg(subgraph.subgraph(answer))


NO_RECORDING = (
    "There is no recorded answer for this question. In replay mode only the recorded questions have an answer: "
    "pick one of the suggested questions."
)


def error_text(error: Exception) -> str:
    """Message shown when the copilot cannot answer; the details stay in the server log (paths of the server).

    A question without recording in replay mode (`LookupError`) gets a hint toward the suggested questions.
    """
    if isinstance(error, LookupError):
        return NO_RECORDING
    return f"The copilot could not answer ({type(error).__name__}). The details are in the log of the server."


class Workspace(Protocol):
    """What the chat may change, given by the composition root (decision H8-W2, FR-GRD-02).

    `dtc serve` gives a copy of the case study: drafts are written to the copy, never to `data/gpca`.
    """

    def draft(self, requirement: str) -> Command:
        """Draft a test case for `requirement`; raise ToolError or ProposalError when no draft is proposed."""
        ...

    def decide(self, command: Command, confirmed: bool) -> bool:
        """Run `command` through `Commands.run` with the answer of the engineer; True when it was written."""
        ...

    async def ask_generation(self, question: str) -> GuardedAnswer:
        """Answer with the profile `generation` of the agent (plan step H5, decision H5-T), behind the guardrail."""
        ...

    async def ask_review(self, changed: Sequence[str]) -> GuardedAnswer:
        """Review the change of the artifacts `changed` with the profile `review` (plan steps X4 and X18)."""
        ...

    def review_changes(self) -> WorkingCopyChanges:
        """The artifacts that the working copy changed, added or removed against the case study (plan step X6)."""
        ...


CONFIRM = "confirm"
CANCEL = "cancel"
"""Names of the two buttons under a proposal."""

DRAFT_COMMAND = "/draft"
"""Chat command that drafts a test case for a requirement, for example `/draft GPCA-R12`."""

_DRAFT = re.compile(r"\s*/draft\s+(\S+)\s*", re.IGNORECASE)

ARCHITECTURE_COMMAND = "/architecture"
"""Chat command that sends the rest of the message to the profile `generation` of the agent (plan step H5)."""

_ARCHITECTURE = re.compile(r"\s*/architecture\s+(.+?)\s*", re.IGNORECASE | re.DOTALL)

REVIEW_COMMAND = "/review"
"""Chat command that reviews a change with the profile `review` (plan steps X4 and X18): `/review GPCA-ME03 GPCA-R01`
reviews the named artifacts; `/review` alone reviews what the working copy changed against the case study."""

_REVIEW = re.compile(r"\s*/review(?:\s+(.*?))?\s*", re.IGNORECASE | re.DOTALL)
_SEPARATORS = re.compile(r"[\s,;]+")

NO_WORKSPACE = "This chat cannot write proposals: it was started without a working copy of the case study."


def draft_request(text: str) -> str | None:
    """The requirement of a `/draft GPCA-R12` message, in upper case; None for any other message."""
    match = _DRAFT.fullmatch(text)
    return match[1].upper() if match else None


def architecture_request(text: str) -> str | None:
    """The request of an `/architecture <request>` message, without the command; None for any other message."""
    match = _ARCHITECTURE.fullmatch(text)
    return match[1] if match else None


def review_request(text: str) -> tuple[str, ...] | None:
    """The identifiers of a `/review` message, in upper case and without repeats; empty for `/review` alone, which
    reviews the working copy; None for any other message."""
    match = _REVIEW.fullmatch(text)
    if match is None:
        return None
    words = (word.upper() for word in _SEPARATORS.split(match[1] or "") if word)
    return tuple(dict.fromkeys(words))


def _identifiers(identifiers: Sequence[str]) -> str:
    return ", ".join(linked(identifier) for identifier in identifiers) if identifiers else "none"


NO_CHANGE = (
    "Nothing to review: no model element, requirement or test case was changed or added in the working copy of the "
    "case study. Name the changed artifacts, for example `/review GPCA-ME03 GPCA-R01`."
)


def working_copy_text(changes: WorkingCopyChanges) -> str:
    """What `/review` alone found in the working copy: changed, added and removed artifacts, and what it reviews."""
    lines = [
        "**Changes of the working copy** (against the case study):",
        "",
        f"- Changed: {_identifiers(changes.changed)}",
        f"- Added: {_identifiers(changes.added)}",
        f"- Removed: {_identifiers(changes.removed)}",
    ]
    if changes.removed:
        lines += ["", "A removed artifact is not in the graph of the working copy any more: it is not reviewed."]
    if not changes.to_review:
        return "\n".join([*lines, "", NO_CHANGE])
    return "\n".join([*lines, "", f"Reviewing {_identifiers(changes.to_review)}."])


_KIND_WORDS = {"model_element": "model element", "requirement": "requirement", "test_case": "test case"}


def review_report(answer: GuardedAnswer) -> str:
    """The report of the last successful `change_review` call of the accepted turn, read from its result only:
    for each changed artifact what it affects, then the test cases to re-run and the requirements left without a
    test. Empty when the accepted turn has no such call (for example the fixed reply of the guardrail)."""
    results = [call.result for call in subgraph.accepted_calls(answer) if call.name == "change_review" and call.result]
    if not results:
        return ""
    result = results[-1]
    lines = ["**Change review** (result of the tool `change_review`):", ""]
    for change in result.get("changes", ()):
        kind = _KIND_WORDS.get(change.get("kind", ""), change.get("kind", ""))
        lines.append(f"- {linked(change['id'])} ({kind}) affects:")
        for key, words in (
            ("model_elements", "Model elements"),
            ("requirements", "Requirements"),
            ("test_cases", "Test cases"),
        ):
            lines.append(f"    - {words}: {_identifiers(change.get(key, ()))}")
    lines += ["", f"**Test cases to re-run:** {_identifiers(result.get('test_cases_to_rerun', ()))}", ""]
    untested = result.get("requirements_without_test", ())
    if untested:
        lines.append("**Requirements left without a test:**")
        lines += ["", *(f"- {linked(row['id'])} {row.get('title', '')}".rstrip() for row in untested)]
    else:
        lines.append("**Requirements left without a test:** none")
    return "\n".join(lines)


NO_REVIEW_RECORDING = (
    "There is no recorded review of this change. In replay mode only the recorded questions have an answer, and no "
    "review is recorded yet: start the chat with a live model to review a change."
)


def review_error_text(error: Exception) -> str:
    """Message shown when a change cannot be reviewed; a missing recording in replay mode is said as such."""
    return NO_REVIEW_RECORDING if isinstance(error, LookupError) else error_text(error)


def review_text(answer: GuardedAnswer) -> str:
    """The answer of the profile `review`, then the report of its tool call."""
    report = review_report(answer)
    return answer_text(answer) + (f"\n\n{report}" if report else "")


def proposal_text(command: Command) -> str:
    """The proposal as it will be written, shown before the engineer confirms it."""
    return "\n".join(
        [
            f"**Proposal:** {command.action} {linked(command.artifact)}. Nothing is written until you confirm.",
            "",
            "```sysml" if command.action == "add architecture" else "```yaml",
            command.describe().rstrip("\n"),
            "```",
        ]
    )


def confirm_question(command: Command) -> str:
    """Text above the buttons Confirm and Cancel."""
    return f"Write {command.artifact} to the working copy of the case study?"


def decision_text(command: Command, written: bool) -> str:
    """What happened after the answer of the engineer."""
    if not written:
        return f"Cancelled: {command.artifact} was not written."
    return (
        f"Confirmed: {command.artifact} written to the working copy and the graph ingested again; the tools of the "
        "next questions see it. In replay mode the text of a recorded answer does not change: read the tool steps."
    )


def _message(error: Exception) -> str | None:
    """The message of an error raised by a tool or a proposal (no server path in it), else None."""
    if isinstance(error, ToolError | ProposalError):
        return str(error)
    return None


def draft_error_text(requirement: str, error: Exception) -> str:
    """Message shown when no draft is proposed for `requirement`."""
    message = _message(error)
    if message is None:
        return f"No draft for {requirement} ({type(error).__name__}). The details are in the log of the server."
    return f"No draft for {requirement}: {message}"


def write_error_text(command: Command, error: Exception) -> str:
    """Message shown when a confirmed proposal could not be written; nothing was written."""
    message = _message(error) or f"{type(error).__name__}; the details are in the log of the server"
    return f"{command.artifact} was not written: {message}"
