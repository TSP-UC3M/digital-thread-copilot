"""Unit tests of the guardrail of the copilot (plan step H3, FR-GRD-01 and FR-GRD-03; ADR-0016, option b with d).

A scripted fake model plays one turn per call of the agent: the tool calls it makes on the real tools of the
whole case study, then the answer it returns. The turns are written here by hand; they are not recordings of a
model (ADR-0010).
"""

import asyncio
from pathlib import Path

import pytest
import rdflib

from digital_thread_copilot.copilot.agent import NO_SUPPORTING_ARTIFACT, Agent
from digital_thread_copilot.copilot.guardrail import (
    RETRY_INSTRUCTION,
    VALIDATORS,
    Guardrail,
    check,
    cites_an_identifier,
    cites_only_tool_evidence,
    evidence,
)
from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.ingest.model import ModelAdapter
from digital_thread_copilot.ingest.pipeline import Source, ingest
from digital_thread_copilot.ingest.requirements import RequirementsAdapter
from digital_thread_copilot.ingest.test_cases import JUnitResultsAdapter, TestCasesAdapter

ROOT = Path(__file__).resolve().parents[2]
GPCA = ROOT / "data" / "gpca"
TRACE_R04 = [("trace", {"id": "GPCA-R04"})]
"""The trace of GPCA-R04 returns GPCA-T05 and GPCA-T07, which verify it."""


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
    """Fake model: plays the next scripted turn at each call and keeps the prompts it was given."""

    name = "scripted fake"

    def __init__(self, *turns: tuple[list, str]) -> None:
        self.turns = list(turns)
        self.prompts: list[str] = []

    async def run(self, question, system, tools, invoke):
        self.prompts.append(question)
        tool_calls, answer = self.turns.pop(0)
        for name, arguments in tool_calls:
            invoke(name, arguments)
        return answer


def guarded(repository, *turns, retries: int = 1):
    model = ScriptedModel(*turns)
    agent = Agent(repository, model)
    return asyncio.run(Guardrail(agent.answer, retries).answer("Which test cases verify GPCA-R04?")), model


def test_an_answer_grounded_in_the_tool_results_is_given_unchanged(repository):
    result, model = guarded(repository, (TRACE_R04, "GPCA-R04 is verified by GPCA-T05 and GPCA-T07."))
    assert result.text == "GPCA-R04 is verified by GPCA-T05 and GPCA-T07."
    assert result.cited == ("GPCA-R04", "GPCA-T05", "GPCA-T07")
    assert result.rejections == () and not result.replaced
    assert len(model.prompts) == 1


@pytest.mark.req("FR-GRD-01")
def test_an_answer_citing_a_non_existent_identifier_is_blocked(repository):
    invented = "GPCA-R04 is verified by GPCA-T05, GPCA-T07 and GPCA-T99."
    result, model = guarded(repository, (TRACE_R04, invented), (TRACE_R04, invented))
    assert result.replaced
    assert result.text == NO_SUPPORTING_ARTIFACT and result.cited == ()
    assert [rejection.identifiers for rejection in result.rejections] == [("GPCA-T99",), ("GPCA-T99",)]
    assert result.raw.text == invented
    assert "GPCA-T99" in model.prompts[1] and model.prompts[1].startswith("Which test cases verify GPCA-R04?")


def test_an_existing_identifier_that_no_tool_returned_is_blocked_too(repository):
    answer = "GPCA-R04 is verified by GPCA-T05 and GPCA-T01."
    result, _ = guarded(repository, (TRACE_R04, answer), retries=0)
    assert result.replaced
    assert result.rejections[0].identifiers == ("GPCA-T01",)


def test_the_retry_names_the_rejected_identifiers_and_its_answer_is_kept_when_grounded(repository):
    result, model = guarded(
        repository,
        (TRACE_R04, "GPCA-R04 is verified by GPCA-T99."),
        (TRACE_R04, "GPCA-R04 is verified by GPCA-T05 and GPCA-T07."),
    )
    assert not result.replaced
    assert result.text == "GPCA-R04 is verified by GPCA-T05 and GPCA-T07."
    assert len(result.turns) == 2 and len(result.rejections) == 1
    assert model.prompts[1].endswith(RETRY_INSTRUCTION.format(reason="no tool returned GPCA-T99 in this turn."))


def test_the_evidence_of_a_rejected_turn_does_not_ground_the_retry(repository):
    result, _ = guarded(
        repository,
        (TRACE_R04, "GPCA-R04 is verified by GPCA-T99."),
        ([], "GPCA-R04 is verified by GPCA-T05 and GPCA-T07."),
    )
    assert result.replaced
    assert result.rejections[1].identifiers == ("GPCA-R04", "GPCA-T05", "GPCA-T07")


def test_the_message_of_a_refused_tool_call_is_not_evidence(repository):
    result, _ = guarded(repository, ([("trace", {"id": "GPCA-R99"})], "GPCA-R99 has no test."), retries=0)
    assert result.replaced
    assert "GPCA-R99" in result.raw.tool_calls[0].error
    assert evidence(result.raw.tool_calls) == frozenset()


@pytest.mark.req("FR-GRD-03")
def test_an_out_of_scope_question_gets_the_no_supporting_artifact_reply(repository):
    model = ScriptedModel(([], "The capital of France is Paris."), ([], "Paris."))
    agent = Agent(repository, model)
    result = asyncio.run(Guardrail(agent.answer).answer("What is the capital of France?"))
    assert result.replaced
    assert result.text == NO_SUPPORTING_ARTIFACT
    assert [rejection.reason for rejection in result.rejections] == ["the answer cites no artifact identifier."] * 2
    assert result.raw.text == "The capital of France is Paris."


@pytest.mark.req("FR-GRD-03")
def test_the_no_supporting_artifact_reply_of_the_agent_is_accepted_at_once(repository):
    result, model = guarded(repository, ([("search", {"query": "weather"})], NO_SUPPORTING_ARTIFACT))
    assert result.text == NO_SUPPORTING_ARTIFACT
    assert not result.replaced and result.rejections == ()
    assert len(model.prompts) == 1


def test_the_chain_stops_at_the_first_rejection_and_keeps_its_order():
    assert (cites_an_identifier, cites_only_tool_evidence) == VALIDATORS
    calls = []

    def never_reached(answer):
        calls.append(answer)

    class Empty:
        text = "Nothing here."
        cited = ()
        tool_calls = ()

    assert check(Empty(), (cites_an_identifier, never_reached)).reason == "the answer cites no artifact identifier."
    assert calls == []


def test_negative_retries_are_refused(repository):
    with pytest.raises(ValueError, match="zero or more"):
        Guardrail(Agent(repository, ScriptedModel()).answer, retries=-1)
