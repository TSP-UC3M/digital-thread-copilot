"""Unit tests of the ingestion of the test cases and of their recorded results (plan step G3, FR-ING-03)."""

import csv
from pathlib import Path

import pytest
import rdflib
import yaml

from digital_thread_copilot.core.graph import DTC, THREAD, GraphRepository
from digital_thread_copilot.ingest.model import ModelAdapter
from digital_thread_copilot.ingest.pipeline import IngestError, Source, ingest, validate
from digital_thread_copilot.ingest.requirements import RequirementsAdapter
from digital_thread_copilot.ingest.test_cases import OSLC_QM, JUnitResultsAdapter, TestCasesAdapter

ROOT = Path(__file__).resolve().parents[2]
GPCA_DATA = ROOT / "data" / "gpca"
TEST_CASES = GPCA_DATA / "tests" / "test-cases.yaml"
RESULTS = GPCA_DATA / "tests" / "results" / "results-2026-11-29.xml"
SHAPES = rdflib.Graph().parse(ROOT / "shapes" / "digital-thread-shapes.ttl", format="turtle")
ONTOLOGY = rdflib.Graph().parse(ROOT / "ontology" / "digital-thread.ttl", format="turtle")
RELATIONS = {"satisfies": DTC.satisfies, "depends-on": DTC.dependsOn, "verifies": DTC.verifies}


def sources() -> list[Source]:
    """The four artifact files of the case study, in the order of the pipeline."""
    return [
        Source(RequirementsAdapter(GPCA_DATA / "requirements.schema.json"), GPCA_DATA / "requirements.yaml"),
        Source(ModelAdapter(), GPCA_DATA / "model" / "gpca.sysml"),
        Source(TestCasesAdapter(GPCA_DATA / "tests" / "test-cases.schema.json"), TEST_CASES),
        Source(JUnitResultsAdapter(), RESULTS),
    ]


@pytest.fixture(scope="module")
def repository() -> GraphRepository:
    """The whole case study, checked against the shapes of E2 with the ontology of E1."""
    repository = GraphRepository()
    ingest(sources(), repository, SHAPES, ONTOLOGY)
    return repository


def identifier(node: rdflib.term.Node) -> str:
    return str(node).removeprefix(str(THREAD))


@pytest.mark.req("FR-ING-03")
def test_each_test_case_is_a_node_linked_to_its_requirements(repository):
    items = yaml.safe_load(TEST_CASES.read_text(encoding="utf-8"))["test_cases"]
    assert repository.count(DTC.TestCase) == len(items) == 12
    rows = repository.query("SELECT ?t ?r WHERE { ?t dtc:verifies ?r }")
    expected = {(item["id"], requirement) for item in items for requirement in item["verifies"]}
    assert {(identifier(t), identifier(r)) for t, r in rows} == expected


@pytest.mark.req("FR-ING-03")
def test_links_of_the_graph_equal_the_reference_links(repository):
    with (GPCA_DATA / "gold-links.csv").open(encoding="utf-8", newline="") as file:
        gold = {(row["source_id"], row["relation"], row["target_id"]) for row in csv.DictReader(file)}
    found = set()
    for relation, predicate in RELATIONS.items():
        for subject, target in repository.query("SELECT ?s ?o WHERE { ?s ?p ?o }", {"p": predicate}):
            found.add((identifier(subject), relation, identifier(target)))
    assert found == gold
    assert len(gold) == 53


@pytest.mark.req("FR-ING-03")
def test_each_recorded_result_reports_on_its_test_case(repository):
    rows = repository.query("SELECT ?r ?t WHERE { ?r a dtc:TestResult ; dtc:reportsOn ?t }")
    assert {(identifier(r), identifier(t)) for r, t in rows} == {
        (f"GPCA-T{n:02d}-RES", f"GPCA-T{n:02d}") for n in range(1, 13)
    }


@pytest.mark.req("FR-ING-03")
def test_skipped_results_are_not_run_with_their_reason(repository):
    # Decision G3-SKIP: no skipped result reaches the graph as passed or failed.
    sparql = "SELECT ?r ?s ?d WHERE { ?r a dtc:TestResult ; ?status ?s ; dcterms:description ?d }"
    rows = repository.query(sparql, {"status": OSLC_QM.status})
    assert len(rows) == 12
    for _, status, reason in rows:
        assert str(status) == "not-run"
        assert str(reason).startswith("Skipped in JUnit XML: not run: no executable model")


def test_failure_error_and_pass_are_mapped(tmp_path):
    results = tmp_path / "results.xml"
    results.write_text(
        "<testsuite>"
        '<testcase name="X-T01"><failure message="flow too high"/></testcase>'
        '<testcase name="X-T02"><error message="crash"/></testcase>'
        '<testcase name="X-T03"/>'
        '<testcase name="X-T04"><skipped/></testcase>'
        "</testsuite>",
        encoding="utf-8",
    )
    graph = JUnitResultsAdapter().read(results)
    status = {identifier(node): str(value) for node, value in graph.subject_objects(OSLC_QM.status)}
    assert status == {"X-T01-RES": "failed", "X-T02-RES": "failed", "X-T03-RES": "passed", "X-T04-RES": "not-run"}
    reasons = [str(value) for value in graph.objects(THREAD["X-T04-RES"], rdflib.namespace.DCTERMS.description)]
    assert reasons == ["Skipped in JUnit XML: no reason given"]


@pytest.mark.req("FR-ING-03")
def test_malformed_xml_is_rejected(tmp_path):
    results = tmp_path / "results.xml"
    results.write_text("<testsuite><testcase name='X-T01'>", encoding="utf-8")
    with pytest.raises(IngestError, match="junit-results: cannot read .*malformed XML"):
        ingest([Source(JUnitResultsAdapter(), results)], GraphRepository())


def test_testcase_without_name_is_rejected(tmp_path):
    results = tmp_path / "results.xml"
    results.write_text("<testsuite><testcase/></testsuite>", encoding="utf-8")
    with pytest.raises(IngestError, match="has no name"):
        ingest([Source(JUnitResultsAdapter(), results)], GraphRepository())


@pytest.mark.req("FR-ING-03")
def test_test_case_verifying_an_unknown_requirement_breaks_the_shapes(tmp_path):
    document = yaml.safe_load(TEST_CASES.read_text(encoding="utf-8"))
    document["test_cases"][0]["verifies"] = ["GPCA-R99"]
    path = tmp_path / "test-cases.yaml"
    path.write_text(yaml.safe_dump(document), encoding="utf-8")
    graph_sources = sources()
    graph_sources[2] = Source(TestCasesAdapter(GPCA_DATA / "tests" / "test-cases.schema.json"), path)
    repository = GraphRepository()
    with pytest.raises(IngestError, match="verifies points to a requirement"):
        ingest(graph_sources, repository, SHAPES, ONTOLOGY)
    assert len(repository) == 0


def test_whole_graph_conforms_to_the_shapes(repository):
    # The module fixture already validated it; checked again on the loaded graph as a whole.
    validate(repository.snapshot(), SHAPES, ONTOLOGY)
