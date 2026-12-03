"""Demonstration scenario of the copilot (plan step H7, NFR-OPS-03).

A scenario is a list of questions, each with the identifiers its answer must cite (`required`) and those it
may cite (`acceptable`). Every question goes through the agent and the guardrail; a step passes when the answer
given to the user cites every required identifier and no identifier outside the required and acceptable ones.
With the replay model (the default), the scenario runs without any credential or network.

Until the full scenario of step J4, the scenario is the 5 smoke questions of step H2
(`tests/fixtures/copilot/smoke-questions.yaml`), two of which follow the example queries of the statement.
"""

from collections.abc import Awaitable, Callable, Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

import yaml

from digital_thread_copilot.copilot.guardrail import GuardedAnswer


@dataclass(frozen=True)
class Step:
    """One question of the scenario with its expected identifiers."""

    id: str
    question: str
    required: frozenset[str]
    acceptable: frozenset[str] = frozenset()


@dataclass(frozen=True)
class Outcome:
    """The answer of one step and its check."""

    step: Step
    answer: GuardedAnswer

    @property
    def missing(self) -> tuple[str, ...]:
        """Required identifiers the answer does not cite."""
        return tuple(sorted(self.step.required - set(self.answer.cited)))

    @property
    def unexpected(self) -> tuple[str, ...]:
        """Cited identifiers that are neither required nor acceptable."""
        allowed = self.step.required | self.step.acceptable
        return tuple(identifier for identifier in self.answer.cited if identifier not in allowed)

    @property
    def passed(self) -> bool:
        return not self.missing and not self.unexpected


def load_scenario(path: Path) -> tuple[Step, ...]:
    """Read a scenario file: a YAML mapping with a list `questions` of `id`, `text`, `required`, `acceptable`."""
    document = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    return tuple(
        Step(
            str(item["id"]),
            str(item["text"]),
            frozenset(item["required"]),
            frozenset(item.get("acceptable", [])),
        )
        for item in document["questions"]
    )


async def run_scenario(ask: Callable[[str], Awaitable[GuardedAnswer]], steps: Iterable[Step]) -> list[Outcome]:
    """Ask every question in order and return the outcomes."""
    return [Outcome(step, await ask(step.question)) for step in steps]


def report(outcomes: Sequence[Outcome], model: str) -> str:
    """Plain text report of a run of the scenario, one block per step and a final count."""
    lines = [f"Demonstration scenario, model: {model}", ""]
    for outcome in outcomes:
        answer = outcome.answer
        tools = ", ".join(call.name for turn in answer.turns for call in turn.tool_calls) or "none"
        lines += [
            f"[{'PASS' if outcome.passed else 'FAIL'}] {outcome.step.id}: {outcome.step.question}",
            "  answer: " + answer.text.replace("\n", "\n    "),
            f"  tools called: {tools}; guardrail: {'replaced the answer' if answer.replaced else 'accepted'}",
        ]
        if outcome.missing:
            lines.append(f"  missing: {', '.join(outcome.missing)}")
        if outcome.unexpected:
            lines.append(f"  not expected: {', '.join(outcome.unexpected)}")
    passed = sum(outcome.passed for outcome in outcomes)
    lines += ["", f"{passed}/{len(outcomes)} steps passed"]
    return "\n".join(lines)
