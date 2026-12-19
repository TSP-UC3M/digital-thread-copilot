"""Unit tests of the agent of the copilot (plan step H2, FR-AGT-02), with a scripted fake model.

The fake model replays the hand-written turns of tests/fixtures/copilot/fixture-turns.yaml (fixtures, not
recordings of a model) against the real tools of `core.tools` on the whole case study. The tests of the
system message of version 2 (plan step A3) check its worked examples: v1.0.0 text first, fictional identifiers
only, no question of the evaluation.
"""

import asyncio
import re
from pathlib import Path

import pytest
import rdflib
import yaml

from digital_thread_copilot.copilot.agent import (
    DEFAULT_TOOLS,
    EMPTY_ANSWER,
    IDENTIFIER,
    NO_SUPPORTING_ARTIFACT,
    SYSTEM_MESSAGE,
    Agent,
    cited_identifiers,
)
from digital_thread_copilot.copilot.guardrail import Guardrail
from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools import TOOLS, ToolError, agent_tools, call
from digital_thread_copilot.ingest.model import ModelAdapter
from digital_thread_copilot.ingest.pipeline import Source, ingest
from digital_thread_copilot.ingest.requirements import RequirementsAdapter
from digital_thread_copilot.ingest.test_cases import JUnitResultsAdapter, TestCasesAdapter

ROOT = Path(__file__).resolve().parents[2]
GPCA = ROOT / "data" / "gpca"
TURNS = {
    turn["id"]: turn
    for turn in yaml.safe_load((ROOT / "tests" / "fixtures" / "copilot" / "fixture-turns.yaml").read_text("utf-8"))[
        "turns"
    ]
}


@pytest.fixture(scope="module")
def repository() -> GraphRepository:
    repository = GraphRepository()
    sources = [
        Source(RequirementsAdapter(GPCA / "requirements.schema.json"), GPCA / "requirements.yaml"),
        Source(ModelAdapter(), GPCA / "model" / "gpca.sysml"),
        Source(TestCasesAdapter(GPCA / "tests" / "test-cases.schema.json"), GPCA / "tests" / "test-cases.yaml"),
        Source(JUnitResultsAdapter(), GPCA / "tests" / "results" / "results-2026-11-29.xml"),
    ]
    shapes = rdflib.Graph().parse(ROOT / "shapes" / "digital-thread-shapes.ttl", format="turtle")
    ontology = rdflib.Graph().parse(ROOT / "ontology" / "digital-thread.ttl", format="turtle")
    ingest(sources, repository, shapes, ontology)
    return repository


class ScriptedModel:
    """Fake model: makes the tool calls of a fixture turn, keeps what it was given, returns the answer."""

    name = "scripted fixture"

    def __init__(self, turn: dict) -> None:
        self.turn = turn
        self.seen: dict = {}

    async def run(self, question, system, tools, invoke):
        self.seen = {"question": question, "system": system, "tools": tools, "results": []}
        for tool_call in self.turn["tool_calls"]:
            self.seen["results"].append(invoke(tool_call["name"], tool_call["arguments"]))
        return self.turn["answer"]


def ask(repository, turn_id: str):
    model = ScriptedModel(TURNS[turn_id])
    answer = asyncio.run(Agent(repository, model).answer(TURNS[turn_id]["question"]))
    return answer, model


@pytest.mark.req("FR-AGT-02")
def test_answer_keeps_the_cited_identifiers_and_the_tool_evidence(repository):
    answer, model = ask(repository, "fixture-trace")
    assert answer.cited == ("GPCA-R04", "GPCA-T05", "GPCA-T07")
    assert [(call.name, dict(call.arguments)) for call in answer.tool_calls] == [("trace", {"id": "GPCA-R04"})]
    evidence = str(answer.tool_calls[0].result)
    assert all(identifier in evidence for identifier in answer.cited)
    assert model.seen["results"][0] == answer.tool_calls[0].result


def test_the_model_gets_the_agent_system_message_and_the_default_tools(repository):
    _, model = ask(repository, "fixture-trace")
    assert model.seen["system"] == SYSTEM_MESSAGE
    assert NO_SUPPORTING_ARTIFACT in SYSTEM_MESSAGE
    assert [spec.name for spec in model.seen["tools"]] == [*TOOLS, "traceability_report"] == list(DEFAULT_TOOLS)
    assert all(spec.parameters == DEFAULT_TOOLS[spec.name].input_schema for spec in model.seen["tools"])


def test_a_refused_tool_call_is_returned_to_the_model_and_the_turn_goes_on(repository):
    answer, model = ask(repository, "fixture-bad-call")
    refused, accepted = answer.tool_calls
    assert refused.result is None and "GPCA-R99" in refused.error
    assert model.seen["results"][0] == {"error": refused.error}
    assert accepted.error is None and accepted.result is not None
    assert answer.text == NO_SUPPORTING_ARTIFACT and answer.cited == ()


def test_an_empty_answer_is_shown_as_such_not_as_the_fixed_reply(repository):
    answer, _ = ask(repository, "fixture-empty")
    assert answer.text == EMPTY_ANSWER == "The model returned an empty answer."
    assert answer.cited == () and answer.tool_calls == ()


def test_an_empty_answer_is_kept_as_the_raw_answer_and_the_guardrail_gives_the_fixed_reply(repository):
    model = ScriptedModel(TURNS["fixture-empty"])
    guarded = asyncio.run(Guardrail(Agent(repository, model).answer).answer(TURNS["fixture-empty"]["question"]))
    assert guarded.raw.text == EMPTY_ANSWER, "the evaluation reads the empty answer as such"
    assert guarded.replaced and guarded.text == NO_SUPPORTING_ARTIFACT
    assert [turn.text for turn in guarded.turns] == [EMPTY_ANSWER, EMPTY_ANSWER], "rejected, retried once"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("GPCA-T05 then GPCA-R04, GPCA-T05 again.", ("GPCA-T05", "GPCA-R04")),
        ("Result GPCA-T06-RES of GPCA-T06; element GPCA-ME09.", ("GPCA-T06-RES", "GPCA-T06", "GPCA-ME09")),
        ("UTF-8, ISO-26262, REQ-6 and GPCA-X01 are not identifiers of the thread.", ()),
    ],
)
def test_cited_identifiers_are_those_of_the_case_study_in_order(text, expected):
    assert cited_identifiers(text) == expected


# System message of v1.0.0: the system message of version 2 starts with it (plan step A3).
V1_SYSTEM_MESSAGE = (
    "You are an engineering assistant for a digital thread made of requirements, model elements and test "
    "cases. Answer only from the results of the tools you are given: call a tool before answering and never "
    "answer from memory. Cite identifiers exactly as the tools return them. If no tool result supports an "
    f"answer, reply exactly: {NO_SUPPORTING_ARTIFACT} Do not modify files and do not run commands."
)
EXAMPLE_QUESTION = re.compile(r"Example \d\. Question: (.+?\?)")
QUESTION_FILES = ("questions.yaml", "questions-heldout.yaml")
"""The frozen questions of v1.0.0 and the held-out questions of version 2 (plan step A4), when present."""


def test_the_system_message_keeps_v1_then_adds_three_worked_examples():
    assert SYSTEM_MESSAGE.startswith(V1_SYSTEM_MESSAGE + " ")
    added = SYSTEM_MESSAGE[len(V1_SYSTEM_MESSAGE) :]
    assert "make every call the question needs before answering" in added
    assert [line.split(".")[0] for line in re.findall(r"Example \d\.", added)] == [
        "Example 1",
        "Example 2",
        "Example 3",
    ]
    assert "counted once" in added and "listed once" in added


def test_the_system_message_names_only_tools_of_the_single_agent():
    every = agent_tools({}, "model")  # plan step X7: the reading tools, then the generation tools
    named = set(re.findall(r"\b([a-z_]+) \{", SYSTEM_MESSAGE)) | {"coverage_matrix", "test_results"}
    assert named <= set(every), named - set(every)
    for name in ("list_artifacts", "query_graph", "draft_test_case", "propose_architecture", "traceability_report"):
        assert name in SYSTEM_MESSAGE


def test_the_system_message_says_when_to_answer_draft_or_propose():
    reading, generation = SYSTEM_MESSAGE.split("\n")
    assert "Example 3." in reading and "Example" not in generation.replace("Example of arguments", "")
    assert generation.startswith("When to answer, draft or propose.")
    assert "it never needs a draft" in generation
    assert "Call draft_test_case only when" in generation
    assert "Call propose_architecture only when" in generation and "once per part" in generation
    assert "the engineer confirms each proposal" in generation
    assert generation.endswith(f"reply exactly: {NO_SUPPORTING_ARTIFACT}")


def test_the_example_identifiers_exist_in_no_artifact_of_the_case_study():
    identifiers = cited_identifiers(SYSTEM_MESSAGE)
    assert len(identifiers) >= 10
    assert all(re.fullmatch(r"GPCA-(?:R|ME|T)9\d", identifier) for identifier in identifiers), identifiers
    for path in sorted(p for p in GPCA.rglob("*") if p.is_file()):
        found = set(IDENTIFIER.findall(path.read_text("utf-8", errors="replace")))
        assert not found & set(identifiers), (path.name, sorted(found & set(identifiers)))


def test_the_example_identifiers_are_unknown_to_the_tools(repository):
    for identifier in cited_identifiers(SYSTEM_MESSAGE):
        with pytest.raises(ToolError):
            call(repository, "trace", {"id": identifier})


@pytest.mark.parametrize("name", QUESTION_FILES)
def test_the_examples_share_no_identifier_and_no_question_with_the_evaluation(name):
    path = ROOT / "eval" / name
    if not path.exists():
        pytest.skip(f"eval/{name} is not in this tree")
    questions = yaml.safe_load(path.read_text("utf-8"))["questions"]
    used = set(IDENTIFIER.findall(path.read_text("utf-8")))
    assert not used & set(cited_identifiers(SYSTEM_MESSAGE))
    texts = {question["text"].strip().lower() for question in questions}
    examples = EXAMPLE_QUESTION.findall(SYSTEM_MESSAGE)
    assert len(examples) == 3
    assert not texts & {example.strip().lower() for example in examples}
