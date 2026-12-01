"""Unit tests of the ingestion of the SysML v2 model of the case study (plan step G2, FR-ING-02)."""

import csv
import re
from pathlib import Path

import pytest
import rdflib
from rdflib.namespace import DCTERMS

from digital_thread_copilot.core.graph import DTC, GPCA, GraphRepository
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
        "SELECT ?t ?d WHERE { ?p dcterms:title ?t ; dcterms:description ?d }", {"p": GPCA["GPCA-ME09"]}
    )
    assert [(str(t), str(d).split(".")[0]) for t, d in rows] == [("FlowSensor", "Measures the output flow rate")]


def test_ports_and_requirement_usages_are_not_ingested(repository):
    # Fallback G (T1-FG): parts and satisfy relationships only; the requirement nodes come from G1.
    assert repository.count(DTC.PortDefinition) == 0
    assert repository.count(DTC.Requirement) == 12
    assert not repository.query("SELECT ?r WHERE { ?r a dtc:Requirement . FILTER NOT EXISTS { ?r dcterms:source ?s } }")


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
    graph.add((GPCA["GPCA-ME99"], rdflib.RDF.type, DTC.PartDefinition))
    graph.add((GPCA["GPCA-ME99"], DCTERMS.identifier, rdflib.Literal("GPCA-ME99")))

    class Fixed:
        name = "fixed"

        def read(self, path: Path) -> rdflib.Graph:
            return graph

    ingest([Source(Fixed(), part)], GraphRepository(), SHAPES)
    with pytest.raises(IngestError, match="exactly one name"):
        ingest([Source(Fixed(), part)], GraphRepository(), SHAPES, ONTOLOGY)
