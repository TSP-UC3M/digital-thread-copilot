"""Functional test of the architecture proposal from requirements (plan step H5, FR-GEN-02; decision H5-T).

The question of the statement, "propose an architecture for these requirements", asked with the profile
`generation` and answered by the replay of a recording made with a live model: the model reads the
requirements with the tools, proposes the parts with one call of `propose_architecture` each (flat input, plan
step X13), the accepted parts of the turn are joined into one validated SysML v2 snippet, and the answer carries
one proposal. The engineer confirms it, the snippet is added to the model of
a copy of the case study, and a new ingestion puts the new parts and their satisfy links in the graph.

The recording is in tests/fixtures/replay/ itself, not in a subfolder: the scenario of step J4 runs once per
subfolder (decision H5-T, condition 2). To record it again (a member, with a live model; real output, never
edited by hand):

    DTC_LLM_MODE=live DTC_RECORD=1 DTC_MODEL=... DTC_MODEL_DIGEST=... [DTC_BASE_URL=...] pytest -m functional
        tests/functional/test_copilot_architecture_proposal.py
"""

import asyncio
import os
import shutil
from importlib.metadata import version
from pathlib import Path

import pytest

from digital_thread_copilot.__main__ import case_study_repository
from digital_thread_copilot.copilot.agent import Agent
from digital_thread_copilot.copilot.commands import Commands
from digital_thread_copilot.copilot.guardrail import Guardrail, evidence
from digital_thread_copilot.copilot.proposals import AddArchitecture, generation_profile
from digital_thread_copilot.core.tools import call
from digital_thread_copilot.core.tools.propose_architecture import insert, parse
from digital_thread_copilot.llm import model_from_environment
from digital_thread_copilot.llm.replay import ReplayModel, recording_of, save

pytestmark = pytest.mark.functional

ROOT = Path(__file__).resolve().parents[2]
REPLAY = ROOT / "tests" / "fixtures" / "replay"
QUESTION = "Propose an architecture for GPCA-R01, GPCA-R02 and GPCA-R03."
REQUIREMENTS = ("GPCA-R01", "GPCA-R02", "GPCA-R03")
RECORDING = "architecture-H5.json"
RECORD = os.environ.get("DTC_RECORD") == "1"


def copy_case_study(target: Path) -> Path:
    """The files that the ingestion reads, copied so that the confirmed write never touches data/gpca."""
    for folder in ("data", "shapes", "ontology"):
        shutil.copytree(ROOT / folder, target / folder)
    return target


def record(agent: Agent, answer) -> None:
    served = getattr(agent.model, "served_models", ())
    metadata = {
        "model": ", ".join(served) or os.environ["DTC_MODEL"],
        "requested_model": os.environ["DTC_MODEL"],
        "model_digest": os.environ.get("DTC_MODEL_DIGEST", "not given"),
        "provider": os.environ.get("DTC_BASE_URL", "GitHub Copilot login"),
        "reasoning_effort": os.environ.get("DTC_REASONING_EFFORT", "default"),
        "sdk": f"github-copilot-sdk {version('github-copilot-sdk')}",
    }
    save(recording_of(answer, agent.system_message, agent.tools, metadata), REPLAY / RECORDING)


@pytest.mark.req("FR-GEN-02")
def test_an_architecture_is_proposed_confirmed_and_ingested(tmp_path):
    root = copy_case_study(tmp_path)
    case_study = root / "data" / "gpca"
    model = model_from_environment() if RECORD else ReplayModel(REPLAY)
    agent = Agent(case_study_repository(root), model, profile=generation_profile(case_study))

    answer = asyncio.run(Guardrail(agent.answer).answer(QUESTION))
    if RECORD:
        record(agent, answer.turns[0])

    # grounded answer: accepted by the guardrail, every cited identifier comes from a tool of the turn
    assert not answer.replaced, answer.rejections
    assert set(answer.cited) <= evidence(answer.turns[-1].tool_calls)
    assert {call.name for call in answer.turns[-1].tool_calls} >= {"propose_architecture"}

    # one proposal of architecture, covering the three requirements, that parses with 0 error
    proposals = [proposal for proposal in answer.proposals if isinstance(proposal, AddArchitecture)]
    assert len(proposals) == 1, answer.proposals
    proposal = proposals[0]
    assert set(proposal.requirements) == set(REQUIREMENTS)  # parts joined in the order of the calls (X13)
    model_file = case_study / "model" / "gpca.sysml"
    before = model_file.read_bytes()
    parse(insert(model_file.read_text(encoding="utf-8"), proposal.snippet))

    # nothing is written without confirmation (FR-GRD-02)
    assert Commands(confirm=lambda command: False).run(proposal) is False
    assert model_file.read_bytes() == before

    # confirmed: written, logged, and in the graph after a new ingestion
    commands = Commands(confirm=lambda command: True)
    assert commands.run(proposal) is True
    assert [(entry.action, entry.artifact) for entry in commands.log] == [("add architecture", proposal.artifact)]
    after = case_study_repository(root)
    for requirement in REQUIREMENTS:
        satisfied_by = {
            link["id"]
            for link in call(after, "trace", {"id": requirement})["links"]
            if link["relation"] == "satisfies" and link["direction"] == "incoming"
        }
        assert satisfied_by & set(proposal.parts), f"{requirement}: no new part satisfies it"
    assert (ROOT / "data" / "gpca" / "model" / "gpca.sysml").read_bytes() == before, "data/gpca is never written"
