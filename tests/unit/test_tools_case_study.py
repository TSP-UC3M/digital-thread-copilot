"""Unit tests of the deterministic tools on the whole case study (plan step H1, FR-TOOL-01 to FR-TOOL-05).

The graph is built once by the ingestion pipeline from the four artifact files of the case study. The impact
tool is checked against the reference traces (`data/gpca/gold-links.csv`, step D5) and against the frozen
reference questions (`eval/questions.yaml`, step I1).
"""

import csv
from collections import defaultdict
from pathlib import Path

import pytest
import rdflib
import yaml

from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools import call
from digital_thread_copilot.ingest.model import ModelAdapter
from digital_thread_copilot.ingest.pipeline import Source, ingest
from digital_thread_copilot.ingest.requirements import RequirementsAdapter
from digital_thread_copilot.ingest.test_cases import JUnitResultsAdapter, TestCasesAdapter

ROOT = Path(__file__).resolve().parents[2]
GPCA_DATA = ROOT / "data" / "gpca"
TEST_FILE = "test-cases.yaml"
TEST_CASES = yaml.safe_load((GPCA_DATA / "tests" / TEST_FILE).read_text(encoding="utf-8"))
REFERENCE = yaml.safe_load((ROOT / "eval" / "questions.yaml").read_text(encoding="utf-8"))
QUESTIONS = {question["id"]: question for question in REFERENCE["questions"]}


@pytest.fixture(scope="module")
def repository() -> GraphRepository:
    repository = GraphRepository()
    sources = [
        Source(RequirementsAdapter(GPCA_DATA / "requirements.schema.json"), GPCA_DATA / "requirements.yaml"),
        Source(ModelAdapter(), GPCA_DATA / "model" / "gpca.sysml"),
        Source(TestCasesAdapter(GPCA_DATA / "tests" / "test-cases.schema.json"), GPCA_DATA / "tests" / TEST_FILE),
        Source(JUnitResultsAdapter(), GPCA_DATA / "tests" / "results" / "results-2026-11-29.xml"),
    ]
    shapes = rdflib.Graph().parse(ROOT / "shapes" / "digital-thread-shapes.ttl", format="turtle")
    ontology = rdflib.Graph().parse(ROOT / "ontology" / "digital-thread.ttl", format="turtle")
    ingest(sources, repository, shapes, ontology)
    return repository


def gold() -> dict[str, set[tuple[str, str]]]:
    links: dict[str, set[tuple[str, str]]] = defaultdict(set)
    with (GPCA_DATA / "gold-links.csv").open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            links[row["relation"]].add((row["source_id"], row["target_id"]))
    return links


def expected_impact(changed: str) -> dict[str, list[str]]:
    """Impact derived from the reference traces alone, with the rules of eval/questions.yaml.

    Independent of the graph and of SPARQL (the links come from the CSV, not from the parsed model), not of the
    reading of the rules: test_impact_answers_the_reference_questions compares with answers written by members.
    """
    links = gold()

    def dependents(target: str) -> set[str]:
        found, frontier = set(), {target}
        while frontier:
            frontier = {a for a, b in links["depends-on"] if b in frontier} - found
            found |= frontier
        return found - {target}

    if changed.startswith("GPCA-ME"):
        elements = {changed} | dependents(changed)
        satisfied = {r for m, r in links["satisfies"] if m in elements}
        requirements = satisfied.union(*(dependents(r) for r in satisfied))
        affected_elements = elements - {changed}
    else:
        requirements = {changed} | dependents(changed)
        affected_elements = {m for m, r in links["satisfies"] if r in requirements}
    tests = {t for t, r in links["verifies"] if r in requirements}
    return {
        "model_elements": sorted(affected_elements),
        "requirements": sorted(requirements - {changed}),
        "test_cases": sorted(tests),
    }


@pytest.mark.req("FR-TOOL-03")
def test_impact_of_every_element_and_requirement_equals_the_reference_traces(repository):
    links = gold()
    changes = sorted({x for pairs in links.values() for pair in pairs for x in pair if not x.startswith("GPCA-T")})
    assert len(changes) == 25  # 13 model elements (GPCA-ME01 has no link) and 12 requirements
    for changed in changes:
        result = call(repository, "impact", {"id": changed})
        assert {key: result[key] for key in ("model_elements", "requirements", "test_cases")} == expected_impact(
            changed
        ), changed


@pytest.mark.req("FR-TOOL-03")
@pytest.mark.parametrize(
    ("question", "changed", "field"),
    [
        ("Q08", "GPCA-ME07", "model_elements"),
        ("Q09", "GPCA-R09", "model_elements"),
        ("Q10", "GPCA-ME13", "test_cases"),
        ("Q11", "GPCA-R08", "requirements"),
        ("Q12", "GPCA-ME12", "model_elements"),
        ("Q13", "GPCA-ME02", "test_cases"),
        ("Q14", "GPCA-ME02", "requirements"),
    ],
)
def test_impact_answers_the_reference_questions(repository, question, changed, field):
    assert changed in QUESTIONS[question]["text"]
    assert call(repository, "impact", {"id": changed})[field] == sorted(QUESTIONS[question]["required"])


@pytest.mark.req("FR-TOOL-02")
def test_example_query_which_requirements_does_this_component_satisfy(repository):
    # Statement, p. 7: "which requirements verify this component", answered by one tool call.
    links = call(repository, "trace", {"id": "GPCA-ME02"})["links"]
    found = [link["id"] for link in links if link["relation"] == "satisfies" and link["direction"] == "outgoing"]
    assert found == sorted(QUESTIONS["Q02"]["required"])


@pytest.mark.req("FR-TOOL-03")
def test_example_query_which_tests_are_affected_by_this_change(repository):
    # Statement, p. 7: "which tests are affected by this change", answered by one tool call.
    assert call(repository, "impact", {"id": "GPCA-ME02"})["test_cases"] == sorted(QUESTIONS["Q13"]["required"])


@pytest.mark.req("FR-TOOL-01")
@pytest.mark.parametrize(
    ("query", "first"),
    [
        ("air bubble", "GPCA-R09"),
        ("lockout period of the bolus", "GPCA-R05"),
        ("audio alarm", "GPCA-R12"),
        ("drug database limits", "GPCA-R11"),
        ("What does GPCA-R07 require?", "GPCA-R07"),
        ("over-infusion", "GPCA-R06"),
        ("air-embolism alarm", "GPCA-R09"),
    ],
)
def test_search_ranks_the_expected_requirement_first(repository, query, first):
    results = call(repository, "search", {"query": query})["results"]
    assert results[0]["id"] == first
    assert {result["kind"] for result in results} == {"requirement"}


@pytest.mark.req("FR-TOOL-02")
def test_trace_of_a_requirement_returns_its_model_elements_and_tests(repository):
    result = call(repository, "trace", {"id": "GPCA-R04"})
    assert result["artifact"]["title"] == "PatientBolusFlowWithinTolerance"
    assert [(link["relation"], link["id"]) for link in result["links"]] == [
        ("satisfies", "GPCA-ME03"),
        ("satisfies", "GPCA-ME04"),
        ("verifies", "GPCA-T05"),
        ("verifies", "GPCA-T07"),
    ]
    assert {link["direction"] for link in result["links"]} == {"incoming"}


@pytest.mark.req("FR-TOOL-04")
def test_each_test_case_returns_its_recorded_result(repository):
    for item in TEST_CASES["test_cases"]:
        result = call(repository, "test_results", {"id": item["id"]})
        assert result["mode"] == "recorded"
        [entry] = result["results"]
        assert (entry["test_case"], entry["result"], entry["verifies"]) == (
            item["id"],
            f"{item['id']}-RES",
            sorted(item["verifies"]),
        )
        # Decision D4-RES: no executable model, every result of the case study is recorded as skipped.
        assert entry["status"] == "not-run"
        assert entry["reason"].startswith("Skipped in JUnit XML: ")


@pytest.mark.req("FR-TOOL-04")
def test_results_of_a_model_element_are_those_of_the_tests_of_its_requirements(repository):
    result = call(repository, "test_results", {"id": "GPCA-ME04"})
    assert [entry["test_case"] for entry in result["results"]] == ["GPCA-T05", "GPCA-T06", "GPCA-T07"]


@pytest.mark.req("FR-TOOL-05")
def test_coverage_gaps_are_the_requirements_left_without_test_on_purpose(repository):
    result = call(repository, "coverage_gaps", {})
    assert [gap["id"] for gap in result["requirements"]] == sorted(TEST_CASES["untested_on_purpose"])
    assert [gap["id"] for gap in result["requirements"]] == sorted(QUESTIONS["Q15"]["required"])


@pytest.mark.req("FR-TOOL-05")
@pytest.mark.parametrize(("element", "question"), [("GPCA-ME05", "Q17"), ("GPCA-ME03", "Q18")])
def test_coverage_gaps_of_a_model_element(repository, element, question):
    result = call(repository, "coverage_gaps", {"satisfied_by": element})
    assert [gap["id"] for gap in result["requirements"]] == sorted(QUESTIONS[question]["required"])
