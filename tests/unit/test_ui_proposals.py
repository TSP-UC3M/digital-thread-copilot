"""Proposals in the web chat (decision H8-W2, FR-GRD-02): texts of the chat and working copy of the case study."""

import json
from pathlib import Path

import pytest

from digital_thread_copilot.__main__ import GPCA, CaseStudyCopy
from digital_thread_copilot.copilot.guardrail import GuardedAnswer, Rejection
from digital_thread_copilot.copilot.ports import Answer
from digital_thread_copilot.copilot.proposals import ProposalError
from digital_thread_copilot.core.tools import ToolError, call
from digital_thread_copilot.ui import render


class Proposal:
    action = "add test case"
    artifact = "GPCA-T13"

    def describe(self) -> str:
        return 'Add test case GPCA-T13 to test-cases.yaml:\n- id: GPCA-T13\n  verifies: ["GPCA-R12"]\n'

    def execute(self) -> None:
        raise AssertionError("the chat never executes a proposal itself")


class NoModel:
    name = "none"

    async def run(self, question, system, tools, invoke):
        raise AssertionError("a draft needs no model")


def files_of(folder: Path) -> dict[str, bytes]:
    return {str(path.relative_to(folder)): path.read_bytes() for path in sorted(folder.rglob("*")) if path.is_file()}


def test_a_draft_request_names_one_requirement():
    assert render.draft_request("/draft GPCA-R12") == "GPCA-R12"
    assert render.draft_request("  /DRAFT gpca-r10 ") == "GPCA-R10"
    assert render.draft_request("/draft") is None
    assert render.draft_request("/draft GPCA-R10 GPCA-R12") is None
    assert render.draft_request("Is requirement GPCA-R12 verified by any test case?") is None


def test_a_proposal_is_shown_as_it_will_be_written_before_any_answer():
    text = render.proposal_text(Proposal())

    assert text.startswith(f"**Proposal:** add test case [GPCA-T13]({render.artifact_url('GPCA-T13')}).")
    assert "Nothing is written until you confirm." in text
    assert "```yaml\nAdd test case GPCA-T13 to test-cases.yaml:\n- id: GPCA-T13" in text
    assert text.endswith("```")
    assert "GPCA-T13" in render.confirm_question(Proposal())


def test_the_outcome_says_whether_the_proposal_was_written():
    assert render.decision_text(Proposal(), False) == "Cancelled: GPCA-T13 was not written."
    written = render.decision_text(Proposal(), True)
    assert written.startswith("Confirmed: GPCA-T13 written to the working copy")
    assert "replay mode" in written, "the known limit of replay mode is said where it shows"


def test_an_error_of_a_tool_or_of_the_schema_is_explained_and_any_other_is_not():
    refused = render.draft_error_text("GPCA-R03", ToolError("GPCA-R03 is already verified by GPCA-T03"))
    assert refused == "No draft for GPCA-R03: GPCA-R03 is already verified by GPCA-T03"
    invalid = render.draft_error_text("GPCA-R10", ProposalError("GPCA-R10", ["'when' is a required property"]))
    assert invalid.startswith("No draft for GPCA-R10: draft for GPCA-R10 not proposed")
    hidden = render.draft_error_text("GPCA-R10", OSError("/srv/app/data/gpca/tests/test-cases.yaml"))
    assert hidden == "No draft for GPCA-R10 (OSError). The details are in the log of the server."
    assert "/srv" not in render.write_error_text(Proposal(), OSError("/srv/app"))


def test_the_proposals_of_an_answer_are_those_of_the_accepted_turn_only():
    proposal = Proposal()
    rejected = Answer("q", "GPCA-X1", ("GPCA-X1",), (), (proposal,))
    accepted = Answer("q", "GPCA-T13", ("GPCA-T13",), (), (proposal,))
    retried = GuardedAnswer("q", accepted.text, accepted.cited, (rejected, accepted), (Rejection("no tool"),))
    replaced = GuardedAnswer("q", "No supporting artifact found.", (), (accepted,), (Rejection("no tool"),))

    assert retried.proposals == (proposal,)
    assert replaced.proposals == ()
    assert Answer("q", "t", ()).proposals == ()


@pytest.fixture(scope="module")
def case_study_copy(tmp_path_factory):
    return CaseStudyCopy(tmp_path_factory.mktemp("chat") / "gpca", NoModel())


def cases_of(copy: CaseStudyCopy, requirement: str) -> str:
    return json.dumps(call(copy.repository, "test_results", {"id": requirement}))


@pytest.mark.req("FR-GRD-02")
def test_the_working_copy_writes_nothing_for_a_cancelled_proposal(case_study_copy):
    before, logged = files_of(case_study_copy.folder), list(case_study_copy.commands.log)

    assert not case_study_copy.decide(case_study_copy.draft("GPCA-R10"), confirmed=False)

    assert files_of(case_study_copy.folder) == before
    assert case_study_copy.commands.log == logged, "nothing is logged without confirmation"


@pytest.mark.req("FR-GRD-02")
def test_the_working_copy_writes_a_confirmed_proposal_and_ingests_it_again(case_study_copy):
    source = files_of(GPCA)
    first = case_study_copy.draft("GPCA-R12")
    assert first.artifact == "GPCA-T13" and "GPCA-T13" not in cases_of(case_study_copy, "GPCA-R12")

    assert case_study_copy.decide(first, confirmed=True)

    assert "GPCA-T13" in cases_of(case_study_copy, "GPCA-R12"), "the graph of the copy holds the new test case"
    assert case_study_copy.commands.log[-1].artifact == "GPCA-T13"
    assert case_study_copy.draft("GPCA-R10").artifact == "GPCA-T14", "the next draft sees GPCA-T13"
    with pytest.raises(ToolError):
        case_study_copy.draft("GPCA-R12")
    assert files_of(GPCA) == source, "data/gpca is never written"


def test_the_working_copy_is_never_the_case_study_itself():
    with pytest.raises(ValueError):
        CaseStudyCopy(GPCA, NoModel())
