"""End-to-end validation scenario of the copilot (plan step J4, validation activity VAL-03).

The 6 expected results of topic 10 (PROYECTO_FINAL p. 7) are run in order, as 6 named steps, on a copy of the
GPCA case study in a temporary folder (nothing is ever written to data/):

1. connected to the repository: the case study is ingested into the graph;
2. queries on requirements, model and tests: the 5 questions of the demonstration, through the agent and the
   guardrail, each with what it queries (requirements, model elements, test cases);
3. artifact generation: a draft test case for each uncovered requirement, valid against the schema (H4);
4. action through a tool: the draft written after confirmation, then a new ingestion puts it in the graph (H4);
5. grounded answers: every identifier cited by the answers exists in the graph and in the tool results;
6. traceability chain: requirement, model element, test case and test result, link by link;
7. architecture proposal from requirements (H5): a SysML v2 snippet for GPCA-R01 to GPCA-R03 written after
   confirmation, its parts and satisfy links in the graph after a new ingestion, and the traceability report
   of the three requirements equal to the reference links.

Steps 2 and 5 use the model: the replay of the recorded answers (ADR-0010, decision T11), with no credential and
no network. The scenario runs once per set of recordings, as the demonstration test does: the development model
(tests/fixtures/replay/) and each subfolder holding the answers of another model (plan step K4). The other steps
call the tools and the commands directly: the draft of step 3 comes from the tool `draft_test_case`, not from
the model, the parts of step 7 are given by the test (deterministic, decision H5-T: the answer of a model is
tested by tests/functional/test_copilot_architecture_proposal.py), and the confirmed write of step 4 is not made
through the web chat (decision H8-W).
"""

import asyncio
import json
import re
import shutil
import xml.etree.ElementTree as ElementTree
from pathlib import Path

import jsonschema
import pytest
import rdflib
import yaml

from digital_thread_copilot.__main__ import SCENARIO, case_study_repository
from digital_thread_copilot.copilot.agent import Agent, cited_identifiers
from digital_thread_copilot.copilot.commands import Commands
from digital_thread_copilot.copilot.demo import Outcome, load_scenario, run_scenario
from digital_thread_copilot.copilot.guardrail import Guardrail, evidence
from digital_thread_copilot.copilot.proposals import propose_architecture, propose_test_case
from digital_thread_copilot.core.graph import DTC, GraphRepository
from digital_thread_copilot.core.tools import call, generation_tools
from digital_thread_copilot.core.tools.artifacts import find
from digital_thread_copilot.core.tools.test_results import STATUSES
from digital_thread_copilot.llm.replay import ReplayModel

pytestmark = pytest.mark.functional

ROOT = Path(__file__).resolve().parents[2]
REPLAY = ROOT / "tests" / "fixtures" / "replay"
RECORDINGS = [REPLAY, *sorted(folder for folder in REPLAY.iterdir() if folder.is_dir() and any(folder.glob("*.json")))]

KINDS = ("requirement", "model_element", "test_case")
"""The three sorts of artifacts that the queries of step 2 must cover together."""

QUERIED = {
    "S1": {"model_element", "requirement"},  # the requirements of a component
    "S2": {"model_element", "test_case"},  # the test cases affected by a change of a component
    "S3": {"requirement", "test_case"},  # the test case of a requirement and its last result
    "S4": {"requirement", "model_element", "test_case"},  # the impact of a change of a requirement
    "S5": {"requirement", "test_case"},  # whether a requirement is verified by a test case
}
"""What each question of the demonstration queries."""

UNCOVERED = ["GPCA-R10", "GPCA-R12"]
"""Requirements of the case study without a test case (D4)."""

CHAIN = ("GPCA-R05", "GPCA-ME04", "GPCA-T06", "GPCA-T06-RES")
"""A complete chain of the case study: requirement, model element, test case, test result (gold-links.csv)."""

PART_DEFINITION = re.compile(r"part def <'(GPCA-ME\d+)'>")
"""Part definitions of the SysML v2 model; port definitions are not ingested (fallback G, decision T1-FG)."""


def copy_case_study(target: Path) -> Path:
    """Copy the case study, the shapes and the ontology into `target`; return `target`."""
    for folder in ("data/gpca", "shapes", "ontology"):
        shutil.copytree(ROOT / folder, target / folder)
    return target


def ids_of_kind(repository: GraphRepository, rdf_class: rdflib.URIRef) -> set[str]:
    rows = repository.query("SELECT ?id WHERE { ?n a ?type ; dcterms:identifier ?id }", {"type": rdf_class})
    return {str(row[0]) for row in rows}


def has_link(repository: GraphRepository, source: str, relation: str, direction: str, other: str, kind: str) -> bool:
    links = call(repository, "trace", {"id": source})["links"]
    wanted = {"relation": relation, "direction": direction, "id": other, "kind": kind}
    return any({key: link[key] for key in wanted} == wanted for link in links)


def step_1_connected_to_the_repository(root: Path) -> GraphRepository:
    """Every requirement, model element, test case and recorded result of the files is a node of the graph."""
    gpca = root / "data" / "gpca"
    repository = case_study_repository(root)
    requirements = yaml.safe_load((gpca / "requirements.yaml").read_text(encoding="utf-8"))["requirements"]
    test_cases = yaml.safe_load((gpca / "tests" / "test-cases.yaml").read_text(encoding="utf-8"))["test_cases"]
    sysml = (gpca / "model" / "gpca.sysml").read_text(encoding="utf-8")
    junit = ElementTree.parse(gpca / "tests" / "results" / "results-2026-11-29.xml").getroot()

    assert ids_of_kind(repository, DTC.Requirement) == {item["id"] for item in requirements}
    assert ids_of_kind(repository, DTC.PartDefinition) == set(PART_DEFINITION.findall(sysml))
    assert ids_of_kind(repository, DTC.TestCase) == {item["id"] for item in test_cases}
    assert ids_of_kind(repository, DTC.TestResult) == {f"{case.get('name')}-RES" for case in junit.iter("testcase")}
    return repository


def step_2_queries_on_requirements_model_and_tests(repository: GraphRepository, folder: Path) -> list[Outcome]:
    """The 5 questions pass through the agent and the guardrail; together they query the three sorts."""
    steps = load_scenario(SCENARIO)
    assert {step.id for step in steps} == set(QUERIED), "each question must say what it queries"
    for step in steps:  # the identifiers of the question and of its expected answer agree with QUERIED
        named = set(cited_identifiers(step.question)) | step.required
        assert {find(repository, identifier).kind for identifier in named} <= QUERIED[step.id], step.id
    assert set().union(*QUERIED.values()) == set(KINDS)

    guardrail = Guardrail(Agent(repository, ReplayModel(folder)).answer)
    outcomes = asyncio.run(run_scenario(guardrail.answer, steps))
    for outcome in outcomes:
        assert outcome.passed, f"{outcome.step.id}: missing {outcome.missing}, not expected {outcome.unexpected}"
    return outcomes


def step_3_artifact_generation(repository: GraphRepository, root: Path) -> None:
    """A draft test case for each uncovered requirement, valid against the schema, not written yet."""
    file = root / "data" / "gpca" / "tests" / "test-cases.yaml"
    before = file.read_bytes()
    gaps = sorted(gap["id"] for gap in call(repository, "coverage_gaps", {})["requirements"])
    assert gaps == UNCOVERED

    schema = json.loads((file.parent / "test-cases.schema.json").read_text(encoding="utf-8"))
    document = yaml.safe_load(before)
    for requirement in gaps:
        command = propose_test_case(repository, requirement, file)
        assert command.test_case["verifies"] == [requirement]
        assert command.describe().startswith(f"Add test case {command.artifact} to test-cases.yaml:\n")
        jsonschema.validate({**document, "test_cases": [*document["test_cases"], dict(command.test_case)]}, schema)
    assert file.read_bytes() == before, "a draft is never written without confirmation"


def step_4_action_through_a_tool(root: Path) -> None:
    """The engineer confirms the draft for GPCA-R10; it is written, logged, and in the graph after re-ingestion."""
    file = root / "data" / "gpca" / "tests" / "test-cases.yaml"
    command = propose_test_case(case_study_repository(root), "GPCA-R10", file)
    shown: list[str] = []
    commands = Commands(confirm=lambda proposed: shown.append(proposed.describe()) or True)

    assert commands.run(command) is True
    assert shown == [command.describe()], "the engineer sees the draft before confirming"
    assert [(entry.action, entry.artifact) for entry in commands.log] == [("add test case", "GPCA-T13")]

    after = case_study_repository(root)
    assert has_link(after, "GPCA-T13", "verifies", "outgoing", "GPCA-R10", "requirement")
    assert [gap["id"] for gap in call(after, "coverage_gaps", {})["requirements"]] == ["GPCA-R12"]
    real = yaml.safe_load((ROOT / "data" / "gpca" / "tests" / "test-cases.yaml").read_text(encoding="utf-8"))
    assert real["test_cases"][-1]["id"] == "GPCA-T12", "the case study of the repository is never written"


def step_5_grounded_answers(repository: GraphRepository, outcomes: list[Outcome]) -> None:
    """Each answer is accepted by the guardrail and cites only identifiers of the graph found by its tools."""
    for outcome in outcomes:
        answer = outcome.answer
        assert not answer.replaced and answer.cited, f"{outcome.step.id}: no grounded answer"
        assert set(answer.cited) <= evidence(answer.turns[-1].tool_calls), outcome.step.id
        for identifier in answer.cited:
            assert find(repository, identifier).id == identifier


def step_6_traceability_chain(repository: GraphRepository) -> None:
    """GPCA-R05 to GPCA-ME04, GPCA-T06 and GPCA-T06-RES, each link checked on its own, in both directions."""
    requirement, element, test_case, result = CHAIN
    gold = (ROOT / "data" / "gpca" / "gold-links.csv").read_text(encoding="utf-8")
    assert f"{element},satisfies,{requirement}," in gold and f"{test_case},verifies,{requirement}," in gold

    assert find(repository, requirement).kind == "requirement"
    # requirement - model element
    assert has_link(repository, requirement, "satisfies", "incoming", element, "model_element")
    assert has_link(repository, element, "satisfies", "outgoing", requirement, "requirement")
    # requirement - test case
    assert has_link(repository, requirement, "verifies", "incoming", test_case, "test_case")
    assert has_link(repository, test_case, "verifies", "outgoing", requirement, "requirement")
    # test case - test result
    assert has_link(repository, test_case, "reports-on", "incoming", result, "test_result")
    assert has_link(repository, result, "reports-on", "outgoing", test_case, "test_case")
    # the result as the copilot reports it for the requirement
    rows = call(repository, "test_results", {"id": requirement})["results"]
    assert [(row["test_case"], row["result"]) for row in rows] == [(test_case, result)]
    assert rows[0]["status"] in STATUSES


ARCHITECTURE = (
    ("GPCA-R01", "GPCA-R02", "GPCA-R03"),
    [
        {
            "name": "DeliveryInterlock",
            "doc": "Stops the pump mechanism unless the pump is in therapy.",
            "satisfies": ["GPCA-R01", "GPCA-R02"],
        },
        {
            "name": "BasalFlowRegulator",
            "doc": "Keeps the basal flow rate within its tolerance.",
            "satisfies": ["GPCA-R03"],
        },
    ],
)
"""Requirements and parts of step 7, as a model would propose them (decision H5-T, condition 3)."""


def step_7_architecture_proposal_from_requirements(root: Path) -> None:
    """A snippet for three requirements, confirmed, written, ingested; the report of the three equals D5."""
    model_file = root / "data" / "gpca" / "model" / "gpca.sysml"
    requirements, parts = ARCHITECTURE
    command = propose_architecture(case_study_repository(root), list(requirements), parts, model_file)
    commands = Commands(confirm=lambda proposed: True)
    assert commands.run(command) is True
    assert [entry.action for entry in commands.log] == ["add architecture"]

    after = case_study_repository(root)
    for part, definition in zip(command.parts, parts, strict=True):
        for requirement in definition["satisfies"]:
            assert has_link(after, part, "satisfies", "outgoing", requirement, "requirement")
    report = call(after, "traceability_report", {"requirements": list(requirements)}, generation_tools({}))
    links = {(link["source"], link["relation"], link["target"]) for link in report["links"]}
    gold = (ROOT / "data" / "gpca" / "gold-links.csv").read_text(encoding="utf-8").splitlines()[1:]
    expected = {
        tuple(row.split(",")[:3])
        for row in gold
        if row.split(",")[1] in ("satisfies", "verifies") and row.split(",")[2] in requirements
    }
    new = {(part, "satisfies", r) for part, d in zip(command.parts, parts, strict=True) for r in d["satisfies"]}
    assert links == expected | new, "the report lists the reference links and the confirmed proposal"
    original = (ROOT / "data" / "gpca" / "model" / "gpca.sysml").read_text(encoding="utf-8")
    assert command.parts[0] not in original, "the model of the repository is never written"


@pytest.mark.parametrize("folder", RECORDINGS, ids=[folder.name for folder in RECORDINGS])
def test_the_end_to_end_scenario_passes_in_order(folder, tmp_path):
    root = copy_case_study(tmp_path)
    repository = step_1_connected_to_the_repository(root)
    outcomes = step_2_queries_on_requirements_model_and_tests(repository, folder)
    step_3_artifact_generation(repository, root)
    step_4_action_through_a_tool(root)
    step_5_grounded_answers(repository, outcomes)
    step_6_traceability_chain(repository)
    step_7_architecture_proposal_from_requirements(root)
