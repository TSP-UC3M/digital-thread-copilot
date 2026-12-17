"""Unit tests of the `kinds` input of the impact tool on the whole case study (version 2, plan step X1).

In the runs of v1.0.0, the questions that ask only which model elements a change affects got a low precision
because the answer cited every list of `impact` (elements, requirements and test cases). With `kinds`, the tool
returns only the lists of the kinds a question names. Without `kinds`, the result is the one of v1.0.0.
"""

from itertools import combinations
from pathlib import Path

import pytest
import rdflib

from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools import TOOLS, ToolError, call
from digital_thread_copilot.core.tools.impact import AFFECTED
from digital_thread_copilot.ingest.model import ModelAdapter
from digital_thread_copilot.ingest.pipeline import Source, ingest
from digital_thread_copilot.ingest.requirements import RequirementsAdapter
from digital_thread_copilot.ingest.test_cases import JUnitResultsAdapter, TestCasesAdapter

ROOT = Path(__file__).resolve().parents[2]
GPCA_DATA = ROOT / "data" / "gpca"
LISTS = ("model_elements", "requirements", "test_cases")
ALL_KINDS = ("model_element", "requirement", "test_case")
SUBSETS = [list(subset) for size in (1, 2, 3) for subset in combinations(ALL_KINDS, size)]
CHANGES = ("GPCA-ME02", "GPCA-ME07", "GPCA-R06", "GPCA-R09")
"""Two model elements and two requirements of the case study, each with a non-empty list of every kind."""


@pytest.fixture(scope="module")
def repository() -> GraphRepository:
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


def test_the_kinds_name_the_three_affected_lists():
    assert dict(zip(ALL_KINDS, LISTS, strict=True)) == AFFECTED


@pytest.mark.req("FR-TOOL-03")
@pytest.mark.parametrize("changed", CHANGES)
def test_the_chosen_changes_affect_every_kind(repository, changed):
    full = call(repository, "impact", {"id": changed})
    assert all(full[key] for key in LISTS), full


@pytest.mark.req("FR-TOOL-03")
@pytest.mark.parametrize("changed", CHANGES)
@pytest.mark.parametrize("kinds", SUBSETS, ids="+".join)
def test_kinds_keep_only_the_named_lists_unchanged(repository, changed, kinds):
    full = call(repository, "impact", {"id": changed})
    filtered = call(repository, "impact", {"id": changed, "kinds": kinds})
    assert filtered == {"changed": full["changed"], **{AFFECTED[kind]: full[AFFECTED[kind]] for kind in kinds}}


@pytest.mark.req("FR-TOOL-03")
def test_without_kinds_the_result_is_the_one_of_v1(repository):
    result = call(repository, "impact", {"id": "GPCA-ME07"})
    assert list(result) == ["changed", *LISTS]
    assert result == call(repository, "impact", {"id": "GPCA-ME07", "kinds": list(ALL_KINDS)})


@pytest.mark.req("FR-TOOL-03")
def test_the_changed_artifact_stays_apart_and_out_of_its_own_kind(repository):
    for changed, kind in (("GPCA-ME07", "model_element"), ("GPCA-R09", "requirement")):
        result = call(repository, "impact", {"id": changed, "kinds": [kind]})
        assert result["changed"] == {"id": changed, "kind": kind}
        assert changed not in result[AFFECTED[kind]]


@pytest.mark.req("FR-TOOL-03")
def test_the_order_of_kinds_does_not_change_the_result(repository):
    assert call(repository, "impact", {"id": "GPCA-R01", "kinds": ["test_case", "model_element"]}) == call(
        repository, "impact", {"id": "GPCA-R01", "kinds": ["model_element", "test_case"]}
    )


@pytest.mark.req("FR-TOOL-03")
@pytest.mark.parametrize(
    ("kinds", "message"),
    [
        ([], "should be non-empty"),
        (["model_element", "model_element"], "non-unique elements"),
        (["test_result"], "is not one of"),
        (["model_elements"], "is not one of"),
        ("test_case", "is not of type 'array'"),
    ],
)
def test_invalid_kinds_are_refused(repository, kinds, message):
    with pytest.raises(ToolError, match=message):
        call(repository, "impact", {"id": "GPCA-ME07", "kinds": kinds})


@pytest.mark.req("FR-TOOL-03")
def test_a_test_case_is_still_refused_with_kinds(repository):
    with pytest.raises(ToolError, match="is a test_case"):
        call(repository, "impact", {"id": "GPCA-T01", "kinds": ["test_case"]})


def test_the_description_says_to_ask_only_for_the_named_kinds():
    tool = TOOLS["impact"]
    assert "Ask only for the kinds of artifact the question names with kinds" in tool.description
    assert tool.description.endswith("without kinds, all three lists are returned.")
    assert tool.input_schema["required"] == ["id"]
    assert tool.input_schema["properties"]["kinds"]["items"] == {"enum": list(ALL_KINDS)}
