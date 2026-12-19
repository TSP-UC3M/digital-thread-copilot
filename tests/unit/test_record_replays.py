"""Unit tests of scripts/record_replays.py (plan step X14): questions, kept attempts, at most 3 attempts."""

import asyncio
import importlib.util
import json
import sys
from pathlib import Path

import pytest

from digital_thread_copilot.__main__ import case_study_repository
from digital_thread_copilot.copilot.agent import Agent
from digital_thread_copilot.copilot.guardrail import Guardrail
from digital_thread_copilot.llm.replay import FORMAT, ReplayModel

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "record_replays.py"
spec = importlib.util.spec_from_file_location("record_replays", SCRIPT)
record_replays = importlib.util.module_from_spec(spec)
sys.modules["record_replays"] = record_replays  # dataclasses look the module up by name
spec.loader.exec_module(record_replays)

S3 = "Which test case verifies GPCA-R05, and what is its last recorded result?"
GOOD = "GPCA-T06 verifies GPCA-R05; its last result GPCA-T06-RES is passed."
ENV = {"DTC_LLM_MODE": "live", "DTC_MODEL": "fake-model"}


class FakeModel:
    """One attempt: calls the tool `test_results` for GPCA-R05 and returns its answer at every turn."""

    name = "fake"

    def __init__(self, answer, served=("fake-served",)):
        self.answer = answer
        self.served_models = served

    async def run(self, question, system, tools, invoke):
        if isinstance(self.answer, Exception):
            raise self.answer
        invoke("test_results", {"id": "GPCA-R05"})
        return self.answer


def attempts(*answers):
    """A factory of new models, one per attempt, and the list of the answers not used yet."""
    left = list(answers)
    return (lambda: FakeModel(left.pop(0))), left


@pytest.fixture(scope="module")
def repository():
    return case_study_repository()


def s3():
    return next(q for q in record_replays.questions() if q.id == "S3")


def test_questions_are_the_5_demonstration_and_20_reference_questions():
    found = record_replays.questions()
    assert [q.id for q in found] == [f"S{i}" for i in range(1, 6)] + [f"Q{i:02d}" for i in range(1, 21)]
    assert found[0].file == "smoke-S1.json" and found[-1].file == "question-Q20.json"


def test_the_first_kept_attempt_is_written_and_replays(tmp_path, repository):
    new_model, left = attempts(RuntimeError("timeout"), "GPCA-T07 verifies it.", GOOD)
    lines = []
    written = record_replays.record(
        s3(), tmp_path, new_model=new_model, repository=repository, env=ENV, log=lines.append
    )
    assert written and left == []
    assert "RuntimeError" in lines[0] and "missing: GPCA-T06" in lines[1] and "written" in lines[2]
    recording = json.loads((tmp_path / "smoke-S3.json").read_text(encoding="utf-8"))
    assert recording["format"] == FORMAT and recording["answer"] == GOOD
    assert recording["attempt"] == "3 of at most 3"
    assert recording["model"] == "fake-served" and recording["requested_model"] == "fake-model"
    assert recording["tool_calls"] == [{"name": "test_results", "arguments": {"id": "GPCA-R05"}}]
    assert ReplayModel(tmp_path).recordings  # loadable by the replay model


def test_a_question_is_not_written_after_3_failed_attempts(tmp_path, repository):
    new_model, left = attempts(*["GPCA-T07 verifies it."] * 4)
    written = record_replays.record(
        s3(), tmp_path, new_model=new_model, repository=repository, env=ENV, log=lambda _: None
    )
    assert not written and len(left) == 1
    assert not list(tmp_path.iterdir())


def test_problems_names_what_cannot_be_kept(repository):
    agent = Agent(repository, FakeModel("GPCA-T06 and GPCA-T01 and GPCA-R05."))
    answer = asyncio.run(Guardrail(agent.answer).answer(S3))
    found = record_replays.problems(s3(), answer)
    assert any("not expected: GPCA-T01" in item or "first turn" in item for item in found)


def test_main_refuses_a_replay_configuration_and_an_unknown_question(tmp_path, capsys):
    assert record_replays.main([str(tmp_path)], environ={"DTC_LLM_MODE": "replay"}) == 2
    new_model, _ = attempts(GOOD)
    assert record_replays.main([str(tmp_path), "--only", "S9"], environ=ENV, new_model=new_model) == 2
    assert "unknown question S9" in capsys.readouterr().err


def test_main_records_the_selected_questions(tmp_path, capsys):
    new_model, _ = attempts(GOOD)
    assert record_replays.main([str(tmp_path), "--only", "S3"], environ=ENV, new_model=new_model) == 0
    assert (tmp_path / "smoke-S3.json").is_file()
    assert "1/1 questions written" in capsys.readouterr().out


def test_the_profile_copilot_is_written_next_to_the_agent_without_profile_and_both_replay(tmp_path, repository):
    for profile in (None, "copilot"):
        new_model, _ = attempts(GOOD)
        assert record_replays.record(
            s3(), tmp_path, new_model=new_model, repository=repository, env=ENV, log=lambda _: None, profile=profile
        )
    assert sorted(path.name for path in tmp_path.iterdir()) == ["smoke-S3.copilot.json", "smoke-S3.json"]
    recordings = ReplayModel(tmp_path).recordings
    assert len(next(iter(recordings.values()))) == 2, "two fingerprints for one question"
    for profile in (None, "copilot"):
        agent = Agent(repository, ReplayModel(tmp_path), profile=record_replays.agent_profile(profile))
        assert asyncio.run(Guardrail(agent.answer).answer(S3)).text == GOOD


def test_an_unknown_profile_is_refused():
    with pytest.raises(ValueError, match="unknown profile"):
        record_replays.agent_profile("review")
