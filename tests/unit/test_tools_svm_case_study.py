"""The deterministic tools on the second case study, the Simple Vehicle Model (plan step X17).

The tools are those of the GPCA case study, unchanged: the graph is built from `data/svm` and the reference
answers of `data/svm/questions.yaml` are checked against the tools, as `test_tools_case_study.py` does for
`eval/questions.yaml`. The impact tool is also checked against the reference links alone.
"""

import csv
from collections import defaultdict
from pathlib import Path

import pytest
import rdflib
import yaml

from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools import agent_tools, call
from digital_thread_copilot.ingest.model import ModelAdapter
from digital_thread_copilot.ingest.pipeline import Source, ingest
from digital_thread_copilot.ingest.requirements import RequirementsAdapter
from digital_thread_copilot.ingest.test_cases import JUnitResultsAdapter, TestCasesAdapter

ROOT = Path(__file__).resolve().parents[2]
SVM = ROOT / "data" / "svm"
REFERENCE = yaml.safe_load((SVM / "questions.yaml").read_text(encoding="utf-8"))
QUESTIONS = {question["id"]: question for question in REFERENCE["questions"]}
TOOLS = agent_tools()


@pytest.fixture(scope="module")
def repository() -> GraphRepository:
    repository = GraphRepository()
    sources = [
        Source(RequirementsAdapter(SVM / "requirements.schema.json"), SVM / "requirements.yaml"),
        Source(ModelAdapter(), SVM / "model" / "svm.sysml"),
        Source(TestCasesAdapter(SVM / "tests" / "test-cases.schema.json"), SVM / "tests" / "test-cases.yaml"),
        Source(JUnitResultsAdapter(), SVM / "tests" / "results" / "results-not-run.xml"),
    ]
    shapes = rdflib.Graph().parse(ROOT / "shapes" / "digital-thread-shapes.ttl", format="turtle")
    ontology = rdflib.Graph().parse(ROOT / "ontology" / "digital-thread.ttl", format="turtle")
    ingest(sources, repository, shapes, ontology)
    return repository


def gold() -> dict[str, set[tuple[str, str]]]:
    links: dict[str, set[tuple[str, str]]] = defaultdict(set)
    with (SVM / "gold-links.csv").open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            links[row["relation"]].add((row["source_id"], row["target_id"]))
    return links


def expected_impact(changed: str) -> dict[str, list[str]]:
    """Impact from the reference links alone, with the rules of data/svm/questions.yaml (those of the GPCA)."""
    links = gold()

    def dependents(target: str) -> set[str]:
        found, frontier = set(), {target}
        while frontier:
            frontier = {a for a, b in links["depends-on"] if b in frontier} - found
            found |= frontier
        return found - {target}

    if changed.startswith("SVM-ME"):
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


def outgoing(repository, identifier: str, relation: str) -> list[str]:
    links = call(repository, "trace", {"id": identifier}, TOOLS)["links"]
    return [link["id"] for link in links if link["relation"] == relation and link["direction"] == "outgoing"]


def incoming(repository, identifier: str, relation: str) -> list[str]:
    links = call(repository, "trace", {"id": identifier}, TOOLS)["links"]
    return [link["id"] for link in links if link["relation"] == relation and link["direction"] == "incoming"]


def test_the_questions_are_written_for_this_case_study():
    assert REFERENCE["case_study"] == "svm"
    assert 5 <= len(QUESTIONS) <= 10
    assert {question["kind"] for question in QUESTIONS.values()} == {"traceability", "coverage", "impact"}


@pytest.mark.req("FR-TOOL-03")
def test_impact_of_every_element_and_requirement_equals_the_reference_links(repository):
    links = gold()
    changes = sorted({x for pairs in links.values() for pair in pairs for x in pair if not x.startswith("SVM-T")})
    assert len(changes) == 17  # 11 model elements and 6 requirements (SVM-R07 has no link)
    for changed in changes:
        result = call(repository, "impact", {"id": changed}, TOOLS)
        assert {key: result[key] for key in ("model_elements", "requirements", "test_cases")} == expected_impact(
            changed
        ), changed


@pytest.mark.req("FR-TOOL-02")
@pytest.mark.parametrize(
    ("question", "identifier", "relation", "direction"),
    [
        ("SVM-Q01", "SVM-R01", "verifies", "incoming"),
        ("SVM-Q02", "SVM-ME02", "satisfies", "outgoing"),
        ("SVM-Q03", "SVM-R03", "satisfies", "incoming"),
        ("SVM-Q04", "SVM-T05", "verifies", "outgoing"),
    ],
)
def test_trace_answers_the_traceability_questions(repository, question, identifier, relation, direction):
    assert identifier in QUESTIONS[question]["text"]
    found = (outgoing if direction == "outgoing" else incoming)(repository, identifier, relation)
    assert found == sorted(QUESTIONS[question]["required"])


@pytest.mark.req("FR-TOOL-05")
def test_coverage_gaps_answers_the_coverage_question(repository):
    gaps = call(repository, "coverage_gaps", {}, TOOLS)["requirements"]
    assert [gap["id"] for gap in gaps] == sorted(QUESTIONS["SVM-Q05"]["required"])
    untested = yaml.safe_load((SVM / "tests" / "test-cases.yaml").read_text(encoding="utf-8"))["untested_on_purpose"]
    assert sorted(untested) == sorted(QUESTIONS["SVM-Q05"]["required"])


@pytest.mark.req("FR-TOOL-03")
@pytest.mark.parametrize(
    ("question", "changed", "field"),
    [
        ("SVM-Q06", "SVM-ME04", "model_elements"),
        ("SVM-Q07", "SVM-R01", "model_elements"),
        ("SVM-Q08", "SVM-ME03", "test_cases"),
    ],
)
def test_impact_answers_the_impact_questions(repository, question, changed, field):
    assert changed in QUESTIONS[question]["text"]
    assert call(repository, "impact", {"id": changed}, TOOLS)[field] == sorted(QUESTIONS[question]["required"])


@pytest.mark.req("FR-TOOL-04")
def test_test_results_reports_the_recorded_status(repository):
    result = call(repository, "test_results", {"id": "SVM-R01"}, TOOLS)
    assert [(row["test_case"], row["status"]) for row in result["results"]] == [("SVM-T01", "not-run")]


@pytest.mark.req("FR-TOOL-01")
def test_search_finds_the_requirements_by_their_words(repository):
    results = call(repository, "search", {"query": "fuel economy"}, TOOLS)["results"]
    assert {"SVM-R02", "SVM-R03"} <= {result["id"] for result in results}


def test_the_reading_tools_of_version_2_work_on_the_vehicle(repository):
    matrix = call(repository, "coverage_matrix", {}, TOOLS)
    counts = {row["id"]: row["count"] for row in matrix["requirements"]}
    assert counts == {"SVM-R01": 1, "SVM-R02": 1, "SVM-R03": 1, "SVM-R04": 1, "SVM-R05": 1, "SVM-R06": 0, "SVM-R07": 0}
    listed = call(repository, "list_artifacts", {"kind": "model_element", "satisfies": "SVM-R01"}, TOOLS)
    assert [artifact["id"] for artifact in listed["artifacts"]] == ["SVM-ME01"]
    query = "SELECT ?id WHERE { ?e dtc:satisfies ?r ; dcterms:identifier ?id . ?r dcterms:identifier 'SVM-R05' }"
    assert call(repository, "query_graph", {"query": query}, TOOLS)["rows"] == [{"id": "SVM-ME02"}]
    report = call(repository, "traceability_report", {"requirements": ["SVM-R04"]}, TOOLS)
    assert "SVM-ME02" in str(report) and "SVM-T02" in str(report)
