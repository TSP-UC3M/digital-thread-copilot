"""Unit tests of the harness on another case study and of the cut of R2 (version 2, plan step B1).

Decision DP-B2 (a), docs/evaluation/v2-scale-protocol.md section 4: when the text of the artifacts does not fit in
the context of the model of R2, the harness cuts it itself, the same way at every run, and records what it kept.
The default case study (data/gpca) gives exactly the system message of R2 of v1.0.0. The models are scripted
fakes; nothing here is a measurement.
"""

import importlib.util
import json
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]


def _load(name, folder="eval"):
    spec = importlib.util.spec_from_file_location(f"b1_{name}", ROOT / folder / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


run = _load("run")
analysis = _load("analysis")
thread_size = _load("thread_size", "scripts")


class RecordingModel:
    """Answers nothing useful and keeps the system message of every call."""

    name = "scripted"

    def __init__(self):
        self.systems = []

    async def run(self, question, system, tools, invoke):
        self.systems.append(system)
        return "GPCA-R01"


def _v1_message():
    parts = [run.R2_SYSTEM_MESSAGE, "", "Artifacts of the digital thread:"]
    for path in run.ARTIFACTS:
        text = (ROOT / path).read_text(encoding="utf-8").replace("\r\n", "\n").rstrip("\n")
        parts += ["", f"File {path}:", "```", text, "```"]
    return "\n".join(parts)


def _big_case_study(root, times=6):
    """A copy of data/gpca under root/data/big whose four files are repeated, so that they no longer fit."""
    folder = root / "data" / "big"
    for path in run.ARTIFACTS:
        source = ROOT / path
        target = folder / Path(path).relative_to("data/gpca")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(source.read_text(encoding="utf-8") * times, encoding="utf-8")
    return "data/big"


def test_the_default_case_study_gives_the_r2_message_of_v1():
    assert run.artifact_paths("data/gpca") == run.ARTIFACTS
    message, record = run.r2_text(ROOT, "data/gpca", run.r2_budget(run.EXPECTED_CONTEXT))
    assert message == _v1_message() == run.r2_system_message()
    assert record["cut"] is False and record["message_chars"] == record["whole_chars"] == len(message)
    assert [f["kept_chars"] for f in record["files"]] == [f["chars"] for f in record["files"]]


def test_the_budget_keeps_a_fixed_room_for_the_question_and_the_answer():
    expected = int((24576 - run.R2_ANSWER_ROOM - run.R2_QUESTION_ROOM) * run.R2_CHARS_PER_TOKEN)
    assert run.r2_budget(24576) == expected
    assert run.r2_budget(24576, 3.5) > expected
    assert run.r2_budget(None) is None and run.r2_budget(0) is None


def test_a_case_study_folder_has_one_model_and_one_results_file(tmp_path):
    folder = tmp_path / "data" / "other"
    for name in ("requirements.yaml", "model/a.sysml", "tests/test-cases.yaml", "tests/results/results-1.xml"):
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text("x\n", encoding="utf-8")
    assert run.artifact_paths("data/other", tmp_path)[-1] == "data/other/tests/results/results-1.xml"
    (folder / "tests/results/results-computed.xml").write_text("x\n", encoding="utf-8")
    assert run.artifact_paths("data/other", tmp_path)[-1] == "data/other/tests/results/results-computed.xml"
    (folder / "model/b.sysml").write_text("x\n", encoding="utf-8")
    with pytest.raises(run.HarnessError, match="one model"):
        run.artifact_paths("data/other", tmp_path)


def test_a_thread_too_large_is_cut_the_same_way_in_every_file_and_every_time(tmp_path):
    case_study = _big_case_study(tmp_path)
    whole, record = run.r2_text(tmp_path, case_study)
    assert record["cut"] is False
    budget = len(whole) // 2
    message, record = run.r2_text(tmp_path, case_study, budget)
    assert (message, record) == run.r2_text(tmp_path, case_study, budget)
    assert record["cut"] is True and len(message) == record["message_chars"] <= budget
    assert record["whole_chars"] == len(whole)
    shares = [f["kept_chars"] / f["chars"] for f in record["files"]]
    assert all(0.4 < share < 0.5 for share in shares)
    for file in record["files"]:
        text = (tmp_path / file["path"]).read_text(encoding="utf-8")
        assert text[file["kept_chars"]] == "\n"
        assert f"File {file['path']}:\n```\n{text[: file['kept_chars']]}\n[cut by the harness: " in message
        assert f"{file['chars'] - file['kept_chars']} of the {file['chars']} characters" in message
    assert message.startswith(run.R2_SYSTEM_MESSAGE)


def test_the_run_file_records_the_case_study_and_the_text_of_r2(tmp_path):
    out = tmp_path / "runs.json"
    model = RecordingModel()
    arguments = ["--out", str(out), "--questions", "Q01", "--repetitions", "1", "--configurations", "R2"]
    assert run.main([*arguments, "--case-study", "data/gpca"], model=model, environ={}) == 0
    document = json.loads(out.read_text("utf-8"))
    assert document["case_study"] == "data/gpca"
    text = document["r2_text"]
    assert text["cut"] is False and text["budget_chars"] is None
    assert text["answer_room_tokens"] == run.R2_ANSWER_ROOM and text["chars_per_token"] == run.R2_CHARS_PER_TOKEN
    assert model.systems == [_v1_message()]


def test_a_run_file_is_never_resumed_with_another_case_study(tmp_path, capsys):
    out = tmp_path / "runs.json"
    arguments = ["--out", str(out), "--questions", "Q01", "--repetitions", "1", "--configurations", "R1"]
    assert run.main(arguments, model=RecordingModel(), environ={}) == 0
    document = json.loads(out.read_text("utf-8"))
    document["case_study"] = "data/other"
    out.write_text(json.dumps(document), encoding="utf-8")
    assert run.main(arguments, model=RecordingModel(), environ={}) == 2
    assert "case_study" in capsys.readouterr().err


def test_a_run_file_written_before_b1_is_still_resumed(tmp_path):
    out = tmp_path / "runs.json"
    arguments = ["--out", str(out), "--questions", "Q01", "--configurations", "R1"]
    assert run.main([*arguments, "--repetitions", "1"], model=RecordingModel(), environ={}) == 0
    document = json.loads(out.read_text("utf-8"))
    del document["case_study"], document["r2_text"]
    out.write_text(json.dumps(document), encoding="utf-8")
    assert run.main([*arguments, "--repetitions", "1"], model=RecordingModel(), environ={}) == 0


def test_an_unknown_case_study_or_a_wrong_ratio_stops_the_harness(tmp_path, capsys):
    out = str(tmp_path / "runs.json")
    assert run.main(["--out", out, "--case-study", "data/none"], model=RecordingModel(), environ={}) == 2
    assert "no case study folder data/none" in capsys.readouterr().err
    assert run.main(["--out", out, "--r2-chars-per-token", "0"], model=RecordingModel(), environ={}) == 2


def test_the_xl_set_runs_on_the_grown_case_study_and_is_frozen_by_its_sha256(tmp_path, monkeypatch):
    assert run.CASE_STUDIES["xl"] == "data/gpca-xl" and run.freeze_of("xl") == f"sha256:{run.XL_SHA256}"
    questions = tmp_path / "questions-xl.yaml"
    questions.write_bytes(b"questions: []\n")
    monkeypatch.setattr(run, "XL", questions)
    monkeypatch.setattr(run, "XL_SHA256", run.sha256_lf(questions))
    assert run.frozen_questions("xl") is True
    questions.write_bytes(b"questions: [] \n")
    assert run.frozen_questions("xl") is False


@pytest.mark.skipif(not (ROOT / "data" / "gpca-xl").is_dir(), reason="data/gpca-xl not merged yet (plan B2 to B4c)")
def test_the_grown_case_study_builds_its_graph_and_its_cut_text():
    grown = len(run.identifiers(run.build_repository(ROOT, "data/gpca-xl")))
    if grown == len(run.identifiers(run.build_repository())):
        pytest.skip("data/gpca-xl has no batch merged yet (plan B3 to B4c)")
    message, record = run.r2_text(ROOT, "data/gpca-xl", run.r2_budget(run.EXPECTED_CONTEXT))
    # The folder grows batch by batch (plan B3 to B4c): it is cut only once its text is over the budget.
    assert record["cut"] is (record["whole_chars"] > record["budget_chars"])
    assert len(message) <= record["budget_chars"]


def test_the_analysis_reports_the_cut_instead_of_a_projection():
    calls = {"C": 2000, "R1": 165, "R2": 22000}
    runs = [
        {"configuration": c, "seconds": 1.0, "usage": {"calls": [{"input_tokens": n, "output_tokens": 100}]}}
        for c, n in calls.items()
    ]
    record = {"case_study": "data/gpca-xl", "cut": True, "message_chars": 600, "whole_chars": 1000}
    document = {
        "runs": runs,
        "context_length": 24576,
        "r2_text": {**record, "answer_room_tokens": 2048, "question_room_tokens": 256},
    }
    text = "\n".join(analysis.scaling_section(document))
    assert "cut the text given to R2 to 600 of its 1,000 characters (60.0 %)" in text
    assert "Projection" not in text
    assert analysis.requirement_count("data/gpca") == 12


def test_the_size_meter_counts_the_tokens_with_the_server_piece_by_piece(tmp_path, capsys):
    counted = []

    def fetch(url, body):
        assert url == "http://localhost:11434/api/generate" and body["raw"] is True
        counted.append(body["prompt"])
        return {"prompt_eval_count": len(body["prompt"]) // 4}

    assert thread_size.pieces("a\n" * 10, size=5) == ["a\na\n"] * 5
    assert "".join(thread_size.pieces("ab" * 50, size=7)) == "ab" * 50
    result = thread_size.measure("data/gpca", 24576, 3.0, "http://localhost:11434/v1", "m", fetch)
    message = run.r2_system_message()
    assert result["characters"] == len(message) and result["cut"] is False
    assert abs(result["tokens"] - len(message) // 4) <= 2 * len(thread_size.pieces(message))
    assert len(counted) == 2 * len(thread_size.pieces(message))
    assert thread_size.main(["--case-study", "data/gpca"], environ={}) == 0
    assert "not measured (no --base-url)" in capsys.readouterr().out
    shutil.rmtree(tmp_path, ignore_errors=True)


def test_a_version_2_page_gets_its_front_matter_and_its_title():
    page = analysis.v2_page("# Evaluation results\n\nText.\n", "Results on the grown case study")
    assert page == "---\nstatus: v2\n---\n\n# Results on the grown case study\n\nText.\n"
    with pytest.raises(ValueError):
        analysis.v2_page("Text.\n", "Title")


def test_the_page_of_the_grown_case_study_says_that_r2_got_part_of_the_thread():
    path = ROOT / "eval" / "runs" / "v2-scale.json"
    questions = analysis.yaml.safe_load((ROOT / "eval" / "questions-xl.yaml").read_text(encoding="utf-8"))
    document = analysis.load_measurement(path, questions["questions"])
    page = analysis.render(document, questions["questions"], "eval/runs/v2-scale.json")
    assert "R2 received 62.1 % of its text, cut by the harness" in page
    assert "with the cut thread in the prompt (R2)" in page
    assert "fits in the prompt of R2" not in page and "fits entirely in the context of R2" not in page
    assert analysis.CUT_THREAT[1] in page
    assert "The test results of `data/gpca-xl` were those of" in page
    assert analysis.TEST_RESULTS_NOTE not in page


def test_the_page_of_the_default_case_study_is_unchanged():
    assert analysis.threats({"runs": []}) == analysis.THREATS
    assert analysis.test_results_note({"case_study": "data/gpca"}) == analysis.TEST_RESULTS_NOTE
    assert analysis.test_results_note({}) == analysis.TEST_RESULTS_NOTE


def test_the_link_to_the_protocol_works_from_a_page_in_a_subfolder():
    page = "The method is the one of the [evaluation protocol](evaluation-protocol.md)."
    docs = ROOT / "docs"
    assert "](../evaluation-protocol.md)" in analysis.relink(page, docs / "evaluation" / "v2-scale-results.md")
    assert analysis.relink(page, docs / "05-evaluation.md") == page
    assert analysis.relink(page, ROOT / "out.md") == page


def _main_with_repetitions(out, repetitions, *more):
    arguments = ["--out", str(out), "--questions", "Q01", "--seed", "1", "--repetitions", repetitions, *more]
    return run.main(arguments, model=RecordingModel(), environ={})


def test_each_configuration_has_its_number_of_repetitions(tmp_path):
    out = tmp_path / "runs.json"
    assert _main_with_repetitions(out, "R2=2,C=2,R1=1", "--limit", "2") == 0
    assert _main_with_repetitions(out, "C=2,R1=1,R2=2") == 0  # the same command in another order resumes
    document = json.loads(out.read_text("utf-8"))
    assert document["selection"]["repetitions"] == {"C": 2, "R1": 1, "R2": 2}
    keys = sorted((r["configuration"], r["repetition"]) for r in document["runs"])
    assert keys == [("C", 1), ("C", 2), ("R1", 1), ("R2", 1), ("R2", 2)]


def test_equal_repetitions_are_recorded_as_one_number_as_before(tmp_path):
    out = tmp_path / "runs.json"
    assert _main_with_repetitions(out, "1") == 0
    assert json.loads(out.read_text("utf-8"))["selection"]["repetitions"] == 1
    assert _main_with_repetitions(out, "C=1,R1=1,R2=1") == 0
    assert _main_with_repetitions(out, "C=2,R1=1,R2=1") == 2


def test_one_number_gives_the_order_of_runs_of_version_2():
    equal = run.plan(["Q01", "Q02"], run.CONFIGURATIONS, dict.fromkeys(run.CONFIGURATIONS, 3), 7)
    assert run.plan(["Q01", "Q02"], run.CONFIGURATIONS, 3, 7) == equal
    document = json.loads((ROOT / "eval" / "runs" / "v2-scale.json").read_text(encoding="utf-8"))
    selection = document["selection"]
    order = run.plan(
        selection["questions"], selection["configurations"], selection["repetitions"], document["order_seed"]
    )
    assert order == [(r["question"], r["configuration"], r["repetition"]) for r in document["runs"]]


@pytest.mark.parametrize("text", ["0", "x", "", "C=0", "C=1,C=2", "C", "C=1,R1", "X=1", "C=1=2", "-1", "3,3"])
def test_wrong_repetitions_are_refused(text):
    with pytest.raises(run.argparse.ArgumentTypeError, match="expected a number"):
        run.parse_repetitions(text)


def test_the_repetitions_name_the_configurations_that_run(tmp_path, capsys):
    assert _main_with_repetitions(tmp_path / "runs.json", "C=2,R1=1") == 2
    assert "the configurations run are C, R1, R2" in capsys.readouterr().err
    assert _main_with_repetitions(tmp_path / "c.json", "C=2", "--configurations", "C") == 0


DEV = ["--question-set", "dev-plant", "--questions", "D01", "--repetitions", "1"]


def test_development_questions_are_accepted_for_a_check_only(tmp_path, capsys):
    out = tmp_path / "runs.json"
    assert run.main([*DEV, "--out", str(out)], model=RecordingModel(), environ={}) == 2
    assert "use --purpose check" in capsys.readouterr().err
    assert run.freeze_of("dev-plant") == "none (development questions)"


# The model file is large and sysmlpy reads it for most of a minute under coverage: the measure is paused, not the test.
@pytest.mark.no_cover
def test_the_text_of_r2_is_cut_to_the_context_given_and_the_examples_take_the_prefix(tmp_path):
    out = tmp_path / "runs.json"
    model = RecordingModel()
    arguments = [*DEV, "--purpose", "check", "--configurations", "R1", "R2", "--r2-context", "10000"]
    assert run.main([*arguments, "--out", str(out)], model=model, environ={}) == 0
    text = json.loads(out.read_text("utf-8"))["r2_text"]
    assert text["cut"] is True and text["message_chars"] <= text["budget_chars"] == run.r2_budget(10000)
    r1, r2 = sorted(model.systems, key=len)
    assert "GPCA-" not in r1 + r2
    assert "for example PLANT-R01" in r1 and "for example PLANT-R01" in r2


def test_a_context_too_small_or_already_known_is_refused(tmp_path, capsys, monkeypatch):
    out = str(tmp_path / "runs.json")
    assert run.main(["--out", out, "--r2-context", "2000"], model=RecordingModel(), environ={}) == 2
    assert "--r2-context must be more than" in capsys.readouterr().err
    monkeypatch.setattr(run, "setup", lambda *arguments: {"context_length": 24576})
    assert run.main(["--out", out, "--r2-context", "9000"], model=RecordingModel(), environ={}) == 2
    assert "does not report its context" in capsys.readouterr().err


@pytest.mark.parametrize(
    ("text", "prefix"), [('  - id: "CAR-R01"', "CAR"), ("- {id: SVM-R01}", "SVM"), ("requirements: []", "GPCA")]
)
def test_the_prefix_is_read_from_the_requirement_file(text, prefix):
    assert run.requirement_prefix(text) == prefix


def test_the_messages_of_the_pump_are_unchanged():
    assert run.with_prefix(run.R2_SYSTEM_MESSAGE, "GPCA") == run.R2_SYSTEM_MESSAGE


@pytest.mark.parametrize("name", run.V3_SHA256)
def test_a_question_set_of_version_3_is_frozen_and_runs_on_its_case_study(name):
    assert run.frozen_questions(name) is True
    assert run.freeze_of(name) == f"sha256:{run.V3_SHA256[name]}"
    document = run.yaml.safe_load(run.QUESTION_SETS[name].read_text(encoding="utf-8"))
    assert document["reference_links"] == f"{run.CASE_STUDIES[name]}/gold-links.csv"
    assert len(document["questions"]) == 40
