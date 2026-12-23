"""Unit tests of the generated digital threads of version 3 (plan step V3-L): data/plant-240 and data/plant-1008."""

import csv
import importlib.util
import json
import re
import sys
from pathlib import Path

import jsonschema
import pytest
import yaml

from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.ingest.model import ModelAdapter
from digital_thread_copilot.ingest.pipeline import Source, ingest
from digital_thread_copilot.ingest.requirements import RequirementsAdapter
from digital_thread_copilot.ingest.test_cases import JUnitResultsAdapter, TestCasesAdapter

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("generate_plant", ROOT / "scripts" / "generate_plant.py")
plant = importlib.util.module_from_spec(spec)
sys.modules["generate_plant"] = plant
spec.loader.exec_module(plant)

LINKS = """
SELECT ?a ?p ?b WHERE {
    ?x ?p ?y . ?x dcterms:identifier ?a . ?y dcterms:identifier ?b .
    FILTER(?p IN (dtc:satisfies, dtc:verifies, dtc:dependsOn))
}
"""


def gold(folder):
    with (folder / "gold-links.csv").open(encoding="utf-8", newline="") as file:
        return [(row["source_id"], row["relation"], row["target_id"]) for row in csv.DictReader(file)]


def test_the_folders_are_what_the_script_writes(capsys):
    assert plant.main(["--check"]) == 0
    assert capsys.readouterr().err == ""


@pytest.mark.parametrize(("name", "count"), [("plant-240", 240), ("plant-1008", 1008)])
def test_the_files_are_valid_and_agree(name, count):
    folder = ROOT / "data" / name
    requirements = yaml.safe_load((folder / "requirements.yaml").read_text(encoding="utf-8"))
    suite = yaml.safe_load((folder / "tests" / "test-cases.yaml").read_text(encoding="utf-8"))
    for content, schema in ((requirements, "requirements.schema.json"), (suite, "tests/test-cases.schema.json")):
        jsonschema.validate(content, json.loads((folder / schema).read_text(encoding="utf-8")))
    ids = [item["id"] for item in requirements["requirements"]]
    names = [item["name"] for item in requirements["requirements"]]
    assert len(ids) == len(set(ids)) == len(set(names)) == count
    tested = {requirement for test in suite["test_cases"] for requirement in test["verifies"]}
    assert suite["untested_on_purpose"] == [i for i in ids if i not in tested]
    assert [i["id"] for i in requirements["requirements"] if not i["tested"]] == suite["untested_on_purpose"]
    assert 0.1 < len(suite["untested_on_purpose"]) / count < 0.3
    links = gold(folder)
    assert len(links) == len(set(links))
    assert {target for _, relation, target in links if relation == "satisfies"} == set(ids)


def test_the_smaller_thread_is_the_start_of_the_larger_one():
    small, large = plant.build(5), plant.build(21)
    assert large.requirements[: len(small.requirements)] == small.requirements
    assert large.elements[: len(small.elements)] == small.elements
    assert large.tests[: len(small.tests)] == small.tests


def test_dependencies_have_no_cycle_and_no_element_reaches_the_whole_plant():
    thread = plant.build(21)
    dependents = {}
    for source, target in thread.depends:
        dependents.setdefault(target, []).append(source)

    def reached(start):
        seen, stack = set(), [start]
        while stack:
            for other in dependents.get(stack.pop(), []):
                if other not in seen:
                    seen.add(other)
                    stack.append(other)
        return seen

    for identifier, *_ in thread.elements:
        impacted = reached(identifier)
        assert identifier not in impacted
        assert len(impacted) < len(thread.elements) / 10


# The model file is large and sysmlpy reads it for most of a minute under coverage: the measure is paused, not the test.
@pytest.mark.no_cover
def test_the_graph_holds_the_reference_links():
    folder = ROOT / "data" / "plant-240"
    repository = GraphRepository()
    sources = [
        Source(RequirementsAdapter(folder / "requirements.schema.json"), folder / "requirements.yaml"),
        Source(ModelAdapter(), folder / "model" / "plant.sysml"),
        Source(TestCasesAdapter(folder / "tests" / "test-cases.schema.json"), folder / "tests" / "test-cases.yaml"),
        Source(JUnitResultsAdapter(), folder / "tests" / "results" / "results-not-run.xml"),
    ]
    ingest(sources, repository)

    def relation(uri):
        return re.sub(r"(?=[A-Z])", "-", str(uri).rsplit("#")[-1].rsplit("/")[-1]).lower()

    rows = {(str(a), relation(p), str(b)) for a, p, b in repository.query(LINKS)}
    assert rows == set(gold(folder))
