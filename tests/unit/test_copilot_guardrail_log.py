"""Unit tests of the log of confirmed writes (FR-GRD-04; plan step X5 of version 2, ADR-0017).

Criterion of the baseline: after a confirmed generation, the log has exactly one new entry. Each entry holds the
date (UTC, ISO 8601), the action of the user and the affected artifact. The writes are the real commands of
`copilot.proposals` (a drafted test case, an architecture), proposed by the agent with the profile `generation`
and a scripted fake model, or built directly. Every write goes to a copy of the case study in a temporary folder,
never to data/.
"""

import asyncio
import shutil
from datetime import UTC, datetime
from pathlib import Path

import pytest

from digital_thread_copilot.__main__ import case_study_repository
from digital_thread_copilot.copilot.agent import Agent
from digital_thread_copilot.copilot.commands import CONFIRMED, Commands, LogEntry
from digital_thread_copilot.copilot.proposals import generation_profile, propose_architecture, propose_test_case
from digital_thread_copilot.core.tools import ToolError

ROOT = Path(__file__).resolve().parents[2]
NOON = datetime(2026, 12, 16, 12, 0, tzinfo=UTC)
PARTS = [
    {
        "name": "DeliveryInterlock",
        "doc": "Stops the pump mechanism unless the pump is in therapy.",
        "satisfies": ["GPCA-R01", "GPCA-R02"],
    },
]


class ScriptedModel:
    """Fake model: calls the given tools in order, then answers with a fixed text."""

    name = "scripted"

    def __init__(self, calls: list[tuple[str, dict]], text: str) -> None:
        self.calls = calls
        self.text = text

    async def run(self, question, system, tools, invoke):
        for name, arguments in self.calls:
            invoke(name, arguments)
        return self.text


class Clock:
    """A clock that moves one minute at each reading, so that each entry has its own date."""

    def __init__(self, start: datetime = NOON) -> None:
        self.now = start

    def __call__(self) -> datetime:
        now, self.now = self.now, self.now.replace(minute=self.now.minute + 1)
        return now


@pytest.fixture
def root(tmp_path) -> Path:
    for folder in ("data/gpca", "shapes", "ontology"):
        shutil.copytree(ROOT / folder, tmp_path / folder)
    return tmp_path


def case_study(root: Path) -> Path:
    return root / "data" / "gpca"


def generate(root: Path, calls: list[tuple[str, dict]]):
    """One turn of the agent with the profile `generation` on the copy: its proposals, to confirm."""
    agent = Agent(
        case_study_repository(root), ScriptedModel(calls, "Draft ready."), profile=generation_profile(case_study(root))
    )
    return asyncio.run(agent.answer("Draft a test case for GPCA-R10.")).proposals


@pytest.mark.req("FR-GRD-04")
def test_a_confirmed_generation_adds_exactly_one_entry_with_date_user_action_and_artifact(root):
    commands = Commands(confirm=lambda command: True, clock=Clock())
    test_cases = case_study(root) / "tests" / "test-cases.yaml"
    assert commands.run(propose_test_case(case_study_repository(root), "GPCA-R12", test_cases)) is True
    before = list(commands.log)
    (proposal,) = generate(root, [("draft_test_case", {"requirement": "GPCA-R10"})])

    assert commands.run(proposal) is True

    assert commands.log[: len(before)] == before, "earlier entries are kept unchanged"
    assert commands.log[len(before) :] == [
        LogEntry("2026-12-16T12:01:00+00:00", CONFIRMED, "add test case", "GPCA-T14")
    ]
    assert "GPCA-T14" in test_cases.read_text(encoding="utf-8")


@pytest.mark.req("FR-GRD-04")
def test_each_confirmed_write_adds_one_entry_and_a_refused_one_adds_none(root):
    answers = iter([True, False, True])
    commands = Commands(confirm=lambda command: next(answers), clock=Clock())
    test_cases = case_study(root) / "tests" / "test-cases.yaml"
    model_file = case_study(root) / "model" / "gpca.sysml"

    first = propose_test_case(case_study_repository(root), "GPCA-R10", test_cases)
    assert commands.run(first) is True
    assert len(commands.log) == 1

    refused = propose_test_case(case_study_repository(root), "GPCA-R12", test_cases)
    assert commands.run(refused) is False
    assert len(commands.log) == 1, "a refused write is not executed and not logged"

    architecture = propose_architecture(case_study_repository(root), ["GPCA-R01", "GPCA-R02"], PARTS, model_file)
    assert commands.run(architecture) is True

    assert commands.log == [
        LogEntry("2026-12-16T12:00:00+00:00", CONFIRMED, "add test case", "GPCA-T13"),
        LogEntry("2026-12-16T12:01:00+00:00", CONFIRMED, "add architecture", architecture.artifact),
    ]


@pytest.mark.req("FR-GRD-04")
def test_every_proposal_of_one_turn_confirmed_gives_one_entry_each(root):
    commands = Commands(confirm=lambda command: True, clock=Clock())
    proposals = generate(
        root,
        [
            ("draft_test_case", {"requirement": "GPCA-R10"}),
            (
                "propose_architecture",
                {"name": "DeliveryInterlock", "description": "Stops.", "requirements": "GPCA-R01"},
            ),
        ],
    )
    assert len(proposals) == 2

    for proposal in proposals:
        assert commands.run(proposal) is True

    assert [(entry.action, entry.artifact) for entry in commands.log] == [
        (proposal.action, proposal.artifact) for proposal in proposals
    ]
    assert len({entry.date for entry in commands.log}) == 2


@pytest.mark.req("FR-GRD-04")
def test_a_write_that_fails_after_confirmation_adds_no_entry(root):
    commands = Commands(confirm=lambda command: True, clock=Clock())
    command = propose_test_case(case_study_repository(root), "GPCA-R10", case_study(root) / "tests" / "test-cases.yaml")
    assert commands.run(command) is True
    written = (case_study(root) / "tests" / "test-cases.yaml").read_bytes()

    with pytest.raises(ToolError, match="already in test-cases.yaml"):
        commands.run(command)  # the same draft twice: the second write is refused by the command

    assert len(commands.log) == 1, "only the writes that happened are logged"
    assert (case_study(root) / "tests" / "test-cases.yaml").read_bytes() == written


@pytest.mark.req("FR-GRD-04")
def test_the_date_of_an_entry_is_utc_iso_8601_by_default(root):
    commands = Commands(confirm=lambda command: True)
    command = propose_test_case(case_study_repository(root), "GPCA-R10", case_study(root) / "tests" / "test-cases.yaml")
    start = datetime.now(UTC).replace(microsecond=0)

    commands.run(command)

    (entry,) = commands.log
    date = datetime.fromisoformat(entry.date)
    assert date.utcoffset().total_seconds() == 0
    assert start <= date <= datetime.now(UTC)
    assert entry.user_action == CONFIRMED and entry.artifact == "GPCA-T13"
