"""Functional test of re-ingestion in the web chat (plan step X6, FR-ING-04): a file of the case study is edited
while the chat runs, and the next answer sees it, without a manual step.

The test builds the working copy of the chat as `dtc serve` does (`CaseStudyCopy`), on a copy of `data/gpca` that it
edits in place of the repository, with the recorded answers (replay mode, no model, no credential). It reads the
answer as the page shows it (`ui.render`): the tool steps of the replayed turn run on the current graph.
"""

import asyncio
import shutil

import pytest

from digital_thread_copilot.__main__ import GPCA, CaseStudyCopy
from digital_thread_copilot.llm import model_from_environment
from digital_thread_copilot.ui import render

pytestmark = pytest.mark.functional

COVERAGE_QUESTION = "Is requirement GPCA-R12 verified by any test case?"
NEW_TEST_CASE = "GPCA-T13"
ADDED = f"""  - id: "{NEW_TEST_CASE}"
    title: "Test case added in the repository while the chat runs"
    verifies: ["GPCA-R12"]
    given: "The pump is in IDLE mode."
    when: "The clinician starts the infusion."
    then: "The pump enters BASAL mode."
"""


def shown(answer) -> str:
    """What the page shows of an answer: the output of each tool step, then the text of the answer."""
    return "\n".join([step.output for step in render.tool_steps(answer)] + [render.answer_text(answer)])


@pytest.mark.req("FR-ING-04")
def test_the_next_answer_sees_a_test_case_added_to_the_case_study(tmp_path):
    repository = tmp_path / "repository" / "gpca"
    shutil.copytree(GPCA, repository, ignore=shutil.ignore_patterns("__pycache__"))
    chat = CaseStudyCopy(tmp_path / "chat" / "gpca", model_from_environment({"DTC_LLM_MODE": "replay"}), repository)

    before = asyncio.run(chat.ask(COVERAGE_QUESTION))
    assert not before.replaced and NEW_TEST_CASE not in shown(before)

    test_cases = repository / "tests" / "test-cases.yaml"
    test_cases.write_text(test_cases.read_text(encoding="utf-8") + ADDED, encoding="utf-8")
    after = asyncio.run(chat.ask(COVERAGE_QUESTION))

    assert not after.replaced, "the recorded answer is still grounded"
    assert NEW_TEST_CASE in shown(after), "the tools of the next answer see the test case added to the case study"
    assert NEW_TEST_CASE in (chat.folder / "tests" / "test-cases.yaml").read_text(encoding="utf-8")
