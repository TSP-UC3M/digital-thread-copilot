"""Unit tests of the SHACL shapes on the example graph and on broken fixtures (plan step E2)."""

import pathlib

import pyshacl
import pytest
import rdflib

ROOT = pathlib.Path(__file__).resolve().parents[2]
ONTOLOGY = ROOT / "ontology" / "digital-thread.ttl"
SHAPES = ROOT / "shapes" / "digital-thread-shapes.ttl"
FIXTURES = ROOT / "tests" / "fixtures" / "ontology"
SH = rdflib.Namespace("http://www.w3.org/ns/shacl#")
DTC = rdflib.Namespace("https://tsp-uc3m.github.io/digital-thread-copilot/ontology#")
DCTERMS = rdflib.Namespace("http://purl.org/dc/terms/")

# Each broken fixture is added to the example graph and gives exactly one violation of this kind.
BROKEN = {
    "broken-missing-identifier.ttl": (SH.MinCountConstraintComponent, DCTERMS.identifier),
    "broken-dangling-link.ttl": (SH.ClassConstraintComponent, DTC.verifies),
    "broken-wrong-type.ttl": (SH.ClassConstraintComponent, DTC.satisfies),
    "broken-wrong-method.ttl": (SH.InConstraintComponent, DTC.hasVerificationMethod),
    "broken-two-descriptions.ttl": (SH.MaxCountConstraintComponent, DCTERMS.description),
}


def violations(*extra: str, inference: str = "none") -> list[tuple[rdflib.URIRef, rdflib.URIRef]]:
    """Validate the example graph plus the given fixtures; return (constraint component, path) per violation."""
    data = rdflib.Graph().parse(FIXTURES / "example-graph.ttl", format="turtle")
    for name in extra:
        data.parse(FIXTURES / name, format="turtle")
    shapes = rdflib.Graph().parse(SHAPES, format="turtle")
    ontology = rdflib.Graph().parse(ONTOLOGY, format="turtle")
    _, report, _ = pyshacl.validate(data, shacl_graph=shapes, ont_graph=ontology, inference=inference)
    found = []
    for result in report.subjects(rdflib.RDF.type, SH.ValidationResult):
        found.append((report.value(result, SH.sourceConstraintComponent), report.value(result, SH.resultPath)))
    return found


@pytest.mark.req("FR-KG-02")
def test_example_graph_conforms_with_no_violation():
    assert violations() == []


@pytest.mark.req("FR-KG-02")
@pytest.mark.parametrize("name", sorted(BROKEN), ids=lambda name: name.removesuffix(".ttl"))
def test_broken_fixture_gives_exactly_the_expected_violation(name):
    assert violations(name) == [BROKEN[name]]


def test_rdfs_inference_would_hide_the_dangling_link():
    # Finding of 2026-11-17: with inference, the range of verifies types the missing target as a requirement,
    # so the class constraint passes. The shapes must be run without inference.
    found = violations("broken-dangling-link.ttl", inference="rdfs")
    assert (SH.ClassConstraintComponent, DTC.verifies) not in found


@pytest.mark.req("FR-KG-02")
def test_skipped_result_is_not_run_with_its_reason():
    # Decision G3-SKIP: a result skipped in JUnit XML has the status not-run and its reason as description.
    data = rdflib.Graph().parse(FIXTURES / "example-graph.ttl", format="turtle")
    result = rdflib.URIRef("https://tsp-uc3m.github.io/digital-thread-copilot/gpca/GPCA-T01-RES")
    assert str(data.value(result, rdflib.URIRef("http://open-services.net/ns/qm#status"))) == "not-run"
    assert str(data.value(result, DCTERMS.description)).startswith("Skipped in JUnit XML: ")
