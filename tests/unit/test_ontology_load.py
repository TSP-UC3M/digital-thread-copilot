"""Unit tests of the ontology and its competency questions on the example graph (plan step E1)."""

import pathlib

import pytest
import rdflib
from rdflib.namespace import OWL, RDF, RDFS

ROOT = pathlib.Path(__file__).resolve().parents[2]
ONTOLOGY = ROOT / "ontology" / "digital-thread.ttl"
QUESTIONS = sorted((ROOT / "ontology" / "competency-questions").glob("*.rq"))
EXAMPLE = ROOT / "tests" / "fixtures" / "ontology" / "example-graph.ttl"
DTC = rdflib.Namespace("https://tsp-uc3m.github.io/digital-thread-copilot/ontology#")


def parse(*paths: pathlib.Path) -> rdflib.Graph:
    graph = rdflib.Graph()
    for path in paths:
        graph.parse(path, format="turtle")
    return graph


def local_terms(graph: rdflib.Graph) -> set[rdflib.URIRef]:
    return {term for term in graph.subjects(RDF.type, None) if str(term).startswith(str(DTC))}


def test_ontology_loads_with_a_version():
    graph = parse(ONTOLOGY)
    ontology = next(graph.subjects(RDF.type, OWL.Ontology))
    assert graph.value(ontology, OWL.versionInfo) is not None


def test_every_term_has_an_english_label_and_comment():
    graph = parse(ONTOLOGY)
    terms = local_terms(graph)
    assert len(terms) >= 10
    for term in terms:
        for predicate in (RDFS.label, RDFS.comment):
            values = [value for value in graph.objects(term, predicate) if getattr(value, "language", None) == "en"]
            assert values, f"{term} has no English {predicate}"


def test_ten_competency_questions_cover_traceability_impact_and_coverage():
    kinds = {path.read_text(encoding="utf-8").split("(", 1)[1].split(")", 1)[0] for path in QUESTIONS}
    assert [path.stem for path in QUESTIONS] == [f"cq{number:02d}" for number in range(1, 11)]
    assert kinds == {"traceability", "impact", "coverage"}


@pytest.mark.req("FR-KG-01")
def test_each_relationship_type_is_in_the_example_graph():
    graph = parse(ONTOLOGY, EXAMPLE)
    for prop in (DTC.satisfies, DTC.verifies, DTC.dependsOn, DTC.reportsOn):
        assert graph.query(f"ASK {{ ?s <{prop}> ?o }}").askAnswer, prop


@pytest.mark.req("FR-KG-01")
@pytest.mark.parametrize("path", QUESTIONS, ids=lambda path: path.stem)
def test_competency_question_returns_at_least_one_row(path):
    graph = parse(ONTOLOGY, EXAMPLE)
    assert len(graph.query(path.read_text(encoding="utf-8"))) >= 1


def test_example_graph_has_the_counts_of_the_case_study():
    graph = parse(EXAMPLE)

    def count(kind: rdflib.URIRef) -> int:
        return len(set(graph.subjects(RDF.type, kind)))

    assert (count(DTC.Requirement), count(DTC.TestCase), count(DTC.TestResult)) == (12, 12, 12)
    assert count(DTC.PartDefinition) + count(DTC.PortDefinition) == 18
    assert len(list(graph.triples((None, DTC.satisfies, None)))) == 24
    assert len(list(graph.triples((None, DTC.dependsOn, None)))) == 17
    assert len(list(graph.triples((None, DTC.verifies, None)))) == 12
