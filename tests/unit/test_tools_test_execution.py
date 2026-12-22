"""Unit tests of the test execution of the tool `test_results` through the port `TestExecutor` (FR-TOOL-04, T7-A).

A fake executor on a small hand-made graph checks the wiring: the tool runs the linked test cases at the call,
returns the computed status in place of the recorded one, and says so in `mode`. The case study checks the
adapter of the composition root: the 12 test cases run on the executable reference model of the pump.
"""

import pytest
import rdflib
from rdflib.namespace import DCTERMS, RDF

from digital_thread_copilot.__main__ import ReferenceModelExecutor, case_study_repository
from digital_thread_copilot.core.graph import DTC, OSLC_QM, THREAD, GraphRepository
from digital_thread_copilot.core.tools import call, test_results


class FakeExecutor:
    name = "fake"

    def __init__(self, results: dict[str, tuple[str, str]]) -> None:
        self.results = results
        self.calls: list[list[str]] = []

    def execute(self, test_cases):
        self.calls.append(list(test_cases))
        return {test_case: self.results[test_case] for test_case in test_cases if test_case in self.results}


def small_graph() -> GraphRepository:
    graph = rdflib.Graph()
    for identifier, rdf_type in (("Y-R1", DTC.Requirement), ("Y-T1", DTC.TestCase), ("Y-T2", DTC.TestCase)):
        node = THREAD[identifier]
        graph += [
            (node, RDF.type, rdf_type),
            (node, DCTERMS.identifier, rdflib.Literal(identifier)),
            (node, DCTERMS.title, rdflib.Literal(f"Title of {identifier}")),
        ]
    graph += [(THREAD["Y-T1"], DTC.verifies, THREAD["Y-R1"]), (THREAD["Y-T2"], DTC.verifies, THREAD["Y-R1"])]
    result = THREAD["Y-T1-RES"]
    graph += [
        (result, RDF.type, DTC.TestResult),
        (result, DCTERMS.identifier, rdflib.Literal("Y-T1-RES")),
        (result, DTC.reportsOn, THREAD["Y-T1"]),
        (result, OSLC_QM.status, rdflib.Literal("not-run")),
    ]
    repository = GraphRepository()
    repository.load(graph)
    return repository


@pytest.mark.req("FR-TOOL-04")
def test_without_executor_the_tool_returns_the_recorded_result():
    output = call(small_graph(), "test_results", {"id": "Y-T1"})
    assert output["mode"] == "recorded"
    assert output["results"][0]["status"] == "not-run"


@pytest.mark.req("FR-TOOL-04")
def test_with_an_executor_the_linked_test_cases_run_at_the_call():
    executor = FakeExecutor({"Y-T1": ("passed", ""), "Y-T2": ("failed", "no alarm")})
    repository = test_results.bind(small_graph(), executor)
    output = call(repository, "test_results", {"id": "Y-R1"})
    assert output["mode"] == "executed"
    assert executor.calls == [["Y-T1", "Y-T2"]]
    assert [(row["test_case"], row["result"], row["status"], row["reason"]) for row in output["results"]] == [
        ("Y-T1", "Y-T1-RES", "passed", ""),
        ("Y-T2", None, "failed", "no alarm"),
    ]


@pytest.mark.req("FR-TOOL-04")
def test_a_test_case_the_executor_does_not_return_is_not_run():
    repository = test_results.bind(small_graph(), FakeExecutor({}))
    [row] = call(repository, "test_results", {"id": "Y-T2"})["results"]
    assert (row["status"], row["reason"]) == ("not-run", "no result from the test executor")


@pytest.mark.req("FR-TOOL-04")
def test_the_case_study_runs_its_test_cases_on_the_reference_model():
    repository = case_study_repository()
    output = call(repository, "test_results", {"id": "GPCA-R04"})
    assert output["mode"] == "executed"
    assert [(row["test_case"], row["result"], row["status"]) for row in output["results"]] == [
        ("GPCA-T05", "GPCA-T05-RES", "passed"),
        ("GPCA-T07", "GPCA-T07-RES", "passed"),
    ]


def test_the_adapter_says_not_run_for_a_test_case_without_scenario():
    results = ReferenceModelExecutor().execute(["GPCA-T01", "GPCA-T99"])
    assert results["GPCA-T01"] == ("passed", "")
    assert results["GPCA-T99"][0] == "not-run"
