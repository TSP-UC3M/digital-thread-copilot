"""Confirmed, logged write actions of the copilot (plan step H3, FR-GRD-02 and FR-GRD-04; ADR-0017).

Command pattern: each write is an object that is shown to the engineer, executed only after the engineer
confirms it, then logged with the date, the action of the user and the affected artifact. The tools of
`core.tools` only read the graph; a tool that proposes a new artifact (plan step H4) returns it, and the
caller wraps the write in a command given to `Commands.run`. Without confirmation nothing is executed and
nothing is logged.

How the engineer is asked is a port (`Confirm`): the chat interface of step H8 asks in the conversation; a
test answers yes or no.
"""

from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Protocol


class Command(Protocol):
    """One write action on the artifacts of the thread."""

    action: str
    """What the command does, in a few words (for example "add test case")."""

    artifact: str
    """Identifier of the affected artifact (for example GPCA-T13)."""

    def describe(self) -> str:
        """What the engineer is asked to confirm: the write and its content, in plain text."""
        ...

    def execute(self) -> None:
        """Make the write; called only after confirmation."""
        ...


Confirm = Callable[[Command], bool]
"""Asks the engineer about one command: True to confirm it, False to cancel it."""


@dataclass(frozen=True)
class LogEntry:
    """One confirmed write: date (UTC, ISO 8601), action of the user, action of the command, artifact."""

    date: str
    user_action: str
    action: str
    artifact: str


CONFIRMED = "confirmed"
"""The action of the user recorded for every executed command."""


class Commands:
    """Runs write commands: shows each one, executes it only after confirmation, then logs it."""

    def __init__(self, confirm: Confirm, clock: Callable[[], datetime] = lambda: datetime.now(UTC)) -> None:
        self._confirm = confirm
        self._clock = clock
        self.log: list[LogEntry] = []

    def run(self, command: Command) -> bool:
        """Ask for confirmation; on yes execute and log the command and return True, otherwise return False."""
        if not self._confirm(command):
            return False
        command.execute()
        date = self._clock().isoformat(timespec="seconds")
        self.log.append(LogEntry(date, CONFIRMED, command.action, command.artifact))
        return True
