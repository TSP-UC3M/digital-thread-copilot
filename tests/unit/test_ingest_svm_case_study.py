"""Ingestion of the second case study, the SysML v2 Simple Vehicle Model (plan step X17).

The four artifact files of `data/svm` go through the same adapters, shapes and ontology as those of
`data/gpca`, with their own JSON Schemas; the graph matches the reference links of `data/svm/gold-links.csv`.
"""

import csv
import json
import re
from pathlib import Path

import jsonschema
import pytest
import rdflib
import yaml
from rdflib.namespace import DCTERMS, RDF

from digital_thread_copilot.core.graph import DTC, OSLC_QM, GraphRepository
from digital_thread_copilot.core.tools.artifacts import IDENTIFIER
from digital_thread_copilot.ingest.model import ModelAdapter
from digital_thread_copilot.ingest.pipeline import IngestError, Source, ingest
from digital_thread_copilot.ingest.requirements import RequirementsAdapter
from digital_thread_copilot.ingest.test_cases import JUnitResultsAdapter, TestCasesAdapter

ROOT = Path(__file__).resolve().parents[2]
SVM = ROOT / "data" / "svm"
REQUIREMENTS = yaml.safe_load((SVM / "requirements.yaml").read_text(encoding="utf-8"))
TEST_CASES = yaml.safe_load((SVM / "tests" / "test-cases.yaml").read_text(encoding="utf-8"))
RELATIONS = {"satisfies": DTC.satisfies, "verifies": DTC.verifies, "depends-on": DTC.dependsOn}


def sources() -> list[Source]:
    return [
        Source(RequirementsAdapter(SVM / "requirements.schema.json"), SVM / "requirements.yaml"),
        Source(ModelAdapter(), SVM / "model" / "svm.sysml"),
        Source(TestCasesAdapter(SVM / "tests" / "test-cases.schema.json"), SVM / "tests" / "test-cases.yaml"),
        Source(JUnitResultsAdapter(), SVM / "tests" / "results" / "results-not-run.xml"),
    ]


def shapes_and_ontology() -> tuple[rdflib.Graph, rdflib.Graph]:
    shapes = rdflib.Graph().parse(ROOT / "shapes" / "digital-thread-shapes.ttl", format="turtle")
    ontology = rdflib.Graph().parse(ROOT / "ontology" / "digital-thread.ttl", format="turtle")
    return shapes, ontology


@pytest.fixture(scope="module")
def repository() -> GraphRepository:
    repository = GraphRepository()
    ingest(sources(), repository, *shapes_and_ontology())
    return repository


def identifier_of(repository: GraphRepository) -> dict:
    return {node: str(value) for node, value in repository.snapshot().subject_objects(DCTERMS.identifier)}


def gold() -> set[tuple[str, str, str]]:
    with (SVM / "gold-links.csv").open(encoding="utf-8", newline="") as file:
        return {(row["source_id"], row["relation"], row["target_id"]) for row in csv.DictReader(file)}


@pytest.mark.req("FR-ING-01", "FR-ING-03")
def test_the_files_follow_their_schemas():
    for document, schema in (
        (REQUIREMENTS, SVM / "requirements.schema.json"),
        (TEST_CASES, SVM / "tests" / "test-cases.schema.json"),
    ):
        jsonschema.validate(document, json.loads(schema.read_text(encoding="utf-8")))
    assert [item["id"] for item in REQUIREMENTS["requirements"]] == [f"SVM-R{n:02d}" for n in range(1, 8)]


@pytest.mark.req("FR-ING-01")
def test_the_schema_refuses_an_identifier_of_the_other_case_study():
    document = yaml.safe_load((SVM / "requirements.yaml").read_text(encoding="utf-8"))
    document["requirements"][0]["id"] = "GPCA-R01"
    schema = json.loads((SVM / "requirements.schema.json").read_text(encoding="utf-8"))
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(document, schema)


@pytest.mark.req("FR-ING-01", "FR-ING-02", "FR-ING-03", "FR-KG-01")
def test_the_case_study_is_ingested_and_conforms_to_the_shapes(repository):
    graph = repository.snapshot()
    counts = {kind: len(set(graph.subjects(RDF.type, kind))) for kind in (DTC.Requirement, DTC.PartDefinition)}
    assert counts == {DTC.Requirement: 7, DTC.PartDefinition: 11}
    assert len(set(graph.subjects(RDF.type, DTC.PortDefinition))) == 5
    assert len(set(graph.subjects(RDF.type, DTC.TestCase))) == len(TEST_CASES["test_cases"]) == 5


@pytest.mark.req("FR-KG-01")
def test_every_identifier_is_one_of_the_tools(repository):
    pattern = re.compile(IDENTIFIER["pattern"])
    identifiers = set(identifier_of(repository).values())
    assert identifiers and all(pattern.fullmatch(value) and value.startswith("SVM-") for value in identifiers)


@pytest.mark.req("FR-KG-01")
def test_the_links_of_the_graph_equal_the_reference_links(repository):
    graph, names = repository.snapshot(), identifier_of(repository)
    found = {
        (names[source], relation, names[target])
        for relation, predicate in RELATIONS.items()
        for source, target in graph.subject_objects(predicate)
        if source in names and target in names
    }
    assert found == gold()


@pytest.mark.req("FR-ING-02")
def test_the_model_repeats_the_texts_of_the_requirements():
    model = (SVM / "model" / "svm.sysml").read_text(encoding="utf-8")
    docs = dict(re.findall(r"requirement def <'(SVM-R\d+)'> \w+ \{\s*doc /\* (.*?) \*/", model))
    assert docs == {item["id"]: item["text"] for item in REQUIREMENTS["requirements"]}


@pytest.mark.req("FR-ING-03")
def test_every_result_is_recorded_as_not_run(repository):
    graph = repository.snapshot()
    statuses = [str(status) for status in graph.objects(None, OSLC_QM.status)]
    assert statuses == ["not-run"] * len(TEST_CASES["test_cases"])


@pytest.mark.req("FR-ING-01")
def test_the_case_studies_cannot_be_loaded_with_the_schema_of_the_other():
    gpca_schema = ROOT / "data" / "gpca" / "requirements.schema.json"
    with pytest.raises(IngestError):
        ingest([Source(RequirementsAdapter(gpca_schema), SVM / "requirements.yaml")], GraphRepository())


def test_the_licence_of_the_source_is_kept_next_to_the_model():
    header = (SVM / "model" / "svm.sysml").read_text(encoding="utf-8").split("package SVM")[0]
    assert "Eclipse Public License 2.0" in header and "LICENSE-EPL-2.0" in header
    assert (SVM / "LICENSE-EPL-2.0").read_text(encoding="utf-8").startswith("Eclipse Public License - v 2.0")
    assert "Systems-Modeling/SysML-v2-Release" in (SVM / "PROVENANCE.md").read_text(encoding="utf-8")
