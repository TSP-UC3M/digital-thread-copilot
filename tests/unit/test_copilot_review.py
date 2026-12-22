"""Unit tests of the change review: the tool `change_review` and the profile `review` (version 2, plan step X4).

The tool is checked on a small hand-made graph (dependencies, a cycle, a requirement without test) and on the
case study; the profile is checked with a scripted fake model, through the guardrail. The default profile of the
agent must stay the one of the replay recordings: the tool is not in `TOOLS` (decision H5-T).
"""

import asyncio
import shutil
from pathlib import Path

import jsonschema
import pytest
import rdflib
from rdflib.namespace import DCTERMS, RDF

from digital_thread_copilot.__main__ import case_study_repository
from digital_thread_copilot.copilot.agent import NO_SUPPORTING_ARTIFACT, SYSTEM_MESSAGE, Agent, tool_specs
from digital_thread_copilot.copilot.guardrail import Guardrail
from digital_thread_copilot.copilot.review import (
    REVIEW,
    REVIEW_SYSTEM_MESSAGE,
    WorkingCopyChanges,
    review_profile,
    review_request,
    review_tools,
    working_copy_changes,
    working_copy_request,
)
from digital_thread_copilot.core.graph import DTC, THREAD, GraphRepository
from digital_thread_copilot.core.tools import TOOLS, ToolError, call, schemas
from digital_thread_copilot.core.tools import change_review as tool

ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = {
    "X-R1": (DTC.Requirement, "FlowStopsWhenOff"),
    "X-R2": (DTC.Requirement, "AlarmOnOcclusion"),
    "X-R3": (DTC.Requirement, "DisplayRate"),
    "X-R4": (DTC.Requirement, "LogAlarms"),
    "X-M1": (DTC.PartDefinition, "PumpMotor"),
    "X-M2": (DTC.PartDefinition, "RateDisplay"),
    "X-M3": (DTC.PartDefinition, "DisplayDriver"),
    "X-T1": (DTC.TestCase, "Flow stops when off"),
    "X-T2": (DTC.TestCase, "Alarm on occlusion"),
    "X-T3": (DTC.TestCase, "Rate shown"),
    "X-T1-RES": (DTC.TestResult, ""),
}
LINKS = [
    ("X-M1", DTC.satisfies, "X-R1"),
    ("X-M2", DTC.satisfies, "X-R3"),
    ("X-M2", DTC.dependsOn, "X-M1"),
    ("X-M2", DTC.dependsOn, "X-M3"),
    ("X-M3", DTC.dependsOn, "X-M2"),  # cycle
    ("X-R2", DTC.dependsOn, "X-R1"),
    ("X-R4", DTC.dependsOn, "X-R2"),  # X-R4 has no test case
    ("X-T1", DTC.verifies, "X-R1"),
    ("X-T2", DTC.verifies, "X-R2"),
    ("X-T3", DTC.verifies, "X-R3"),
    ("X-T1-RES", DTC.reportsOn, "X-T1"),
]


class ScriptedModel:
    """Calls the given tools in order, then answers with a fixed text."""

    name = "scripted"

    def __init__(self, calls: list[tuple[str, dict]], text: str) -> None:
        self.calls = calls
        self.text = text
        self.seen: list[tuple[str, tuple[str, ...]]] = []
        self.results: list[dict] = []

    async def run(self, question, system, tools, invoke):
        self.seen.append((system, tuple(spec.name for spec in tools)))
        for name, arguments in self.calls:
            self.results.append(dict(invoke(name, arguments)))
        return self.text


def small_graph(artifacts: dict = ARTIFACTS, links: list = LINKS) -> GraphRepository:
    graph = rdflib.Graph()
    for identifier, (rdf_type, title) in artifacts.items():
        node = THREAD[identifier]
        graph += [(node, RDF.type, rdf_type), (node, DCTERMS.identifier, rdflib.Literal(identifier))]
        if title:
            graph.add((node, DCTERMS.title, rdflib.Literal(title)))
    graph += [(THREAD[source], predicate, THREAD[target]) for source, predicate, target in links]
    repository = GraphRepository()
    repository.load(graph)
    return repository


@pytest.fixture(scope="module")
def small() -> GraphRepository:
    return small_graph()


@pytest.fixture(scope="module")
def gpca() -> GraphRepository:
    return case_study_repository(ROOT)


def review(repository: GraphRepository, *changed: str) -> dict:
    return call(repository, tool.NAME, {"changed": list(changed)}, review_tools())


def by_id(result: dict) -> dict[str, dict]:
    return {change["id"]: change for change in result["changes"]}


def test_the_schemas_are_valid_json_schemas():
    jsonschema.Draft202012Validator.check_schema(tool.INPUT_SCHEMA)
    jsonschema.Draft202012Validator.check_schema(tool.OUTPUT_SCHEMA)


def test_a_changed_model_element_gives_the_result_of_impact(small):
    change = by_id(review(small, "X-M1"))["X-M1"]
    affected = call(small, "impact", {"id": "X-M1"})

    assert change["kind"] == "model_element"
    for key in ("model_elements", "requirements", "test_cases"):
        assert change[key] == affected[key]
    assert change["model_elements"] == ["X-M2", "X-M3"]
    assert change["requirements"] == ["X-R1", "X-R2", "X-R3", "X-R4"]
    assert change["test_cases"] == ["X-T1", "X-T2", "X-T3"]
    assert change["requirements_without_test"] == ["X-R4"]


def test_a_changed_requirement_counts_itself_when_it_has_no_test(small):
    changes = by_id(review(small, "X-R4", "X-R2"))

    assert changes["X-R4"] == {
        "id": "X-R4",
        "kind": "requirement",
        "model_elements": [],
        "requirements": [],
        "test_cases": [],
        "requirements_without_test": ["X-R4"],
    }
    assert changes["X-R2"]["requirements"] == ["X-R4"] and changes["X-R2"]["test_cases"] == ["X-T2"]


def test_a_changed_test_case_is_re_run_and_points_to_what_it_verifies(small):
    result = review(small, "X-T3")

    assert result["changes"] == [
        {
            "id": "X-T3",
            "kind": "test_case",
            "model_elements": [],
            "requirements": ["X-R3"],
            "test_cases": ["X-T3"],
            "requirements_without_test": [],
        }
    ]
    assert result["test_cases_to_rerun"] == ["X-T3"] and result["requirements_without_test"] == []


def test_the_summary_is_the_union_of_the_changes_without_repetition(small):
    result = review(small, "X-R1", "X-M2", "X-T2")

    assert [change["id"] for change in result["changes"]] == ["X-R1", "X-M2", "X-T2"]
    assert result["test_cases_to_rerun"] == ["X-T1", "X-T2", "X-T3"]
    assert result["requirements_without_test"] == [{"id": "X-R4", "title": "LogAlarms"}]


@pytest.mark.parametrize(
    ("changed", "message"),
    [
        (["X-R9"], "no artifact with identifier 'X-R9'"),
        (["X-T1-RES"], "X-T1-RES is a test_result"),
        ([], "invalid arguments"),
        (["X-R1", "X-R1"], "invalid arguments"),
        ([f"X-R{n}" for n in range(tool.MAX_CHANGED + 1)], "invalid arguments"),
    ],
)
def test_a_wrong_change_is_refused(small, changed, message):
    with pytest.raises(ToolError, match=message):
        call(small, tool.NAME, {"changed": changed}, review_tools())


def test_on_the_case_study_a_shared_element_leaves_two_requirements_without_test(gpca):
    result = review(gpca, "GPCA-ME03", "GPCA-T06")
    changes = by_id(result)

    assert changes["GPCA-ME03"]["requirements_without_test"] == ["GPCA-R10", "GPCA-R12"]
    assert changes["GPCA-T06"]["requirements"] == ["GPCA-R05"]
    assert "GPCA-T06" in result["test_cases_to_rerun"]
    gaps = call(gpca, "coverage_gaps", {})["requirements"]
    assert result["requirements_without_test"] == gaps


def test_the_tool_is_not_a_default_tool():
    """A new default tool makes every replay recording stale (decision H5-T): only the profile adds it."""
    assert tool.NAME not in TOOLS and tool.NAME not in schemas()


def test_the_review_profile_adds_the_tool_and_its_system_message(small):
    profile = review_profile()
    agent = Agent(small, ScriptedModel([], "x"), profile=profile)

    assert profile.name == REVIEW and profile.system_message == REVIEW_SYSTEM_MESSAGE
    assert list(profile.tools) == [*TOOLS, tool.NAME]
    assert agent.system_message == REVIEW_SYSTEM_MESSAGE
    assert [spec.name for spec in agent.tools] == [*TOOLS, tool.NAME]
    assert Agent(small, ScriptedModel([], "x")).system_message == SYSTEM_MESSAGE
    assert Agent(small, ScriptedModel([], "x")).tools == tool_specs()


def test_a_review_turn_is_accepted_by_the_guardrail_and_proposes_nothing(gpca):
    model = ScriptedModel(
        [("change_review", {"changed": ["GPCA-R99"]}), ("change_review", {"changed": ["GPCA-R12", "GPCA-ME04"]})],
        "GPCA-R12 changed: re-run no test, GPCA-R12 is left without a test. GPCA-ME04 changed: re-run GPCA-T06.",
    )
    agent = Agent(gpca, model, profile=review_profile())

    answer = asyncio.run(Guardrail(agent.answer).answer(review_request(["GPCA-R12", "GPCA-ME04"])))

    assert model.seen[0] == (REVIEW_SYSTEM_MESSAGE, (*TOOLS, tool.NAME))
    assert "error" in model.results[0] and "GPCA-R99" in model.results[0]["error"]
    assert not answer.replaced and answer.proposals == ()
    calls = answer.turns[-1].tool_calls
    assert [tool_call.name for tool_call in calls] == ["change_review", "change_review"]
    assert calls[0].error and "GPCA-T06" in calls[1].result["test_cases_to_rerun"]
    assert answer.cited == ("GPCA-R12", "GPCA-ME04", "GPCA-T06")


def test_a_review_answer_without_evidence_is_replaced(gpca):
    model = ScriptedModel([], "GPCA-T01 must be re-run.")
    answer = asyncio.run(Guardrail(Agent(gpca, model, profile=review_profile()).answer).answer("q"))

    assert answer.replaced and answer.text == NO_SUPPORTING_ARTIFACT


def test_the_review_request_names_each_change_once():
    question = review_request(["GPCA-ME03", "GPCA-R01", "GPCA-ME03"])

    assert question.startswith("These artifacts changed: GPCA-ME03, GPCA-R01.")
    with pytest.raises(ValueError, match="at least one"):
        review_request([])


def test_the_same_graph_has_no_working_copy_change(small):
    changes = working_copy_changes(small, small_graph())

    assert changes == WorkingCopyChanges((), (), ())
    with pytest.raises(ValueError, match="no model element, requirement or test case changed"):
        working_copy_request(changes)


def test_working_copy_changes_are_titles_links_added_and_removed_artifacts(small):
    artifacts = {**ARTIFACTS, "X-R1": (DTC.Requirement, "FlowStopsWhenIdle"), "X-T4": (DTC.TestCase, "Log")}
    del artifacts["X-T3"]
    links = [link for link in LINKS if link[0] != "X-T3" and link != ("X-M2", DTC.dependsOn, "X-M3")]
    links += [("X-T4", DTC.verifies, "X-R4"), ("X-T1-RES", DTC.reportsOn, "X-T2")]  # a result is not reviewed

    changes = working_copy_changes(small, small_graph(artifacts, links))

    assert changes == WorkingCopyChanges(("X-M2", "X-R1"), ("X-T4",), ("X-T3",))
    assert changes.to_review == ("X-M2", "X-R1", "X-T4")
    assert working_copy_request(changes).startswith("These artifacts changed: X-M2, X-R1, X-T4.")


def test_a_working_copy_of_the_case_study_is_reviewed_after_ingestion(gpca, tmp_path):
    copy = tmp_path / "gpca"
    shutil.copytree(ROOT / "data" / "gpca", copy, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    test_cases = copy / "tests" / "test-cases.yaml"
    text = test_cases.read_text(encoding="utf-8")
    text = text.replace('"The output flow rate is zero."', '"The output flow rate is below the detection limit."', 1)
    text = text.replace(
        'id: "GPCA-T04"\n    title: "Basal flow at the limit of the tolerance"\n    verifies: ["GPCA-R06"]',
        'id: "GPCA-T04"\n    title: "Basal flow at the limit of the tolerance"\n    verifies: ["GPCA-R10"]',
    )
    test_cases.write_text(text, encoding="utf-8")

    working_copy = case_study_repository(ROOT, copy)
    changes = working_copy_changes(gpca, working_copy)
    result = review(working_copy, *changes.to_review)

    assert changes == WorkingCopyChanges(("GPCA-T01", "GPCA-T04"), (), ())
    assert result["test_cases_to_rerun"] == ["GPCA-T01", "GPCA-T04"]
    assert by_id(result)["GPCA-T04"]["requirements"] == ["GPCA-R10"]
    assert result["requirements_without_test"] == []
