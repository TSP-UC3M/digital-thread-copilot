"""Unit tests of the replay of recorded turns (plan step H2, ADR-0010, decision T11).

The recordings used here are written by the tests in a temporary folder; the real recordings of the smoke
questions live in tests/fixtures/replay/ and are used by tests/functional/test_copilot_smoke.py.
"""

import asyncio
import json

import pytest

from digital_thread_copilot.copilot.ports import Answer, ToolCall, ToolSpec
from digital_thread_copilot.llm.replay import FORMAT, ReplayError, ReplayModel, fingerprint, recording_of, save

TOOLS = (ToolSpec("trace", "Return an artifact and its links.", {"type": "object"}),)
SYSTEM = "Answer only from tool results."
ANSWER = Answer(
    "Which test cases verify GPCA-R04?",
    "GPCA-T05 and GPCA-T07.",
    ("GPCA-T05", "GPCA-T07"),
    (ToolCall("trace", {"id": "GPCA-R04"}, result={"id": "GPCA-R04"}),),
)
METADATA = {"model": "qwen3:8b", "model_digest": "test-digest", "sdk": "github-copilot-sdk 1.0.34"}


def recorded(tmp_path, **changes):
    recording = {**recording_of(ANSWER, SYSTEM, TOOLS, METADATA), **changes}
    save(recording, tmp_path / "turn.json")
    return ReplayModel(tmp_path)


def replay(model, question=ANSWER.question, system=SYSTEM, tools=TOOLS):
    log = []
    text = asyncio.run(model.run(question, system, tools, lambda name, args: log.append((name, args)) or {}))
    return text, log


def test_a_recording_keeps_the_question_the_tool_calls_the_answer_and_the_provenance(tmp_path):
    model = recorded(tmp_path)
    recording = json.loads((tmp_path / "turn.json").read_text(encoding="utf-8"))
    assert recording["format"] == FORMAT and recording["model"] == "qwen3:8b"
    assert recording["fingerprint_sha256"] == fingerprint(SYSTEM, TOOLS)
    assert recording["tool_calls"] == [{"name": "trace", "arguments": {"id": "GPCA-R04"}}]
    assert "result" not in recording["tool_calls"][0]
    assert model.name == "replay"


def test_replay_runs_the_recorded_tool_calls_again_and_returns_the_recorded_answer(tmp_path):
    text, log = replay(recorded(tmp_path), question="  Which test cases   verify GPCA-R04? ")
    assert text == "GPCA-T05 and GPCA-T07."
    assert log == [("trace", {"id": "GPCA-R04"})]


@pytest.mark.parametrize(
    ("changes", "question", "system", "message"),
    [
        ({}, "Another question?", SYSTEM, "no recording"),
        ({}, ANSWER.question, "Another system message.", "another system message or other tools"),
        ({"tool_calls": [{"name": "delete", "arguments": {}}]}, ANSWER.question, SYSTEM, "not available"),
    ],
)
def test_a_missing_stale_or_unknown_recording_is_refused(tmp_path, changes, question, system, message):
    with pytest.raises(ReplayError, match=message):
        replay(recorded(tmp_path, **changes), question=question, system=system)


def test_a_file_of_another_format_is_refused(tmp_path):
    (tmp_path / "other.json").write_text('{"format": "other"}', encoding="utf-8")
    with pytest.raises(ReplayError, match="not a recording"):
        ReplayModel(tmp_path)


def test_a_changed_input_schema_makes_the_recording_stale(tmp_path):
    changed = (ToolSpec("trace", TOOLS[0].description, {"type": "object", "required": ["id"]}),)
    model = recorded(tmp_path)
    assert replay(model)[0] == ANSWER.text
    with pytest.raises(ReplayError, match="another system message or other tools"):
        replay(model, tools=changed)


PROFILE_TOOLS = (*TOOLS, ToolSpec("draft_test_case", "Draft a test case.", {"type": "object"}))
"""The tools of another agent, as the profile `copilot` of the web chat gives more tools (plan step R2-REC)."""


def test_two_recordings_of_a_question_are_replayed_by_their_fingerprint(tmp_path):
    save(recording_of(ANSWER, SYSTEM, TOOLS, METADATA), tmp_path / "turn.json")
    other = Answer(ANSWER.question, "GPCA-T05.", ("GPCA-T05",), (ToolCall("trace", {"id": "GPCA-T05"}),))
    save(recording_of(other, SYSTEM, PROFILE_TOOLS, METADATA), tmp_path / "turn.copilot.json")
    model = ReplayModel(tmp_path)
    assert replay(model) == (ANSWER.text, [("trace", {"id": "GPCA-R04"})])
    assert replay(model, tools=PROFILE_TOOLS) == ("GPCA-T05.", [("trace", {"id": "GPCA-T05"})])
    with pytest.raises(ReplayError, match="another system message or other tools"):
        replay(model, system="Another system message.")


def test_two_recordings_of_a_question_with_the_same_fingerprint_are_refused(tmp_path):
    save(recording_of(ANSWER, SYSTEM, TOOLS, METADATA), tmp_path / "turn.json")
    save(recording_of(ANSWER, SYSTEM, TOOLS, METADATA), tmp_path / "turn-again.json")
    with pytest.raises(ReplayError, match="same fingerprint"):
        ReplayModel(tmp_path)
