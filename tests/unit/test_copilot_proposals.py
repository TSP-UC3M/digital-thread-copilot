"""Unit tests of the confirmed write of a drafted test case (plan step H4, FR-GEN-01, FR-GEN-04, FR-GRD-02).

Every test works on a copy of the case study in a temporary folder (data/gpca, the shapes and the ontology):
nothing is ever written to data/. The re-ingestion uses `case_study_repository` of the entry point on the copy.
"""

import shutil
from pathlib import Path

import pytest
import rdflib
import yaml

from digital_thread_copilot.__main__ import case_study_repository
from digital_thread_copilot.copilot.commands import Commands
from digital_thread_copilot.copilot.proposals import AddTestCase, ProposalError, propose_test_case
from digital_thread_copilot.core.tools import ToolError, call

ROOT = Path(__file__).resolve().parents[2]
SOURCE_TESTS = ROOT / "data" / "gpca" / "tests" / "test-cases.yaml"


@pytest.fixture
def root(tmp_path) -> Path:
    for folder in ("data/gpca", "shapes", "ontology"):
        shutil.copytree(ROOT / folder, tmp_path / folder)
    return tmp_path


def cases_file(root: Path) -> Path:
    return root / "data" / "gpca" / "tests" / "test-cases.yaml"


def verified_by(repository, requirement: str) -> list[str]:
    rows = repository.query(
        "SELECT ?id WHERE { ?t dtc:verifies ?r ; dcterms:identifier ?id . ?r dcterms:identifier ?rid }",
        {"rid": rdflib.Literal(requirement)},
    )
    return sorted(str(row[0]) for row in rows)


@pytest.mark.req("FR-GEN-01")
@pytest.mark.req("FR-GRD-02")
def test_a_confirmed_draft_is_written_and_appears_in_the_graph_after_re_ingestion(root):
    file = cases_file(root)
    repository = case_study_repository(root)
    commands = Commands(confirm=lambda command: True)

    first = propose_test_case(repository, "GPCA-R10", file)
    assert commands.run(first) is True
    after_first = case_study_repository(root)
    assert verified_by(after_first, "GPCA-R10") == ["GPCA-T13"]

    second = propose_test_case(after_first, "GPCA-R12", file)
    assert second.artifact == "GPCA-T14"
    assert commands.run(second) is True
    after_second = case_study_repository(root)
    assert verified_by(after_second, "GPCA-R12") == ["GPCA-T14"]
    assert call(after_second, "coverage_gaps", {})["requirements"] == []

    written = yaml.safe_load(file.read_text(encoding="utf-8"))["test_cases"]
    assert [item["id"] for item in written[-2:]] == ["GPCA-T13", "GPCA-T14"]
    assert [(entry.action, entry.artifact) for entry in commands.log] == [
        ("add test case", "GPCA-T13"),
        ("add test case", "GPCA-T14"),
    ]


@pytest.mark.req("FR-GRD-02")
def test_without_confirmation_the_file_is_unchanged_and_the_log_is_empty(root):
    file = cases_file(root)
    before = file.read_bytes()
    commands = Commands(confirm=lambda command: False)
    assert commands.run(propose_test_case(case_study_repository(root), "GPCA-R10", file)) is False
    assert file.read_bytes() == before
    assert commands.log == []
    assert verified_by(case_study_repository(root), "GPCA-R10") == []


def test_the_engineer_sees_the_draft_before_confirming(root):
    file = cases_file(root)
    seen = []
    command = propose_test_case(case_study_repository(root), "GPCA-R10", file)
    Commands(confirm=lambda c: seen.append(c.describe()) or False).run(command)
    assert seen[0].startswith("Add test case GPCA-T13 to test-cases.yaml:\n")
    shown = yaml.safe_load(seen[0].split("\n", 1)[1])
    assert shown == [dict(command.test_case)]
    assert shown[0]["verifies"] == ["GPCA-R10"]


def test_the_write_keeps_the_comments_and_the_existing_entries(root):
    file = cases_file(root)
    before = file.read_text(encoding="utf-8")
    Commands(confirm=lambda c: True).run(propose_test_case(case_study_repository(root), "GPCA-R10", file))
    after = file.read_text(encoding="utf-8")
    assert after.startswith(before)
    assert after[len(before) :].startswith('  - id: "GPCA-T13"\n')


def test_the_wording_of_the_model_is_written_when_given(root):
    file = cases_file(root)
    steps = {
        "title": "Keep vein open in PAUSED mode",
        "given": "The pump is in BASAL mode.",
        "when": "The pump enters PAUSED mode and the output flow rate is measured.",
        "then": "The output flow rate equals the keep-vein-open flow rate within the maximum flow tolerance.",
    }
    command = propose_test_case(case_study_repository(root), "GPCA-R10", file, steps)
    Commands(confirm=lambda c: True).run(command)
    written = yaml.safe_load(file.read_text(encoding="utf-8"))["test_cases"][-1]
    assert {key: written[key] for key in steps} == steps


@pytest.mark.req("FR-GEN-04")
def test_an_invalid_draft_is_not_proposed_and_its_errors_are_shown(root):
    with pytest.raises(ProposalError, match="given: 'the pump is paused' does not match") as error:
        propose_test_case(case_study_repository(root), "GPCA-R10", cases_file(root), {"given": "the pump is paused"})
    assert error.value.errors and error.value.requirement == "GPCA-R10"


def test_a_requirement_with_a_test_gets_no_proposal(root):
    with pytest.raises(ToolError, match="already verified"):
        propose_test_case(case_study_repository(root), "GPCA-R04", cases_file(root))


def test_a_stale_draft_is_not_written_twice(root):
    file = cases_file(root)
    repository = case_study_repository(root)
    first = propose_test_case(repository, "GPCA-R10", file)
    stale = propose_test_case(repository, "GPCA-R12", file)  # drafted before the first write: also GPCA-T13
    commands = Commands(confirm=lambda c: True)
    commands.run(first)
    before = file.read_bytes()
    with pytest.raises(ToolError, match="GPCA-T13 is already in test-cases.yaml"):
        commands.run(stale)
    assert file.read_bytes() == before
    assert len(commands.log) == 1


def test_the_command_follows_the_protocol_of_the_commands(root):
    command = propose_test_case(case_study_repository(root), "GPCA-R12", cases_file(root))
    assert isinstance(command, AddTestCase)
    assert (command.action, command.artifact) == ("add test case", "GPCA-T13")
    assert callable(command.describe) and callable(command.execute)


def test_the_real_test_case_file_is_never_written_by_these_tests():
    document = yaml.safe_load(SOURCE_TESTS.read_text(encoding="utf-8"))
    assert [item["id"] for item in document["test_cases"]][-1] == "GPCA-T12"
