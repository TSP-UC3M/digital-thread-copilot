"""Unit tests of the tool calls of a turn (version 3, plan step V3-AGENT): where identifiers come from."""

import asyncio
from pathlib import Path
from types import SimpleNamespace

import pytest

from digital_thread_copilot.copilot.agent import Agent, cited_identifiers
from digital_thread_copilot.copilot.turn import MAX_RESULT, TurnTools
from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools import ToolError, call
from digital_thread_copilot.ingest.model import ModelAdapter
from digital_thread_copilot.ingest.pipeline import Source, ingest
from digital_thread_copilot.ingest.requirements import RequirementsAdapter
from digital_thread_copilot.ingest.test_cases import TestCasesAdapter
from digital_thread_copilot.llm.live import step_listener

GPCA = Path(__file__).resolve().parents[2] / "data" / "gpca"
GPCA_XL = GPCA.with_name("gpca-xl")
H09 = "How many test cases verify the requirements satisfied by GPCA-ME05? List them."


def turn(question, results=None):
    return TurnTools(question, lambda name, arguments: (results or {}).get(name, {}), cited_identifiers)


@pytest.fixture(scope="module")
def grown():
    """Graph of the grown pump case study (60 requirements), without the results of its test cases."""
    repository = GraphRepository()
    tests = GPCA_XL / "tests"
    sources = [
        Source(RequirementsAdapter(GPCA_XL / "requirements.schema.json"), GPCA_XL / "requirements.yaml"),
        Source(ModelAdapter(), GPCA_XL / "model" / "gpca.sysml"),
        Source(TestCasesAdapter(tests / "test-cases.schema.json"), tests / "test-cases.yaml"),
    ]
    ingest(sources, repository)
    return repository


def refused(result):
    return "call not run" in result.get("error", "")


def test_an_identifier_invented_in_the_step_of_the_first_call_is_refused():
    tools = turn(H09, {"trace": {"links": ["GPCA-R06", "GPCA-R07"]}})
    tools.new_step()
    assert not refused(tools("trace", {"id": "GPCA-ME05"}))
    answer = tools("coverage_matrix", {"ids": ["GPCA-R01", "GPCA-R02"]})
    assert "GPCA-R01, GPCA-R02 are not in the question" in answer["error"]
    assert "call coverage_matrix again" in answer["error"]
    tools.new_step()
    assert not refused(tools("coverage_matrix", {"ids": ["GPCA-R06", "GPCA-R07"]}))
    assert [call.error is None for call in tools.calls] == [True, False, True]


def test_an_identifier_of_a_result_not_read_yet_is_refused():
    # X06: GPCA-R01 is in the result of trace, but the model wrote both calls before reading it.
    tools = turn("Which test cases verify the requirements of GPCA-ME03?", {"trace": {"links": ["GPCA-R01"]}})
    tools.new_step()
    tools("trace", {"id": "GPCA-ME03"})
    assert refused(tools("coverage_matrix", {"ids": ["GPCA-R01"]}))
    tools.new_step()
    assert not refused(tools("coverage_matrix", {"ids": ["GPCA-R01"]}))


@pytest.mark.parametrize("question", ["Is GPCA-R05 tested?", "is gpca-r05 tested?", "Is R05 tested?"])
def test_identifiers_of_the_question_are_accepted(question):
    tools = turn(question)
    tools.new_step()
    assert not refused(tools("trace", {"id": "GPCA-R05"}))


@pytest.mark.parametrize("question", ["Is GPCA-R050 tested?", "Is SVM-R05 tested?", "Is GPCA-T05-RES passed?"])
def test_a_close_identifier_of_the_question_is_not_enough(question):
    tools = turn(question)
    tools.new_step()
    assert refused(tools("trace", {"id": "GPCA-R05"}))
    assert refused(tools("trace", {"id": "GPCA-T05"}))


def test_calls_without_identifier_and_queries():
    tools = turn("Which requirement has no test?")
    tools.new_step()
    assert not refused(tools("coverage_matrix", {}))
    assert refused(tools("query_graph", {"query": 'SELECT ?t WHERE { ?r dcterms:identifier "GPCA-R01" }'}))


def test_generation_tools_and_models_without_steps_are_not_checked():
    tools = turn("Propose an architecture.")
    assert not refused(tools("trace", {"id": "GPCA-R01"}))
    tools.new_step()
    assert not refused(tools("propose_architecture", {"name": "Pump", "requirements": "GPCA-R01"}))


def test_the_error_of_a_tool_is_kept_as_before():
    def run(name, arguments):
        raise ToolError("unknown artifact")

    tools = TurnTools("Trace GPCA-R99", run, cited_identifiers)
    tools.new_step()
    assert tools("trace", {"id": "GPCA-R99"}) == {"error": "unknown artifact"}
    assert tools.calls[0].error == "unknown artifact"


def test_the_agent_recovers_on_the_real_graph():
    class Scripted:
        """Calls of the measured runs of H09, then the call made once the result of trace is read."""

        name = "scripted"

        async def run(self, question, system, tools, invoke):
            start = step_listener(invoke)
            start(SimpleNamespace(type="assistant.turn_start"))
            first = invoke("trace", {"id": "GPCA-ME05"})
            assert "error" in invoke("coverage_matrix", {"ids": ["GPCA-R01", "GPCA-R02"]})
            start(SimpleNamespace(type="assistant.usage"))
            start(SimpleNamespace(type="assistant.turn_start"))
            ids = [link["id"] for link in first["links"] if link["relation"] == "satisfies"]
            matrix = invoke("coverage_matrix", {"ids": ids})
            return ", ".join(t["test_case"] for r in matrix["requirements"] for t in r["test_cases"])

    repository = GraphRepository()
    sources = [
        Source(RequirementsAdapter(GPCA / "requirements.schema.json"), GPCA / "requirements.yaml"),
        Source(ModelAdapter(), GPCA / "model" / "gpca.sysml"),
        Source(TestCasesAdapter(GPCA / "tests" / "test-cases.schema.json"), GPCA / "tests" / "test-cases.yaml"),
    ]
    ingest(sources, repository)
    answer = asyncio.run(Agent(repository, Scripted()).answer(H09))
    # The required identifiers of H09 in eval/questions-heldout.yaml.
    assert answer.cited == ("GPCA-T04", "GPCA-T08", "GPCA-T09", "GPCA-T10", "GPCA-T11")


def test_a_result_too_long_for_the_model_gives_its_counts_and_how_to_narrow_the_call():
    artifacts = [{"id": f"GPCA-R{number}", "title": "x" * 60} for number in range(100, 500)]
    tools = turn("How many requirements are there?", {"list_artifacts": {"count": 400, "artifacts": artifacts}})
    answer = tools("list_artifacts", {"kind": "requirement"})
    assert set(answer) == {"error"}
    assert '"count": 400' in answer["error"]
    assert "GPCA-R" not in answer["error"]
    assert "call list_artifacts again" in answer["error"]
    assert tools.calls[0].result is None


def test_the_identifiers_of_a_result_not_shown_stay_unread():
    entries = [{"id": f"GPCA-R{number}", "title": "x" * 60} for number in range(100, 500)]
    tools = turn("List the requirements.", {"coverage_matrix": {"requirements": entries, "totals": {"verified": 9}}})
    tools.new_step()
    assert '"totals": {"verified": 9}' in tools("coverage_matrix", {})["error"]
    tools.new_step()
    assert refused(tools("trace", {"id": "GPCA-R100"}))


def test_a_result_at_the_limit_is_given_whole():
    result = {"text": "x" * (MAX_RESULT - len('{"text": ""}'))}
    assert turn("?", {"search": result})("search", {"query": "x"}) == result


def test_every_listing_of_the_grown_pump_case_study_is_given_whole(grown):
    tools = TurnTools("?", lambda name, arguments: call(grown, name, arguments), cited_identifiers)
    for kind in ("requirement", "model_element", "test_case"):
        assert "error" not in tools("list_artifacts", {"kind": kind})
    assert "error" not in tools("coverage_matrix", {})


def test_an_identifier_of_a_new_case_study_is_checked_too(monkeypatch):
    class Scripted:
        name = "scripted"

        async def run(self, question, system, tools, invoke):
            invoke.new_step()
            return invoke("trace", {"id": "NEW-R01"}).get("error", "")

    monkeypatch.setattr("digital_thread_copilot.copilot.agent.identifiers", lambda repository: {None: "NEW-R02"})
    answer = asyncio.run(Agent(GraphRepository(), Scripted()).answer("Which requirements are not tested?"))
    assert "NEW-R01 is not in the question" in answer.text
