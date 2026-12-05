"""Unit tests of the live model of `llm` with a fake SDK client (plan step H2, ADR-0002, ADR-0010).

The fake client stands for `copilot.CopilotClient`: no Copilot CLI and no network are needed, so the live
path is checked in CI. What is checked is what the agent asks of the SDK: only our tools, as
`custom:<name>`, the system message of the agent in mode `replace`, and model and provider from the
environment.
"""

import asyncio
from types import SimpleNamespace

import pytest
from copilot.generated.session_events import SessionEventType

from digital_thread_copilot.copilot.ports import ToolSpec
from digital_thread_copilot.llm import ConfigurationError, model_from_environment
from digital_thread_copilot.llm.live import DEFAULT_TIMEOUT, NO_PERMISSION, LiveModel, deny_every_permission
from digital_thread_copilot.llm.replay import ReplayModel

ID_ONLY = {"type": "object", "properties": {"id": {"type": "string"}}}
TOOLS = (
    ToolSpec("trace", "Return an artifact and its links.", ID_ONLY),
    ToolSpec("impact", "Return what a change affects.", ID_ONLY),
)
OLLAMA = {
    "DTC_LLM_MODE": "live",
    "DTC_MODEL": "qwen3:8b",
    "DTC_BASE_URL": "http://localhost:11434/v1",
    "DTC_REASONING_EFFORT": "none",
    "DTC_TIMEOUT": "900",
}


class FakeSession:
    """Calls each SDK tool handler once, as the runtime would, then returns the final assistant message."""

    def __init__(self, options, calls, served=()):
        self.options = options
        self.calls = calls
        self.results = []
        self.served = served
        self.listeners = []

    def on(self, handler):
        self.listeners.append(handler)
        return lambda: self.listeners.remove(handler)

    def emit_usage(self, model):
        event = SimpleNamespace(type=SessionEventType.ASSISTANT_USAGE, data=SimpleNamespace(model=model))
        for listener in self.listeners:
            listener(event)

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    async def send_and_wait(self, prompt, timeout):
        self.prompt, self.timeout = prompt, timeout
        for tool, arguments in zip(self.options["tools"], self.calls, strict=False):
            self.results.append(tool.handler(SimpleNamespace(arguments=arguments)))
        for model in self.served:
            self.emit_usage(model)
        return SimpleNamespace(data=SimpleNamespace(content="GPCA-R04 is verified by GPCA-T05."))


class FakeClient:
    def __init__(self, calls=(), served=()):
        self.calls = calls
        self.served = served
        self.sessions = []

    def __call__(self):
        return self

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    async def create_session(self, **options):
        self.sessions.append(FakeSession(options, self.calls, self.served))
        return self.sessions[-1]


def invoke_echo(log):
    def invoke(name, arguments):
        log.append((name, dict(arguments)))
        if arguments.get("id") == "GPCA-R99":
            return {"error": "unknown identifier GPCA-R99"}
        return {"id": arguments["id"]}

    return invoke


def test_only_our_tools_are_available_as_custom_tools():
    options = LiveModel("m").session_options("system", TOOLS, invoke_echo([]))
    assert options["available_tools"] == ["custom:trace", "custom:impact"]
    assert [tool.name for tool in options["tools"]] == ["trace", "impact"]
    assert [tool.parameters for tool in options["tools"]] == [dict(spec.parameters) for spec in TOOLS]


def test_every_permission_request_is_refused():
    options = LiveModel("m").session_options("system", TOOLS, invoke_echo([]))
    assert options["on_permission_request"] is deny_every_permission
    decision = deny_every_permission(SimpleNamespace(kind="shell", full_command_text="dir"), {"session_id": "s"})
    assert (decision.kind, decision.feedback) == ("reject", NO_PERMISSION)
    assert all(tool.skip_permission for tool in options["tools"])


def test_the_system_message_of_the_sdk_is_replaced_by_the_agent_one():
    options = LiveModel("m").session_options("Answer only from tool results.", TOOLS, invoke_echo([]))
    assert options["system_message"] == {"mode": "replace", "content": "Answer only from tool results."}


def test_model_and_provider_come_from_the_environment():
    model = LiveModel.from_environment({**OLLAMA, "DTC_API_KEY": "test-key"})
    options = model.session_options("system", TOOLS, invoke_echo([]))
    assert options["model"] == "qwen3:8b"
    assert options["provider"] == {
        "type": "openai",
        "base_url": "http://localhost:11434/v1",
        "wire_api": "completions",
        "api_key": "test-key",
    }
    assert options["reasoning_effort"] == "none"
    assert model.timeout == 900.0


def test_without_endpoint_the_github_copilot_login_is_used():
    model = LiveModel.from_environment({"DTC_MODEL": "gpt-test"})
    options = model.session_options("system", TOOLS, invoke_echo([]))
    assert "provider" not in options and "reasoning_effort" not in options
    assert model.timeout == DEFAULT_TIMEOUT


@pytest.mark.parametrize(
    "env", [{"DTC_LLM_MODE": "live"}, {**OLLAMA, "DTC_TIMEOUT": "ten"}, {"DTC_LLM_MODE": "offline"}]
)
def test_a_missing_or_invalid_setting_is_refused(env):
    with pytest.raises(ConfigurationError):
        model_from_environment(env)


def test_the_mode_setting_chooses_the_provider(tmp_path):
    assert isinstance(model_from_environment({"DTC_REPLAY_DIR": str(tmp_path)}), ReplayModel)
    assert isinstance(model_from_environment(OLLAMA), LiveModel)


def test_a_turn_runs_the_tool_calls_through_the_agent_and_returns_the_answer():
    client, log = FakeClient(calls=[{"id": "GPCA-R04"}, {"id": "GPCA-R99"}]), []
    model = LiveModel.from_environment(OLLAMA, client_factory=client)
    text = asyncio.run(model.run("Which test cases verify GPCA-R04?", "system", TOOLS, invoke_echo(log)))
    session = client.sessions[0]
    assert text == "GPCA-R04 is verified by GPCA-T05."
    assert (session.prompt, session.timeout) == ("Which test cases verify GPCA-R04?", 900.0)
    assert log == [("trace", {"id": "GPCA-R04"}), ("impact", {"id": "GPCA-R99"})]
    accepted, refused = session.results
    assert (accepted.result_type, accepted.text_result_for_llm) == ("success", '{"id": "GPCA-R04"}')
    assert (refused.result_type, refused.error) == ("failure", "unknown identifier GPCA-R99")


def test_no_final_message_gives_an_empty_answer():
    class Silent(FakeSession):
        async def send_and_wait(self, prompt, timeout):
            return None

    class Client(FakeClient):
        async def create_session(self, **options):
            return Silent(options, ())

    assert asyncio.run(LiveModel("m", client_factory=Client()).run("q", "s", TOOLS, invoke_echo([]))) == ""


def test_the_models_that_served_the_turn_are_kept_in_order_without_repetition():
    client = FakeClient(served=("mai-code-2-flash", "other-model", "mai-code-2-flash"))
    model = LiveModel("auto", client_factory=client)
    asyncio.run(model.run("q", "s", TOOLS, invoke_echo([])))
    assert model.served_models == ("mai-code-2-flash", "other-model")
    client.served = ()
    asyncio.run(model.run("q", "s", TOOLS, invoke_echo([])))
    assert model.served_models == ()
