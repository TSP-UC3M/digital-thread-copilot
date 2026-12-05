"""What the web chat shows for one answer of the copilot, as plain data (plan step H8, FR-UI-01).

No Chainlit here, so that the presentation can be tested without a server. Nothing is decided here: the answer,
its cited identifiers, the tool calls of each turn and the rejections all come from the guardrail
(`copilot.guardrail.GuardedAnswer`). Each identifier is linked to its section of the page "Case study artifacts"
of the published documentation (`docs/case-study.md`, generated from the same graph by
`scripts/case_study_page.py`).
"""

import json
import re
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass
from typing import Any

from digital_thread_copilot.copilot.agent import IDENTIFIER
from digital_thread_copilot.copilot.guardrail import GuardedAnswer
from digital_thread_copilot.copilot.ports import ToolCall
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
        parts = [
            _count(len(result.get(key, ())), words)
            for key, words in (("model_elements", "model element"), ("requirements", "requirement"))
        ]
        return f"{', '.join(parts)}, {_count(len(result.get('test_cases', ())), 'test case')} affected"
    if call.name == "test_results":
        results = list(result.get("results", ()))
        return _count(len(results), "test case") + (f" ({_statuses(results)})" if results else "")
    if call.name == "coverage_gaps":
        return _count(len(result.get("requirements", ())), "requirement") + " without test case"
    if call.name == "search":
        return _count(len(result.get("results", ())), "matching artifact")
    return "done"


def _subject(arguments: Mapping[str, Any]) -> str:
    for key in ("id", "satisfied_by", "query"):
        value = arguments.get(key) if isinstance(arguments, Mapping) else None
        if value:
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
