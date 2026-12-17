"""Unit tests of the list artifacts tool (plan step X2 of version 2).

On the whole case study, the graph is built once by the ingestion pipeline and every expected list is derived
from the data files alone, independently of the graph and of SPARQL: the requirement file, the test case file
(`verifies`, `untested_on_purpose`) and the gold links (`satisfies`, `depends-on`), which test_gold_links.py
already checks against the model. The tool is not in `TOOLS` (step X7 registers it), so every call names it.
"""

import csv
import re
from pathlib import Path

import jsonschema
import pytest
import rdflib
import yaml

from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools import TOOLS, Tool, ToolError, call, list_artifacts
from digital_thread_copilot.ingest.model import ModelAdapter
from digital_thread_copilot.ingest.pipeline import Source, ingest
from digital_thread_copilot.ingest.requirements import RequirementsAdapter
from digital_thread_copilot.ingest.test_cases import JUnitResultsAdapter, TestCasesAdapter

ROOT = Path(__file__).resolve().parents[2]
GPCA_DATA = ROOT / "data" / "gpca"
REQUIREMENTS = yaml.safe_load((GPCA_DATA / "requirements.yaml").read_text(encoding="utf-8"))
TEST_CASES = yaml.safe_load((GPCA_DATA / "tests" / "test-cases.yaml").read_text(encoding="utf-8"))
with (GPCA_DATA / "gold-links.csv").open(encoding="utf-8", newline="") as gold_file:
    GOLD = [(row["source_id"], row["relation"], row["target_id"]) for row in csv.DictReader(gold_file)]
MODEL_ELEMENTS = dict(
    re.findall(r"part def <'(GPCA-ME\d+)'> (\w+)", (GPCA_DATA / "model" / "gpca.sysml").read_text(encoding="utf-8"))
)
LISTER = {list_artifacts.NAME: Tool.of(list_artifacts)}


def listed(repository: GraphRepository, arguments: dict) -> dict:
    return call(repository, list_artifacts.NAME, arguments, LISTER)


def ids(result: dict) -> list[str]:
    return [artifact["id"] for artifact in result["artifacts"]]


def gold(relation: str, *, source: str | None = None, target: str | None = None) -> list[str]:
    """Sources (when `target` is given) or targets (when `source` is given) of the gold links of `relation`."""
    if target is not None:
        return sorted({s for s, r, t in GOLD if r == relation and t == target})
    return sorted({t for s, r, t in GOLD if r == relation and s == source})


def verified_by() -> dict[str, list[str]]:
    """Test cases of each requirement, from the test case file alone."""
    found: dict[str, set[str]] = {item["id"]: set() for item in REQUIREMENTS["requirements"]}
    for item in TEST_CASES["test_cases"]:
        for requirement in item["verifies"]:
            found[requirement].add(item["id"])
    return {requirement: sorted(test_cases) for requirement, test_cases in found.items()}


@pytest.fixture(scope="module")
def case_study() -> GraphRepository:
    repository = GraphRepository()
    sources = [
        Source(RequirementsAdapter(GPCA_DATA / "requirements.schema.json"), GPCA_DATA / "requirements.yaml"),
        Source(ModelAdapter(), GPCA_DATA / "model" / "gpca.sysml"),
        Source(
            TestCasesAdapter(GPCA_DATA / "tests" / "test-cases.schema.json"), GPCA_DATA / "tests" / "test-cases.yaml"
        ),
        Source(JUnitResultsAdapter(), GPCA_DATA / "tests" / "results" / "results-2026-11-29.xml"),
    ]
    shapes = rdflib.Graph().parse(ROOT / "shapes" / "digital-thread-shapes.ttl", format="turtle")
    ontology = rdflib.Graph().parse(ROOT / "ontology" / "digital-thread.ttl", format="turtle")
    ingest(sources, repository, shapes, ontology)
    return repository


def test_the_tool_has_the_shape_of_the_other_tools_and_is_not_a_default_tool():
    assert list_artifacts.NAME == "list_artifacts"
    jsonschema.Draft202012Validator.check_schema(list_artifacts.INPUT_SCHEMA)
    jsonschema.Draft202012Validator.check_schema(list_artifacts.OUTPUT_SCHEMA)
    assert "listing and aggregate questions" in list_artifacts.DESCRIPTION
    assert callable(list_artifacts.run)
    # Registered by step X7 of round 2, with the replay recordings made again in R2-REC.
    assert list_artifacts.NAME not in TOOLS


def test_every_requirement_with_its_title(case_study):
    result = listed(case_study, {"kind": "requirement"})
    expected = {item["id"]: item["name"] for item in REQUIREMENTS["requirements"]}
    assert result["artifacts"] == [{"id": key, "title": expected[key]} for key in sorted(expected)]
    assert result["count"] == len(expected)
    assert (result["kind"], result["filters"]) == ("requirement", {})


def test_every_model_element_and_every_test_case(case_study):
    elements = listed(case_study, {"kind": "model_element"})
    assert elements["artifacts"] == [{"id": key, "title": MODEL_ELEMENTS[key]} for key in sorted(MODEL_ELEMENTS)]
    test_cases = listed(case_study, {"kind": "test_case"})
    expected = {item["id"]: item["title"] for item in TEST_CASES["test_cases"]}
    assert test_cases["artifacts"] == [{"id": key, "title": expected[key]} for key in sorted(expected)]
    assert test_cases["count"] == len(TEST_CASES["test_cases"])


def test_requirements_without_test_are_those_left_untested_on_purpose(case_study):
    untested = listed(case_study, {"kind": "requirement", "has_test": False})
    assert ids(untested) == sorted(TEST_CASES["untested_on_purpose"])
    assert untested["filters"] == {"has_test": False}
    tested = listed(case_study, {"kind": "requirement", "has_test": True})
    assert ids(tested) == sorted(key for key, tests in verified_by().items() if tests)
    assert tested["count"] + untested["count"] == len(REQUIREMENTS["requirements"])


@pytest.mark.parametrize("element", sorted(MODEL_ELEMENTS))
def test_requirements_satisfied_by_each_model_element(case_study, element):
    result = listed(case_study, {"kind": "requirement", "satisfied_by": element})
    assert ids(result) == gold("satisfies", source=element)
    assert result["filters"] == {"satisfied_by": element}


@pytest.mark.parametrize("requirement", sorted(item["id"] for item in REQUIREMENTS["requirements"]))
def test_model_elements_and_test_cases_of_each_requirement(case_study, requirement):
    elements = listed(case_study, {"kind": "model_element", "satisfies": requirement})
    assert ids(elements) == gold("satisfies", target=requirement)
    test_cases = listed(case_study, {"kind": "test_case", "verifies": requirement})
    assert ids(test_cases) == verified_by()[requirement]


@pytest.mark.parametrize("kind", ["requirement", "model_element"])
def test_artifacts_depending_directly_on_each_artifact(case_study, kind):
    prefix = {"requirement": "GPCA-R", "model_element": "GPCA-ME"}[kind]
    targets = sorted({t for _, relation, t in GOLD if relation == "depends-on" and t.startswith(prefix)})
    assert targets, "the case study has depends-on links to this kind"
    for target in targets:
        result = listed(case_study, {"kind": kind, "depends_on": target})
        expected = [source for source in gold("depends-on", target=target) if source.startswith(prefix)]
        assert ids(result) == expected, target


def test_a_requirement_depends_on_requirements_only_in_the_gold_links(case_study):
    # GPCA-R12 (audio alarm) depends on the requirements of the alarms it sounds; no model element depends on one.
    for requirement in gold("depends-on", source="GPCA-R12"):
        assert ids(listed(case_study, {"kind": "requirement", "depends_on": requirement})) == ["GPCA-R12"]
        assert listed(case_study, {"kind": "model_element", "depends_on": requirement})["count"] == 0


def test_filters_combine_with_and(case_study):
    element = "GPCA-ME03"
    result = listed(case_study, {"kind": "requirement", "satisfied_by": element, "has_test": True})
    tested = {key for key, tests in verified_by().items() if tests}
    assert ids(result) == [key for key in gold("satisfies", source=element) if key in tested]
    assert result["filters"] == {"has_test": True, "satisfied_by": element}
    both = listed(case_study, {"kind": "model_element", "satisfies": "GPCA-R01", "depends_on": "GPCA-ME02"})
    expected = set(gold("satisfies", target="GPCA-R01")) & set(gold("depends-on", target="GPCA-ME02"))
    assert ids(both) == sorted(expected)


def test_null_filters_are_the_same_as_absent_filters(case_study):
    arguments = {"kind": "requirement", "has_test": None, "satisfied_by": None, "depends_on": None}
    assert listed(case_study, arguments) == listed(case_study, {"kind": "requirement"})


@pytest.mark.parametrize(
    "arguments, message",
    [
        ({"kind": "test_case", "has_test": True}, "has_test applies to requirements only"),
        ({"kind": "model_element", "satisfied_by": "GPCA-ME03"}, "satisfied_by applies to requirement only"),
        ({"kind": "requirement", "satisfies": "GPCA-R01"}, "satisfies applies to model_element only"),
        ({"kind": "requirement", "verifies": "GPCA-R01"}, "verifies applies to test_case only"),
        ({"kind": "requirement", "satisfied_by": "GPCA-R01"}, "GPCA-R01 is a requirement; expected: model_element"),
        ({"kind": "test_case", "verifies": "GPCA-T01"}, "GPCA-T01 is a test_case; expected: requirement"),
        ({"kind": "requirement", "depends_on": "GPCA-R99"}, "no artifact with identifier 'GPCA-R99'"),
    ],
)
def test_a_filter_of_another_kind_or_an_unknown_identifier_is_refused(case_study, arguments, message):
    with pytest.raises(ToolError, match=message):
        listed(case_study, arguments)


@pytest.mark.parametrize(
    "arguments",
    [{}, {"kind": "test_result"}, {"kind": "requirement", "priority": "high"}, {"kind": "requirement", "has_test": 1}],
)
def test_invalid_arguments_are_refused_by_the_input_schema(case_study, arguments):
    with pytest.raises(ToolError, match="invalid arguments"):
        listed(case_study, arguments)
