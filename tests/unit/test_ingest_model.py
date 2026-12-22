"""Unit tests of the ingestion of the SysML v2 model of the case study (plan step G2, FR-ING-02)."""

import csv
import re
from pathlib import Path

import pytest
import rdflib
from rdflib.namespace import DCTERMS

from digital_thread_copilot.core.graph import DTC, THREAD, GraphRepository
from digital_thread_copilot.ingest.model import ModelAdapter
from digital_thread_copilot.ingest.pipeline import IngestError, Source, ingest
from digital_thread_copilot.ingest.requirements import RequirementsAdapter

ROOT = Path(__file__).resolve().parents[2]
GPCA_DATA = ROOT / "data" / "gpca"
MODEL = GPCA_DATA / "model" / "gpca.sysml"
SHAPES = rdflib.Graph().parse(ROOT / "shapes" / "digital-thread-shapes.ttl", format="turtle")
ONTOLOGY = rdflib.Graph().parse(ROOT / "ontology" / "digital-thread.ttl", format="turtle")
FIXTURES = ROOT / "tests" / "fixtures" / "ingest"
RELATIONS = {"satisfies": DTC.satisfies, "depends-on": DTC.dependsOn}


def requirements_source() -> Source:
    return Source(RequirementsAdapter(GPCA_DATA / "requirements.schema.json"), GPCA_DATA / "requirements.yaml")


@pytest.fixture(scope="module")
def repository() -> GraphRepository:
    """Requirements (G1) then model (G2), checked against the shapes of E2 with the ontology of E1."""
    repository = GraphRepository()
    ingest([requirements_source(), Source(ModelAdapter(), MODEL)], repository, SHAPES, ONTOLOGY)
    return repository


def links(repository: GraphRepository, relation: str) -> set[tuple[str, str]]:
    sparql = "SELECT ?s ?o WHERE { ?a ?p ?b . ?a dcterms:identifier ?s . ?b dcterms:identifier ?o }"
    return {(str(s), str(o)) for s, o in repository.query(sparql, {"p": RELATIONS[relation]})}


def gold(relation: str) -> set[tuple[str, str]]:
    with (GPCA_DATA / "gold-links.csv").open(encoding="utf-8", newline="") as file:
        return {(row["source_id"], row["target_id"]) for row in csv.DictReader(file) if row["relation"] == relation}


@pytest.mark.req("FR-ING-02")
def test_each_part_definition_is_a_node(repository):
    expected = re.findall(r"^\s*part def <'([^']+)'>", MODEL.read_text(encoding="utf-8"), re.M)
    assert len(expected) == 14
    rows = repository.query("SELECT ?id WHERE { ?p a dtc:PartDefinition ; dcterms:identifier ?id }")
    assert sorted(str(row[0]) for row in rows) == sorted(expected)


@pytest.mark.req("FR-ING-02")
def test_each_satisfy_relationship_is_an_edge(repository):
    count = len(re.findall(r"^\s*satisfy ", MODEL.read_text(encoding="utf-8"), re.M))
    assert count == len(links(repository, "satisfies")) == 24
    assert links(repository, "satisfies") == gold("satisfies")


@pytest.mark.req("FR-ING-02")
def test_dependencies_equal_the_reference_links(repository):
    assert links(repository, "depends-on") == gold("depends-on")
    assert len(gold("depends-on")) == 17


@pytest.mark.req("FR-ING-02")
def test_part_keeps_its_name_and_doc(repository):
    rows = repository.query(
        "SELECT ?t ?d WHERE { ?p dcterms:title ?t ; dcterms:description ?d }", {"p": THREAD["GPCA-ME09"]}
    )
    assert [(str(t), str(d).split(".")[0]) for t, d in rows] == [("FlowSensor", "Measures the output flow rate")]


@pytest.mark.req("FR-ING-02")
def test_each_port_definition_is_a_model_element_node(repository):
    # Version 2 (plan step X16): the port definitions are no longer left out (old fallback G, T1-FG).
    expected = re.findall(r"^\s*port def <'([^']+)'> (\w+)", MODEL.read_text(encoding="utf-8"), re.M)
    assert len(expected) == 4
    rows = repository.query(
        "SELECT ?id ?t WHERE { ?p a dtc:PortDefinition ; dcterms:identifier ?id ; dcterms:title ?t }"
    )
    assert sorted((str(i), str(t)) for i, t in rows) == sorted(expected)
    assert repository.count(DTC.PartDefinition) == 14


@pytest.mark.req("FR-ING-02")
def test_each_port_of_a_part_definition_is_an_edge(repository):
    text = MODEL.read_text(encoding="utf-8")
    expected = set()
    for part, body in re.findall(r"^\s*part def <'([^']+)'> \w+ \{(.*?)^\s*\}", text, re.M | re.S):
        for port_type in re.findall(r"^\s*port \w+ : (\w+);", body, re.M):
            port_id = re.search(rf"port def <'([^']+)'> {port_type}\b", text).group(1)
            expected.add((part, port_id))
    assert len(expected) == 10
    rows = repository.query(
        "SELECT ?a ?b WHERE { ?p dtc:hasPort ?q . ?p dcterms:identifier ?a . ?q dcterms:identifier ?b }"
    )
    assert {(str(a), str(b)) for a, b in rows} == expected


@pytest.mark.req("FR-ING-02")
def test_each_requirement_usage_points_to_its_requirement(repository):
    text = MODEL.read_text(encoding="utf-8")
    definitions = dict((name, rid) for rid, name in re.findall(r"^\s*requirement def <'([^']+)'> (\w+)", text, re.M))
    expected = {
        (usage, definitions[typed]) for usage, typed in re.findall(r"^\s*requirement (\w+) : (\w+);", text, re.M)
    }
    assert len(expected) == 12
    rows = repository.query(
        "SELECT ?n ?id WHERE { ?u a dtc:RequirementUsage ; dcterms:title ?n ; dtc:usageOf ?r . "
        "?r dcterms:identifier ?id }"
    )
    assert {(str(n), str(i)) for n, i in rows} == expected
    assert not repository.query("SELECT ?u WHERE { ?u a dtc:RequirementUsage ; dcterms:identifier ?id }")


def test_requirement_nodes_still_come_from_the_requirements_file(repository):
    # The model adds no requirement node: the 12 requirements of G1, each with its source.
    assert repository.count(DTC.Requirement) == 12
    assert not repository.query("SELECT ?r WHERE { ?r a dtc:Requirement . FILTER NOT EXISTS { ?r dcterms:source ?s } }")


def test_a_port_of_an_unknown_port_definition_is_rejected(tmp_path):
    model = tmp_path / "model.sysml"
    model.write_text("package P {\n    part def <'P-ME01'> A {\n        port p : Ghost;\n    }\n}\n", encoding="utf-8")
    with pytest.raises(IngestError, match="unresolved port definition: Ghost"):
        ingest([Source(ModelAdapter(), model)], GraphRepository())


def test_a_port_definition_without_short_name_is_rejected(tmp_path):
    model = tmp_path / "model.sysml"
    model.write_text("package P {\n    port def Plain;\n}\n", encoding="utf-8")
    with pytest.raises(IngestError, match="port definition Plain has no short name"):
        ingest([Source(ModelAdapter(), model)], GraphRepository())


@pytest.mark.req("FR-ING-02")
def test_syntax_error_is_rejected_and_nothing_is_loaded():
    repository = GraphRepository()
    with pytest.raises(IngestError, match="sysml-model: cannot read .*syntax error"):
        ingest([Source(ModelAdapter(), FIXTURES / "model-syntax-error.sysml")], repository)
    assert len(repository) == 0


@pytest.mark.req("FR-ING-02")
def test_satisfy_by_an_unknown_part_is_rejected():
    with pytest.raises(IngestError, match="unresolved part usage: pump.ghost|unresolved part usage: ghost"):
        ingest([Source(ModelAdapter(), FIXTURES / "model-unknown-part.sysml")], GraphRepository())


def test_model_alone_breaks_the_shapes():
    # The satisfied requirements must exist in the graph: the model is ingested after the requirements.
    with pytest.raises(IngestError, match="satisfies points to a requirement"):
        ingest([Source(ModelAdapter(), MODEL)], GraphRepository(), SHAPES, ONTOLOGY)


def test_part_definitions_are_checked_through_the_ontology(tmp_path):
    # Without the ontology, the shape of dtc:ModelElement does not reach a dtc:PartDefinition.
    part = tmp_path / "part.ttl"
    part.write_text("", encoding="utf-8")
    graph = rdflib.Graph()
    graph.add((THREAD["GPCA-ME99"], rdflib.RDF.type, DTC.PartDefinition))
    graph.add((THREAD["GPCA-ME99"], DCTERMS.identifier, rdflib.Literal("GPCA-ME99")))

    class Fixed:
        name = "fixed"

        def read(self, path: Path) -> rdflib.Graph:
            return graph

    ingest([Source(Fixed(), part)], GraphRepository(), SHAPES)
    with pytest.raises(IngestError, match="exactly one name"):
        ingest([Source(Fixed(), part)], GraphRepository(), SHAPES, ONTOLOGY)
