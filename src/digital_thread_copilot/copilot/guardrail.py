"""Guardrail of the copilot: no answer cites an identifier without tool evidence (plan step H3, ADR-0016).

Option (b) with (d) of ADR-0016 (decision H3-G): an answer is accepted only if every identifier it cites appears
in the results of the tools called in the same turn; otherwise the agent is asked once more, with an instruction
that names the rejected identifiers, and if that answer is rejected too the fixed reply is returned. An answer
must also cite at least one identifier or be the fixed reply (FR-AGT-02, FR-GRD-03), so an out-of-scope answer
ends as the fixed reply.

The checks are a chain of validators (Chain of Responsibility, ADR-0017): each one accepts the answer or returns
a rejection, and the first rejection stops the chain. An identifier returned by a tool exists in the graph, so the
chain also enforces FR-GRD-01. Only successful tool results count as evidence: the message of a refused call may
repeat the identifier that was refused.

Only the values of a result that are an identifier count as evidence, never an identifier written inside the text
of an artifact or inside a value that the tool repeats from its arguments (NFR-SEC-02, plan step X5 of version 2):
an instruction hidden in a requirement that names an identifier does not ground an answer that cites it.

The guardrail applies to the copilot only. The raw answer of every turn is kept, because the evaluation reads
precision and hallucination rate on the raw answer and reports them after the guardrail next to it
(docs/evaluation-protocol.md).
"""

from collections.abc import Awaitable, Callable, Iterator, Mapping, Sequence
from dataclasses import dataclass

from digital_thread_copilot.copilot.agent import ANY_IDENTIFIER, NO_SUPPORTING_ARTIFACT
from digital_thread_copilot.copilot.commands import Command
from digital_thread_copilot.copilot.ports import Answer, ToolCall

RETRY_INSTRUCTION = (
    "Your previous answer was rejected: {reason} Call the tools again and cite only identifiers that the tools "
    f"return in this turn. If no tool result supports an answer, reply exactly: {NO_SUPPORTING_ARTIFACT}"
)
"""Added to the question for the retry of option (d); `{reason}` names the rejected identifiers."""


@dataclass(frozen=True)
class Rejection:
    """Why a validator rejected an answer, with the identifiers concerned."""

    reason: str
    identifiers: tuple[str, ...] = ()


Validator = Callable[[Answer], Rejection | None]
"""One link of the chain: returns None to accept the answer, or the rejection."""


TEXT_FIELDS = frozenset(
    {"text", "title", "doc", "name", "given", "when", "then", "reason", "query", "markdown", "snippet", "errors"}
)
"""Keys of tool results whose values are text (of an artifact, of a report, or repeated from the arguments)."""


def _identifier_values(value: object, key: str | None = None) -> Iterator[str]:
    """The values of a tool result that are exactly one identifier, outside the text fields."""
    if key in TEXT_FIELDS:
        return
    if isinstance(value, Mapping):
        for name, item in value.items():
            yield from _identifier_values(item, str(name))
    elif isinstance(value, list | tuple):
        for item in value:
            yield from _identifier_values(item, key)
    elif isinstance(value, str) and ANY_IDENTIFIER.fullmatch(value):
        yield value


def evidence(tool_calls: Sequence[ToolCall]) -> frozenset[str]:
    """Identifiers returned as values by the successful tool calls of one turn (not those inside a text)."""
    found: set[str] = set()
    for tool_call in tool_calls:
        if tool_call.result is not None:
            found.update(_identifier_values(tool_call.result))
    return frozenset(found)


def cites_an_identifier(answer: Answer) -> Rejection | None:
    """An answer cites at least one identifier of the thread (FR-AGT-02); out of scope, it is the fixed reply."""
    if answer.cited:
        return None
    return Rejection("the answer cites no artifact identifier.")


def cites_only_tool_evidence(answer: Answer) -> Rejection | None:
    """Every cited identifier appears in the tool results of the same turn (option b of ADR-0016, FR-GRD-01)."""
    unsupported = tuple(identifier for identifier in answer.cited if identifier not in evidence(answer.tool_calls))
    if not unsupported:
        return None
    return Rejection(f"no tool returned {', '.join(unsupported)} in this turn.", unsupported)


VALIDATORS: tuple[Validator, ...] = (cites_an_identifier, cites_only_tool_evidence)
"""The chain, in order."""


def check(answer: Answer, validators: Sequence[Validator] = VALIDATORS) -> Rejection | None:
    """Run the chain on one answer: the fixed reply is always accepted; the first rejection stops the chain."""
    if answer.text.strip() == NO_SUPPORTING_ARTIFACT:
        return None
    for validator in validators:
        rejection = validator(answer)
        if rejection is not None:
            return rejection
    return None


@dataclass(frozen=True)
class GuardedAnswer:
    """The answer given to the user, with every turn of the agent and the rejections of the guardrail."""

    question: str
    text: str
    cited: tuple[str, ...]
    turns: tuple[Answer, ...]
    rejections: tuple[Rejection, ...]

    @property
    def replaced(self) -> bool:
        """True when the guardrail returned the fixed reply in place of the answers of the agent."""
        return len(self.rejections) == len(self.turns)

    @property
    def proposals(self) -> tuple[Command, ...]:
        """The proposals of the accepted turn, to confirm in the interface; none after the fixed reply."""
        return () if self.replaced else self.turns[-1].proposals

    @property
    def raw(self) -> Answer:
        """The first answer of the agent, before the guardrail (read by the evaluation)."""
        return self.turns[0]


class Guardrail:
    """Asks the agent, checks its answer, retries once with an explicit instruction, then falls back."""

    def __init__(
        self,
        ask: Callable[[str], Awaitable[Answer]],
        retries: int = 1,
        validators: Sequence[Validator] = VALIDATORS,
    ) -> None:
        if retries < 0:
            raise ValueError("retries must be zero or more")
        self._ask = ask
        self._retries = retries
        self._validators = tuple(validators)

    async def answer(self, question: str) -> GuardedAnswer:
        """Return the first accepted answer, or the fixed reply once every try is rejected.

        Each answer is checked against the tool calls of its own turn only: the evidence of a rejected turn does
        not ground a later answer.
        """
        turns: list[Answer] = []
        rejections: list[Rejection] = []
        prompt = question
        for _ in range(self._retries + 1):
            answer = await self._ask(prompt)
            turns.append(answer)
            rejection = check(answer, self._validators)
            if rejection is None:
                return GuardedAnswer(question, answer.text, answer.cited, tuple(turns), tuple(rejections))
            rejections.append(rejection)
            prompt = f"{question}\n\n{RETRY_INSTRUCTION.format(reason=rejection.reason)}"
        return GuardedAnswer(question, NO_SUPPORTING_ARTIFACT, (), tuple(turns), tuple(rejections))
