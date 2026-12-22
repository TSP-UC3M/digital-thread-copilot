"""Unit tests of the tool calls of a turn (version 3, plan step V3-AGENT): where identifiers come from."""

import asyncio
from pathlib import Path
from types import SimpleNamespace

import pytest

from digital_thread_copilot.copilot.agent import Agent, cited_identifiers
from digital_thread_copilot.copilot.turn import TurnTools
from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools import ToolError
from digital_thread_copilot.ingest.model import ModelAdapter
from digital_thread_copilot.ingest.pipeline import Source, ingest
from digital_thread_copilot.ingest.requirements import RequirementsAdapter
from digital_thread_copilot.ingest.test_cases import TestCasesAdapter
from digital_thread_copilot.llm.live import step_listener

GPCA = Path(__file__).resolve().parents[2] / "data" / "gpca"
H09 = "How many test cases verify the requirements satisfied by GPCA-ME05? List them."


def turn(question, results=None):
    return TurnTools(question, lambda name, arguments: (results or {}).get(name, {}), cited_identifiers)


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
