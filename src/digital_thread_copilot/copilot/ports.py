"""Port of the language model, as seen by the agent (hexagonal architecture, ADR-0017).

The agent owns the tools and their evidence; a model only decides which tool to call and writes the answer.
The package `llm` implements this port twice (Strategy, ADR-0010): a live model through the GitHub Copilot SDK
and the replay of recorded turns.
"""

from collections.abc import Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any, Protocol

from digital_thread_copilot.copilot.commands import Command


@dataclass(frozen=True)
class ToolSpec:
    """A tool as the model sees it: name, description and JSON Schema of its arguments."""

    name: str
    description: str
    parameters: Mapping[str, Any]


@dataclass(frozen=True)
class ToolCall:
    """One call of a tool during a turn, with its result or the error returned to the model."""

    name: str
    arguments: Mapping[str, Any]
    result: Mapping[str, Any] | None = None
    error: str | None = None


@dataclass(frozen=True)
class Answer:
    """Answer of one turn: the text, the identifiers it cites and the tool calls that are its evidence.

    `proposals` are the writes drafted during the turn (for example by a generation tool of step H5): the
    interface shows each one and runs it through `copilot.commands.Commands` only if the engineer confirms it.
    """

    question: str
    text: str
    cited: tuple[str, ...]
    tool_calls: tuple[ToolCall, ...] = field(default=())
    proposals: tuple[Command, ...] = field(default=())


Invoke = Callable[[str, Mapping[str, Any]], Mapping[str, Any]]
"""Runs a tool by name: returns its result, or `{"error": message}` when the call is refused."""


def signal_step(invoke: Invoke) -> None:
    """Tell the agent that the model starts another step, with the results of the previous one (`copilot.turn`)."""
    new_step = getattr(invoke, "new_step", None)
    if new_step is not None:
        new_step()


class Model(Protocol):
    """A language model that answers one question, calling the tools it is given through `invoke`."""

    name: str

    def run(self, question: str, system: str, tools: Sequence[ToolSpec], invoke: Invoke) -> Awaitable[str]:
        """Return the final answer text of the turn."""
        ...
