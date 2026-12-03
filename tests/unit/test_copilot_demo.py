"""Unit tests of the demonstration scenario of the copilot (plan step H7).

The answers are built by hand here; the run of the scenario on the recorded answers is the functional test
tests/functional/test_copilot_demo_without_credential.py.
"""

import asyncio

from digital_thread_copilot.__main__ import SCENARIO, main
from digital_thread_copilot.copilot.demo import Outcome, Step, load_scenario, report, run_scenario
from digital_thread_copilot.copilot.guardrail import GuardedAnswer
from digital_thread_copilot.copilot.ports import Answer, ToolCall

STEP = Step("S9", "Which test case verifies GPCA-R05?", frozenset({"GPCA-T06"}), frozenset({"GPCA-R05"}))


def guarded(text: str, cited: tuple[str, ...], replaced: bool = False) -> GuardedAnswer:
    turn = Answer(STEP.question, text, cited, (ToolCall("trace", {"id": "GPCA-R05"}, result={}),))
    rejections = ("rejected",) if replaced else ()
    return GuardedAnswer(STEP.question, text, () if replaced else cited, (turn,), rejections)


def test_a_step_passes_with_the_required_and_acceptable_identifiers_only():
    outcome = Outcome(STEP, guarded("GPCA-R05 is verified by GPCA-T06.", ("GPCA-R05", "GPCA-T06")))
    assert outcome.passed and outcome.missing == () and outcome.unexpected == ()


def test_a_step_fails_on_a_missing_or_an_unexpected_identifier():
    missing = Outcome(STEP, guarded("GPCA-R05 has a test.", ("GPCA-R05",)))
    assert not missing.passed and missing.missing == ("GPCA-T06",)
    unexpected = Outcome(STEP, guarded("GPCA-T06 and GPCA-T07.", ("GPCA-T06", "GPCA-T07")))
    assert not unexpected.passed and unexpected.unexpected == ("GPCA-T07",)


def test_the_scenario_is_the_five_smoke_questions_until_step_j4():
    steps = load_scenario(SCENARIO)
    assert [step.id for step in steps] == ["S1", "S2", "S3", "S4", "S5"]
    assert all(step.required for step in steps)


def test_the_questions_are_asked_in_order_and_reported():
    asked = []

    async def ask(question):
        asked.append(question)
        return guarded("GPCA-R05 is verified by GPCA-T06.", ("GPCA-R05", "GPCA-T06"))

    outcomes = asyncio.run(run_scenario(ask, [STEP, STEP]))
    assert asked == [STEP.question, STEP.question]
    text = report(outcomes, "fake model")
    assert text.startswith("Demonstration scenario, model: fake model")
    assert "[PASS] S9: Which test case verifies GPCA-R05?" in text
    assert "tools called: trace; guardrail: accepted" in text
    assert text.endswith("2/2 steps passed")


def test_a_failed_step_is_reported_with_its_missing_and_unexpected_identifiers():
    outcome = Outcome(STEP, guarded("GPCA-T07 only.", ("GPCA-T07",)))
    text = report([outcome], "fake model")
    assert "[FAIL] S9" in text
    assert "missing: GPCA-T06" in text and "not expected: GPCA-T07" in text
    assert text.endswith("0/1 steps passed")


def test_the_demo_command_returns_1_when_a_step_fails(tmp_path, monkeypatch, capsys):
    for name in ("DTC_LLM_MODE", "DTC_REPLAY_DIR"):
        monkeypatch.delenv(name, raising=False)
    scenario = tmp_path / "scenario.yaml"
    question = load_scenario(SCENARIO)[4].question
    scenario.write_text(
        f'questions:\n  - id: "X1"\n    text: "{question}"\n    required: ["GPCA-T01"]\n', encoding="utf-8"
    )
    assert main(["demo", "--scenario", str(scenario)]) == 1
    assert "0/1 steps passed" in capsys.readouterr().out
