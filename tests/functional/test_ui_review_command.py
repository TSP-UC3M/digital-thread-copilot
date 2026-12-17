"""Functional test of the chat command `/review` (version 2, plan step X18) with a scripted fake model.

The handlers of the web chat run on the working copy of `dtc serve`, as `dtc serve` wires them, with a scripted
model in place of the replay (no review is recorded). Chainlit itself is replaced by a recorder of what the chat
would send to the page, since a scripted model cannot be given to the server process of `test_ui_web_chat.py`.
The engineer confirms a drafted test case, then types `/review` alone: the chat shows the change of the working
copy, reviews it with the profile `review` and shows the report; nothing more is written.
"""

import asyncio
import hashlib
from pathlib import Path
from types import SimpleNamespace

import pytest

from digital_thread_copilot.__main__ import GPCA, CaseStudyCopy
from digital_thread_copilot.copilot.agent import IDENTIFIER, NO_SUPPORTING_ARTIFACT
from digital_thread_copilot.ui import chat, render

pytestmark = pytest.mark.functional


def digest(folder: Path) -> str:
    sha = hashlib.sha256()
    for path in sorted(p for p in folder.rglob("*") if p.is_file() and "__pycache__" not in p.parts):
        sha.update(str(path.relative_to(folder)).encode("utf-8"))
        sha.update(path.read_bytes())
    return sha.hexdigest()


class ReviewModel:
    """Calls `change_review` with the identifiers of the question, then cites what the tool returned."""

    name = "scripted"

    async def run(self, question, system, tools, invoke):
        if "change_review" not in {spec.name for spec in tools}:
            return NO_SUPPORTING_ARTIFACT
        result = invoke("change_review", {"changed": list(dict.fromkeys(IDENTIFIER.findall(question)))})
        if "error" in result:
            return NO_SUPPORTING_ARTIFACT
        changed = ", ".join(change["id"] for change in result["changes"])
        return f"{changed} changed: re-run {', '.join(result['test_cases_to_rerun']) or 'no test case'}."


class Page:
    """What the chat sends to the page: messages, error messages and tool steps, in order."""

    def __init__(self) -> None:
        self.sent: list[tuple[str, str]] = []
        page = self

        class Message:
            kind = "message"

            def __init__(self, content: str, elements=(), author: str = "") -> None:
                self.content = content

            async def send(self):
                page.sent.append((self.kind, self.content))
                return self

        class ErrorMessage(Message):
            kind = "error"

        class Step:
            def __init__(self, name: str, **_) -> None:
                self.name = name

            async def __aenter__(self):
                return self

            async def __aexit__(self, *exc):
                page.sent.append(("step", self.name))

        self.cl = SimpleNamespace(Message=Message, ErrorMessage=ErrorMessage, Step=Step, Image=SimpleNamespace)

    def of(self, kind: str) -> list[str]:
        return [content for sent_kind, content in self.sent if sent_kind == kind]


@pytest.fixture
def page(monkeypatch, tmp_path):
    workspace = CaseStudyCopy(tmp_path / "gpca", ReviewModel())
    recorder = Page()
    monkeypatch.setattr(chat, "cl", recorder.cl)
    monkeypatch.setattr(chat, "_ask", workspace.ask)
    monkeypatch.setattr(chat, "_workspace", workspace)
    recorder.workspace = workspace
    return recorder


def send(text: str) -> None:
    asyncio.run(chat.on_message(SimpleNamespace(content=text)))


@pytest.mark.req("FR-UI-01")
def test_review_alone_reviews_the_test_case_written_to_the_working_copy(page):
    before = digest(GPCA)
    send("/review")
    assert page.of("message") == [render.working_copy_text(page.workspace.review_changes())]
    assert page.of("message")[0].endswith(render.NO_CHANGE)

    assert page.workspace.decide(page.workspace.draft("GPCA-R12"), confirmed=True)
    written = digest(page.workspace.folder)
    page.sent.clear()
    send("/review")

    changes, answer = page.of("message")
    assert "- Added: " + render.linked("GPCA-T13") in changes
    assert changes.endswith(f"Reviewing {render.linked('GPCA-T13')}.")
    assert page.of("step") == ["change_review GPCA-T13: 1 test case to re-run, 0 requirements without test"]
    assert answer.startswith(f"{render.linked('GPCA-T13')} changed: re-run {render.linked('GPCA-T13')}.")
    assert f"- {render.linked('GPCA-T13')} (test case) affects:" in answer
    assert f"    - Requirements: {render.linked('GPCA-R12')}" in answer
    assert f"**Test cases to re-run:** {render.linked('GPCA-T13')}" in answer
    assert answer.endswith("**Requirements left without a test:** none")
    assert digest(page.workspace.folder) == written, "a review writes nothing"
    assert digest(GPCA) == before, "data/gpca is never written"


def test_review_of_named_artifacts_and_of_an_unknown_one(page):
    send("/review GPCA-ME04 GPCA-R12")

    [answer] = page.of("message")
    assert f"- {render.linked('GPCA-R12')} (requirement) affects:" in answer
    assert f"- {render.linked('GPCA-R12')}" in answer.split("**Requirements left without a test:**")[1]
    page.sent.clear()

    send("/review GPCA-R99")

    [answer] = page.of("message")
    assert answer.startswith(NO_SUPPORTING_ARTIFACT) and "**Change review**" not in answer
    assert page.of("step") == ["change_review GPCA-R99: refused"]


def test_review_without_a_working_copy_or_a_recording_is_explained(page, monkeypatch):
    async def no_recording(changed):
        raise LookupError("no recording for the question in /srv/app/tests/fixtures/replay")

    monkeypatch.setattr(page.workspace, "ask_review", no_recording)
    send("/review GPCA-R12")
    assert page.of("error") == [render.NO_REVIEW_RECORDING]

    monkeypatch.setattr(chat, "_workspace", None)
    send("/review GPCA-R12")
    assert page.of("error")[-1] == render.NO_WORKSPACE
