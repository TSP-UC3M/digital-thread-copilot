"""Checks of the third case study, the car lights of the ABZ 2020 case study (version 3, step V3-3).

The files of `data/car` validate against the schemas of the folder, the graph they give matches the reference
links, and the results are those of a new run on the reference model. The agent is not needed here.
"""

import csv
import importlib.util
import json
import re
from collections import Counter
from pathlib import Path

import pytest
import rdflib
import yaml
from jsonschema import Draft7Validator
from rdflib.namespace import DCTERMS, RDF

from digital_thread_copilot.core.graph import DTC, OSLC_QM, GraphRepository
from digital_thread_copilot.core.tools import impact
from digital_thread_copilot.ingest.model import ModelAdapter
from digital_thread_copilot.ingest.pipeline import Source, ingest
from digital_thread_copilot.ingest.requirements import RequirementsAdapter
from digital_thread_copilot.ingest.test_cases import JUnitResultsAdapter, TestCasesAdapter

ROOT = Path(__file__).resolve().parents[2]
CAR = ROOT / "data" / "car"
MODEL = (CAR / "model" / "car.sysml").read_text(encoding="utf-8")
REQUIREMENTS = yaml.safe_load((CAR / "requirements.yaml").read_text(encoding="utf-8"))["requirements"]
SUITE = yaml.safe_load((CAR / "tests" / "test-cases.yaml").read_text(encoding="utf-8"))
RELATIONS = {"satisfies": DTC.satisfies, "verifies": DTC.verifies, "depends-on": DTC.dependsOn}


def gold() -> list[dict[str, str]]:
    with (CAR / "gold-links.csv").open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


@pytest.fixture(scope="module")
def repository() -> GraphRepository:
    repository = GraphRepository()
    sources = [
        Source(RequirementsAdapter(CAR / "requirements.schema.json"), CAR / "requirements.yaml"),
        Source(ModelAdapter(), CAR / "model" / "car.sysml"),
        Source(TestCasesAdapter(CAR / "tests" / "test-cases.schema.json"), CAR / "tests" / "test-cases.yaml"),
        Source(JUnitResultsAdapter(), CAR / "tests" / "results" / "results-computed.xml"),
    ]
    shapes = rdflib.Graph().parse(ROOT / "shapes" / "digital-thread-shapes.ttl", format="turtle")
    ontology = rdflib.Graph().parse(ROOT / "ontology" / "digital-thread.ttl", format="turtle")
    ingest(sources, repository, shapes, ontology)
    return repository


@pytest.mark.parametrize(
    ("document", "schema"),
    [
        ("requirements.yaml", "requirements.schema.json"),
        ("tests/test-cases.yaml", "tests/test-cases.schema.json"),
    ],
)
def test_the_files_follow_the_schemas_of_the_folder(document, schema):
    validator = Draft7Validator(json.loads((CAR / schema).read_text(encoding="utf-8")))
    errors = validator.iter_errors(yaml.safe_load((CAR / document).read_text(encoding="utf-8")))
    assert [f"{list(error.path)}: {error.message}" for error in errors] == []


def test_identifiers_have_no_gap():
    assert [r["id"] for r in REQUIREMENTS] == [f"CAR-R{n:02d}" for n in range(1, 53)]
    cases = [t["id"] for t in SUITE["test_cases"]]
    assert cases == [f"CAR-T{n:02d}" for n in range(1, len(cases) + 1)]
    elements = sorted(re.findall(r"def <'(CAR-ME\d+)'>", MODEL))
    assert elements == [f"CAR-ME{n:02d}" for n in range(1, len(elements) + 1)]


def test_every_active_light_requirement_of_the_source_is_there_once():
    sources = [identifier for r in REQUIREMENTS for identifier in r["source"]["identifiers"]]
    lights = [f"ELS-{n}" for n in range(1, 50) if n != 20]  # ELS-20 is deleted in the source
    assert sources == [*lights, "SCS-2", "SCS-12", "SCS-20", "SCS-43"]


def test_untested_on_purpose_are_exactly_the_requirements_without_test_case():
    verified = {r for case in SUITE["test_cases"] for r in case["verifies"]}
    untested = [r["id"] for r in REQUIREMENTS if r["id"] not in verified]
    assert untested == SUITE["untested_on_purpose"] == [r["id"] for r in REQUIREMENTS if not r["tested"]]


def test_the_model_repeats_the_names_and_texts_of_the_requirements():
    found = re.findall(r"requirement def <'(CAR-R\d+)'> (\w+) \{\s*doc /\* (.*?) \*/", MODEL)
    assert found == [(r["id"], r["name"], r["text"]) for r in REQUIREMENTS]


def test_the_links_of_the_graph_equal_the_reference_links(repository):
    graph = repository.snapshot()
    names = {node: str(value) for node, value in graph.subject_objects(DCTERMS.identifier)}
    found = Counter(
        (names[source], relation, names[target])
        for relation, predicate in RELATIONS.items()
        for source, target in graph.subject_objects(predicate)
        if source in names and target in names
    )
    assert found == Counter((row["source_id"], row["relation"], row["target_id"]) for row in gold())


def test_dependencies_have_no_cycle():
    waiting = {}
    for row in gold():
        if row["relation"] == "depends-on":
            waiting.setdefault(row["source_id"], set()).add(row["target_id"])
    while free := [node for node in waiting if not waiting[node] & waiting.keys()]:
        for node in free:
            del waiting[node]
    assert waiting == {}


def test_no_model_element_reaches_every_requirement(repository):
    elements = {row["source_id"] for row in gold() if row["relation"] == "satisfies"}
    reach = {e: len(impact.run(repository, e, ["requirement"])["requirements"]) for e in elements}
    assert max(reach.values()) <= 0.75 * len(REQUIREMENTS), reach


def test_every_test_case_has_a_computed_result_that_passes(repository):
    graph = repository.snapshot()
    statuses = [str(graph.value(result, OSLC_QM.status)) for result in graph.subjects(RDF.type, DTC.TestResult)]
    assert statuses == ["passed"] * len(SUITE["test_cases"])


def load_script(name: str):
    spec = importlib.util.spec_from_file_location(f"{name}_for_car", ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_reference_links_have_no_problem(capsys):
    assert load_script("check_gold_links").main(["--folder", "data/car"]) == 0, capsys.readouterr().out


def test_computed_results_are_those_of_a_new_run(capsys):
    assert load_script("gpca_run_tests").main(["--folder", "data/car", "--check"]) == 0, capsys.readouterr().out


def test_the_provenance_links_the_sources_and_the_source_files_are_not_copied():
    text = (CAR / "PROVENANCE.md").read_text(encoding="utf-8")
    assert "https://abz2020.uni-ulm.de/case-study" in text
    assert "0c06e176a3e6e7d7cb38eaf5c07cc7bcdb06fdac4ed9299850795136db6d43dd" in text
    assert "9bba37fdfc55d22ab671ade29f62399185a369578d90a948fc89e2445c4dade0" in text
    assert not [path for path in CAR.rglob("*") if path.suffix in {".pdf", ".xlsx"}]
