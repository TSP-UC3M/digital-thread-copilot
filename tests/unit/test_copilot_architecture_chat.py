"""The architecture request in the web chat (plan step H5, decisions H5-T and H5-CHAT; FR-GEN-02, FR-GRD-02).

Since plan step X7 a question and `/architecture <request>` go to the same single agent, which chooses itself to
propose an architecture; the working copy of `dtc serve` answers with the guardrail, on the copy only, and
rebuilds the agent after every confirmed write, since the profile reads the model of the copy when it is built.
"""

import asyncio
import hashlib
import json
from pathlib import Path

import pytest

from digital_thread_copilot.__main__ import ARCHITECTURE_STARTER, GPCA, CaseStudyCopy
from digital_thread_copilot.copilot.proposals import AddArchitecture
from digital_thread_copilot.core.tools import call
from digital_thread_copilot.llm.replay import ReplayModel
from digital_thread_copilot.ui import render

ROOT = Path(__file__).resolve().parents[2]
REPLAY = ROOT / "tests" / "fixtures" / "replay"


def digest(folder: Path) -> str:
    """SHA-256 over the relative paths and contents of every file of `folder`."""
    sha = hashlib.sha256()
    for path in sorted(p for p in folder.rglob("*") if p.is_file()):
        sha.update(str(path.relative_to(folder)).encode("utf-8"))
        sha.update(path.read_bytes())
    return sha.hexdigest()


class OnePartModel:
    """Proposes one part named after a counter for GPCA-R01, then cites its identifier."""

    name = "scripted"

    def __init__(self) -> None:
        self.count = 0

    async def run(self, question, system, tools, invoke):
        if "propose_architecture" not in {spec.name for spec in tools}:
            return "No supporting artifact found."
        self.count += 1
        part = {
            "name": f"SafetyMonitor{self.count}",
            "description": "Watches the delivery.",
            "requirements": "GPCA-R01",
        }
        result = invoke("propose_architecture", part)
        return f"{result['part']['name']} satisfies GPCA-R01."


def satisfied_by(repository, requirement: str) -> set[str]:
    links = call(repository, "trace", {"id": requirement})["links"]
    return {link["id"] for link in links if link["relation"] == "satisfies" and link["direction"] == "incoming"}


def test_an_architecture_request_is_the_message_without_the_command():
    request = "Propose an architecture for GPCA-R01, GPCA-R02 and GPCA-R03."
    assert render.architecture_request(f"/architecture {request}") == request
    assert render.architecture_request(f"  /ARCHITECTURE  {request} ") == request
    assert render.architecture_request(request) is None
    assert render.architecture_request("/architecture") is None
    assert render.draft_request(f"/architecture {request}") is None


def test_the_starter_is_the_question_of_the_recording():
    recording = json.loads((REPLAY / "architecture-H5.json").read_text(encoding="utf-8"))
    assert render.architecture_request(ARCHITECTURE_STARTER) == recording["question"]


@pytest.mark.req("FR-GEN-02")
@pytest.mark.req("FR-GRD-02")
def test_the_recorded_request_is_proposed_and_written_to_the_copy_only(tmp_path):
    before = digest(GPCA)
    workspace = CaseStudyCopy(tmp_path / "gpca", ReplayModel(REPLAY))

    answer = asyncio.run(workspace.ask_generation(render.architecture_request(ARCHITECTURE_STARTER)))

    assert not answer.replaced
    [proposal] = answer.proposals
    assert isinstance(proposal, AddArchitecture)
    assert proposal.model_file == tmp_path / "gpca" / "model" / "gpca.sysml"
    assert "```sysml" in render.proposal_text(proposal)
    assert workspace.decide(proposal, confirmed=False) is False
    assert workspace.decide(proposal, confirmed=True) is True
    for requirement in ("GPCA-R01", "GPCA-R02", "GPCA-R03"):
        assert satisfied_by(workspace.repository, requirement) & set(proposal.parts)
    assert digest(GPCA) == before, "data/gpca is never written"


def test_two_confirmed_architectures_in_a_row_get_different_identifiers(tmp_path):
    before = digest(GPCA)
    workspace = CaseStudyCopy(tmp_path / "gpca", OnePartModel())

    first = asyncio.run(workspace.ask_generation("Propose a part for GPCA-R01.")).proposals[0]
    assert workspace.decide(first, confirmed=True) is True
    second = asyncio.run(workspace.ask_generation("Propose another part for GPCA-R01.")).proposals[0]
    assert workspace.decide(second, confirmed=True) is True

    assert (first.artifact, second.artifact) == ("GPCA-ME19", "GPCA-ME20")
    assert satisfied_by(workspace.repository, "GPCA-R01") >= {"GPCA-ME19", "GPCA-ME20"}
    assert digest(GPCA) == before, "data/gpca is never written"


def test_a_question_without_the_command_goes_to_the_same_single_agent(tmp_path):
    before = digest(GPCA)
    workspace = CaseStudyCopy(tmp_path / "gpca", OnePartModel())
    answer = asyncio.run(workspace.ask("Propose a part for GPCA-R01."))
    [proposal] = answer.proposals  # the agent chose propose_architecture itself (plan step X7)
    assert isinstance(proposal, AddArchitecture) and proposal.parts == ("GPCA-ME19",)
    assert workspace.decide(proposal, confirmed=False) is False
    assert digest(GPCA) == before, "nothing is written without the confirmation of the engineer"
