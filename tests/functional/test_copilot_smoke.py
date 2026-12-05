"""Smoke test of the copilot on 5 questions (plan step H2, FR-AGT-02; ADR-0010).

By default the model is the replay of the recordings in tests/fixtures/replay/: no credential, no network,
deterministic. The recorded tool calls run again on the real tools of the case study, so the cited
identifiers are checked against the evidence of the current graph. Replayed answers are never measured.

To record again (a member, with a live model; the files are real outputs, never edited by hand):

    DTC_LLM_MODE=live DTC_RECORD=1 DTC_MODEL=... DTC_MODEL_DIGEST=... [DTC_BASE_URL=...] pytest -m functional
        tests/functional/test_copilot_smoke.py

The recordings go to tests/fixtures/replay/, or to DTC_REPLAY_DIR when it is set: the answers of a second model
(plan step H7, K4) go to a subfolder named after it, for example tests/fixtures/replay/<model>/. The field
`model` of a recording is the model that served the turn as reported by the SDK (with `auto`, the model chosen
by GitHub Copilot); `requested_model` is the value of DTC_MODEL.
"""

import asyncio
import json
import os
from importlib.metadata import version
from pathlib import Path

import pytest
import rdflib
import yaml

from digital_thread_copilot.copilot.agent import NO_SUPPORTING_ARTIFACT, SYSTEM_MESSAGE, Agent
from digital_thread_copilot.copilot.guardrail import Guardrail
from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.ingest.model import ModelAdapter
from digital_thread_copilot.ingest.pipeline import Source, ingest
from digital_thread_copilot.ingest.requirements import RequirementsAdapter
from digital_thread_copilot.ingest.test_cases import JUnitResultsAdapter, TestCasesAdapter
from digital_thread_copilot.llm import model_from_environment
from digital_thread_copilot.llm.replay import ReplayModel, recording_of, save

pytestmark = pytest.mark.functional

ROOT = Path(__file__).resolve().parents[2]
GPCA = ROOT / "data" / "gpca"
REPLAY = ROOT / "tests" / "fixtures" / "replay"
QUESTIONS = yaml.safe_load((ROOT / "tests" / "fixtures" / "copilot" / "smoke-questions.yaml").read_text("utf-8"))[
    "questions"
]
RECORD = os.environ.get("DTC_RECORD") == "1"


@pytest.fixture(scope="module")
def agent() -> Agent:
    repository = GraphRepository()
    sources = [
        Source(RequirementsAdapter(GPCA / "requirements.schema.json"), GPCA / "requirements.yaml"),
        Source(ModelAdapter(), GPCA / "model" / "gpca.sysml"),
        Source(TestCasesAdapter(GPCA / "tests" / "test-cases.schema.json"), GPCA / "tests" / "test-cases.yaml"),
        Source(JUnitResultsAdapter(), GPCA / "tests" / "results" / "results-2026-11-29.xml"),
    ]
    shapes = rdflib.Graph().parse(ROOT / "shapes" / "digital-thread-shapes.ttl", format="turtle")
    ontology = rdflib.Graph().parse(ROOT / "ontology" / "digital-thread.ttl", format="turtle")
    ingest(sources, repository, shapes, ontology)
    model = model_from_environment() if RECORD else ReplayModel(REPLAY)
    return Agent(repository, model)


def record(agent: Agent, answer, question_id: str) -> None:
    served = getattr(agent.model, "served_models", ())
    metadata = {
        "model": ", ".join(served) or os.environ["DTC_MODEL"],
        "requested_model": os.environ["DTC_MODEL"],
        "model_digest": os.environ.get("DTC_MODEL_DIGEST", "not given"),
        "provider": os.environ.get("DTC_BASE_URL", "GitHub Copilot login"),
        "reasoning_effort": os.environ.get("DTC_REASONING_EFFORT", "default"),
        "sdk": f"github-copilot-sdk {version('github-copilot-sdk')}",
    }
    folder = Path(os.environ.get("DTC_REPLAY_DIR", str(REPLAY)))
    folder.mkdir(parents=True, exist_ok=True)
    save(recording_of(answer, SYSTEM_MESSAGE, agent.tools, metadata), folder / f"smoke-{question_id}.json")


@pytest.mark.req("FR-AGT-02")
@pytest.mark.parametrize("question", QUESTIONS, ids=[question["id"] for question in QUESTIONS])
def test_answer_cites_exactly_the_expected_identifiers(agent, question):
    answer = asyncio.run(agent.answer(question["text"]))
    if RECORD:
        record(agent, answer, question["id"])
    cited = set(answer.cited)
    assert answer.tool_calls, "the answer must come from at least one tool call"
    assert cited or answer.text == NO_SUPPORTING_ARTIFACT
    assert set(question["required"]) <= cited, f"missing: {set(question['required']) - cited}"
    assert cited <= set(question["required"]) | set(question["acceptable"]), "unexpected identifiers"
    evidence = json.dumps([call.result for call in answer.tool_calls if call.result is not None])
    assert all(identifier in evidence for identifier in cited), "an identifier is not in the tool results"


@pytest.mark.skipif(RECORD, reason="the recordings are being written")
@pytest.mark.parametrize("question", QUESTIONS, ids=[question["id"] for question in QUESTIONS])
def test_the_guardrail_accepts_each_recorded_answer_at_the_first_turn(agent, question):
    result = asyncio.run(Guardrail(agent.answer).answer(question["text"]))
    assert result.rejections == ()
    assert len(result.turns) == 1
    assert result.text == result.raw.text
