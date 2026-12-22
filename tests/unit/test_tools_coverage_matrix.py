"""Unit tests of the coverage matrix tool (plan step A2 of version 2).

On the whole case study, the graph is built once by the ingestion pipeline and the expected matrix is derived
from the test case file alone (`data/gpca/tests/test-cases.yaml`), independently of the graph and of SPARQL.
A small hand-made graph adds what the case study lacks: a passed and a failed result, and a test case with no
recorded result. The tool is not in `TOOLS` (step A3 registers it), so every call names it explicitly.
"""

from pathlib import Path

import jsonschema
import pytest
import rdflib
import yaml
from rdflib.namespace import DCTERMS, RDF

from digital_thread_copilot.core.graph import DTC, OSLC_QM, THREAD, GraphRepository
from digital_thread_copilot.core.tools import TOOLS, Tool, ToolError, call, coverage_matrix
from digital_thread_copilot.ingest.model import ModelAdapter
from digital_thread_copilot.ingest.pipeline import Source, ingest
from digital_thread_copilot.ingest.requirements import RequirementsAdapter
from digital_thread_copilot.ingest.test_cases import JUnitResultsAdapter, TestCasesAdapter

ROOT = Path(__file__).resolve().parents[2]
GPCA_DATA = ROOT / "data" / "gpca"
TEST_CASES = yaml.safe_load((GPCA_DATA / "tests" / "test-cases.yaml").read_text(encoding="utf-8"))
REQUIREMENTS = yaml.safe_load((GPCA_DATA / "requirements.yaml").read_text(encoding="utf-8"))
MATRIX = {coverage_matrix.NAME: Tool.of(coverage_matrix)}


def matrix(repository: GraphRepository, arguments: dict) -> dict:
    return call(repository, coverage_matrix.NAME, arguments, MATRIX)


@pytest.fixture(scope="module")
def case_study() -> GraphRepository:
    repository = GraphRepository()
    sources = [
        Source(RequirementsAdapter(GPCA_DATA / "requirements.schema.json"), GPCA_DATA / "requirements.yaml"),
        Source(ModelAdapter(), GPCA_DATA / "model" / "gpca.sysml"),
        Source(
            TestCasesAdapter(GPCA_DATA / "tests" / "test-cases.schema.json"), GPCA_DATA / "tests" / "test-cases.yaml"
        ),
        Source(JUnitResultsAdapter(), GPCA_DATA / "tests" / "results" / "results-2026-11-29.xml"),
    ]
    shapes = rdflib.Graph().parse(ROOT / "shapes" / "digital-thread-shapes.ttl", format="turtle")
    ontology = rdflib.Graph().parse(ROOT / "ontology" / "digital-thread.ttl", format="turtle")
    ingest(sources, repository, shapes, ontology)
    return repository


@pytest.fixture(scope="module")
def small() -> GraphRepository:
    graph = rdflib.Graph()
    artifacts = {
        "X-R1": DTC.Requirement,
        "X-R2": DTC.Requirement,
        "X-R3": DTC.Requirement,
        "X-M1": DTC.PartDefinition,
        "X-T1": DTC.TestCase,
        "X-T2": DTC.TestCase,
        "X-T3": DTC.TestCase,
    }
    for identifier, rdf_type in artifacts.items():
        node = THREAD[identifier]
        graph += [
            (node, RDF.type, rdf_type),
            (node, DCTERMS.identifier, rdflib.Literal(identifier)),
            (node, DCTERMS.title, rdflib.Literal(f"Title of {identifier}")),
        ]
    graph += [
        (THREAD["X-T1"], DTC.verifies, THREAD["X-R1"]),
        (THREAD["X-T2"], DTC.verifies, THREAD["X-R2"]),
        (THREAD["X-T3"], DTC.verifies, THREAD["X-R2"]),
        (THREAD["X-T3"], DTC.verifies, THREAD["X-R1"]),
    ]
    for test_case, status in {"X-T1": "passed", "X-T2": "failed"}.items():  # X-T3 has no recorded result
        node = THREAD[f"{test_case}-RES"]
        graph += [
            (node, RDF.type, DTC.TestResult),
            (node, DCTERMS.identifier, rdflib.Literal(f"{test_case}-RES")),
            (node, DTC.reportsOn, THREAD[test_case]),
            (node, OSLC_QM.status, rdflib.Literal(status)),
        ]
    repository = GraphRepository()
    repository.load(graph)
    return repository


def expected_test_cases() -> dict[str, list[str]]:
    """Test cases of each requirement of the case study, from the test case file alone."""
    found: dict[str, set[str]] = {item["id"]: set() for item in REQUIREMENTS["requirements"]}
    for item in TEST_CASES["test_cases"]:
        for requirement in item["verifies"]:
            found[requirement].add(item["id"])
    return {requirement: sorted(test_cases) for requirement, test_cases in found.items()}


def test_the_tool_has_the_shape_of_the_other_tools_and_is_a_default_tool():
    assert coverage_matrix.NAME == "coverage_matrix"
    jsonschema.Draft202012Validator.check_schema(coverage_matrix.INPUT_SCHEMA)
    jsonschema.Draft202012Validator.check_schema(coverage_matrix.OUTPUT_SCHEMA)
    assert "counting and comparison questions" in coverage_matrix.DESCRIPTION
    # Registered by step A3 after the 5 tools of v1 (recordings of step A5); X7 adds two tools after it.
    assert list(TOOLS)[5] == coverage_matrix.NAME and TOOLS[coverage_matrix.NAME] == Tool.of(coverage_matrix)


def test_every_requirement_of_the_case_study_with_its_test_cases_and_count(case_study):
    result = matrix(case_study, {})
    expected = expected_test_cases()
    assert [entry["id"] for entry in result["requirements"]] == sorted(expected)
    for entry in result["requirements"]:
        assert [test["test_case"] for test in entry["test_cases"]] == expected[entry["id"]], entry["id"]
        assert entry["count"] == len(expected[entry["id"]]), entry["id"]


def test_requirements_without_test_are_those_left_untested_on_purpose(case_study):
    result = matrix(case_study, {"ids": None})
    untested = [entry["id"] for entry in result["requirements"] if entry["count"] == 0]
    assert untested == sorted(TEST_CASES["untested_on_purpose"])
    totals = result["totals"]
    assert totals["requirements"] == len(REQUIREMENTS["requirements"])
    assert totals["not_verified"] == len(untested)
    assert totals["verified"] == totals["requirements"] - len(untested)
    assert totals["test_cases"] == len(TEST_CASES["test_cases"])


def test_recorded_results_of_the_case_study_are_not_run(case_study):
    # Decision D4-RES: every result of results-2026-11-29.xml is recorded as skipped, hence not-run.
    result = matrix(case_study, {})
    for entry in result["requirements"]:
        for test in entry["test_cases"]:
            assert (test["result"], test["status"]) == (f"{test['test_case']}-RES", "not-run")
        assert entry["statuses"]["not-run"] == entry["count"]
    assert result["totals"]["statuses"] == {
        "failed": 0,
        "no-result": 0,
        "not-run": len(TEST_CASES["test_cases"]),
        "passed": 0,
    }


def test_a_given_list_keeps_its_order_and_agrees_with_the_trace_tool(case_study):
    result = matrix(case_study, {"ids": ["GPCA-R04", "GPCA-R01", "GPCA-R12"]})
    assert [(entry["id"], entry["count"]) for entry in result["requirements"]] == [
        ("GPCA-R04", 2),
        ("GPCA-R01", len(expected_test_cases()["GPCA-R01"])),
        ("GPCA-R12", 0),
    ]
    assert result["requirements"][0]["title"] == "PatientBolusFlowWithinTolerance"
    for entry in result["requirements"]:
        links = call(case_study, "trace", {"id": entry["id"]})["links"]
        verified_by = [link["id"] for link in links if link["relation"] == "verifies"]
        assert [test["test_case"] for test in entry["test_cases"]] == verified_by
    assert result["totals"]["requirements"] == 3
    assert result["totals"]["not_verified"] == 1


def test_passed_failed_and_missing_results_are_counted(small):
    result = matrix(small, {})
    rows = {entry["id"]: entry for entry in result["requirements"]}
    assert [(test["test_case"], test["result"], test["status"]) for test in rows["X-R1"]["test_cases"]] == [
        ("X-T1", "X-T1-RES", "passed"),
        ("X-T3", None, "no-result"),
    ]
    assert rows["X-R2"]["statuses"] == {"failed": 1, "no-result": 1, "not-run": 0, "passed": 0}
    assert rows["X-R3"]["count"] == 0
    assert rows["X-R3"]["test_cases"] == []
    # X-T3 verifies two requirements but is counted once in the totals.
    assert result["totals"] == {
        "requirements": 3,
        "verified": 2,
        "not_verified": 1,
        "test_cases": 3,
        "statuses": {"failed": 1, "no-result": 1, "not-run": 0, "passed": 1},
    }


@pytest.mark.parametrize(
    ("arguments", "message"),
    [
        ({"ids": ["X-R9"]}, "no artifact with identifier 'X-R9'"),
        ({"ids": ["X-M1"]}, "X-M1 is a model_element; expected: requirement"),
        ({"ids": ["X-T1"]}, "X-T1 is a test_case; expected: requirement"),
    ],
)
def test_an_identifier_that_is_not_a_requirement_is_refused(small, arguments, message):
    with pytest.raises(ToolError, match=message):
        matrix(small, arguments)


@pytest.mark.parametrize(
    "arguments",
    [{"ids": []}, {"ids": ["X-R1", "X-R1"]}, {"ids": ["x-r1"]}, {"ids": "X-R1"}, {"id": "X-R1"}],
)
def test_invalid_arguments_are_refused_by_the_input_schema(small, arguments):
    with pytest.raises(ToolError, match="coverage_matrix: invalid arguments"):
        matrix(small, arguments)
