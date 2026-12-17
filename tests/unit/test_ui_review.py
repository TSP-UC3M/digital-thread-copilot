"""The chat command `/review` (version 2, plan step X18): a change reviewed with the profile `review` of plan step X4.

The texts of the chat are checked without Chainlit; the working copy of `dtc serve` answers a review with a scripted
fake model, behind the guardrail, and compares itself with the case study it follows (plan step X6).
"""

import asyncio
from pathlib import Path

import pytest

from digital_thread_copilot.__main__ import GPCA, CaseStudyCopy
from digital_thread_copilot.copilot.agent import IDENTIFIER, NO_SUPPORTING_ARTIFACT
from digital_thread_copilot.copilot.guardrail import GuardedAnswer, Rejection
from digital_thread_copilot.copilot.ports import Answer, ToolCall
from digital_thread_copilot.copilot.review import REVIEW_SYSTEM_MESSAGE, WorkingCopyChanges, review_request
from digital_thread_copilot.ui import render

RESULT = {
    "changes": [
        {
            "id": "GPCA-ME04",
            "kind": "model_element",
            "model_elements": ["GPCA-ME01"],
            "requirements": ["GPCA-R05"],
            "test_cases": ["GPCA-T06"],
            "requirements_without_test": [],
        },
        {
            "id": "GPCA-R12",
            "kind": "requirement",
            "model_elements": [],
            "requirements": [],
            "test_cases": [],
            "requirements_without_test": ["GPCA-R12"],
        },
    ],
    "test_cases_to_rerun": ["GPCA-T06"],
    "requirements_without_test": [{"id": "GPCA-R12", "title": "Bolus limit"}],
}
REVIEW_CALL = ToolCall("change_review", {"changed": ["GPCA-ME04", "GPCA-R12"]}, RESULT)
REFUSED = ToolCall("change_review", {"changed": ["GPCA-R99"]}, None, "unknown identifier GPCA-R99")


def reviewed(*calls: ToolCall, text: str = "GPCA-ME04 changed: re-run GPCA-T06.") -> GuardedAnswer:
    turn = Answer("q", text, tuple(IDENTIFIER.findall(text)), calls)
    return GuardedAnswer("q", turn.text, turn.cited, (turn,), ())


class ReviewModel:
    """Calls `change_review` with the identifiers of the question, then cites what the tool returned."""

    name = "scripted"

    def __init__(self) -> None:
        self.seen: list[tuple[str, str]] = []

    async def run(self, question, system, tools, invoke):
        self.seen.append((question, system))
        result = invoke("change_review", {"changed": list(dict.fromkeys(IDENTIFIER.findall(question)))})
        if "error" in result:
            return NO_SUPPORTING_ARTIFACT
        changed = ", ".join(change["id"] for change in result["changes"])
        return f"{changed} changed: re-run {', '.join(result['test_cases_to_rerun']) or 'no test case'}."


def test_a_review_request_names_the_changed_artifacts_or_none():
    assert render.review_request("/review GPCA-ME03 GPCA-R01") == ("GPCA-ME03", "GPCA-R01")
    assert render.review_request("  /REVIEW gpca-me03, gpca-r01;GPCA-ME03 ") == ("GPCA-ME03", "GPCA-R01")
    assert render.review_request("/review") == ()
    assert render.review_request(" /review  ") == ()
    assert render.review_request("/reviewer GPCA-R01") is None
    assert render.review_request("Review GPCA-R01") is None
    assert render.review_request("/draft GPCA-R12") is None
    assert render.draft_request("/review GPCA-R12") is None
    assert render.architecture_request("/review GPCA-R12") is None


def test_the_report_lists_what_each_change_affects_and_what_to_rerun():
    report = render.review_report(reviewed(REFUSED, REVIEW_CALL))

    link = render.linked
    assert report.startswith("**Change review** (result of the tool `change_review`):")
    assert f"- {link('GPCA-ME04')} (model element) affects:" in report
    assert f"    - Model elements: {link('GPCA-ME01')}" in report
    assert f"    - Requirements: {link('GPCA-R05')}" in report
    assert f"    - Test cases: {link('GPCA-T06')}" in report
    assert f"- {link('GPCA-R12')} (requirement) affects:" in report
    assert "    - Model elements: none" in report
    assert f"**Test cases to re-run:** {link('GPCA-T06')}" in report
    assert report.endswith(f"**Requirements left without a test:**\n\n- {link('GPCA-R12')} Bolus limit")


def test_a_change_that_leaves_every_requirement_tested_says_none():
    result = {**RESULT, "changes": RESULT["changes"][:1], "requirements_without_test": []}
    report = render.review_report(reviewed(ToolCall("change_review", {"changed": ["GPCA-ME04"]}, result)))

    assert report.endswith("**Requirements left without a test:** none")


def test_no_report_without_a_review_call_in_the_accepted_turn():
    assert render.review_report(reviewed(REFUSED)) == ""
    assert render.review_report(reviewed(REVIEW_CALL, text=NO_SUPPORTING_ARTIFACT)) == ""
    turn = Answer("q", "GPCA-T06", ("GPCA-T06",), (REVIEW_CALL,))
    replaced = GuardedAnswer("q", NO_SUPPORTING_ARTIFACT, (), (turn,), (Rejection("no tool"),))
    assert render.review_report(replaced) == ""
    assert render.review_text(replaced) == render.answer_text(replaced)


def test_the_review_text_is_the_answer_then_the_report():
    answer = reviewed(REVIEW_CALL)

    assert render.review_text(answer) == f"{render.answer_text(answer)}\n\n{render.review_report(answer)}"


def test_the_step_of_a_review_call_says_what_it_reviewed_and_found():
    steps = render.tool_steps(reviewed(REFUSED, REVIEW_CALL))

    assert [step.summary for step in steps] == [
        "change_review GPCA-R99: refused",
        "change_review GPCA-ME04, GPCA-R12: 1 test case to re-run, 1 requirement without test",
    ]


def test_the_changes_of_the_working_copy_are_shown_before_the_review():
    text = render.working_copy_text(WorkingCopyChanges(("GPCA-R12",), ("GPCA-T13",), ("GPCA-T02",)))

    link = render.linked
    assert f"- Changed: {link('GPCA-R12')}" in text and f"- Added: {link('GPCA-T13')}" in text
    assert f"- Removed: {link('GPCA-T02')}" in text and "it is not reviewed" in text
    assert text.endswith(f"Reviewing {link('GPCA-R12')}, {link('GPCA-T13')}.")


def test_an_unchanged_working_copy_has_nothing_to_review():
    text = render.working_copy_text(WorkingCopyChanges((), (), ()))

    assert "- Changed: none" in text and "it is not reviewed" not in text
    assert text.endswith(render.NO_CHANGE)


def test_a_review_without_recording_says_that_replay_mode_has_none():
    assert render.review_error_text(LookupError("no recording for 'q' in /srv/app")) == render.NO_REVIEW_RECORDING
    hidden = render.review_error_text(OSError("/srv/app/data"))
    assert hidden == render.error_text(OSError("/srv/app/data")) and "/srv" not in hidden


@pytest.fixture
def case_study_copy(tmp_path) -> CaseStudyCopy:
    return CaseStudyCopy(tmp_path / "gpca", ReviewModel())


def test_the_working_copy_reviews_named_artifacts_with_the_review_profile(tmp_path):
    model = ReviewModel()
    answer = asyncio.run(CaseStudyCopy(tmp_path / "gpca", model).ask_review(("GPCA-ME04", "GPCA-R12")))

    assert model.seen == [(review_request(["GPCA-ME04", "GPCA-R12"]), REVIEW_SYSTEM_MESSAGE)]
    assert not answer.replaced and answer.proposals == ()
    [review_call] = answer.turns[-1].tool_calls
    assert review_call.name == "change_review" and review_call.error is None
    assert "GPCA-T06" in review_call.result["test_cases_to_rerun"]
    assert render.linked("GPCA-T06") in render.review_report(answer)


def test_a_new_test_case_of_the_working_copy_is_the_change_to_review(case_study_copy):
    assert case_study_copy.review_changes() == WorkingCopyChanges((), (), ())

    assert case_study_copy.decide(case_study_copy.draft("GPCA-R12"), confirmed=True)

    changes = case_study_copy.review_changes()
    assert changes == WorkingCopyChanges((), ("GPCA-T13",), ())
    assert case_study_copy.review_changes() is not changes, "compared again at each call"


def test_a_file_changed_in_the_case_study_is_followed_not_reviewed(tmp_path):
    source = tmp_path / "source"
    source.mkdir()
    for path in GPCA.rglob("*"):
        if path.is_file() and "__pycache__" not in path.parts:
            target = source / path.relative_to(GPCA)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(path.read_bytes())
    workspace = CaseStudyCopy(tmp_path / "gpca", ReviewModel(), source=source)
    requirements = source / "requirements.yaml"
    text = requirements.read_text(encoding="utf-8")
    edited = text.replace("output flow rate equal to zero).", "output flow rate equal to zero, edited).", 1)
    assert edited != text

    requirements.write_text(edited, encoding="utf-8")

    assert workspace.review_changes() == WorkingCopyChanges((), (), ()), "the copy follows the case study (X6)"
    assert (Path(workspace.folder) / "requirements.yaml").read_text(encoding="utf-8") == requirements.read_text(
        encoding="utf-8"
    )
