"""Unit tests of the draft test case tool (plan step H4, FR-GEN-01 and FR-GEN-04) on the whole case study.

The tool only proposes a draft; the confirmed write to the test case file goes through `copilot.commands`
(plan step H3). The re-ingestion test writes the accepted draft to a copy of the file in a temporary folder.
"""

import json
import shutil
from pathlib import Path

import pytest
import rdflib
import yaml

from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools import TOOLS, ToolError, call, generation_tools
from digital_thread_copilot.core.tools.draft_test_case import derive_steps
from digital_thread_copilot.ingest.model import ModelAdapter
from digital_thread_copilot.ingest.pipeline import Source, ingest
from digital_thread_copilot.ingest.requirements import RequirementsAdapter
from digital_thread_copilot.ingest.test_cases import JUnitResultsAdapter, TestCasesAdapter

ROOT = Path(__file__).resolve().parents[2]
GPCA = ROOT / "data" / "gpca"
SCHEMA_PATH = GPCA / "tests" / "test-cases.schema.json"
SCHEMA = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
UNTESTED = yaml.safe_load((GPCA / "tests" / "test-cases.yaml").read_text(encoding="utf-8"))["untested_on_purpose"]
TOOL = generation_tools(SCHEMA)


def build(test_cases: Path) -> GraphRepository:
    repository = GraphRepository()
    sources = [
        Source(RequirementsAdapter(GPCA / "requirements.schema.json"), GPCA / "requirements.yaml"),
        Source(ModelAdapter(), GPCA / "model" / "gpca.sysml"),
        Source(TestCasesAdapter(SCHEMA_PATH), test_cases),
        Source(JUnitResultsAdapter(), GPCA / "tests" / "results" / "results-2026-11-29.xml"),
    ]
    shapes = rdflib.Graph().parse(ROOT / "shapes" / "digital-thread-shapes.ttl", format="turtle")
    ontology = rdflib.Graph().parse(ROOT / "ontology" / "digital-thread.ttl", format="turtle")
    ingest(sources, repository, shapes, ontology)
    return repository


@pytest.fixture(scope="module")
def repository() -> GraphRepository:
    return build(GPCA / "tests" / "test-cases.yaml")


def draft(repository, **arguments) -> dict:
    return call(repository, "draft_test_case", arguments, TOOL)


@pytest.mark.req("FR-GEN-01")
@pytest.mark.parametrize("requirement", UNTESTED)
def test_a_valid_draft_is_proposed_for_each_requirement_left_without_test(repository, requirement):
    result = draft(repository, requirement=requirement)
    assert result["proposed"] is True
    assert result["errors"] == []
    assert result["test_case"]["id"] == "GPCA-T13"
    assert result["test_case"]["verifies"] == [requirement]


def test_the_two_requirements_left_without_test_are_r10_and_r12():
    assert UNTESTED == ["GPCA-R10", "GPCA-R12"]


def test_steps_are_derived_from_the_requirement_text(repository):
    r10 = draft(repository, requirement="GPCA-R10")["test_case"]
    assert r10["given"] == "The pump is in PAUSED mode."
    assert r10["then"].startswith("The pump delivers the drug at the keep-vein-open flow rate")
    r12 = draft(repository, requirement="GPCA-R12")["test_case"]
    assert r12["when"] == "A notification that requires an audio alarm occurs."
    assert r12["then"].startswith("The pump emits an audible sound at the configured audio level")


def test_the_wording_of_the_model_is_used_when_given(repository):
    steps = {
        "title": "Keep vein open in PAUSED mode",
        "given": "The pump is in BASAL mode.",
        "when": "The pump enters PAUSED mode and the output flow rate is measured.",
        "then": "The output flow rate equals the keep-vein-open flow rate within the maximum flow tolerance.",
    }
    result = draft(repository, requirement="GPCA-R10", **steps)
    assert result["proposed"] is True
    assert {key: result["test_case"][key] for key in steps} == steps


@pytest.mark.req("FR-GEN-04")
def test_an_invalid_draft_is_not_proposed_and_its_error_is_shown(repository):
    result = draft(repository, requirement="GPCA-R12", given="the pump is running", title="")
    assert result["proposed"] is False
    assert len(result["errors"]) == 2
    assert result["errors"][0].startswith("given: 'the pump is running' does not match")
    assert result["errors"][1].startswith("title: '' should be non-empty")


def test_a_requirement_already_verified_gets_no_draft(repository):
    with pytest.raises(ToolError, match="GPCA-R04 is already verified by GPCA-T05, GPCA-T07"):
        draft(repository, requirement="GPCA-R04")


@pytest.mark.parametrize(("identifier", "message"), [("GPCA-T01", "is a test_case"), ("GPCA-R99", "no artifact")])
def test_only_a_requirement_of_the_graph_can_be_drafted(repository, identifier, message):
    with pytest.raises(ToolError, match=message):
        draft(repository, requirement=identifier)


def test_unknown_arguments_are_refused_before_the_tool_runs(repository):
    with pytest.raises(ToolError, match="invalid arguments"):
        draft(repository, requirement="GPCA-R10", verifies=["GPCA-R01"])


def test_a_requirement_text_of_another_form_is_refused():
    with pytest.raises(ToolError, match="While\\|When"):
        derive_steps("The pump shall stop.")


def test_the_tool_is_not_given_to_the_agent_before_the_confirmed_write():
    # Step H3 adds the confirmed write; the tool then joins TOOLS, with new replay recordings.
    assert "draft_test_case" not in TOOLS


def test_an_accepted_draft_appears_in_the_graph_after_re_ingestion(repository, tmp_path):
    proposed = draft(repository, requirement="GPCA-R10")["test_case"]
    copy = tmp_path / "test-cases.yaml"
    shutil.copy(GPCA / "tests" / "test-cases.yaml", copy)
    document = yaml.safe_load(copy.read_text(encoding="utf-8"))
    document["test_cases"].append(proposed)
    copy.write_text(yaml.safe_dump(document, sort_keys=False, allow_unicode=True), encoding="utf-8")

    after = build(copy)
    assert call(after, "trace", {"id": "GPCA-R10"}) != call(repository, "trace", {"id": "GPCA-R10"})
    assert "GPCA-T13" in json.dumps(call(after, "trace", {"id": "GPCA-R10"}))
    gaps = [gap["id"] for gap in call(after, "coverage_gaps", {})["requirements"]]
    assert gaps == ["GPCA-R12"]
    assert draft(after, requirement="GPCA-R12")["test_case"]["id"] == "GPCA-T14"
