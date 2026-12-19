"""Replay of every recorded question, for every model (plan step X14, FR-AGT-02, NFR-OPS-03; ADR-0010).

The recordings are written by scripts/record_replays.py with a live model: the demonstration questions
(smoke-<id>.json) and the 20 frozen reference questions of the evaluation (question-<id>.json), in
tests/fixtures/replay/ for the development model and in one subfolder per other model (plan step K4). This test
runs each recording found in replay mode, with no credential and no network, through the agent and the guardrail
on the real tools of the case study: the recorded tool calls run again on the current graph, so the cited
identifiers are checked against its evidence. Only the recordings found are collected: a question with no
recording in a folder gives no test case, so no skipped test keeps FR-AGT-02 or NFR-OPS-03 from the gate
`complete` of the verification matrix (plan step X10). Replayed answers are never measured (evaluation
protocol): this test checks that the recordings still replay and still give the expected identifiers, not the
quality of a model.

A question may also have a recording of the agent of the web chat (`<name>.copilot.json`, written by
scripts/record_replays.py --profile copilot, plan step R2-REC): it is replayed by that agent.

The checks are those of tests/functional/test_copilot_smoke.py, with the identifiers of the question itself also
allowed, as the metrics of the evaluation do (`neutral` identifiers, eval/metrics.py).
"""

import asyncio
import json
from pathlib import Path

import pytest
import yaml

from digital_thread_copilot.__main__ import case_study_repository
from digital_thread_copilot.copilot.agent import NO_SUPPORTING_ARTIFACT, Agent, cited_identifiers
from digital_thread_copilot.copilot.guardrail import Guardrail
from digital_thread_copilot.copilot.proposals import copilot_profile
from digital_thread_copilot.llm.replay import FORMAT, ReplayModel

pytestmark = pytest.mark.functional

ROOT = Path(__file__).resolve().parents[2]
REPLAY = ROOT / "tests" / "fixtures" / "replay"
FOLDERS = [REPLAY, *sorted(folder for folder in REPLAY.iterdir() if folder.is_dir())]
SOURCES = (
    (ROOT / "tests" / "fixtures" / "copilot" / "smoke-questions.yaml", "smoke"),
    (ROOT / "eval" / "questions.yaml", "question"),
)
QUESTIONS = [
    {**item, "file": f"{prefix}-{item['id']}.json"}
    for path, prefix in SOURCES
    for item in yaml.safe_load(path.read_text(encoding="utf-8"))["questions"]
]
PROFILES = (None, "copilot")
"""The agent without a profile (`<name>.json`) and the agent of the web chat (`<name>.copilot.json`)."""


def _file(question: dict, profile: str | None) -> str:
    return question["file"] if profile is None else question["file"].replace(".json", f".{profile}.json")


CASES = [
    (folder, question, profile)
    for folder in FOLDERS
    for question in QUESTIONS
    for profile in PROFILES
    if (folder / _file(question, profile)).is_file()
]


def _name(folder: Path) -> str:
    return "default" if folder == REPLAY else folder.name


@pytest.fixture(scope="module")
def repository():
    return case_study_repository()  # computed results, test cases run on the reference model (T7-A)


@pytest.mark.req("FR-AGT-02")
@pytest.mark.req("NFR-OPS-03")
@pytest.mark.parametrize(
    ("folder", "question", "profile"),
    CASES,
    ids=[f"{_name(folder)}-{question['id']}{'-' + profile if profile else ''}" for folder, question, profile in CASES],
)
def test_each_recording_replays_with_the_expected_identifiers(repository, folder, question, profile):
    agent_profile = None if profile is None else copilot_profile(ROOT / "data" / "gpca")
    agent = Agent(repository, ReplayModel(folder), profile=agent_profile)
    result = asyncio.run(Guardrail(agent.answer).answer(question["text"]))

    assert result.rejections == (), "the guardrail must accept the recorded answer"
    assert len(result.turns) == 1 and result.text == result.raw.text
    raw = result.raw
    cited = set(raw.cited)
    assert raw.tool_calls, "the answer must come from at least one tool call"
    assert cited or raw.text == NO_SUPPORTING_ARTIFACT
    required = set(question["required"])
    allowed = required | set(question.get("acceptable", [])) | set(cited_identifiers(question["text"]))
    assert required <= cited, f"missing: {required - cited}"
    assert cited <= allowed, f"unexpected identifiers: {cited - allowed}"
    evidence = json.dumps([call.result for call in raw.tool_calls if call.result is not None])
    assert all(identifier in evidence for identifier in cited), "an identifier is not in the tool results"


def test_every_recording_is_named_after_a_known_question():
    """A recording of a question that left both files would never be replayed: it must be removed."""
    known = {_file(question, profile) for question in QUESTIONS for profile in PROFILES} | {"architecture-H5.json"}
    for folder in FOLDERS:
        for path in folder.glob("*.json"):
            recording = json.loads(path.read_text(encoding="utf-8"))
            assert recording.get("format") == FORMAT, path
            assert path.name in known, f"{path.relative_to(ROOT).as_posix()}: no question of that name"
