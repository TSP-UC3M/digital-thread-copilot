"""Unit tests of the confirmed, logged write actions of the copilot (plan step H3, FR-GRD-02; ADR-0017).

The command used here writes a copy of the test case file in a temporary folder; the write of a generated test
case comes with the second pull request of step H4.
"""

from datetime import UTC, datetime
from pathlib import Path

import pytest

from digital_thread_copilot.copilot.commands import CONFIRMED, Commands, LogEntry

ROOT = Path(__file__).resolve().parents[2]
TEST_CASES = ROOT / "data" / "gpca" / "tests" / "test-cases.yaml"
NEW_TEST_CASE = "  - id: GPCA-T13\n    title: Draft for the test of the guardrail\n"


class AppendToFile:
    """Command of the test: appends text to a file."""

    action = "add test case"
    artifact = "GPCA-T13"

    def __init__(self, path: Path) -> None:
        self.path = path

    def describe(self) -> str:
        return f"Append to {self.path.name}:\n{NEW_TEST_CASE}"

    def execute(self) -> None:
        with self.path.open("a", encoding="utf-8") as file:
            file.write(NEW_TEST_CASE)


@pytest.fixture
def copy(tmp_path) -> Path:
    path = tmp_path / "test-cases.yaml"
    path.write_bytes(TEST_CASES.read_bytes())
    return path


@pytest.mark.req("FR-GRD-02")
def test_without_confirmation_the_repository_is_unchanged(copy):
    shown = []

    def refuse(command):
        shown.append(command.describe())
        return False

    commands = Commands(refuse)
    assert commands.run(AppendToFile(copy)) is False
    assert copy.read_bytes() == TEST_CASES.read_bytes()
    assert commands.log == []
    assert shown == [f"Append to test-cases.yaml:\n{NEW_TEST_CASE}"]


def test_a_confirmed_command_is_executed_and_logged_once(copy):
    commands = Commands(lambda command: True, clock=lambda: datetime(2026, 12, 3, 19, 0, tzinfo=UTC))
    assert commands.run(AppendToFile(copy)) is True
    assert copy.read_text(encoding="utf-8").endswith(NEW_TEST_CASE)
    assert commands.log == [LogEntry("2026-12-03T19:00:00+00:00", CONFIRMED, "add test case", "GPCA-T13")]
