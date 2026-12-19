"""Replay of recorded turns, for CI and the demonstration only (ADR-0010, decision T11).

A recording is one JSON file per question, written from a live run and never edited by hand. Replaying it
runs the recorded tool calls again through the agent, so the evidence of the answer comes from the real tools
of the current graph, then returns the recorded answer. A recording made with another system message or other
tools (name, description, input schema) is refused: it is stale and must be recorded again (ADR-0010).
A folder may hold several recordings of the same question made with different system messages or tools, for
example by the agent without a profile and by the profile `copilot` of the web chat (plan step R2-REC): the one
whose fingerprint matches is replayed. Two recordings of a question with the same fingerprint are refused.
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
    """Serves the recorded turns of a folder, one JSON file per question and fingerprint."""

    name = "replay"

    def __init__(self, directory: Path) -> None:
        self.directory = Path(directory)
        self.recordings: dict[str, dict[str, dict[str, Any]]] = {}
        """Recordings by question (spaces normalised), then by fingerprint."""
        for path in sorted(self.directory.glob("*.json")):
            recording = json.loads(path.read_text(encoding="utf-8"))
            if recording.get("format") != FORMAT:
                raise ReplayError(f"{path.name}: not a recording of format {FORMAT}")
            by_fingerprint = self.recordings.setdefault(_key(recording["question"]), {})
            recorded = recording.get("fingerprint_sha256", "")
            if recorded in by_fingerprint:
                raise ReplayError(
                    f"{path.name}: a second recording of {recording['question']!r} with the same fingerprint"
                )
            by_fingerprint[recorded] = recording

    async def run(self, question: str, system: str, tools: Sequence[ToolSpec], invoke: Invoke) -> str:
        by_fingerprint = self.recordings.get(_key(question))
        if not by_fingerprint:
            raise ReplayError(f"no recording for the question {question!r} in {self.directory}")
        recording = by_fingerprint.get(fingerprint(system, tools))
        if recording is None:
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
