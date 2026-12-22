"""Evaluation harness: the frozen questions in configurations C, R1 and R2 (plan step I2, FR-EVAL-01).

Sections 3, 4 and 9 of docs/evaluation-protocol.md. One command runs every question of eval/questions.yaml in
the three configurations, 3 times each, in an order drawn at random with a recorded seed, each run in a new
session of the model, and writes one run file in the format read by eval/analysis.py (`dtc-eval-runs/1`):

    python eval/run.py --out eval/runs/measurement.json

Identifiers written in the question are neutral in the metrics (eval/metrics.py).

- C: the copilot behind the guardrail (plan step H3). Recall, precision and hallucination rate on the raw
  answer of the agent (its first turn), precision and hallucination rate again on the answer given to the
  user; the time runs to the answer given to the user, retry of the guardrail included.
- R1: the same model with the question alone, no tool.
- R2: the same model, no tool, the four files of the case study in the system message.

The model comes from the settings of the copilot (`DTC_*`, see src/digital_thread_copilot/llm/__init__.py).
Only a live model gives measurements; with any other model the file is marked fictitious. With a local Ollama
server (`DTC_BASE_URL`), the harness reads the version of the server and the digests and context length of
the model, and refuses to run when the context length is not `DTC_EXPECTED_CONTEXT` (default 24576), because
through its OpenAI-compatible endpoint Ollama would truncate the prompt of R2 without any error, or when the API
is not `responses` (`DTC_WIRE_API`), because the SDK passes the reasoning setting only through that API.

The file is written after every complete run, in one replacement of the file, so a run cut in the middle is
never stored: the same command run again skips the stored runs by their identifier (question, configuration,
repetition) and runs the others, the interrupted one included. Only a failure of the infrastructure (connection,
timeout, error of the Ollama server or of the SDK) is run again, once, and listed in `deviations`; a second
failure stops the command, which can then be resumed. A wrong or empty answer of the model is never run again:
it is a measured failure. Any other error stops the command at once. Each turn of the model waits at most
1200 s (`TIMEOUT`), recorded in the file.

Each run also stores what section 9 of the protocol asks for the audit (answers, cited identifiers, turns and
tool calls, date, token usage reported by the SDK); eval/analysis.py ignores these fields.

Replication (ADR-0015, optional, reported apart, never in the verdict): without `DTC_BASE_URL` the model is reached
through the GitHub Copilot login of the machine. With a Copilot Free or Student plan, only the model `auto` is
available, chosen by Copilot; the models that served each run are recorded from the SDK (`served_models`, per run
and for the file), and the file is marked `--purpose replication`. `--limit` stops after a number of new runs, so
that the quota can be checked before the same command resumes:

    python eval/run.py --out eval/runs/replication-copilot-auto.json --purpose replication --limit 20

Held-out questions (version 2, plan step A5): `--question-set heldout` runs eval/questions-heldout.yaml instead,
frozen by its SHA-256 (`HELDOUT_SHA256`) rather than by a git tag; the file and its freeze are recorded in the run
file, and a run file is never resumed with the other set:

    python eval/run.py --question-set heldout --out eval/runs/v2-heldout.json

Another case study (version 2, plan step B1): `--case-study <folder>` builds the graph of C and the text of R2 from
that folder (default `data/gpca`, as at v1.0.0); `--question-set xl` runs eval/questions-xl.yaml, frozen by its
SHA-256 (`XL_SHA256`), on `data/gpca-xl` (plan step B5). When the text of the artifacts does not fit in the context
of the model of R2, the harness cuts it itself (decision DP-B2 (a), docs/evaluation/v2-scale-protocol.md, section
4): every file keeps the same share of its text, from its start to the end of a line, with one line saying how
much was left out, so that the prompt plus a fixed room for the question and the answer fits in the context. The
cut is the same at every run and is recorded in the run file (`r2_text`). It never applies to `data/gpca`, whose
text fits:

    python eval/run.py --question-set xl --out eval/runs/v2-scale.json

Repetitions (version 3, plan step V3-2): `--repetitions` takes one number for every configuration, as before, or one
number for each, recorded in `selection` of the run file:

    python eval/run.py --repetitions C=5,R1=3,R2=5 --out eval/runs/replication.json

Large thread (version 3, plan step V3-L): `--question-set dev-plant` runs the development questions of
eval/questions-dev-plant.yaml on `data/plant-1008`, with the purpose `check` only: they are not frozen and never enter
a result. A hosted model does not report its context: `--r2-context` gives the number of tokens to which the text of R2
is cut, recorded in the run file; without it the text is not cut:

    python eval/run.py --question-set dev-plant --purpose check --r2-context 128000 --out dev.json

The measured questions of version 3 are the sets `v3-gpca`, `v3-car`, `v3-plant-240` and `v3-plant`, each frozen by
the SHA-256 of its file (`V3_SHA256`) and run on its own case study (docs/evaluation/v3-protocol.md).

On another case study than the pump, the example identifiers of the messages of R1 and R2 take its prefix.
"""

import argparse
import asyncio
import hashlib
import importlib.util
import json
import os
import random
import re
import subprocess
import sys
import time
import urllib.request
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from typing import Any

import rdflib
import yaml

from digital_thread_copilot.copilot.agent import (
    LLM_ONLY,
    LLM_ONLY_SYSTEM_MESSAGE,
    NO_SUPPORTING_ARTIFACT,
    Agent,
    cited_identifiers,
    repository_pattern,
)
from digital_thread_copilot.copilot.guardrail import Guardrail
from digital_thread_copilot.copilot.ports import Answer, Invoke, Model, ToolSpec
from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.core.tools.artifacts import identifiers
from digital_thread_copilot.ingest.model import ModelAdapter
from digital_thread_copilot.ingest.pipeline import Source, ingest
from digital_thread_copilot.ingest.requirements import RequirementsAdapter
from digital_thread_copilot.ingest.test_cases import JUnitResultsAdapter, TestCasesAdapter
from digital_thread_copilot.llm import model_from_environment
from digital_thread_copilot.llm.live import LiveModel, step_listener

ROOT = Path(__file__).resolve().parents[1]
GPCA = ROOT / "data" / "gpca"
QUESTIONS = ROOT / "eval" / "questions.yaml"
MODELFILE = ROOT / "eval" / "Modelfile"
FORMAT = "dtc-eval-runs/1"
CONFIGURATIONS = ("C", "R1", "R2")
REPETITIONS = 3
FREEZE_TAG = "eval-questions-v1"
HELDOUT = ROOT / "eval" / "questions-heldout.yaml"
HELDOUT_SHA256 = "049382ceb169cc610b5cf2e41fa254b739fb3849e1923750e4bea7c309168a3c"
"""SHA-256 of eval/questions-heldout.yaml (LF line ends) frozen by plan step A4 before any run of version 2."""
XL = ROOT / "eval" / "questions-xl.yaml"
XL_SHA256 = "cbfbad7d11fd9fcbb02df8769ff3ae2c693ac783bb6ec4586906f5da5a4e8445"
"""SHA-256 of eval/questions-xl.yaml (LF line ends) frozen by plan step B5 before any run on data/gpca-xl."""
DEV_PLANT = ROOT / "eval" / "questions-dev-plant.yaml"
QUESTION_SETS = {"frozen": QUESTIONS, "heldout": HELDOUT, "xl": XL, "dev-plant": DEV_PLANT}
"""Question files the harness can run: the 20 frozen questions (default), the held-out questions of version 2, the
questions of the grown case study of scenario B, or the development questions on the large thread (version 3)."""
DEVELOPMENT_SETS = ("dev-plant",)
"""Question sets that are not frozen: accepted with the purpose `check` only."""
V3_SHA256 = {
    "v3-gpca": "7bb55f596cbc8b6281b1dabf1465da65709c2030ca6f2880c71128d8fb43c987",
    "v3-car": "8093ebc4853ec5003a1827dec973a061c027d38df712e1531d53f7ac1068b4cb",
    "v3-plant-240": "14b10ba55dc4ba0437fd6e016ba0ef0e4e5ef2132a57a863490f35e87ebf2a9e",
    "v3-plant": "35ceb6f902683c2cad8d22c2022546bc9169fa2988b73b0f6dae3f2ae04f5e03",
}
"""SHA-256 of the question files of version 3 (LF line ends), frozen before any measured run of version 3."""
QUESTION_SETS |= {name: ROOT / "eval" / f"questions-{name}.yaml" for name in V3_SHA256}
SHA256_SETS = ("heldout", "xl", *V3_SHA256)
"""Question sets frozen by the SHA-256 of their file instead of a git tag."""
CASE_STUDIES = {"frozen": "data/gpca", "heldout": "data/gpca", "xl": "data/gpca-xl", "dev-plant": "data/plant-1008"}
CASE_STUDIES |= {
    "v3-gpca": "data/gpca-xl",
    "v3-car": "data/car",
    "v3-plant-240": "data/plant-240",
    "v3-plant": "data/plant-1008",
}
"""Case study of each question set, when `--case-study` is not given."""
EXPECTED_CONTEXT = 24576
TIMEOUT = 1200.0
"""Seconds that one turn of the model may take (one `send_and_wait` of the SDK), fixed for every run."""
ARTIFACTS = (
    "data/gpca/requirements.yaml",
    "data/gpca/model/gpca.sysml",
    "data/gpca/tests/test-cases.yaml",
    "data/gpca/tests/results/results-2026-11-29.xml",
)
"""The text of all artifacts of the case study, given to configuration R2 (protocol, section 3)."""
R2_ANSWER_ROOM = 2048
"""Tokens of the context kept for the answer of R2 when its text is cut (largest answer of R2 at v1.0.0: 665)."""
R2_QUESTION_ROOM = 256
"""Tokens of the context kept for the question and the wrapping of the messages when the text of R2 is cut."""
R2_CHARS_PER_TOKEN = 3.0
"""Characters per token used to turn the room left in the context into characters (`--r2-chars-per-token`).

Below the about 3.5 measured on the text of data/gpca at v1.0.0 (26,734 characters plus the instructions gave
7,540 tokens), so that the cut text fits; scripts/thread_size.py measures the value of a case study with the
Ollama server.
"""

R2_SYSTEM_MESSAGE = (
    "You are an engineering assistant for a digital thread made of requirements, model elements and test "
    "cases. You have no tool: answer only from the artifacts given below, never from memory. Cite identifiers "
    "exactly as they are written in the artifacts, for example GPCA-R01, GPCA-ME01 or GPCA-T01. If the artifacts "
    f"do not support an answer, reply exactly: {NO_SUPPORTING_ARTIFACT} Do not modify files and do not run "
    "commands."
)
"""The system message of R1 (`LLM_ONLY_SYSTEM_MESSAGE`) with the artifacts in place of "no access to them"."""

WIRE_API = "responses"
"""API of the provider used by the SDK for the measured runs (setting `DTC_WIRE_API`).

Through the API `completions`, the SDK does not pass the reasoning setting to Ollama and Qwen3 reasons at every
call; through `responses`, `DTC_REASONING_EFFORT=none` reaches the model (check runs of 2026-12-03, decision of
Ferdinand Lacroix). The harness refuses another value for a live model served by Ollama.
"""


class HarnessError(RuntimeError):
    """The harness cannot run: wrong setup, inconsistent file to resume, or a run failed twice."""


def infrastructure_failure(error: BaseException) -> bool:
    """True for a failure of the infrastructure, never for an answer of the model (which raises nothing).

    Connection and timeout errors; errors of the SDK process and of its JSON-RPC link; a session error of the SDK,
    which carries the HTTP errors of the provider; a session closed or aborted before the answer.
    """
    if isinstance(error, (TimeoutError, OSError)):
        return True
    if type(error).__name__ in ("JsonRpcError", "ProcessExitedError"):
        return True
    if isinstance(error, RuntimeError) and str(error).startswith("Session "):
        return True
    return type(error) is Exception and str(error).startswith("Session error:")


def _module(name: str):
    """A sibling script of eval/ (the folder is not a package)."""
    spec = importlib.util.spec_from_file_location(f"eval_{name}", ROOT / "eval" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


metrics = _module("metrics")


# Case study


def artifact_paths(case_study: str = "data/gpca", root: Path = ROOT) -> tuple[str, ...]:
    """Requirements, model, test cases and results of a case study folder, relative to the root.

    `data/gpca` gives `ARTIFACTS`, the files of v1.0.0; another folder has one model in `model/` and one results
    file in `tests/results/` (`results-computed.xml` when there are several), as `data/gpca-xl`.
    """
    case_study = case_study.replace("\\", "/").strip("/")
    if case_study == "data/gpca":
        return ARTIFACTS
    folder = root / case_study
    models = sorted((folder / "model").glob("*.sysml"))
    results = sorted((folder / "tests" / "results").glob("*.xml"))
    if len(results) > 1:
        results = [path for path in results if path.name == "results-computed.xml"]
    if len(models) != 1 or len(results) != 1:
        raise HarnessError(f"{case_study}: expected one model in model/ and one results file in tests/results/")
    paths = [folder / "requirements.yaml", models[0], folder / "tests" / "test-cases.yaml", results[0]]
    missing = [path.name for path in paths if not path.exists()]
    if missing:
        raise HarnessError(f"{case_study}: missing {', '.join(missing)}")
    return tuple(path.relative_to(root).as_posix() for path in paths)


def r2_budget(context: int | None, chars_per_token: float = R2_CHARS_PER_TOKEN) -> int | None:
    """Characters of the system message of R2 that fit in the context with the rooms; None: no known context."""
    if not context:
        return None
    return int((context - R2_ANSWER_ROOM - R2_QUESTION_ROOM) * chars_per_token)


def with_prefix(message: str, prefix: str) -> str:
    """A system message whose example identifiers carry the prefix of the case study instead of GPCA."""
    return message.replace("GPCA-", f"{prefix}-")


def requirement_prefix(text: str) -> str:
    """Prefix of the identifiers of a requirement file (GPCA when it has none that can be read)."""
    match = re.search(r'\bid: *"?([A-Z][A-Z0-9]*)-R\d', text)
    return match[1] if match else "GPCA"


def _cut_line(kept: int, total: int) -> str:
    return (
        f"[cut by the harness: {total - kept} of the {total} characters of this file are left out to fit the context]"
    )


def r2_text(root: Path = ROOT, case_study: str = "data/gpca", budget: int | None = None) -> tuple[str, dict[str, Any]]:
    """System message of R2 (instructions, then each artifact file with its path) and what was kept of it.

    When the message is longer than `budget` characters, every file keeps the same share of its text, from its
    start to the end of a line, followed by one line saying how much was left out (decision DP-B2 (a)).
    """
    paths = artifact_paths(case_study, root)
    texts = [(root / path).read_text(encoding="utf-8").replace("\r\n", "\n").rstrip("\n") for path in paths]

    instructions = with_prefix(R2_SYSTEM_MESSAGE, requirement_prefix(texts[0]))

    def message(bodies: Sequence[str]) -> str:
        parts = [instructions, "", "Artifacts of the digital thread:"]
        for path, body in zip(paths, bodies, strict=True):
            parts += ["", f"File {path}:", "```", body, "```"]
        return "\n".join(parts)

    whole = message(texts)
    kept = [len(text) for text in texts]
    bodies = list(texts)
    if budget is not None and len(whole) > budget:
        frame = len(message([""] * len(texts))) + sum(len(_cut_line(n, n)) + 1 for n in kept)
        share = max(0, budget - frame) / sum(kept)
        for index, text in enumerate(texts):
            end = text.rfind("\n", 0, int(len(text) * share) + 1)
            end = max(end, 0)
            kept[index] = end
            bodies[index] = (text[:end] + "\n" if end else "") + _cut_line(end, len(text))
    result = message(bodies)
    record = {
        "case_study": case_study,
        "budget_chars": budget,
        "message_chars": len(result),
        "whole_chars": len(whole),
        "cut": result != whole,
        "files": [
            {"path": path, "chars": len(text), "kept_chars": n}
            for path, text, n in zip(paths, texts, kept, strict=True)
        ],
    }
    return result, record


def r2_system_message(root: Path = ROOT, case_study: str = "data/gpca") -> str:
    """System message of R2: instructions, then each artifact file with its path, never cut."""
    return r2_text(root, case_study)[0]


def build_repository(root: Path = ROOT, case_study: str = "data/gpca") -> GraphRepository:
    """The graph of the case study, built as the copilot builds it."""
    requirements, model, test_cases, results = (root / path for path in artifact_paths(case_study, root))
    folder = root / case_study
    repository = GraphRepository()
    sources = [
        Source(RequirementsAdapter(folder / "requirements.schema.json"), requirements),
        Source(ModelAdapter(), model),
        Source(TestCasesAdapter(folder / "tests" / "test-cases.schema.json"), test_cases),
        Source(JUnitResultsAdapter(), results),
    ]
    shapes = rdflib.Graph().parse(root / "shapes" / "digital-thread-shapes.ttl", format="turtle")
    ontology = rdflib.Graph().parse(root / "ontology" / "digital-thread.ttl", format="turtle")
    ingest(sources, repository, shapes, ontology)
    return repository


# Model


class MeteredModel:
    """A live model that also keeps the token usage and the reasoning text reported by the SDK for each call.

    Same session as `LiveModel.run` (same options, from `LiveModel.session_options`), with one listener of the
    session events. Information only: the analysis does not read these values.
    """

    def __init__(self, live: LiveModel, client_factory: Callable[[], Any] | None = None) -> None:
        if client_factory is None:
            from copilot import CopilotClient

            client_factory = CopilotClient
        self._live = live
        self._client_factory = client_factory
        self.name = live.name
        self.calls: list[dict] = []
        self.reasoning_chars = 0

    def reset(self) -> None:
        self.calls = []
        self.reasoning_chars = 0

    def observe(self, event: Any) -> None:
        kind = getattr(event, "type", None)
        kind = getattr(kind, "value", kind)
        data = getattr(event, "data", None)
        if kind == "assistant.usage":
            self.calls.append(
                {
                    field: getattr(data, field, None)
                    for field in ("model", "input_tokens", "output_tokens", "reasoning_tokens")
                }
            )
        elif kind == "assistant.reasoning":
            self.reasoning_chars += len(getattr(data, "content", "") or "")

    async def run(self, question: str, system: str, tools: Sequence[ToolSpec], invoke: Invoke) -> str:
        options = self._live.session_options(system, tools, invoke)
        async with self._client_factory() as client, await client.create_session(**options) as session:
            unsubscribe = session.on(self.observe)
            stop_signal = session.on(step_listener(invoke))
            try:
                event = await session.send_and_wait(question, timeout=self._live.timeout)
            finally:
                unsubscribe()
                stop_signal()
        return "" if event is None else str(getattr(event.data, "content", "") or "")


Fetch = Callable[[str, Mapping[str, Any] | None], Mapping[str, Any]]


def http_json(url: str, body: Mapping[str, Any] | None = None) -> Mapping[str, Any]:
    """GET (no body) or POST a JSON request to the local Ollama server."""
    data = None if body is None else json.dumps(body).encode("utf-8")
    request = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def _server(base_url: str) -> str:
    server = base_url.rstrip("/")
    return server[: -len("/v1")] if server.endswith("/v1") else server


def _tag(name: str) -> str:
    return name if ":" in name else f"{name}:latest"


def base_model(modelfile: Path = MODELFILE) -> str:
    """The model named by the FROM line of eval/Modelfile."""
    for line in modelfile.read_text(encoding="utf-8").splitlines():
        if line.upper().startswith("FROM "):
            return line.split(maxsplit=1)[1].strip()
    raise HarnessError(f"{modelfile} has no FROM line")


def ollama_setup(base_url: str, model: str, expected_context: int, fetch: Fetch = http_json) -> dict[str, Any]:
    """Server version, digests, context length and parameters of the model; HarnessError on another context."""
    server = _server(base_url)
    try:
        server_version = fetch(f"{server}/api/version", None).get("version", "unknown")
        shown = fetch(f"{server}/api/show", {"model": model})
        tags = fetch(f"{server}/api/tags", None).get("models", [])
    except OSError as error:
        raise HarnessError(f"the Ollama server at {server} does not answer: {error}") from error
    parameters = dict(
        line.split(maxsplit=1) for line in str(shown.get("parameters", "")).splitlines() if len(line.split()) > 1
    )
    context = int(parameters.get("num_ctx", "0").strip() or 0)
    if context != expected_context:
        raise HarnessError(
            f"{model} has a context length of {context or 'the server default'}, not {expected_context}: create it "
            "with `ollama create qwen3-8b-ctx24k -f eval/Modelfile` (docs/evaluation-protocol.md, section 3)"
        )
    digests = {_tag(entry.get("name", "")): str(entry.get("digest", ""))[:12] for entry in tags}
    base = base_model()
    digest = digests.get(_tag(model), "unknown")
    return {
        "model_version": f"{digest} ({base} {digests.get(_tag(base), 'not installed')} with num_ctx {context})",
        "provider": f"Ollama {server_version}, OpenAI-compatible endpoint {base_url}",
        "context_length": context,
        "model_parameters": " ".join(" ".join(line.split()) for line in str(shown.get("parameters", "")).splitlines()),
    }


def loaded_context(base_url: str, model: str, fetch: Fetch = http_json) -> int | None:
    """Context length of the model as loaded by the server (`ollama ps`), or None if it is not loaded."""
    for entry in fetch(f"{_server(base_url)}/api/ps", None).get("models", []):
        if _tag(entry.get("name", "")) == _tag(model):
            return entry.get("context_length")
    return None


# Setup


def _git(*arguments: str) -> str | None:
    try:
        result = subprocess.run(["git", *arguments], cwd=ROOT, capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return None
    return result.stdout


def commit() -> str:
    """Commit of the code, marked when the working tree has uncommitted changes."""
    head = (_git("rev-parse", "HEAD") or "unknown").strip()
    changes = _git("status", "--porcelain", "--untracked-files=no")
    return f"{head} (uncommitted changes)" if changes else head


def sha256_lf(path: Path) -> str:
    """SHA-256 of a text file with LF line ends, so a checkout with CRLF gives the same value."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _sha256_freeze(question_set: str) -> tuple[Path, str]:
    """File and frozen SHA-256 of a question set frozen by its hash (read at each call)."""
    if question_set in V3_SHA256:
        return QUESTION_SETS[question_set], V3_SHA256[question_set]
    return (HELDOUT, HELDOUT_SHA256) if question_set == "heldout" else (XL, XL_SHA256)


def freeze_of(question_set: str) -> str:
    """How a question set is frozen: the git tag of the 20 questions, the SHA-256 of the other files."""
    if question_set in DEVELOPMENT_SETS:
        return "none (development questions)"
    return FREEZE_TAG if question_set == "frozen" else f"sha256:{_sha256_freeze(question_set)[1]}"


def frozen_questions(question_set: str = "frozen") -> bool:
    """True when the question file is the frozen one: same text as the freeze tag, or same SHA-256 (other sets).

    A development set has no freeze: `main` accepts it for a check only.
    """
    if question_set in DEVELOPMENT_SETS:
        return True
    if question_set in SHA256_SETS:
        path, frozen = _sha256_freeze(question_set)
        return path.exists() and sha256_lf(path) == frozen
    tagged = _git("show", f"{FREEZE_TAG}:eval/questions.yaml")
    current = QUESTIONS.read_text(encoding="utf-8")
    return tagged is not None and tagged.replace("\r\n", "\n") == current.replace("\r\n", "\n")


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def setup(
    model: Model, live: bool, env: Mapping[str, str], fetch: Fetch, question_set: str = "frozen"
) -> dict[str, Any]:
    """Setup fields of the run file (protocol, sections 3 and 9)."""
    try:
        sdk = f"github-copilot-sdk {version('github-copilot-sdk')}"
    except PackageNotFoundError:
        sdk = "not installed"
    timeout = env.get("DTC_TIMEOUT")
    if timeout is not None and timeout.strip() not in (str(int(TIMEOUT)), str(TIMEOUT)):
        raise HarnessError(
            f"DTC_TIMEOUT is {timeout}: the timeout of a turn is fixed at {TIMEOUT:g} s (protocol, section 9)"
        )
    if not live:
        fictitious = "none (fictitious)"
        return {
            "fictitious": True,
            "model": model.name,
            "model_version": fictitious,
            "provider": fictitious,
            "reasoning": fictitious,
            "context_length": None,
            "sdk_version": sdk,
            "commit": commit(),
            "freeze_tag": fictitious,
            "timeout_seconds": TIMEOUT,
            "wire_api": fictitious,
        }
    if not frozen_questions(question_set):
        if question_set in SHA256_SETS:
            path, frozen = _sha256_freeze(question_set)
            raise HarnessError(f"{path.name} does not have the SHA-256 {frozen}: the questions are frozen")
        raise HarnessError(f"eval/questions.yaml differs from the tag {FREEZE_TAG}: the questions are frozen")
    fields: dict[str, Any] = {
        "model_version": "not pinned by the provider",
        "provider": "GitHub Copilot login of the machine",
        "context_length": None,
    }
    wire_api = env.get("DTC_WIRE_API", "completions")
    if env.get("DTC_BASE_URL"):
        if wire_api != WIRE_API:
            raise HarnessError(
                f"DTC_WIRE_API is {wire_api}: set it to {WIRE_API}, the only API through which the SDK passes the "
                "reasoning setting to Ollama (docs/evaluation-protocol.md, section 3)"
            )
        expected = int(env.get("DTC_EXPECTED_CONTEXT", EXPECTED_CONTEXT))
        fields = ollama_setup(env["DTC_BASE_URL"], model.name, expected, fetch)
    return {
        "fictitious": False,
        "model": model.name,
        **fields,
        "reasoning": env.get("DTC_REASONING_EFFORT") or "provider default",
        "sdk_version": sdk,
        "commit": commit(),
        "freeze_tag": freeze_of(question_set),
        "timeout_seconds": TIMEOUT,
        "wire_api": wire_api,
    }


# Runs


Repetitions = int | dict[str, int]
"""Repetitions of each question: one number for every configuration, or one number for each."""


def parse_repetitions(text: str) -> Repetitions:
    """`3`, or `C=5,R1=3,R2=5` with each configuration at most once; every number is at least 1."""
    pairs = [part.split("=") for part in text.split(",")]
    single = len(pairs) == 1 and len(pairs[0]) == 1
    if single:
        pairs = [[name, text] for name in CONFIGURATIONS]
    names = [pair[0] for pair in pairs]
    if (
        any(len(pair) != 2 or not pair[1].isdecimal() or int(pair[1]) < 1 for pair in pairs)
        or len(names) != len(set(names))
        or not set(names) <= set(CONFIGURATIONS)
    ):
        raise argparse.ArgumentTypeError(f"{text!r}: expected a number, or one per configuration as C=5,R1=3,R2=5")
    return int(text) if single else {name: int(number) for name, number in pairs}


def selected_repetitions(repetitions: Repetitions, configurations: Sequence[str]) -> Repetitions:
    """The repetitions as the run file records them: one number when all are equal, else one per configuration.

    HarnessError when the configurations named are not exactly those that run.
    """
    if isinstance(repetitions, int):
        return repetitions
    if set(repetitions) != set(configurations):
        raise HarnessError(
            f"--repetitions names {', '.join(repetitions)}, but the configurations run are {', '.join(configurations)}"
        )
    if len(set(repetitions.values())) == 1:
        return next(iter(repetitions.values()))
    return {name: repetitions[name] for name in CONFIGURATIONS if name in repetitions}


def plan(
    question_ids: Sequence[str], configurations: Sequence[str], repetitions: Repetitions, seed: int
) -> list[tuple]:
    """Every (question, configuration, repetition), in an order drawn with `seed` (protocol, section 3)."""
    counts = dict.fromkeys(configurations, repetitions) if isinstance(repetitions, int) else repetitions
    items = [(q, c, r) for q in question_ids for c in configurations for r in range(1, counts[c] + 1)]
    random.Random(seed).shuffle(items)
    return items


def _turn(answer: Answer) -> dict[str, Any]:
    return {
        "text": answer.text,
        "cited": list(answer.cited),
        "tool_calls": [
            {"name": c.name, "arguments": c.arguments, "result": c.result, "error": c.error} for c in answer.tool_calls
        ],
    }


async def run_one(
    question: Mapping[str, Any],
    configuration: str,
    *,
    repository: GraphRepository,
    model: Model,
    graph: frozenset[str],
    r2_message: str,
    r1_message: str = LLM_ONLY_SYSTEM_MESSAGE,
) -> dict[str, Any]:
    """One run in a new session: the answer, its metrics and what the audit needs."""
    if isinstance(model, MeteredModel):
        model.reset()
    start = time.perf_counter()
    if configuration == "C":
        result = await Guardrail(Agent(repository, model).answer).answer(question["text"])
        raw, turns = result.raw, result.turns
        guarded_text, guarded_cited = result.text, result.cited
        rejections = [rejection.reason for rejection in result.rejections]
    else:
        system = r2_message if configuration == "R2" else r1_message
        raw = await Agent(repository, model, system_message=system, configuration=LLM_ONLY).answer(question["text"])
        turns, guarded_text, guarded_cited, rejections = (raw,), None, None, []
    seconds = time.perf_counter() - start
    required, acceptable = question["required"], question.get("acceptable", [])
    neutral = cited_identifiers(question["text"], repository_pattern(repository))
    raw_scores = metrics.score(raw.cited, required, acceptable, graph, neutral)
    guarded = None if guarded_cited is None else metrics.score(guarded_cited, required, acceptable, graph, neutral)
    record: dict[str, Any] = {
        "recall": raw_scores.recall,
        "precision_raw": raw_scores.precision,
        "precision_guarded": None if guarded is None else guarded.precision,
        "cited_raw": raw_scores.cited,
        "hallucinated_raw": raw_scores.hallucinated,
        "cited_guarded": None if guarded is None else guarded.cited,
        "hallucinated_guarded": None if guarded is None else guarded.hallucinated,
        "seconds": round(seconds, 3),
        "date": _now(),
        "answer_raw": raw.text,
        "answer_guarded": guarded_text,
        "cited_ids_raw": list(raw.cited),
        "cited_ids_guarded": None if guarded_cited is None else list(guarded_cited),
        "neutral_ids": [identifier for identifier in neutral if identifier not in required],
        "guardrail_rejections": rejections,
        "turns": [_turn(turn) for turn in turns],
    }
    if isinstance(model, MeteredModel):
        visible = sum(len(turn.text) for turn in turns)
        record["usage"] = {
            "calls": model.calls,
            "input_tokens_max": max((c["input_tokens"] or 0 for c in model.calls), default=None),
            "output_tokens": sum(c["output_tokens"] or 0 for c in model.calls),
            "reasoning_chars": model.reasoning_chars,
            "visible_chars": visible,
            "served_models": list(dict.fromkeys(c["model"] for c in model.calls if c["model"])),
        }
    return record


def _load_questions(selected: Sequence[str] | None, question_set: str = "frozen") -> list[dict]:
    questions = yaml.safe_load(QUESTION_SETS[question_set].read_text(encoding="utf-8"))["questions"]
    if selected:
        unknown = sorted(set(selected) - {q["id"] for q in questions})
        if unknown:
            raise HarnessError(f"unknown question {', '.join(unknown)}")
        questions = [q for q in questions if q["id"] in selected]
    return questions


def _save(document: Mapping[str, Any], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(document, indent=1, ensure_ascii=False, default=str) + "\n", encoding="utf-8")
    os.replace(temporary, path)


SAME_ON_RESUME = (
    "fictitious",
    "purpose",
    "model",
    "model_version",
    "reasoning",
    "context_length",
    "timeout_seconds",
    "wire_api",
    "selection",
)
SAME_ON_RESUME_SINCE_B1 = ("case_study", "r2_text")
"""Fields written since plan step B1: compared when the stored file has them (older files resume as before)."""


def _open(path: Path, header: dict[str, Any], seed: int | None) -> dict[str, Any]:
    if not path.exists():
        drawn = seed if seed is not None else random.SystemRandom().randrange(2**31)
        return {
            "format": FORMAT,
            **header,
            "order_seed": drawn,
            "started": _now(),
            "finished": None,
            "excluded": [],
            "deviations": [],
            "secondary": {"measured": False, "participants": 0},
            "runs": [],
        }
    document = json.loads(path.read_text(encoding="utf-8"))
    stored = dict(document)
    if isinstance(stored.get("selection"), dict):  # files written before version 2 name no question file
        stored["selection"] = {"questions_file": "eval/questions.yaml", **stored["selection"]}
    changed = [key for key in SAME_ON_RESUME if stored.get(key) != header.get(key)]
    changed += [key for key in SAME_ON_RESUME_SINCE_B1 if key in stored and stored[key] != header.get(key)]
    if seed is not None and seed != document.get("order_seed"):
        changed.append("order_seed")
    if document.get("format") != FORMAT or changed:
        raise HarnessError(f"{path} was started with another setup ({', '.join(changed) or 'format'}): use a new file")
    keys = [(r["question"], r["configuration"], r["repetition"]) for r in document["runs"]]
    if len(keys) != len(set(keys)):
        raise HarnessError(f"{path} stores a run twice: check the file before resuming")
    return document


def main(
    argv: Sequence[str] | None = None,
    *,
    model: Model | None = None,
    environ: Mapping[str, str] | None = None,
    fetch: Fetch = http_json,
    client_factory: Callable[[], Any] | None = None,
) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, required=True, help="run file to write or resume")
    parser.add_argument(
        "--question-set",
        choices=tuple(QUESTION_SETS),
        default="frozen",
        help="frozen: the 20 questions of eval/questions.yaml; heldout: eval/questions-heldout.yaml (version 2); "
        "xl: eval/questions-xl.yaml (grown case study, scenario B); "
        "dev-plant: eval/questions-dev-plant.yaml (large thread, development, --purpose check only); "
        "v3-gpca, v3-car, v3-plant-240, v3-plant: eval/questions-<name>.yaml (version 3)",
    )
    parser.add_argument(
        "--case-study",
        help="folder of the case study, relative to the repository (default: the one of the question set)",
    )
    parser.add_argument(
        "--r2-chars-per-token",
        type=float,
        default=R2_CHARS_PER_TOKEN,
        help=f"characters per token used to cut the text of R2 to the context (default {R2_CHARS_PER_TOKEN})",
    )
    parser.add_argument(
        "--r2-context",
        type=int,
        help="tokens to which the text of R2 is cut, for a model that does not report its context (default: no cut)",
    )
    parser.add_argument("--questions", nargs="+", help="question identifiers (default: all of the set)")
    parser.add_argument("--configurations", nargs="+", choices=CONFIGURATIONS, default=list(CONFIGURATIONS))
    parser.add_argument(
        "--repetitions",
        type=parse_repetitions,
        default=REPETITIONS,
        metavar="N|C=N,R1=N,R2=N",
        help=f"runs of each question, for every configuration or for each one (default {REPETITIONS})",
    )
    parser.add_argument("--seed", type=int, help="seed of the order of the runs (default: drawn and recorded)")
    parser.add_argument(
        "--purpose",
        choices=("measurement", "check", "replication"),
        default="measurement",
        help="check: a run of the harness; replication: reported apart, never in the verdict (ADR-0015)",
    )
    parser.add_argument("--limit", type=int, help="stop after this number of new runs (the same command resumes)")
    args = parser.parse_args(argv)
    env = os.environ if environ is None else environ
    try:
        case_study = (args.case_study or CASE_STUDIES[args.question_set]).replace("\\", "/").strip("/")
        if not (ROOT / case_study).is_dir():
            raise HarnessError(f"no case study folder {case_study}")
        if args.r2_chars_per_token <= 0:
            raise HarnessError("--r2-chars-per-token must be positive")
        if args.r2_context is not None and args.r2_context <= R2_ANSWER_ROOM + R2_QUESTION_ROOM:
            raise HarnessError(f"--r2-context must be more than {R2_ANSWER_ROOM + R2_QUESTION_ROOM} tokens")
        if args.question_set in DEVELOPMENT_SETS and args.purpose != "check":
            raise HarnessError(f"{args.question_set} holds development questions: use --purpose check")
        repetitions = selected_repetitions(args.repetitions, args.configurations)
        questions = _load_questions(args.questions, args.question_set)
        if model is None:
            model = model_from_environment(env)
        live = isinstance(model, LiveModel)
        if live:
            model.timeout = TIMEOUT
            model = MeteredModel(model, client_factory)
        header = setup(model, live, env, fetch, args.question_set)
        header["purpose"] = args.purpose
        header["selection"] = {
            "questions_file": QUESTION_SETS[args.question_set].relative_to(ROOT).as_posix(),
            "questions": [q["id"] for q in questions],
            "configurations": list(args.configurations),
            "repetitions": repetitions,
        }
        header["case_study"] = case_study
        if args.r2_context is not None and header.get("context_length"):
            raise HarnessError("--r2-context is for a model that does not report its context")
        budget = r2_budget(args.r2_context or header.get("context_length"), args.r2_chars_per_token)
        r2_message, r2_record = r2_text(ROOT, case_study, budget)
        r1_message = with_prefix(
            LLM_ONLY_SYSTEM_MESSAGE,
            requirement_prefix((ROOT / case_study / "requirements.yaml").read_text(encoding="utf-8")),
        )
        header["r2_text"] = {
            **r2_record,
            "answer_room_tokens": R2_ANSWER_ROOM,
            "question_room_tokens": R2_QUESTION_ROOM,
            "chars_per_token": args.r2_chars_per_token,
        }
        document = _open(args.out, header, args.seed)
    except HarnessError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    by_id = {q["id"]: q for q in questions}
    repository = build_repository(ROOT, case_study)
    graph = frozenset(identifiers(repository).values())
    if r2_record["cut"] and "R2" in args.configurations:
        print(
            f"R2: text cut to {r2_record['message_chars']} of {r2_record['whole_chars']} characters to fit the context",
            file=sys.stderr,
        )
    done = {(r["question"], r["configuration"], r["repetition"]) for r in document["runs"]}
    order = plan(list(by_id), args.configurations, repetitions, document["order_seed"])
    new_runs = 0
    for index, (question_id, configuration, repetition) in enumerate(order, start=1):
        if (question_id, configuration, repetition) in done:
            continue
        for attempt in (1, 2):
            try:
                record = asyncio.run(
                    run_one(
                        by_id[question_id],
                        configuration,
                        repository=repository,
                        model=model,
                        graph=graph,
                        r2_message=r2_message,
                        r1_message=r1_message,
                    )
                )
                break
            except Exception as error:
                where = f"{question_id} {configuration} repetition {repetition}"
                if not infrastructure_failure(error):
                    _save(document, args.out)
                    print(f"error: {where}: {type(error).__name__}: {error} (not run again)", file=sys.stderr)
                    return 4
                if attempt == 2:
                    _save(document, args.out)
                    print(f"error: {where} failed twice ({error}); run the same command to resume", file=sys.stderr)
                    return 3
                document["deviations"].append(f"{where}: run again after {type(error).__name__}: {error}")
        record = {"question": question_id, "configuration": configuration, "repetition": repetition, **record}
        record["attempts"] = attempt
        document["runs"].append(record)
        served = record.get("usage", {}).get("served_models", [])
        if served or "served_models" in document:
            document["served_models"] = sorted(set(document.get("served_models", [])) | set(served))
        if live and env.get("DTC_BASE_URL") and "context_length_loaded" not in document:
            document["context_length_loaded"] = loaded_context(env["DTC_BASE_URL"], model.name, fetch)
            if document["context_length_loaded"] != document["context_length"]:
                _save(document, args.out)
                print(
                    f"error: the server loaded the model with a context of {document['context_length_loaded']}, "
                    f"not {document['context_length']} (ollama ps)",
                    file=sys.stderr,
                )
                return 2
        document["finished"] = _now()
        _save(document, args.out)
        print(
            f"[{index}/{len(order)}] {question_id} {configuration} {repetition}: recall {record['recall']:.2f}, "
            f"precision {record['precision_raw']:.2f}, {record['seconds']:.0f} s"
        )
        new_runs += 1
        if args.limit is not None and new_runs >= args.limit and len(document["runs"]) < len(order):
            print(f"stopped after {new_runs} new runs (--limit): run the same command to resume")
            return 0
    _report(document, len(r2_message))
    return 0


def _report(document: Mapping[str, Any], r2_chars: int) -> None:
    """Information printed at the end, per configuration: smallest prompt and output tokens per visible character.

    A prompt of R2 much smaller than its system message means a truncation; many output tokens for a short
    visible answer mean hidden reasoning. Neither value is read by the analysis.
    """
    for configuration in CONFIGURATIONS:
        usages = [r["usage"] for r in document["runs"] if r["configuration"] == configuration and "usage" in r]
        if not usages:
            continue
        prompts = [u["input_tokens_max"] for u in usages if u["input_tokens_max"]]
        output = sum(u["output_tokens"] for u in usages)
        visible = sum(u["visible_chars"] for u in usages)
        reasoning = sum(u["reasoning_chars"] for u in usages)
        print(
            f"{configuration}: {len(usages)} runs, smallest prompt {min(prompts, default='not reported')} tokens, "
            f"{output} output tokens for {visible} visible characters, {reasoning} characters of reasoning"
        )
        if configuration == "R2" and prompts and min(prompts) < r2_chars // 5:
            print("warning: the prompt of R2 looks truncated; check the log of the Ollama server", file=sys.stderr)


if __name__ == "__main__":
    raise SystemExit(main())
