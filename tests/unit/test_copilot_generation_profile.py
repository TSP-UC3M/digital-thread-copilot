"""Unit tests of the profile of the single agent and of the proposals of a turn (plan steps H5, X13 and X7).

A scripted fake model calls the tools. Since plan step X7 there is one agent with one system message: without a
case study it has the reading tools and `traceability_report`; the profile `copilot` (v1 name `generation`)
adds `draft_test_case` and `propose_architecture` and is the only one that turns accepted drafts into
proposals. Since plan step X13 an architecture is proposed one part per call: the accepted parts of the turn
are joined into one proposal.
"""

import asyncio
from pathlib import Path

import pytest

from digital_thread_copilot.__main__ import case_study_repository
from digital_thread_copilot.copilot.agent import SYSTEM_MESSAGE, Agent, Profile, tool_specs
from digital_thread_copilot.copilot.guardrail import Guardrail
from digital_thread_copilot.copilot.proposals import (
    COPILOT,
    GENERATION,
    GENERATION_SYSTEM_MESSAGE,
    AddArchitecture,
    AddTestCase,
    copilot_profile,
    generation_profile,
)
from digital_thread_copilot.core.tools import TOOLS

ROOT = Path(__file__).resolve().parents[2]
CASE_STUDY = ROOT / "data" / "gpca"
PART = {"name": "DeliveryInterlock", "description": "Stops delivery unless in therapy.", "requirements": "GPCA-R01"}


class ScriptedModel:
    """Calls the given tools in order, then answers with a fixed text."""

    name = "scripted"

    def __init__(self, calls: list[tuple[str, dict]], text: str) -> None:
        self.calls = calls
        self.text = text
        self.seen: list[tuple[str, tuple[str, ...]]] = []

    async def run(self, question, system, tools, invoke):
        self.seen.append((system, tuple(spec.name for spec in tools)))
        for name, arguments in self.calls:
            invoke(name, arguments)
        return self.text


@pytest.fixture(scope="module")
def repository():
    return case_study_repository(ROOT)


def test_without_a_case_study_the_agent_has_the_reading_tools_and_the_report(repository):
    agent = Agent(repository, ScriptedModel([], "x"))

    assert agent.system_message == SYSTEM_MESSAGE
    assert agent.tools == tool_specs() and [spec.name for spec in agent.tools] == [*TOOLS, "traceability_report"]
    # 5 tools of H1, coverage_matrix (A3), list_artifacts and query_graph (X7); recordings made again in R2-REC.
    assert len(TOOLS) == 8, "a new default tool makes every replay recording stale (decision H5-T)"


def test_the_profile_of_a_case_study_adds_the_generation_tools_with_the_one_system_message():
    profile = copilot_profile(CASE_STUDY)

    assert generation_profile is copilot_profile and GENERATION == COPILOT == profile.name
    assert profile.system_message == GENERATION_SYSTEM_MESSAGE == SYSTEM_MESSAGE
    assert list(profile.tools) == [
        *TOOLS,
        "draft_test_case",
        "traceability_report",
        "propose_architecture",
    ]


def test_a_profile_is_for_the_copilot_configuration_only(repository):
    with pytest.raises(ValueError, match="copilot configuration only"):
        Agent(repository, ScriptedModel([], "x"), configuration="llm-only", profile=generation_profile(CASE_STUDY))


@pytest.mark.req("FR-GEN-02")
def test_accepted_drafts_of_the_turn_become_proposals(repository):
    model = ScriptedModel(
        [
            ("trace", {"id": "GPCA-R01"}),
            ("propose_architecture", {**PART, "name": "ModeController"}),  # refused: the name is taken
            ("propose_architecture", PART),
            ("draft_test_case", {"requirement": "GPCA-R10"}),
            ("traceability_report", {"requirements": ["GPCA-R01"]}),
        ],
        "DeliveryInterlock satisfies GPCA-R01; draft GPCA-T13 verifies GPCA-R10.",
    )
    agent = Agent(repository, model, profile=generation_profile(CASE_STUDY))

    answer = asyncio.run(Guardrail(agent.answer).answer("Propose an architecture for GPCA-R01."))

    assert model.seen[0][0] == GENERATION_SYSTEM_MESSAGE and "propose_architecture" in model.seen[0][1]
    assert not answer.replaced
    kinds = [(type(proposal), proposal.artifact) for proposal in answer.proposals]
    assert kinds == [(AddTestCase, "GPCA-T13"), (AddArchitecture, "GPCA-ME19")]
    assert answer.proposals[1].model_file == CASE_STUDY / "model" / "gpca.sysml"
    assert "ModeController" not in answer.proposals[1].snippet


@pytest.mark.req("FR-GEN-02")
def test_the_parts_of_the_turn_are_joined_into_one_proposal(repository):
    second = {"name": "TherapyGate", "description": "Opens the delivery in therapy.", "requirements": "GPCA-R02"}
    model = ScriptedModel([("propose_architecture", PART), ("propose_architecture", second)], "GPCA-R01, GPCA-R02.")
    answer = asyncio.run(Agent(repository, model, profile=generation_profile(CASE_STUDY)).answer("q"))

    [proposal] = answer.proposals
    assert isinstance(proposal, AddArchitecture)
    assert proposal.parts == ("GPCA-ME19", "GPCA-ME20") and proposal.requirements == ("GPCA-R01", "GPCA-R02")
    assert "satisfy r01 by deliveryInterlock;" in proposal.snippet
    assert "satisfy r02 by therapyGate;" in proposal.snippet


def test_a_later_draft_of_the_same_part_replaces_the_first(repository):
    corrected = {**PART, "description": "Blocks the delivery outside therapy."}
    model = ScriptedModel([("propose_architecture", PART), ("propose_architecture", corrected)], "GPCA-R01.")
    answer = asyncio.run(Agent(repository, model, profile=generation_profile(CASE_STUDY)).answer("q"))

    [proposal] = answer.proposals
    assert proposal.parts == ("GPCA-ME19",)
    assert "Blocks the delivery outside therapy." in proposal.snippet and "Stops delivery" not in proposal.snippet


def test_without_a_profile_or_when_replaced_there_is_no_proposal(repository):
    calls = [("trace", {"id": "GPCA-R01"})]
    plain = asyncio.run(Agent(repository, ScriptedModel(calls, "GPCA-R01.")).answer("q"))
    assert plain.proposals == ()

    model = ScriptedModel([("propose_architecture", PART)], "GPCA-R77.")
    guarded = asyncio.run(
        Guardrail(Agent(repository, model, profile=generation_profile(CASE_STUDY)).answer).answer("q")
    )
    assert guarded.replaced and guarded.proposals == ()


def test_a_profile_without_proposals_returns_none(repository):
    profile = Profile("reading", SYSTEM_MESSAGE, TOOLS)
    answer = asyncio.run(
        Agent(repository, ScriptedModel([("trace", {"id": "GPCA-R01"})], "GPCA-R01."), profile=profile).answer("q")
    )
    assert answer.proposals == ()
