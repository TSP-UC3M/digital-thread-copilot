"""Unit tests of the competency questions on the graph of the case study (version 2, plan step X9).

The graph is built by the ingestion pipeline from the four artifact files of `data/gpca`, with the results computed
on the reference model (`results-computed.xml`, decision T7-A). Each of the ten questions of
`ontology/competency-questions/` is run on it and must return exactly the rows below, so that a change of the
ontology, of the ingestion or of the case study that changes an answer is seen.
"""

from pathlib import Path

import pytest
import rdflib

from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.ingest.model import ModelAdapter
from digital_thread_copilot.ingest.pipeline import Source, ingest
from digital_thread_copilot.ingest.requirements import RequirementsAdapter
from digital_thread_copilot.ingest.test_cases import JUnitResultsAdapter, TestCasesAdapter

ROOT = Path(__file__).resolve().parents[2]
GPCA = ROOT / "data" / "gpca"
QUESTIONS = ROOT / "ontology" / "competency-questions"
# CQ10: (model elements, test cases) of each requirement.
COUNTS = {1: (2, 1), 2: (2, 1), 3: (2, 1), 4: (2, 2), 5: (1, 1), 6: (3, 2)}
COUNTS |= {7: (2, 1), 8: (2, 1), 9: (2, 1), 10: (2, 0), 11: (2, 1), 12: (2, 0)}

EXPECTED = {
    "cq01": [("GPCA-T04",), ("GPCA-T08",)],
    "cq02": [("GPCA-R10",), ("GPCA-R12",)],
    "cq03": [("GPCA-T03",), ("GPCA-T04",), ("GPCA-T08",), ("GPCA-T09",)],
    "cq04": [("GPCA-ME03",), ("GPCA-ME05",), ("GPCA-ME14",)],
    "cq05": [("GPCA-ME03", "GPCA-T03", "GPCA-T03-RES", "passed"), ("GPCA-ME09", "GPCA-T03", "GPCA-T03-RES", "passed")],
    "cq06": [("GPCA-R10",), ("GPCA-R12",)],
    "cq07": [(f"GPCA-R{number:02d}",) for number in (1, 2, 3, 4, 6, 7, 8, 9, 10, 12)],
    "cq08": [("GPCA-ME03", "6"), ("GPCA-ME05", "5"), ("GPCA-ME02", "3"), ("GPCA-ME09", "3"), ("GPCA-ME04", "2")],
    "cq09": [
        ("GPCA-ME03", "GPCA-ME05"),
        ("GPCA-ME14", "GPCA-ME05"),
        ("GPCA-ME03", "GPCA-ME09"),
        ("GPCA-ME05", "GPCA-ME09"),
    ],
    "cq10": [(f"GPCA-R{number:02d}", str(elements), str(tests)) for number, (elements, tests) in COUNTS.items()],
}


@pytest.fixture(scope="module")
def graph() -> rdflib.Graph:
    repository = GraphRepository()
    sources = [
        Source(RequirementsAdapter(GPCA / "requirements.schema.json"), GPCA / "requirements.yaml"),
        Source(ModelAdapter(), GPCA / "model" / "gpca.sysml"),
        Source(TestCasesAdapter(GPCA / "tests" / "test-cases.schema.json"), GPCA / "tests" / "test-cases.yaml"),
        Source(JUnitResultsAdapter(), GPCA / "tests" / "results" / "results-computed.xml"),
    ]
    shapes = rdflib.Graph().parse(ROOT / "shapes" / "digital-thread-shapes.ttl", format="turtle")
    ontology = rdflib.Graph().parse(ROOT / "ontology" / "digital-thread.ttl", format="turtle")
    ingest(sources, repository, shapes, ontology)
    return repository.snapshot()


def test_every_question_has_its_expected_rows():
    assert sorted(EXPECTED) == sorted(path.stem for path in QUESTIONS.glob("*.rq"))


@pytest.mark.parametrize("stem", sorted(EXPECTED))
def test_competency_question_answers_on_the_case_study_graph(graph, stem):
    rows = graph.query((QUESTIONS / f"{stem}.rq").read_text(encoding="utf-8"))
    assert [tuple(str(value) for value in row) for row in rows] == EXPECTED[stem]


def test_a_requirement_whose_only_test_fails_has_no_passed_result(graph):
    changed = rdflib.Graph()
    for triple in graph:
        changed.add(triple)
    status = rdflib.URIRef("http://open-services.net/ns/qm#status")
    result = rdflib.URIRef("https://tsp-uc3m.github.io/digital-thread-copilot/gpca/GPCA-T03-RES")
    changed.set((result, status, rdflib.Literal("failed")))
    rows = changed.query((QUESTIONS / "cq06.rq").read_text(encoding="utf-8"))
    assert [str(row[0]) for row in rows] == ["GPCA-R03", "GPCA-R10", "GPCA-R12"]
