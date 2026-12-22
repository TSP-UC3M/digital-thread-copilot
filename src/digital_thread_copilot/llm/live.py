"""Live model through the GitHub Copilot SDK (ADR-0002, ADR-0010).

Each turn opens one SDK session restricted to our tools (`available_tools` lists `custom:<name>` only, so no
built-in tool of the SDK is available), with the system message of the agent in place of the SDK's own
(mode `replace`). Our tools are read-only and need no permission (`skip_permission`); every permission request
is refused, a second barrier behind `available_tools`. The model and the provider come from the environment
(`llm` module documentation).

The SDK reports the model that served each call (event `assistant.usage`): with the model `auto` of GitHub
Copilot (the only choice on the Free and Student plans), it is the model chosen by Copilot. `served_models` keeps
the models of the last turn, so that a recording names the model that really answered (plan step H7).
"""

import json
from collections.abc import Callable, Mapping, Sequence
from typing import Any

from copilot import CopilotClient, Tool, ToolResult
from copilot.generated.rpc import PermissionDecisionReject
from copilot.generated.session_events import SessionEventType

from digital_thread_copilot.copilot.ports import Invoke, ToolSpec, signal_step

DEFAULT_TIMEOUT = 600.0
"""The SDK waits 60 s by default (spike H0), too short for a local model on a CPU."""


NO_PERMISSION = "This copilot grants no permission: only its own read-only tools are available."


def deny_every_permission(request: Any, invocation: Any) -> PermissionDecisionReject:
    """Permission handler of the session: refuses every request (file, shell, URL, built-in tool)."""
    return PermissionDecisionReject(feedback=NO_PERMISSION)


class LiveModel:
    """A model reached through the GitHub Copilot SDK."""

    def __init__(
        self,
        model: str,
        provider: Mapping[str, str] | None = None,
        *,
        reasoning_effort: str | None = None,
        timeout: float = DEFAULT_TIMEOUT,
        client_factory: Callable[[], Any] = CopilotClient,
    ) -> None:
        self.name = model
        self.provider = dict(provider) if provider else None
        self.reasoning_effort = reasoning_effort
        self.timeout = timeout
        self._client_factory = client_factory
        self.served_models: tuple[str, ...] = ()
        """Models that served the last turn, in order of first use, as reported by the SDK."""

    @classmethod
    def from_environment(cls, env: Mapping[str, str], **kwargs: Any) -> "LiveModel":
        from digital_thread_copilot.llm import ConfigurationError

        model = env.get("DTC_MODEL")
        if not model:
            raise ConfigurationError("DTC_MODEL is required in live mode")
        provider = None
        if env.get("DTC_BASE_URL"):
            provider = {
                "type": env.get("DTC_PROVIDER_TYPE", "openai"),
                "base_url": env["DTC_BASE_URL"],
                "wire_api": env.get("DTC_WIRE_API", "completions"),
            }
            if env.get("DTC_API_KEY"):
                provider["api_key"] = env["DTC_API_KEY"]
        try:
            timeout = float(env.get("DTC_TIMEOUT", DEFAULT_TIMEOUT))
        except ValueError as error:
            raise ConfigurationError(f"DTC_TIMEOUT must be a number of seconds: {error}") from error
        return cls(model, provider, reasoning_effort=env.get("DTC_REASONING_EFFORT") or None, timeout=timeout, **kwargs)

    def session_options(self, system: str, tools: Sequence[ToolSpec], invoke: Invoke) -> dict[str, Any]:
        """Arguments of `create_session` for one turn."""
        options: dict[str, Any] = {
            "on_permission_request": deny_every_permission,
            "model": self.name,
            "tools": [_sdk_tool(spec, invoke) for spec in tools],
            "available_tools": [f"custom:{spec.name}" for spec in tools],
            "system_message": {"mode": "replace", "content": system},
        }
        if self.provider:
            options["provider"] = dict(self.provider)
        if self.reasoning_effort:
            options["reasoning_effort"] = self.reasoning_effort
        return options

    async def run(self, question: str, system: str, tools: Sequence[ToolSpec], invoke: Invoke) -> str:
        options = self.session_options(system, tools, invoke)
        served: list[str] = []

        def keep_served_model(event: Any) -> None:
            if event.type == SessionEventType.ASSISTANT_USAGE and event.data.model:
                served.append(event.data.model)

        async with self._client_factory() as client, await client.create_session(**options) as session:
            session.on(keep_served_model)
            session.on(step_listener(invoke))
            event = await session.send_and_wait(question, timeout=self.timeout)
        self.served_models = tuple(dict.fromkeys(served))
        return "" if event is None else str(getattr(event.data, "content", "") or "")


def step_listener(invoke: Invoke) -> Callable[[Any], None]:
    """Listener of the session events that signals each model call to the agent.

    The SDK sends `assistant.turn_start` before each call of the model, so before the tools that this call asks
    for, and after the results of the previous tools.
    """

    def listen(event: Any) -> None:
        kind = getattr(event, "type", None)
        if getattr(kind, "value", kind) == SessionEventType.ASSISTANT_TURN_START.value:
            signal_step(invoke)

    return listen


def _sdk_tool(spec: ToolSpec, invoke: Invoke) -> Tool:
    def handler(invocation: Any) -> ToolResult:
        result = invoke(spec.name, invocation.arguments if invocation.arguments is not None else {})
        text = json.dumps(result, ensure_ascii=False)
        if "error" in result:
            return ToolResult(text_result_for_llm=text, result_type="failure", error=str(result["error"]))
        return ToolResult(text_result_for_llm=text)

    return Tool(
        name=spec.name,
        description=spec.description,
        parameters=dict(spec.parameters),
        handler=handler,
        skip_permission=True,
        idempotent=True,
    )
