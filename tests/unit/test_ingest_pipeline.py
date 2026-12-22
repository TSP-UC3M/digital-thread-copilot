"""Unit tests of the graph repository and of the ingestion pipeline (plan step G1, ADR-0017)."""

from pathlib import Path

import pytest
import rdflib
from rdflib.namespace import DCTERMS

from digital_thread_copilot.core.graph import DTC, THREAD, GraphRepository
from digital_thread_copilot.ingest.pipeline import IngestError, Source, ingest

PREFIXES = """
@prefix dtc: <https://tsp-uc3m.github.io/digital-thread-copilot/ontology#> .
@prefix gpca: <https://tsp-uc3m.github.io/digital-thread-copilot/gpca/> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
"""

# Minimal shape for the tests: every requirement has exactly one identifier.
SHAPES = rdflib.Graph().parse(
    data=PREFIXES
    + """
gpca:RequirementShape a sh:NodeShape ;
    sh:targetClass dtc:Requirement ;
    sh:property [ sh:path dcterms:identifier ; sh:minCount 1 ; sh:maxCount 1 ] .
""",
    format="turtle",
)


class TurtleAdapter:
    """Test adapter: reads a Turtle file, malformed Turtle raises ValueError like a real adapter."""

    name = "turtle"

    def read(self, path: Path) -> rdflib.Graph:
        text = path.read_text(encoding="utf-8")
        try:
            return rdflib.Graph().parse(data=PREFIXES + text, format="turtle")
        except Exception as error:  # rdflib raises BadSyntax, a SyntaxError, on malformed Turtle
            raise ValueError(str(error)) from error


def write(tmp_path: Path, name: str, text: str) -> Source:
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return Source(TurtleAdapter(), path)


def requirement(number: int, identifier: bool = True) -> str:
    node = f"gpca:GPCA-R{number:02d} a dtc:Requirement"
    return node + (f' ; dcterms:identifier "GPCA-R{number:02d}" .\n' if identifier else " .\n")


def test_ingest_loads_every_source_into_the_repository(tmp_path):
    repository = GraphRepository()
    sources = [write(tmp_path, "a.ttl", requirement(1)), write(tmp_path, "b.ttl", requirement(2))]
    added = ingest(sources, repository, SHAPES)
    assert added == 4
    assert len(repository) == 4
    assert repository.count(DTC.Requirement) == 2


def test_ingest_of_the_same_source_twice_adds_nothing(tmp_path):
    repository = GraphRepository()
    source = write(tmp_path, "a.ttl", requirement(1))
    ingest([source], repository)
    assert ingest([source], repository) == 0
    assert repository.count(DTC.Requirement) == 1


def test_malformed_input_raises_and_loads_nothing(tmp_path):
    repository = GraphRepository()
    sources = [write(tmp_path, "a.ttl", requirement(1)), write(tmp_path, "bad.ttl", "gpca:GPCA-R02 a ")]
    with pytest.raises(IngestError, match="turtle: cannot read .*bad.ttl"):
        ingest(sources, repository)
    assert len(repository) == 0


def test_missing_file_raises(tmp_path):
    with pytest.raises(IngestError, match="cannot read"):
        ingest([Source(TurtleAdapter(), tmp_path / "missing.ttl")], GraphRepository())


def test_shape_violation_raises_and_loads_nothing(tmp_path):
    repository = GraphRepository()
    ingest([write(tmp_path, "a.ttl", requirement(1))], repository, SHAPES)
    with pytest.raises(IngestError, match="SHACL validation failed"):
        ingest([write(tmp_path, "b.ttl", requirement(2, identifier=False))], repository, SHAPES)
    assert repository.count(DTC.Requirement) == 1


def test_validation_covers_the_graph_already_loaded(tmp_path):
    # A second identifier for a requirement already in the repository breaks sh:maxCount 1.
    repository = GraphRepository()
    ingest([write(tmp_path, "a.ttl", requirement(1))], repository, SHAPES)
    duplicate = write(tmp_path, "b.ttl", 'gpca:GPCA-R01 dcterms:identifier "R01" .\n')
    with pytest.raises(IngestError, match="SHACL validation failed"):
        ingest([duplicate], repository, SHAPES)


def test_validation_runs_without_inference(tmp_path):
    # With RDFS inference, rdfs:domain would type GPCA-R03 as a requirement with no identifier.
    text = 'gpca:mentions rdfs:domain dtc:Requirement .\ngpca:GPCA-R03 gpca:mentions "pump" .\n'
    repository = GraphRepository()
    ingest([write(tmp_path, "a.ttl", text)], repository, SHAPES)
    assert repository.count(DTC.Requirement) == 0


def test_query_with_bindings_returns_rows(tmp_path):
    repository = GraphRepository()
    ingest([write(tmp_path, "a.ttl", requirement(1) + requirement(2))], repository)
    sparql = "SELECT ?id WHERE { ?r dcterms:identifier ?id }"
    rows = repository.query(sparql, {"r": THREAD["GPCA-R02"]})
    assert rows == [(rdflib.Literal("GPCA-R02"),)]
    assert len(repository.query("SELECT ?r WHERE { ?r a dtc:Requirement }")) == 2


def test_snapshot_is_a_copy(tmp_path):
    repository = GraphRepository()
    ingest([write(tmp_path, "a.ttl", requirement(1))], repository)
    copy = repository.snapshot()
    copy.add((THREAD["GPCA-R09"], DCTERMS.identifier, rdflib.Literal("GPCA-R09")))
    assert len(repository) == 2
