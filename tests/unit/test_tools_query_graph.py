"""Unit tests of the graph query tool (plan step X3 of version 2): read-only SPARQL SELECT on the graph.

A small hand-made graph (250 requirements, two test cases with a result) checks the rows, the row cap and the
timeout without the ingestion pipeline. On the case study, the competency question CQ08 of step X9 and the example
query of the description must return the rows that `test_ontology_case_study.py` expects. Every refused query is
a ToolError, as the agent returns it to the model. The tool is in `TOOLS` since step X7 (round 2); the calls of
the hand-made graph still name it explicitly.
"""

import threading
from pathlib import Path

import jsonschema
import pytest
import rdflib
from rdflib.namespace import DCTERMS, RDF

from digital_thread_copilot.core.graph import DTC, OSLC_QM, THREAD, GraphRepository
from digital_thread_copilot.core.tools import TOOLS, Tool, ToolError, call, query_graph
from digital_thread_copilot.ingest.model import ModelAdapter
from digital_thread_copilot.ingest.pipeline import Source, ingest
from digital_thread_copilot.ingest.requirements import RequirementsAdapter
from digital_thread_copilot.ingest.test_cases import JUnitResultsAdapter, TestCasesAdapter

ROOT = Path(__file__).resolve().parents[2]
GPCA_DATA = ROOT / "data" / "gpca"
QUERY_GRAPH = {query_graph.NAME: Tool.of(query_graph)}
REQUIREMENTS = 250  # more than ROW_LIMIT
CQ08_ROWS = [("GPCA-ME03", "6"), ("GPCA-ME05", "5"), ("GPCA-ME02", "3"), ("GPCA-ME09", "3"), ("GPCA-ME04", "2")]


def ask(repository: GraphRepository, query: str) -> dict:
    return call(repository, query_graph.NAME, {"query": query}, QUERY_GRAPH)


@pytest.fixture(scope="module")
def small() -> GraphRepository:
    graph = rdflib.Graph()
    for number in range(1, REQUIREMENTS + 1):
        node = THREAD[f"X-R{number:03d}"]
        graph += [(node, RDF.type, DTC.Requirement), (node, DCTERMS.identifier, rdflib.Literal(f"X-R{number:03d}"))]
    for test_case, requirement, status in (("X-T1", "X-R001", "passed"), ("X-T2", "X-R002", "failed")):
        node, result = THREAD[test_case], THREAD[f"{test_case}-RES"]
        graph += [
            (node, RDF.type, DTC.TestCase),
            (node, DCTERMS.identifier, rdflib.Literal(test_case)),
            (node, DTC.verifies, THREAD[requirement]),
            (result, RDF.type, DTC.TestResult),
            (result, DCTERMS.identifier, rdflib.Literal(f"{test_case}-RES")),
            (result, DTC.reportsOn, node),
            (result, OSLC_QM.status, rdflib.Literal(status)),
        ]
    repository = GraphRepository()
    repository.load(graph)
    return repository


@pytest.fixture(scope="module")
def case_study() -> GraphRepository:
    repository = GraphRepository()
    sources = [
        Source(RequirementsAdapter(GPCA_DATA / "requirements.schema.json"), GPCA_DATA / "requirements.yaml"),
        Source(ModelAdapter(), GPCA_DATA / "model" / "gpca.sysml"),
        Source(
            TestCasesAdapter(GPCA_DATA / "tests" / "test-cases.schema.json"), GPCA_DATA / "tests" / "test-cases.yaml"
        ),
        Source(JUnitResultsAdapter(), GPCA_DATA / "tests" / "results" / "results-computed.xml"),
    ]
    shapes = rdflib.Graph().parse(ROOT / "shapes" / "digital-thread-shapes.ttl", format="turtle")
    ontology = rdflib.Graph().parse(ROOT / "ontology" / "digital-thread.ttl", format="turtle")
    ingest(sources, repository, shapes, ontology)
    return repository


def test_a_default_tool_since_step_x7():
    assert list(TOOLS)[-1] == query_graph.NAME and TOOLS[query_graph.NAME] == Tool.of(query_graph)


def test_description_says_last_resort_and_gives_one_example():
    assert "only when no other tool answers" in query_graph.DESCRIPTION
    assert query_graph.DESCRIPTION.endswith(
        f"Example, model elements that satisfy more than one requirement: {query_graph.EXAMPLE}"
    )


def test_select_returns_variables_rows_and_prefixed_names(small):
    result = ask(
        small,
        "SELECT ?id ?test ?status WHERE { ?t dtc:verifies ?r ; dcterms:identifier ?test . "
        "?r dcterms:identifier ?id . ?res dtc:reportsOn ?t ; oslc_qm:status ?status } ORDER BY ?id",
    )
    assert result == {
        "variables": ["id", "test", "status"],
        "rows": [
            {"id": "X-R001", "test": "X-T1", "status": "passed"},
            {"id": "X-R002", "test": "X-T2", "status": "failed"},
        ],
        "row_count": 2,
        "truncated": False,
    }
    jsonschema.validate(result, query_graph.OUTPUT_SCHEMA)
    rows = ask(small, "SELECT ?node ?type WHERE { ?node dcterms:identifier 'X-T1' ; a ?type }")["rows"]
    assert rows == [{"node": "gpca:X-T1", "type": "dtc:TestCase"}]


def test_unbound_optional_variable_is_null(small):
    rows = ask(
        small,
        "SELECT ?id ?t WHERE { ?r dcterms:identifier ?id FILTER (?id IN ('X-R001', 'X-R003')) "
        "OPTIONAL { ?t dtc:verifies ?r } } ORDER BY ?id",
    )["rows"]
    assert rows == [{"id": "X-R001", "t": "gpca:X-T1"}, {"id": "X-R003", "t": None}]


def test_rows_are_capped_and_the_count_says_how_many_were_found(small):
    result = ask(small, "SELECT ?id WHERE { ?r a dtc:Requirement ; dcterms:identifier ?id } ORDER BY ?id")
    assert len(result["rows"]) == query_graph.ROW_LIMIT == 200
    assert result["row_count"] == REQUIREMENTS
    assert result["truncated"] is True
    assert result["rows"][-1] == {"id": "X-R200"}
    within = ask(small, "SELECT ?id WHERE { ?r a dtc:Requirement ; dcterms:identifier ?id } LIMIT 10")
    assert (within["row_count"], within["truncated"]) == (10, False)


def test_a_prefix_line_may_repeat_a_fixed_prefix(small):
    query = f"PREFIX dtc: <{DTC}>\nSELECT (COUNT(?r) AS ?n) WHERE {{ ?r a dtc:Requirement }}"
    assert ask(small, query)["rows"] == [{"n": str(REQUIREMENTS)}]


@pytest.mark.parametrize(
    ("query", "message"),
    [
        ("DELETE WHERE { ?s ?p ?o }", "DELETE is not allowed"),
        ("INSERT DATA { gpca:X-R001 dtc:verifies gpca:X-R002 }", "INSERT is not allowed"),
        ("LOAD <https://example.org/graph.ttl>", "LOAD is not allowed"),
        ("CLEAR DEFAULT", "CLEAR is not allowed"),
        ("SELECT ?s WHERE { ?s ?p ?o } ; DELETE WHERE { ?s ?p ?o }", "does not parse as one SPARQL query"),
        ("SELECT ?s WHERE { ?s ?p ?o } SELECT ?o WHERE { ?s ?p ?o }", "does not parse as one SPARQL query"),
        ("ASK { ?s ?p ?o }", "ASK is not allowed"),
        ("CONSTRUCT { ?s ?p ?o } WHERE { ?s ?p ?o }", "CONSTRUCT is not allowed"),
        ("DESCRIBE gpca:X-R001", "DESCRIBE is not allowed"),
        ("SELECT * WHERE { SERVICE <https://example.org/sparql> { ?s ?p ?o } }", "SERVICE"),
        ("SELECT ?s WHERE { { SELECT ?s WHERE { SERVICE <https://example.org/s> { ?s ?p ?o } } } }", "SERVICE"),
        ("SELECT * FROM <https://example.org/graph.ttl> WHERE { ?s ?p ?o }", "FROM and FROM NAMED"),
        ("SELECT * FROM NAMED <https://example.org/graph.ttl> WHERE { ?s ?p ?o }", "FROM and FROM NAMED"),
        ("BASE <https://example.org/> SELECT ?s WHERE { ?s ?p ?o }", "BASE is not allowed"),
        ("PREFIX ex: <https://example.org/> SELECT ?s WHERE { ?s a ex:Thing }", "PREFIX ex:"),
        (f"PREFIX dtc: <{THREAD}> SELECT ?s WHERE {{ ?s a dtc:Requirement }}", "PREFIX dtc:"),
        ("SELECT ?s WHERE { ?s a schema:Thing }", "unknown prefix in schema:Thing"),
        ("SELECT ?s WHERE { ?s a :Thing }", "unknown prefix in :Thing"),
        ("SELEC ?s WHERE { ?s ?p ?o }", "does not parse"),
    ],
)
def test_refused_queries_are_tool_errors_the_model_can_read(small, query, message):
    with pytest.raises(ToolError, match=r"^query_graph: ") as error:
        ask(small, query)
    assert message in str(error.value)


def test_the_graph_is_unchanged_by_a_refused_update(small):
    before = len(small)
    with pytest.raises(ToolError):
        ask(small, "DELETE WHERE { ?s ?p ?o }")
    assert len(small) == before


def test_empty_or_too_long_query_is_refused_by_the_input_schema(small):
    with pytest.raises(ToolError, match="invalid arguments"):
        ask(small, "")
    with pytest.raises(ToolError, match="invalid arguments"):
        ask(small, "SELECT ?s WHERE { ?s ?p ?o } #" + "x" * query_graph.MAX_LENGTH)


def test_a_query_past_the_timeout_is_stopped(small, monkeypatch):
    monkeypatch.setattr(query_graph, "TIMEOUT", 0.2)
    cross = "SELECT (COUNT(*) AS ?n) WHERE { ?a a dtc:Requirement . ?b a dtc:Requirement . ?c a dtc:Requirement }"
    with pytest.raises(ToolError, match=r"more than 0\.2 s and was stopped"):
        ask(small, cross)
    assert not [thread for thread in threading.enumerate() if thread.name == "query_graph-worker"]
    assert ask(small, "SELECT ?id WHERE { ?r dcterms:identifier ?id } LIMIT 1")["row_count"] == 1


def test_an_evaluation_error_is_a_tool_error(small, monkeypatch):
    def failing(*_arguments, **_options):
        raise ValueError("broken store")

    monkeypatch.setattr(small, "query", failing)
    with pytest.raises(ToolError, match="query_graph: the query failed: broken store"):
        ask(small, "SELECT ?s WHERE { ?s ?p ?o }")


def test_competency_question_cq08_on_the_case_study(case_study):
    query = (ROOT / "ontology" / "competency-questions" / "cq08.rq").read_text(encoding="utf-8")
    result = ask(case_study, query)
    assert result["variables"] == ["id", "requirements"]
    assert [(row["id"], row["requirements"]) for row in result["rows"]] == CQ08_ROWS


def test_example_query_of_the_description_runs_on_the_case_study(case_study):
    rows = ask(case_study, query_graph.EXAMPLE)["rows"]
    assert sorted((row["id"], row["n"]) for row in rows) == sorted(CQ08_ROWS)
