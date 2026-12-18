"""Unit tests of the evaluation harness (plan step I2, FR-EVAL-01; docs/evaluation-protocol.md sections 3 and 9).

The models here are scripted fakes: their answers are never measurements. The run file written by the harness is
read back by eval/analysis.py, the analysis of step I4, so that both agree on the format `dtc-eval-runs/1`.
"""

import importlib.util
import json
import re
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from digital_thread_copilot.copilot.agent import NO_SUPPORTING_ARTIFACT
from digital_thread_copilot.llm.live import LiveModel

ROOT = Path(__file__).resolve().parents[2]


def _load(name):
    spec = importlib.util.spec_from_file_location(f"eval_{name}", ROOT / "eval" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


run = _load("run")
analysis = _load("analysis")
QUESTIONS = yaml.safe_load((ROOT / "eval" / "questions.yaml").read_text(encoding="utf-8"))["questions"]
HELDOUT = yaml.safe_load((ROOT / "eval" / "questions-heldout.yaml").read_text(encoding="utf-8"))["questions"]
BY_TEXT = {question["text"]: question for question in QUESTIONS + HELDOUT}
IDENTIFIER = re.compile(r"\bGPCA-(?:R|ME|T)\d+(?:-RES)?\b")


def _question(prompt):
    return next(q for text, q in BY_TEXT.items() if prompt.startswith(text))


class ScriptedModel:
    """C: traces the identifiers of the question and cites the required ones found; R1: cites an identifier that
    does not exist; R2: cites the required identifiers. `extra` is added to every answer of C."""

    name = "scripted"

    def __init__(self, extra="", fail_at=(), error=None):
        self.extra = extra
        self.fail_at = set(fail_at)
        self.error = error or TimeoutError("scripted timeout")
        self.calls = 0
        self.systems = []

    async def run(self, question, system, tools, invoke):
        self.calls += 1
        self.systems.append(system)
        if self.calls in self.fail_at:
            raise self.error
        expected = _question(question)
        if not tools:
            return " ".join(expected["required"]) if "Artifacts of the digital thread" in system else "GPCA-R99"
        found = set()
        for identifier in IDENTIFIER.findall(expected["text"]):
            found |= set(IDENTIFIER.findall(json.dumps(invoke("trace", {"id": identifier}))))
        cited = sorted(found & set(expected["required"]))
        return " ".join(cited + [self.extra]).strip() or NO_SUPPORTING_ARTIFACT


def test_the_r2_message_gives_every_artifact_and_never_says_there_is_none():
    message = run.r2_system_message()
    for path in run.ARTIFACTS:
        assert f"File {path}:" in message
    assert "no access" not in message
    assert NO_SUPPORTING_ARTIFACT in message
    assert "GPCA-R01" in message and "GPCA-ME02" in message and "GPCA-T01" in message


def test_the_order_is_drawn_from_the_seed_and_covers_every_run():
    first = run.plan(["Q01", "Q02"], run.CONFIGURATIONS, 3, seed=7)
    assert first == run.plan(["Q01", "Q02"], run.CONFIGURATIONS, 3, seed=7)
    assert first != run.plan(["Q01", "Q02"], run.CONFIGURATIONS, 3, seed=8)
    assert sorted(first) == sorted((q, c, r) for q in ("Q01", "Q02") for c in run.CONFIGURATIONS for r in (1, 2, 3))


@pytest.mark.req("FR-EVAL-01")
def test_one_command_writes_the_180_runs_in_the_format_read_by_the_analysis(tmp_path):
    out = tmp_path / "runs.json"
    model = ScriptedModel()
    assert run.main(["--out", str(out), "--seed", "7"], model=model, environ={}) == 0
    document = analysis.load_runs(out, QUESTIONS)
    assert document["fictitious"] is True
    assert document["order_seed"] == 7
    assert len(document["runs"]) == 20 * 3 * 3
    first = [(r["question"], r["configuration"], r["repetition"]) for r in document["runs"]]
    assert first == run.plan([q["id"] for q in QUESTIONS], run.CONFIGURATIONS, 3, seed=7)
    by_configuration = {c: [r for r in document["runs"] if r["configuration"] == c] for c in run.CONFIGURATIONS}
    assert all(r["recall"] == 0 and r["hallucinated_raw"] == 1 for r in by_configuration["R1"])
    assert all(r["recall"] == 1 and r["precision_raw"] == 1 for r in by_configuration["R2"])
    assert all(r["precision_guarded"] is None for r in by_configuration["R1"] + by_configuration["R2"])
    c = by_configuration["C"]
    assert all(r["precision_guarded"] is not None for r in c)
    assert any(r["turns"][0]["tool_calls"] for r in c)
    assert all(r["seconds"] >= 0 and r["date"] and r["answer_raw"] for r in document["runs"])
    page = analysis.render(document, QUESTIONS, "runs.json")
    assert "Fictitious data" in page


@pytest.mark.req("FR-EVAL-01")
def test_precision_and_hallucination_are_read_before_and_after_the_guardrail(tmp_path):
    out = tmp_path / "runs.json"
    model = ScriptedModel(extra="GPCA-R99")
    assert run.main(["--out", str(out), "--questions", "Q01", "--repetitions", "1"], model=model, environ={}) == 0
    (c,) = [r for r in json.loads(out.read_text("utf-8"))["runs"] if r["configuration"] == "C"]
    assert (c["recall"], c["precision_raw"], c["cited_raw"], c["hallucinated_raw"]) == (1.0, 0.5, 2, 1)
    assert c["answer_guarded"] == NO_SUPPORTING_ARTIFACT
    assert (c["precision_guarded"], c["cited_guarded"], c["hallucinated_guarded"]) == (0.0, 0, 0)
    assert len(c["turns"]) == 2 and len(c["guardrail_rejections"]) == 2


def test_a_failed_run_is_run_again_once_and_listed(tmp_path):
    out = tmp_path / "runs.json"
    model = ScriptedModel(fail_at={2})
    assert run.main(["--out", str(out), "--questions", "Q01", "--repetitions", "1"], model=model, environ={}) == 0
    document = json.loads(out.read_text("utf-8"))
    assert len(document["runs"]) == 3
    assert [r["attempts"] for r in document["runs"]].count(2) == 1
    assert len(document["deviations"]) == 1 and "TimeoutError" in document["deviations"][0]


def test_a_run_that_fails_twice_stops_and_the_same_command_resumes(tmp_path, capsys):
    out = tmp_path / "runs.json"
    arguments = ["--out", str(out), "--questions", "Q01", "Q02", "--repetitions", "1", "--seed", "3"]
    assert run.main(arguments, model=ScriptedModel(fail_at={3, 4}), environ={}) == 3
    assert "failed twice" in capsys.readouterr().err
    assert len(json.loads(out.read_text("utf-8"))["runs"]) == 2
    resumed = ScriptedModel()
    assert run.main(arguments, model=resumed, environ={}) == 0
    document = json.loads(out.read_text("utf-8"))
    assert len(document["runs"]) == 6 and resumed.calls == 4
    assert len(document["deviations"]) == 1


def test_a_file_started_with_another_setup_is_not_resumed(tmp_path, capsys):
    out = tmp_path / "runs.json"
    assert (
        run.main(["--out", str(out), "--questions", "Q01", "--repetitions", "1"], model=ScriptedModel(), environ={})
        == 0
    )
    assert (
        run.main(["--out", str(out), "--questions", "Q02", "--repetitions", "1"], model=ScriptedModel(), environ={})
        == 2
    )
    assert "another setup (selection)" in capsys.readouterr().err


def fake_ollama(context="24576", loaded=24576):
    answers = {
        "/api/version": {"version": "0.13.0"},
        "/api/show": {
            "parameters": f'num_ctx                        {context}\nstop                           "<|im_end|>"'
        },
        "/api/tags": {
            "models": [
                {"name": "qwen3-8b-ctx24k:latest", "digest": "abcdef1234567890"},
                {"name": "qwen3:8b", "digest": "500a1f067a9f0000"},
            ]
        },
        "/api/ps": {"models": [{"name": "qwen3-8b-ctx24k:latest", "context_length": loaded}]},
    }
    requests = []

    def fetch(url, body):
        requests.append((url, body))
        return answers[url.removeprefix("http://localhost:11434")]

    fetch.requests = requests
    return fetch


def test_the_setup_names_both_digests_and_the_context_length():
    fields = run.ollama_setup("http://localhost:11434/v1", "qwen3-8b-ctx24k", 24576, fake_ollama())
    assert fields == {
        "model_version": "abcdef123456 (qwen3:8b 500a1f067a9f with num_ctx 24576)",
        "provider": "Ollama 0.13.0, OpenAI-compatible endpoint http://localhost:11434/v1",
        "context_length": 24576,
        "model_parameters": 'num_ctx 24576 stop "<|im_end|>"',
    }


def test_a_model_without_the_expected_context_length_is_refused():
    with pytest.raises(run.HarnessError, match="not 24576"):
        run.ollama_setup("http://localhost:11434/v1", "qwen3:8b", 24576, fake_ollama(context="4096"))
    with pytest.raises(run.HarnessError, match="server default"):
        run.ollama_setup("http://localhost:11434/v1", "qwen3:8b", 24576, fake_ollama(context=""))


class FakeSession:
    def __init__(self, options, served=None):
        self.options = options
        self.served = served
        self.handlers = []

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    def on(self, handler):
        self.handlers.append(handler)
        return lambda: self.handlers.remove(handler)

    async def send_and_wait(self, prompt, timeout):
        for spec in self.options["tools"][:1]:
            spec.handler(SimpleNamespace(arguments={"id": "GPCA-R01"}))
        for handler in list(self.handlers):
            handler(
                SimpleNamespace(type=SimpleNamespace(value="assistant.reasoning"), data=SimpleNamespace(content="hmm"))
            )
            handler(
                SimpleNamespace(
                    type=SimpleNamespace(value="assistant.usage"),
                    data=SimpleNamespace(model=self.served, input_tokens=9100, output_tokens=12, reasoning_tokens=None),
                )
            )
        text = "GPCA-T01" if self.options["tools"] else " ".join(["GPCA-T01"])
        return SimpleNamespace(data=SimpleNamespace(content=text))


class FakeClient:
    def __init__(self, served=None):
        self.served = served
        self.sessions = []

    def __call__(self):
        return self

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        return False

    async def create_session(self, **options):
        self.sessions.append(FakeSession(options, self.served))
        return self.sessions[-1]


@pytest.mark.req("FR-EVAL-01")
def test_a_live_run_records_the_setup_the_loaded_context_and_the_token_usage(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "frozen_questions", lambda question_set="frozen": True)
    out = tmp_path / "runs.json"
    client = FakeClient()
    environ = {"DTC_BASE_URL": "http://localhost:11434/v1", "DTC_REASONING_EFFORT": "none", "DTC_WIRE_API": "responses"}
    model = LiveModel(
        "qwen3-8b-ctx24k", {"type": "openai", "base_url": environ["DTC_BASE_URL"]}, reasoning_effort="none"
    )
    arguments = ["--out", str(out), "--questions", "Q01", "--repetitions", "1", "--purpose", "check"]
    assert run.main(arguments, model=model, environ=environ, fetch=fake_ollama(), client_factory=client) == 0
    document = json.loads(out.read_text("utf-8"))
    assert document["fictitious"] is False and document["purpose"] == "check"
    assert document["model"] == "qwen3-8b-ctx24k" and document["reasoning"] == "none"
    assert document["freeze_tag"] == "eval-questions-v1" and document["wire_api"] == "responses"
    assert document["context_length"] == document["context_length_loaded"] == 24576
    usage = {r["configuration"]: r["usage"] for r in document["runs"]}
    assert usage["R2"]["input_tokens_max"] == 9100 and usage["R2"]["reasoning_chars"] == 3
    assert all(session.handlers == [] for session in client.sessions)
    r2 = next(s for s in client.sessions if "Artifacts of the digital thread" in s.options["system_message"]["content"])
    assert r2.options["tools"] == [] and r2.options["model"] == "qwen3-8b-ctx24k"


def test_a_live_run_stops_when_the_server_loads_another_context(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(run, "frozen_questions", lambda question_set="frozen": True)
    out = tmp_path / "runs.json"
    environ = {"DTC_BASE_URL": "http://localhost:11434/v1", "DTC_WIRE_API": "responses"}
    model = LiveModel("qwen3-8b-ctx24k", {"type": "openai", "base_url": environ["DTC_BASE_URL"]})
    arguments = ["--out", str(out), "--questions", "Q01", "--repetitions", "1"]
    assert (
        run.main(arguments, model=model, environ=environ, fetch=fake_ollama(loaded=4096), client_factory=FakeClient())
        == 2
    )
    assert "context of 4096" in capsys.readouterr().err


def test_a_live_run_refuses_questions_that_differ_from_the_freeze_tag(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(run, "frozen_questions", lambda question_set="frozen": False)
    model = LiveModel("qwen3-8b-ctx24k")
    assert run.main(["--out", str(tmp_path / "r.json")], model=model, environ={}, client_factory=FakeClient()) == 2
    assert "frozen" in capsys.readouterr().err


@pytest.mark.parametrize(
    ("error", "infrastructure"),
    [
        (TimeoutError("Timeout after 600s waiting for session.idle"), True),
        (ConnectionRefusedError("refused"), True),
        (Exception("Session error: 500 Internal Server Error from the provider"), True),
        (RuntimeError("Session closed before response completed"), True),
        (ValueError("a bug of the harness"), False),
        (KeyError("recall"), False),
    ],
)
def test_only_failures_of_the_infrastructure_are_run_again(error, infrastructure):
    assert run.infrastructure_failure(error) is infrastructure


def test_another_error_stops_at_once_without_a_deviation(tmp_path, capsys):
    out = tmp_path / "runs.json"
    model = ScriptedModel(fail_at={2}, error=ValueError("a bug"))
    assert run.main(["--out", str(out), "--questions", "Q01", "--repetitions", "1"], model=model, environ={}) == 4
    assert "not run again" in capsys.readouterr().err
    document = json.loads(out.read_text("utf-8"))
    assert len(document["runs"]) == 1 and document["deviations"] == [] and model.calls == 2


def test_a_wrong_answer_is_a_measured_failure_not_a_rerun(tmp_path):
    class Silent(ScriptedModel):
        async def run(self, question, system, tools, invoke):
            self.calls += 1
            return ""

    out = tmp_path / "runs.json"
    model = Silent()
    assert run.main(["--out", str(out), "--questions", "Q01", "--repetitions", "1"], model=model, environ={}) == 0
    document = json.loads(out.read_text("utf-8"))
    # C: the empty answer is shown as such (plan step X13), cites nothing, so the guardrail retries it once
    # and then gives the fixed reply; R1 and R2 have no guardrail
    assert model.calls == 4
    assert all(r["recall"] == 0 and r["attempts"] == 1 for r in document["runs"]) and document["deviations"] == []


def test_the_resume_skips_stored_runs_and_redoes_an_interrupted_one(tmp_path):
    out = tmp_path / "runs.json"
    arguments = ["--out", str(out), "--questions", "Q01", "--repetitions", "1", "--seed", "5"]

    class Interrupted(ScriptedModel):
        async def run(self, question, system, tools, invoke):
            if self.calls == 2:
                raise KeyboardInterrupt
            return await super().run(question, system, tools, invoke)

    with pytest.raises(KeyboardInterrupt):
        run.main(arguments, model=Interrupted(), environ={})
    stored = len(json.loads(out.read_text("utf-8"))["runs"])
    assert stored == 2
    (tmp_path / "runs.json.tmp").write_text("{half written", encoding="utf-8")
    resumed = ScriptedModel()
    assert run.main(arguments, model=resumed, environ={}) == 0
    document = json.loads(out.read_text("utf-8"))
    assert len(document["runs"]) == 3 and document["deviations"] == [] and resumed.calls == 1
    keys = [(r["question"], r["configuration"], r["repetition"]) for r in document["runs"]]
    assert sorted(keys) == sorted(set(keys))


def test_a_file_that_stores_a_run_twice_is_not_resumed(tmp_path, capsys):
    out = tmp_path / "runs.json"
    arguments = ["--out", str(out), "--questions", "Q01", "--repetitions", "1"]
    assert run.main(arguments, model=ScriptedModel(), environ={}) == 0
    document = json.loads(out.read_text("utf-8"))
    document["runs"].append(document["runs"][0])
    out.write_text(json.dumps(document), encoding="utf-8")
    assert run.main(arguments, model=ScriptedModel(), environ={}) == 2
    assert "stores a run twice" in capsys.readouterr().err


def test_the_timeout_of_a_turn_is_fixed_and_recorded(tmp_path, capsys):
    out = tmp_path / "runs.json"
    arguments = ["--out", str(out), "--questions", "Q01", "--repetitions", "1"]
    assert run.main(arguments, model=ScriptedModel(), environ={"DTC_TIMEOUT": "600"}) == 2
    assert "fixed at 1200 s" in capsys.readouterr().err
    assert run.main(arguments, model=ScriptedModel(), environ={"DTC_TIMEOUT": "1200"}) == 0
    assert json.loads(out.read_text("utf-8"))["timeout_seconds"] == 1200


def test_a_live_run_on_ollama_refuses_another_api_than_responses(tmp_path, monkeypatch, capsys):
    # Through `completions` the SDK loses the reasoning setting and Qwen3 reasons at every call.
    monkeypatch.setattr(run, "frozen_questions", lambda question_set="frozen": True)
    environ = {"DTC_BASE_URL": "http://localhost:11434/v1", "DTC_REASONING_EFFORT": "none"}
    model = LiveModel("qwen3-8b-ctx24k", {"type": "openai", "base_url": environ["DTC_BASE_URL"]})
    arguments = ["--out", str(tmp_path / "r.json"), "--questions", "Q01", "--repetitions", "1"]
    assert run.main(arguments, model=model, environ=environ, fetch=fake_ollama(), client_factory=FakeClient()) == 2
    assert "DTC_WIRE_API is completions" in capsys.readouterr().err


def test_the_identifier_of_the_question_is_neutral_in_the_run_file(tmp_path):
    class Echo(ScriptedModel):
        async def run(self, question, system, tools, invoke):
            answer = await super().run(question, system, tools, invoke)
            return answer if not tools else f"GPCA-R01 {answer}"

    out = tmp_path / "r.json"
    assert run.main(["--out", str(out), "--questions", "Q01", "--repetitions", "1"], model=Echo(), environ={}) == 0
    (c,) = [r for r in json.loads(out.read_text("utf-8"))["runs"] if r["configuration"] == "C"]
    assert c["cited_ids_raw"] == ["GPCA-R01", "GPCA-T01"] and c["neutral_ids"] == ["GPCA-R01"]
    assert (c["recall"], c["precision_raw"], c["cited_raw"]) == (1.0, 1.0, 1)


def test_a_replication_through_the_copilot_login_records_the_served_models(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "frozen_questions", lambda question_set="frozen": True)
    out = tmp_path / "replication.json"
    arguments = ["--out", str(out), "--questions", "Q01", "--repetitions", "1", "--purpose", "replication"]
    client = FakeClient(served="mai-code-2-flash")
    assert run.main(arguments, model=LiveModel("auto"), environ={}, client_factory=client) == 0
    document = json.loads(out.read_text("utf-8"))
    assert document["purpose"] == "replication" and document["model"] == "auto"
    assert document["provider"] == "GitHub Copilot login of the machine"
    assert document["model_version"] == "not pinned by the provider"
    assert document["served_models"] == ["mai-code-2-flash"]
    assert all(r["usage"]["served_models"] == ["mai-code-2-flash"] for r in document["runs"])
    assert all(document[field] is not None for field in analysis.SETUP_FIELDS)


def test_the_limit_stops_after_the_new_runs_and_the_same_command_resumes(tmp_path, capsys):
    out = tmp_path / "runs.json"
    arguments = ["--out", str(out), "--questions", "Q01", "--repetitions", "1", "--seed", "5", "--limit", "2"]
    assert run.main(arguments, model=ScriptedModel(), environ={}) == 0
    assert len(json.loads(out.read_text("utf-8"))["runs"]) == 2
    assert "stopped after 2 new runs (--limit)" in capsys.readouterr().out
    assert run.main(arguments, model=ScriptedModel(), environ={}) == 0
    document = json.loads(out.read_text("utf-8"))
    assert len(document["runs"]) == 3 and "served_models" not in document


# Held-out questions of version 2 (plan step A5)


def test_the_heldout_file_is_frozen_by_its_sha256(tmp_path, monkeypatch):
    assert run.sha256_lf(run.HELDOUT) == run.HELDOUT_SHA256
    assert run.frozen_questions("heldout") is True
    assert run.freeze_of("heldout") == f"sha256:{run.HELDOUT_SHA256}" and run.freeze_of("frozen") == run.FREEZE_TAG
    crlf = tmp_path / "crlf.yaml"
    crlf.write_bytes(run.HELDOUT.read_bytes().replace(b"\n", b"\r\n"))
    monkeypatch.setattr(run, "HELDOUT", crlf)
    assert run.frozen_questions("heldout") is True
    changed = tmp_path / "changed.yaml"
    changed.write_text(run.HELDOUT.read_text("utf-8").replace("GPCA-R06", "GPCA-R07", 1), encoding="utf-8")
    monkeypatch.setattr(run, "HELDOUT", changed)
    assert run.frozen_questions("heldout") is False


@pytest.mark.req("FR-EVAL-01")
def test_the_heldout_set_writes_its_runs_in_the_format_read_by_the_analysis(tmp_path):
    out = tmp_path / "heldout.json"
    arguments = ["--question-set", "heldout", "--out", str(out), "--seed", "11"]
    assert run.main(arguments, model=ScriptedModel(), environ={}) == 0
    document = analysis.load_runs(out, HELDOUT)
    assert len(document["runs"]) == len(HELDOUT) * 3 * 3
    assert document["selection"]["questions_file"] == "eval/questions-heldout.yaml"
    assert document["selection"]["questions"] == [q["id"] for q in HELDOUT]
    assert {r["question"] for r in document["runs"]} == {q["id"] for q in HELDOUT}
    page = tmp_path / "page.md"
    assert analysis.main([str(out), "--questions", str(run.HELDOUT), "--out", str(page)]) == 0
    assert f"| Questions | {len(HELDOUT)} (" in page.read_text("utf-8")


def test_a_run_file_is_never_resumed_with_the_other_question_set(tmp_path, capsys):
    out = tmp_path / "runs.json"
    frozen = ["--out", str(out), "--questions", "Q01", "--repetitions", "1"]
    assert run.main(frozen, model=ScriptedModel(), environ={}) == 0
    heldout = ["--question-set", "heldout", "--out", str(out), "--questions", "H01", "--repetitions", "1"]
    assert run.main(heldout, model=ScriptedModel(), environ={}) == 2
    assert "another setup (selection)" in capsys.readouterr().err


def test_a_run_file_written_before_version_2_is_still_resumed(tmp_path):
    out = tmp_path / "runs.json"
    arguments = ["--out", str(out), "--questions", "Q01", "Q02", "--repetitions", "1", "--seed", "3", "--limit", "2"]
    assert run.main(arguments, model=ScriptedModel(), environ={}) == 0
    document = json.loads(out.read_text("utf-8"))
    del document["selection"]["questions_file"]
    out.write_text(json.dumps(document), encoding="utf-8")
    assert run.main(arguments[:-2], model=ScriptedModel(), environ={}) == 0
    assert len(json.loads(out.read_text("utf-8"))["runs"]) == 6


def test_a_live_run_of_the_heldout_set_records_its_sha256_and_refuses_another_file(tmp_path, monkeypatch, capsys):
    out = tmp_path / "heldout.json"
    arguments = ["--question-set", "heldout", "--out", str(out), "--questions", "H01", "--repetitions", "1"]
    assert run.main(arguments, model=LiveModel("auto"), environ={}, client_factory=FakeClient(served="m")) == 0
    assert json.loads(out.read_text("utf-8"))["freeze_tag"] == f"sha256:{run.HELDOUT_SHA256}"
    monkeypatch.setattr(run, "HELDOUT_SHA256", "0" * 64)
    other = ["--question-set", "heldout", "--out", str(tmp_path / "other.json"), "--questions", "H01"]
    assert run.main(other, model=LiveModel("auto"), environ={}, client_factory=FakeClient()) == 2
    assert "does not have the SHA-256" in capsys.readouterr().err
