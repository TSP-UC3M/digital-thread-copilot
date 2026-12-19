"""Unit tests of the switch between the copilot and the baseline "LLM only" (plan step H6).

The baseline is configuration R1 of docs/evaluation-protocol.md: the same model, provider, parameters and
SDK as the copilot, given the question alone. These tests check that no tool is registered in "LLM only",
at the agent and in what the agent asks of the SDK. The requirement FR-EVAL-01 stays planned for step I2.
"""

import asyncio

import pytest

from digital_thread_copilot.copilot.agent import (
    COPILOT,
    LLM_ONLY,
    LLM_ONLY_SYSTEM_MESSAGE,
    NO_SUPPORTING_ARTIFACT,
    SYSTEM_MESSAGE,
    Agent,
    configuration_from_environment,
)
from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools import TOOLS
from digital_thread_copilot.llm.live import LiveModel

OLLAMA = {"DTC_LLM_MODE": "live", "DTC_MODEL": "qwen3:8b", "DTC_BASE_URL": "http://localhost:11434/v1"}


class RecordingModel:
    """Fake model: keeps what the agent gives it and calls no tool."""

    name = "recording fake"

    def __init__(self) -> None:
        self.seen: dict = {}

    async def run(self, question, system, tools, invoke):
        self.seen = {"question": question, "system": system, "tools": tools}
        return "GPCA-R04 is verified by GPCA-T05."


def test_llm_only_registers_no_tool():
    agent = Agent(GraphRepository(), RecordingModel(), configuration=LLM_ONLY)
    assert agent.tools == ()
    options = LiveModel("m").session_options(agent.system_message, agent.tools, lambda name, arguments: {})
    assert options["tools"] == []
    assert options["available_tools"] == []


def test_llm_only_gives_the_model_the_question_alone_and_no_tool():
    model = RecordingModel()
    answer = asyncio.run(Agent(GraphRepository(), model, configuration=LLM_ONLY).answer("What verifies GPCA-R04?"))
    assert model.seen == {"question": "What verifies GPCA-R04?", "system": LLM_ONLY_SYSTEM_MESSAGE, "tools": ()}
    assert answer.tool_calls == ()
    assert answer.cited == ("GPCA-R04", "GPCA-T05")


def test_the_copilot_registers_the_reading_tools_and_the_report():
    agent = Agent(GraphRepository(), RecordingModel())
    assert agent.configuration == COPILOT
    assert [spec.name for spec in agent.tools] == [*TOOLS, "traceability_report"]
    assert agent.system_message == SYSTEM_MESSAGE


def test_llm_only_system_message_asks_for_no_tool_and_keeps_the_refusal():
    assert "call a tool" not in LLM_ONLY_SYSTEM_MESSAGE
    assert "no tool" in LLM_ONLY_SYSTEM_MESSAGE
    assert NO_SUPPORTING_ARTIFACT in LLM_ONLY_SYSTEM_MESSAGE


def test_both_configurations_send_the_same_model_and_parameters_to_the_sdk():
    model = LiveModel.from_environment({**OLLAMA, "DTC_REASONING_EFFORT": "none"})
    copilot, llm_only = (Agent(GraphRepository(), model, configuration=c) for c in (COPILOT, LLM_ONLY))
    options = [model.session_options(a.system_message, a.tools, lambda n, args: {}) for a in (copilot, llm_only)]
    differing = {key for key in options[0] if options[0][key] != options[1][key]}
    assert differing == {"tools", "available_tools", "system_message"}
    assert options[1]["model"] == "qwen3:8b"
    assert options[1]["reasoning_effort"] == "none"


def test_the_setting_chooses_the_configuration():
    assert configuration_from_environment({}) == COPILOT
    assert configuration_from_environment({"DTC_CONFIGURATION": "copilot"}) == COPILOT
    assert configuration_from_environment({"DTC_CONFIGURATION": "llm-only"}) == LLM_ONLY


@pytest.mark.parametrize("value", ["LLM only", "r1", ""])
def test_an_unknown_configuration_is_refused(value):
    with pytest.raises(ValueError, match="copilot or llm-only"):
        configuration_from_environment({"DTC_CONFIGURATION": value})
    with pytest.raises(ValueError, match="copilot or llm-only"):
        Agent(GraphRepository(), RecordingModel(), configuration=value)
