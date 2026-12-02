"""Replay of recorded turns, for CI and the demonstration only (ADR-0010, decision T11).

A recording is one JSON file per question, written from a live run and never edited by hand. Replaying it
runs the recorded tool calls again through the agent, so the evidence of the answer comes from the real tools
of the current graph, then returns the recorded answer. A recording made with another system message or other
tools (name, description, input schema) is refused: it is stale and must be recorded again (ADR-0010).
Replayed answers are never measured (evaluation protocol).
"""

import hashlib
import json
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from digital_thread_copilot.copilot.ports import Answer, Invoke, ToolSpec

FORMAT = "dtc-replay/1"


class ReplayError(LookupError):
    """No usable recording for a question."""


def fingerprint(system: str, tools: Sequence[ToolSpec]) -> str:
    """SHA-256 of the system message and of the tools as the model sees them, in sorted JSON.

    Stored in each recording: a change of the prompt, of a tool description or of an input schema makes the
    recording stale.
    """
    content = {
        "system": system,
        "tools": [
            {"name": spec.name, "description": spec.description, "parameters": spec.parameters}
            for spec in sorted(tools, key=lambda spec: spec.name)
        ],
    }
    return hashlib.sha256(json.dumps(content, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def _key(question: str) -> str:
    return " ".join(question.split())


class ReplayModel:
    """Serves the recorded turns of a folder, one JSON file per question."""

    name = "replay"

    def __init__(self, directory: Path) -> None:
        self.directory = Path(directory)
        self.recordings: dict[str, dict[str, Any]] = {}
        for path in sorted(self.directory.glob("*.json")):
            recording = json.loads(path.read_text(encoding="utf-8"))
            if recording.get("format") != FORMAT:
                raise ReplayError(f"{path.name}: not a recording of format {FORMAT}")
            self.recordings[_key(recording["question"])] = recording

    async def run(self, question: str, system: str, tools: Sequence[ToolSpec], invoke: Invoke) -> str:
        recording = self.recordings.get(_key(question))
        if recording is None:
            raise ReplayError(f"no recording for the question {question!r} in {self.directory}")
        if recording.get("fingerprint_sha256") != fingerprint(system, tools):
            raise ReplayError(
                f"the recording of {question!r} was made with another system message or other tools: record it again"
            )
        names = {spec.name for spec in tools}
        for tool_call in recording["tool_calls"]:
            if tool_call["name"] not in names:
                raise ReplayError(f"the recording of {question!r} calls {tool_call['name']!r}, not available here")
            invoke(tool_call["name"], tool_call["arguments"])
        return recording["answer"]


def recording_of(answer: Answer, system: str, tools: Sequence[ToolSpec], metadata: Mapping[str, str]) -> dict[str, Any]:
    """The recording of a live answer: question, tool calls with their arguments, answer text, provenance."""
    return {
        "format": FORMAT,
        "recorded_at": datetime.now(UTC).isoformat(timespec="seconds"),
        **dict(metadata),
        "fingerprint_sha256": fingerprint(system, tools),
        "question": answer.question,
        "tool_calls": [{"name": call.name, "arguments": call.arguments} for call in answer.tool_calls],
        "answer": answer.text,
    }


def save(recording: Mapping[str, Any], path: Path) -> None:
    """Write a recording as UTF-8 JSON with a final newline."""
    path.write_text(json.dumps(recording, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
