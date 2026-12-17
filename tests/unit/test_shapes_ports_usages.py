"""Unit tests of the shapes of the ports and requirement usages of the model (version 2, plan step X16).

Each case adds a few triples to the example graph of `tests/fixtures/ontology/` and validates it as
`test_shapes_validate.py` does: ontology as ontology graph, no inference.
"""

import pathlib

import pyshacl
import pytest
import rdflib
from rdflib.namespace import DCTERMS, RDF

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / "tests" / "fixtures" / "ontology" / "example-graph.ttl"
SH = rdflib.Namespace("http://www.w3.org/ns/shacl#")
DTC = rdflib.Namespace("https://tsp-uc3m.github.io/digital-thread-copilot/ontology#")
GPCA = rdflib.Namespace("https://tsp-uc3m.github.io/digital-thread-copilot/gpca/")
USAGE = GPCA["GPCA-R01/r01"]


def violations(triples) -> list[tuple[rdflib.URIRef, rdflib.URIRef | None]]:
    data = rdflib.Graph().parse(EXAMPLE, format="turtle")
    for triple in triples:
        data.add(triple)
    shapes = rdflib.Graph().parse(ROOT / "shapes" / "digital-thread-shapes.ttl", format="turtle")
    ontology = rdflib.Graph().parse(ROOT / "ontology" / "digital-thread.ttl", format="turtle")
    _, report, _ = pyshacl.validate(data, shacl_graph=shapes, ont_graph=ontology, inference="none")
    return [
        (report.value(result, SH.sourceConstraintComponent), report.value(result, SH.resultPath))
        for result in report.subjects(RDF.type, SH.ValidationResult)
    ]


def usage(*extra) -> list[tuple]:
    return [(USAGE, RDF.type, DTC.RequirementUsage), (USAGE, DCTERMS.title, rdflib.Literal("r01")), *extra]


def test_ports_and_a_usage_conform():
    triples = [(GPCA["GPCA-ME03"], DTC.hasPort, GPCA["GPCA-ME15"]), *usage((USAGE, DTC.usageOf, GPCA["GPCA-R01"]))]
    assert violations(triples) == []


@pytest.mark.parametrize(
    ("triples", "expected"),
    [
        ([(GPCA["GPCA-ME03"], DTC.hasPort, GPCA["GPCA-ME02"])], (SH.ClassConstraintComponent, DTC.hasPort)),
        ([(GPCA["GPCA-ME03"], DTC.hasPort, GPCA["GPCA-ME99"])], (SH.ClassConstraintComponent, DTC.hasPort)),
        ([(GPCA["GPCA-T01"], DTC.hasPort, GPCA["GPCA-ME15"])], (SH.ClassConstraintComponent, None)),
        (usage(), (SH.MinCountConstraintComponent, DTC.usageOf)),
        (usage((USAGE, DTC.usageOf, GPCA["GPCA-ME02"])), (SH.ClassConstraintComponent, DTC.usageOf)),
        (
            usage((USAGE, DTC.usageOf, GPCA["GPCA-R01"]), (USAGE, DTC.usageOf, GPCA["GPCA-R02"])),
            (SH.MaxCountConstraintComponent, DTC.usageOf),
        ),
        (
            usage((USAGE, DTC.usageOf, GPCA["GPCA-R01"]), (USAGE, DCTERMS.identifier, rdflib.Literal("GPCA-R01-U"))),
            (SH.MaxCountConstraintComponent, DCTERMS.identifier),
        ),
        (
            [(USAGE, RDF.type, DTC.RequirementUsage), (USAGE, DTC.usageOf, GPCA["GPCA-R01"])],
            (SH.MinCountConstraintComponent, DCTERMS.title),
        ),
    ],
    ids=[
        "port-is-a-part",
        "dangling-port",
        "test-case-with-port",
        "usage-of-nothing",
        "usage-of-a-part",
        "usage-of-two",
        "usage-with-identifier",
        "usage-without-name",
    ],
)
def test_each_broken_case_gives_exactly_one_violation(triples, expected):
    assert violations(triples) == [expected]
