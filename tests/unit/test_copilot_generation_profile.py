"""Unit tests of the profile `generation` of the agent and of the proposals of a turn (plan step H5, H5-T).

A scripted fake model calls the tools; the default profile must stay exactly the one of the replay recordings
(5 tools of H1, system message of H2), and only the profile `generation` turns accepted drafts into proposals.
"""

import asyncio
from pathlib import Path

import pytest

from digital_thread_copilot.__main__ import case_study_repository
from digital_thread_copilot.copilot.agent import SYSTEM_MESSAGE, Agent, Profile, tool_specs
from digital_thread_copilot.copilot.guardrail import Guardrail
from digital_thread_copilot.copilot.proposals import (
    GENERATION,
    GENERATION_SYSTEM_MESSAGE,
    AddArchitecture,
    AddTestCase,
    generation_profile,
)
from digital_thread_copilot.core.tools import TOOLS

ROOT = Path(__file__).resolve().parents[2]
CASE_STUDY = ROOT / "data" / "gpca"
PARTS = [{"name": "DeliveryInterlock", "doc": "Stops delivery unless in therapy.", "satisfies": ["GPCA-R01"]}]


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


def test_the_default_profile_is_unchanged(repository):
    agent = Agent(repository, ScriptedModel([], "x"))

    assert agent.system_message == SYSTEM_MESSAGE
    assert agent.tools == tool_specs() and [spec.name for spec in agent.tools] == list(TOOLS)
    # 5 tools of H1, then coverage_matrix (plan step A3, recordings made again in step A5).
    assert len(TOOLS) == 6, "a new default tool makes every replay recording stale (decision H5-T)"


def test_the_generation_profile_adds_the_generation_tools_and_its_system_message():
    profile = generation_profile(CASE_STUDY)

    assert profile.name == GENERATION and profile.system_message == GENERATION_SYSTEM_MESSAGE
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
            ("propose_architecture", {"requirements": ["GPCA-R01", "GPCA-R02"], "parts": PARTS}),  # refused
            ("propose_architecture", {"requirements": ["GPCA-R01"], "parts": PARTS}),
            ("draft_test_case", {"requirement": "GPCA-R10"}),
            ("traceability_report", {"requirements": ["GPCA-R01"]}),
        ],
        "GPCA-ME19 DeliveryInterlock satisfies GPCA-R01; draft GPCA-T13 verifies GPCA-R10.",
    )
    agent = Agent(repository, model, profile=generation_profile(CASE_STUDY))

    answer = asyncio.run(Guardrail(agent.answer).answer("Propose an architecture for GPCA-R01."))

    assert model.seen[0][0] == GENERATION_SYSTEM_MESSAGE and "propose_architecture" in model.seen[0][1]
    assert not answer.replaced
    kinds = [(type(proposal), proposal.artifact) for proposal in answer.proposals]
    assert kinds == [(AddArchitecture, "GPCA-ME19"), (AddTestCase, "GPCA-T13")]
    assert answer.proposals[0].model_file == CASE_STUDY / "model" / "gpca.sysml"


def test_a_later_draft_of_the_same_artifact_replaces_the_first(repository):
    draft = ("propose_architecture", {"requirements": ["GPCA-R01"], "parts": PARTS})
    second = {**PARTS[0], "name": "TherapyGate"}
    model = ScriptedModel(
        [draft, ("propose_architecture", {"requirements": ["GPCA-R01"], "parts": [second]})], "GPCA-ME19 for GPCA-R01."
    )
    answer = asyncio.run(Agent(repository, model, profile=generation_profile(CASE_STUDY)).answer("q"))

    assert [proposal.snippet.count("TherapyGate") > 0 for proposal in answer.proposals] == [True]


def test_without_a_profile_or_when_replaced_there_is_no_proposal(repository):
    calls = [("trace", {"id": "GPCA-R01"})]
    plain = asyncio.run(Agent(repository, ScriptedModel(calls, "GPCA-R01.")).answer("q"))
    assert plain.proposals == ()

    model = ScriptedModel([("propose_architecture", {"requirements": ["GPCA-R01"], "parts": PARTS})], "GPCA-R77.")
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
