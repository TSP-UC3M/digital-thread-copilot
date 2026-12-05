"""Functional test of the web chat (plan step H8, FR-UI-01): one question in the chat, one answer with identifiers.

The command `dtc serve` runs as a separate process, in replay mode (no credential). The test plays the part of the
browser page: it opens the Socket.IO connection of the Chainlit front end, sends one question as the page does, and
reads the messages the page would display. It drives the same server protocol as the page, without rendering it.
A step arrives in two events, `new_message` when it opens and `update_message` with its output when it closes: the test
keeps the last state of each step.
"""

import asyncio
import json
import os
import socket
import subprocess
import sys
import time
import urllib.request
import uuid
from datetime import UTC, datetime

import pytest
import socketio

from digital_thread_copilot.ui import render

pytestmark = pytest.mark.functional

QUESTION = "Component GPCA-ME09: which requirements is it responsible for?"
EXPECTED = ("GPCA-R03", "GPCA-R06", "GPCA-R07")
UNRECORDED = "Which colour is the casing of the pump?"
START_TIMEOUT = 120
ANSWER_TIMEOUT = 60
SETTLE = 1.0


def free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def wait_until_served(url: str, process: subprocess.Popen) -> None:
    deadline = time.monotonic() + START_TIMEOUT
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise AssertionError(f"dtc serve stopped with code {process.returncode}")
        try:
            with urllib.request.urlopen(url, timeout=2) as response:
                if response.status == 200:
                    return
        except OSError:
            time.sleep(0.5)
    raise AssertionError(f"the web chat did not answer on {url} within {START_TIMEOUT} s")


@pytest.fixture(scope="module")
def web_chat(tmp_path_factory):
    port = free_port()
    chat_root = tmp_path_factory.mktemp("chat")
    environment = {**os.environ, "DTC_LLM_MODE": "replay", "DTC_UI_ROOT": str(chat_root)}
    environment.pop("DTC_REPLAY_DIR", None)
    process = subprocess.Popen(
        [sys.executable, "-m", "digital_thread_copilot", "serve", "--port", str(port)],
        env=environment,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        url = f"http://127.0.0.1:{port}"
        wait_until_served(url + "/", process)
        yield url
    finally:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()


async def ask(url: str, question: str) -> list[dict]:
    """Send one question as the page does; return the last state of each message and step, in order of arrival."""
    received: dict[str, dict] = {}
    answered = asyncio.Event()
    client = socketio.AsyncClient()

    def keep(step: dict) -> None:
        received[step["id"]] = {**received.get(step["id"], {}), **step}
        if step.get("type") == "assistant_message":
            answered.set()

    @client.on("new_message")
    async def new_message(step):
        keep(step)

    @client.on("update_message")
    async def update_message(step):
        keep(step)

    @client.on("element")
    async def element(item):
        received[item["id"]] = {**item, "type": f"element-{item.get('type')}"}

    await client.connect(
        url,
        socketio_path="/ws/socket.io",
        transports=["websocket"],
        auth={"sessionId": str(uuid.uuid4()), "clientType": "webapp"},
    )
    try:
        await client.emit("connection_successful")
        message = {
            "id": str(uuid.uuid4()),
            "name": "User",
            "type": "user_message",
            "output": question,
            "createdAt": datetime.now(UTC).isoformat(),
        }
        await client.emit("client_message", {"message": message, "fileReferences": None})
        await asyncio.wait_for(answered.wait(), ANSWER_TIMEOUT)
        await asyncio.sleep(SETTLE)  # the elements of a message are sent just after it
    finally:
        await client.disconnect()
    return list(received.values())


def settings(url: str) -> dict:
    """The settings the page reads when it opens: suggested questions and features."""
    with urllib.request.urlopen(url + "/project/settings?language=en-US", timeout=10) as response:
        return json.load(response)


@pytest.mark.req("FR-UI-01")
def test_web_chat_answers_with_artifact_identifiers(web_chat):
    received = asyncio.run(ask(web_chat, QUESTION))

    answers = [step["output"] for step in received if step.get("type") == "assistant_message"]
    assert len(answers) == 1
    for identifier in EXPECTED:
        assert identifier in answers[0]
    assert "Cited artifacts" in answers[0]
    assert f"[GPCA-R03]({render.artifact_url('GPCA-R03')})" in answers[0], "identifiers link to the artifacts page"
    assert "**Trace**" in answers[0] and "GPCA-ME09" in answers[0].split("**Trace**", 1)[1]

    tool_steps = [step for step in received if step.get("type") == "tool"]
    assert tool_steps, "the steps of the agent (tool calls) are shown before the answer"
    assert all(not step.get("isError") for step in tool_steps)
    assert all(step.get("output") and step.get("language") == "json" for step in tool_steps), "results are shown"
    assert any("GPCA-R03" in step["output"] for step in tool_steps), "the cited identifier comes from a tool result"
    assert any(step.get("name", "").startswith("trace GPCA-ME09: ") for step in tool_steps), "the step says what it did"


@pytest.mark.req("FR-UI-02")
def test_web_chat_attaches_the_picture_of_the_subgraph(web_chat):
    received = asyncio.run(ask(web_chat, QUESTION))

    answer = next(step for step in received if step.get("type") == "assistant_message")
    pictures = [item for item in received if item.get("type") == "element-image"]
    assert len(pictures) == 1, "one picture of the subgraph under the answer"
    assert pictures[0]["mime"] == "image/svg+xml" and pictures[0]["display"] == "inline"
    assert pictures[0]["forId"] == answer["id"]


@pytest.mark.req("FR-UI-01")
def test_web_chat_suggests_the_scenario_and_takes_no_file(web_chat):
    page = settings(web_chat)

    assert QUESTION in [starter["message"] for starter in page["starters"]]
    assert not page["features"]["spontaneous_file_upload"]["enabled"]


def test_web_chat_serves_the_logo_and_the_theme(web_chat):
    with urllib.request.urlopen(web_chat + "/logo?theme=light", timeout=10) as response:
        assert b"Digital thread copilot" in response.read(), "the logo of the copilot, not the one of Chainlit"
    with urllib.request.urlopen(web_chat + "/public/theme.json", timeout=10) as response:
        assert set(json.load(response)["variables"]) == {"light", "dark"}
    with urllib.request.urlopen(web_chat + "/", timeout=10) as response:
        assert "window.theme = " in response.read().decode("utf-8"), "the page applies the theme"


@pytest.mark.req("FR-UI-01")
def test_web_chat_explains_a_question_without_recording_and_keeps_serving(web_chat):
    received = asyncio.run(ask(web_chat, UNRECORDED))

    errors = [step for step in received if step.get("type") == "assistant_message"]
    assert len(errors) == 1 and errors[0].get("isError")
    assert "suggested questions" in errors[0]["output"]
    assert "replay" in errors[0]["output"] and os.sep + "tests" + os.sep not in errors[0]["output"], "no server path"
    assert not [step for step in received if step.get("type") == "tool"]

    answers = [
        step["output"] for step in asyncio.run(ask(web_chat, QUESTION)) if step.get("type") == "assistant_message"
    ]
    assert all(identifier in answers[0] for identifier in EXPECTED), "the server still answers after an error"
