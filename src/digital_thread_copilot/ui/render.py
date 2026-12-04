"""What the web chat shows for one answer of the copilot, as plain data (plan step H8, FR-UI-01).

No Chainlit here, so that the presentation can be tested without a server. Nothing is decided here: the answer,
its cited identifiers, the tool calls of each turn and the rejections all come from the guardrail
(`copilot.guardrail.GuardedAnswer`).
"""

import json
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass
from typing import Any

from digital_thread_copilot.copilot.guardrail import GuardedAnswer

Ask = Callable[[str], Awaitable[GuardedAnswer]]
"""The question callable given by the composition root: the agent behind the guardrail."""


@dataclass(frozen=True)
class ToolStep:
    """One tool call of the agent, as a step of the chat."""

    name: str
    input: str
    output: str
    is_error: bool
    language: str
    """How the chat shows the output: `json` for a result, `text` for the error message of a refused call."""


def _json(value: Mapping[str, Any] | None) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, default=str)


def tool_steps(answer: GuardedAnswer) -> list[ToolStep]:
    """Every tool call of every turn, in order; a refused call shows its error message."""
    steps = []
    for number, turn in enumerate(answer.turns, start=1):
        for call in turn.tool_calls:
            name = call.name if len(answer.turns) == 1 else f"{call.name} (try {number})"
            if call.error is not None:
                steps.append(ToolStep(name, _json(call.arguments), call.error, True, "text"))
            else:
                steps.append(ToolStep(name, _json(call.arguments), _json(call.result), False, "json"))
    return steps


def answer_text(answer: GuardedAnswer) -> str:
    """The answer given to the user, then the artifacts it cites and what the guardrail did."""
    lines = [answer.text.strip()]
    if answer.cited:
        lines += ["", "**Cited artifacts:** " + ", ".join(f"`{identifier}`" for identifier in answer.cited)]
    if answer.rejections:
        reasons = " ".join(rejection.reason for rejection in answer.rejections)
        action = "replaced the answer by the fixed reply" if answer.replaced else "asked the model once more"
        lines += ["", f"_Guardrail: {action} ({reasons})_"]
    return "\n".join(lines)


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
