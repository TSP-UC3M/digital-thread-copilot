"""The ports and requirement usages of the model leave every tool output unchanged (version 2, plan step X16).

The graph is built twice from `data/gpca`: as the ingestion builds it now, and without the triples that step X16
added (port definitions, `dtc:hasPort`, requirement usages). The graph without them is the graph of v1.0.0: the
same 14 part definitions, 24 satisfy and 17 depends-on links. Every tool is then called on both graphs with the
identifiers and the texts of the 20 reference questions of `eval/questions.yaml`, and the results must be equal.
Only a query of `query_graph` that names every identifier of the graph sees the change: the 4 port definitions.
"""

import re
from pathlib import Path

import pytest
import rdflib
import yaml
from rdflib.namespace import RDF

from digital_thread_copilot.core.graph import DTC, GraphRepository
from digital_thread_copilot.core.tools import (
    TOOLS,
    Tool,
    ToolError,
    call,
    list_artifacts,
    query_graph,
    traceability_report,
)
from digital_thread_copilot.ingest.model import ModelAdapter
from digital_thread_copilot.ingest.pipeline import Source, ingest
from digital_thread_copilot.ingest.requirements import RequirementsAdapter
from digital_thread_copilot.ingest.test_cases import JUnitResultsAdapter, TestCasesAdapter

ROOT = Path(__file__).resolve().parents[2]
GPCA_DATA = ROOT / "data" / "gpca"
QUESTIONS = yaml.safe_load((ROOT / "eval" / "questions.yaml").read_text(encoding="utf-8"))["questions"]
IDENTIFIER = re.compile(r"\bGPCA-[A-Z0-9]+(?:-[A-Z0-9]+)*\b")
ALL_TOOLS = {**TOOLS, **{module.NAME: Tool.of(module) for module in (list_artifacts, query_graph, traceability_report)}}
QUERIES = (
    "SELECT ?id (COUNT(?r) AS ?n) WHERE { ?e dtc:satisfies ?r ; dcterms:identifier ?id } GROUP BY ?id "
    "ORDER BY DESC(?n) ?id",
    "SELECT ?id WHERE { ?e a dtc:PartDefinition ; dcterms:identifier ?id } ORDER BY ?id",
)
EVERY_IDENTIFIER = "SELECT ?id WHERE { ?a dcterms:identifier ?id } ORDER BY ?id"


class WithoutX16:
    """The model adapter, minus the triples of step X16."""

    name = ModelAdapter.name

    def read(self, path: Path) -> rdflib.Graph:
        graph = ModelAdapter().read(path)
        added = {*graph.subjects(RDF.type, DTC.PortDefinition), *graph.subjects(RDF.type, DTC.RequirementUsage)}
        for subject in added:
            graph.remove((subject, None, None))
        graph.remove((None, DTC.hasPort, None))
        return graph


def build(model_adapter) -> GraphRepository:
    repository = GraphRepository()
    sources = [
        Source(RequirementsAdapter(GPCA_DATA / "requirements.schema.json"), GPCA_DATA / "requirements.yaml"),
        Source(model_adapter, GPCA_DATA / "model" / "gpca.sysml"),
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
def graphs() -> tuple[GraphRepository, GraphRepository]:
    return build(WithoutX16()), build(ModelAdapter())


def identifiers() -> list[str]:
    found = set()
    for question in QUESTIONS:
        found |= {*question["required"], *question["acceptable"], *IDENTIFIER.findall(question["text"])}
    return sorted(found)


def calls() -> list[tuple[str, dict]]:
    result = []
    for identifier in identifiers():
        result += [(name, {"id": identifier}) for name in ("trace", "impact", "test_results")]
        result += [("search", {"query": identifier, "kind": "any"}), ("coverage_gaps", {"satisfied_by": identifier})]
    for question in QUESTIONS:
        result += [("search", {"query": question["text"], "kind": kind}) for kind in ("requirement", "any")]
    requirements = [identifier for identifier in identifiers() if re.fullmatch(r"GPCA-R\d+", identifier)]
    result += [("coverage_gaps", {}), ("coverage_matrix", {}), ("coverage_matrix", {"ids": requirements})]
    result += [("traceability_report", {"requirements": requirements})]
    result += [("list_artifacts", {"kind": kind}) for kind in ("requirement", "model_element", "test_case")]
    result += [("query_graph", {"query": query}) for query in QUERIES]
    return result


def outcome(repository: GraphRepository, name: str, arguments: dict):
    try:
        return call(repository, name, arguments, ALL_TOOLS)
    except ToolError as error:
        return f"ToolError: {error}"


def test_the_questions_name_the_20_reference_questions():
    assert len(QUESTIONS) == 20
    assert len(identifiers()) >= 20


def test_the_graph_without_x16_is_the_graph_of_v1(graphs):
    before, after = graphs
    assert before.count(DTC.PortDefinition) == before.count(DTC.RequirementUsage) == 0
    assert before.count(DTC.PartDefinition) == after.count(DTC.PartDefinition) == 14
    assert after.count(DTC.PortDefinition) == 4
    assert after.count(DTC.RequirementUsage) == 12
    for relation, count in ((DTC.satisfies, 24), (DTC.dependsOn, 17)):
        sparql = "SELECT ?a ?b WHERE { ?a ?p ?b }"
        assert len(before.query(sparql, {"p": relation})) == len(after.query(sparql, {"p": relation})) == count


@pytest.mark.parametrize(("name", "arguments"), calls(), ids=lambda value: str(value)[:60])
def test_tool_outputs_are_unchanged(graphs, name, arguments):
    before, after = graphs
    assert outcome(after, name, arguments) == outcome(before, name, arguments)


def test_only_a_query_of_every_identifier_sees_the_port_definitions(graphs):
    before, after = (call(graph, "query_graph", {"query": EVERY_IDENTIFIER}, ALL_TOOLS) for graph in graphs)
    added = sorted({row["id"] for row in after["rows"]} - {row["id"] for row in before["rows"]})
    assert added == ["GPCA-ME15", "GPCA-ME16", "GPCA-ME17", "GPCA-ME18"]
    assert after["row_count"] == before["row_count"] + 4
