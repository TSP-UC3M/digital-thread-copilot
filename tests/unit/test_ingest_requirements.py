"""Unit tests of the ingestion of the case study requirements (plan step G1, FR-ING-01)."""

from pathlib import Path

import pytest
import rdflib
import yaml
from rdflib.namespace import DCTERMS

from digital_thread_copilot.core.graph import DTC, THREAD, GraphRepository
from digital_thread_copilot.ingest.pipeline import IngestError, Source, ingest
from digital_thread_copilot.ingest.requirements import RequirementsAdapter

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "gpca" / "requirements.yaml"
SCHEMA = ROOT / "data" / "gpca" / "requirements.schema.json"
SHAPES = rdflib.Graph().parse(ROOT / "shapes" / "digital-thread-shapes.ttl", format="turtle")
FIXTURES = ROOT / "tests" / "fixtures" / "ingest"


def load(path: Path, shapes: rdflib.Graph | None = SHAPES) -> GraphRepository:
    repository = GraphRepository()
    ingest([Source(RequirementsAdapter(SCHEMA), path)], repository, shapes)
    return repository


@pytest.mark.req("FR-ING-01")
def test_one_node_per_requirement_of_the_case_study():
    expected = len(yaml.safe_load(DATA.read_text(encoding="utf-8"))["requirements"])
    repository = load(DATA)
    assert expected == 12  # D2-SIZE
    assert repository.count(DTC.Requirement) == expected


@pytest.mark.req("FR-ING-01")
def test_each_node_has_the_identifier_and_text_of_the_file():
    items = yaml.safe_load(DATA.read_text(encoding="utf-8"))["requirements"]
    repository = load(DATA)
    sparql = "SELECT ?text WHERE { ?r dcterms:identifier ?id ; dcterms:description ?text }"
    for item in items:
        rows = repository.query(sparql, {"id": rdflib.Literal(item["id"])})
        assert rows == [(rdflib.Literal(item["text"]),)], item["id"]


@pytest.mark.req("FR-ING-01")
def test_source_is_written_as_in_the_example_graph():
    repository = load(DATA)
    rows = repository.query("SELECT ?s WHERE { ?r dcterms:source ?s }", {"r": THREAD["GPCA-R01"]})
    assert rows == [(rdflib.Literal("S1, section 4.1.2.1, REQ 6"),)]


@pytest.mark.req("FR-ING-01")
def test_malformed_yaml_is_rejected_and_nothing_is_loaded():
    repository = GraphRepository()
    with pytest.raises(IngestError, match="requirements: cannot read .*malformed YAML"):
        ingest([Source(RequirementsAdapter(SCHEMA), FIXTURES / "requirements-malformed.yaml")], repository)
    assert len(repository) == 0


@pytest.mark.req("FR-ING-01")
def test_schema_violation_is_rejected(tmp_path):
    document = yaml.safe_load(DATA.read_text(encoding="utf-8"))
    del document["requirements"][0]["text"]
    path = tmp_path / "requirements.yaml"
    path.write_text(yaml.safe_dump(document), encoding="utf-8")
    with pytest.raises(IngestError, match="schema violation"):
        load(path)


def test_requirement_without_text_breaks_the_shapes():
    # The shapes of E2 are the second line of defence when an adapter maps a requirement badly.
    graph = load(DATA, shapes=None).snapshot()
    graph.remove((THREAD["GPCA-R01"], DCTERMS.description, None))
    repository = GraphRepository()
    with pytest.raises(IngestError, match="exactly one text"):
        ingest([Source(_Fixed(graph), DATA)], repository, SHAPES)


class _Fixed:
    name = "fixed"

    def __init__(self, graph: rdflib.Graph) -> None:
        self._graph = graph

    def read(self, path: Path) -> rdflib.Graph:
        return self._graph
