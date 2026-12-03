"""Unit tests of the agent of the copilot (plan step H2, FR-AGT-02), with a scripted fake model.

The fake model replays the hand-written turns of tests/fixtures/copilot/fixture-turns.yaml (fixtures, not
recordings of a model) against the real tools of `core.tools` on the whole case study.
"""

import asyncio
from pathlib import Path

import pytest
import rdflib
import yaml

from digital_thread_copilot.copilot.agent import NO_SUPPORTING_ARTIFACT, SYSTEM_MESSAGE, Agent, cited_identifiers
from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools import TOOLS
from digital_thread_copilot.ingest.model import ModelAdapter
from digital_thread_copilot.ingest.pipeline import Source, ingest
from digital_thread_copilot.ingest.requirements import RequirementsAdapter
from digital_thread_copilot.ingest.test_cases import JUnitResultsAdapter, TestCasesAdapter

ROOT = Path(__file__).resolve().parents[2]
GPCA = ROOT / "data" / "gpca"
TURNS = {
    turn["id"]: turn
    for turn in yaml.safe_load((ROOT / "tests" / "fixtures" / "copilot" / "fixture-turns.yaml").read_text("utf-8"))[
        "turns"
    ]
}


@pytest.fixture(scope="module")
def repository() -> GraphRepository:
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
    return repository


class ScriptedModel:
    """Fake model: makes the tool calls of a fixture turn, keeps what it was given, returns the answer."""

    name = "scripted fixture"

    def __init__(self, turn: dict) -> None:
        self.turn = turn
        self.seen: dict = {}

    async def run(self, question, system, tools, invoke):
        self.seen = {"question": question, "system": system, "tools": tools, "results": []}
        for tool_call in self.turn["tool_calls"]:
            self.seen["results"].append(invoke(tool_call["name"], tool_call["arguments"]))
        return self.turn["answer"]


def ask(repository, turn_id: str):
    model = ScriptedModel(TURNS[turn_id])
    answer = asyncio.run(Agent(repository, model).answer(TURNS[turn_id]["question"]))
    return answer, model


@pytest.mark.req("FR-AGT-02")
def test_answer_keeps_the_cited_identifiers_and_the_tool_evidence(repository):
    answer, model = ask(repository, "fixture-trace")
    assert answer.cited == ("GPCA-R04", "GPCA-T05", "GPCA-T07")
    assert [(call.name, dict(call.arguments)) for call in answer.tool_calls] == [("trace", {"id": "GPCA-R04"})]
    evidence = str(answer.tool_calls[0].result)
    assert all(identifier in evidence for identifier in answer.cited)
    assert model.seen["results"][0] == answer.tool_calls[0].result


def test_the_model_gets_the_agent_system_message_and_the_five_tools(repository):
    _, model = ask(repository, "fixture-trace")
    assert model.seen["system"] == SYSTEM_MESSAGE
    assert NO_SUPPORTING_ARTIFACT in SYSTEM_MESSAGE
    assert [spec.name for spec in model.seen["tools"]] == list(TOOLS)
    assert all(spec.parameters == TOOLS[spec.name].input_schema for spec in model.seen["tools"])


def test_a_refused_tool_call_is_returned_to_the_model_and_the_turn_goes_on(repository):
    answer, model = ask(repository, "fixture-bad-call")
    refused, accepted = answer.tool_calls
    assert refused.result is None and "GPCA-R99" in refused.error
    assert model.seen["results"][0] == {"error": refused.error}
    assert accepted.error is None and accepted.result is not None
    assert answer.text == NO_SUPPORTING_ARTIFACT and answer.cited == ()


def test_an_empty_answer_becomes_the_no_supporting_artifact_reply(repository):
    answer, _ = ask(repository, "fixture-empty")
    assert answer.text == NO_SUPPORTING_ARTIFACT
    assert answer.tool_calls == ()


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("GPCA-T05 then GPCA-R04, GPCA-T05 again.", ("GPCA-T05", "GPCA-R04")),
        ("Result GPCA-T06-RES of GPCA-T06; element GPCA-ME09.", ("GPCA-T06-RES", "GPCA-T06", "GPCA-ME09")),
        ("UTF-8, ISO-26262, REQ-6 and GPCA-X01 are not identifiers of the thread.", ()),
    ],
)
def test_cited_identifiers_are_those_of_the_case_study_in_order(text, expected):
    assert cited_identifiers(text) == expected
