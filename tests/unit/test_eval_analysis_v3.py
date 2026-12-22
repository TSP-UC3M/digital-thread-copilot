"""Unit tests of the statistics of version 3 of the evaluation (plan step V3-1).

The statistics are checked on published or hand-computed values; the verdict on invented runs, never
measurements; the reading of files on the stored runs of version 2, against the numbers of eval/analysis.py.
"""

import dataclasses
import importlib.util
import json
import random
import statistics
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("analysis_v3", ROOT / "eval" / "analysis_v3.py")
v3 = importlib.util.module_from_spec(spec)
sys.modules["analysis_v3"] = v3
spec.loader.exec_module(v3)

RUNS = ROOT / "eval" / "runs"
HELDOUT = (RUNS / "v2r2-heldout.json", ROOT / "eval" / "questions-heldout.yaml")
XL = (RUNS / "v2-scale.json", ROOT / "eval" / "questions-xl.yaml")
THREE = {"C": 3, "R1": 3, "R2": 3}


def make_case(
    model="m",
    case_study="data/a",
    recall=(1.0,) * 40,
    r2=(0.5,) * 40,
    precision=1.0,
    wrong=0,
    prefix="A",
    r2_tokens=400,
):
    """Invented runs: one repetition, 2 identifiers cited per answer, `wrong` hallucinated in all."""
    runs = []
    for index, (mine, text) in enumerate(zip(recall, r2, strict=True)):
        for configuration, value in (("C", mine), ("R1", 0.0), ("R2", text)):
            bad = int(configuration == "C" and index < wrong)
            guarded = configuration == "C"
            runs.append(
                {
                    "question": f"{prefix}{index:02d}",
                    "configuration": configuration,
                    "repetition": 1,
                    "recall": value,
                    "precision_raw": precision,
                    "precision_guarded": precision if guarded else None,
                    "cited_raw": 2,
                    "hallucinated_raw": bad,
                    "cited_guarded": 2 if guarded else None,
                    "hallucinated_guarded": 0 if guarded else None,
                    "seconds": 1.0,
                    "usage": {"calls": [{"input_tokens": 100 if guarded else r2_tokens}]},
                }
            )
    summaries = {name: v3.analysis.summarize(runs, name) for name in v3.analysis.CONFIGURATIONS}
    return v3.CaseRuns(model, case_study, runs, summaries)


def make_model(name="m", small=None, large=None, middle=()):
    """A model whose thresholds all hold, unless another case is given."""
    small = small or [make_case(name, r2=(1.0,) * 40), make_case(name, "data/b", r2=(1.0,) * 40, prefix="B")]
    return small, [large or make_case(name, "data/l", prefix="L")], list(middle)


def decide(*models):
    small, large, middle = ([case for model in models for case in model[role]] for role in range(3))
    return {result.model: result for result in v3.verdicts(v3.assemble(small, large, middle))}


# Statistics


def test_wilson_interval_on_a_published_example():
    # Newcombe (1998), table I, method 3: 81 of 263 gives 0.2553 to 0.3662; 0 of 20 gives 0 to 0.1611.
    assert v3.wilson_interval(81, 263) == pytest.approx((0.2553, 0.3662), abs=5e-5)
    assert v3.wilson_interval(0, 20) == pytest.approx((0.0, 0.1611), abs=5e-5)


def test_wilson_interval_at_the_ends():
    assert v3.wilson_interval(0, 0) == (0.0, 1.0)
    assert v3.wilson_interval(0, 7)[0] == 0.0
    assert v3.wilson_interval(7, 7)[1] == 1.0
    with pytest.raises(ValueError, match="3 of 2"):
        v3.wilson_interval(3, 2)


def test_bootstrap_mean_interval_is_reproducible_and_near_the_normal_one():
    generator = random.Random(1)
    values = [generator.random() for _ in range(200)]
    low, high = v3.bootstrap_mean_interval(values, resamples=4000)
    assert (low, high) == v3.bootstrap_mean_interval(values, resamples=4000)
    half = 1.96 * statistics.stdev(values) / 200**0.5
    assert low == pytest.approx(statistics.fmean(values) - half, abs=0.005)
    assert high == pytest.approx(statistics.fmean(values) + half, abs=0.005)


def test_bootstrap_difference_of_constant_samples_is_exact():
    assert v3.bootstrap_difference_interval([0.8] * 5, [0.9] * 7, resamples=50) == pytest.approx((-0.1, -0.1))


def test_mann_whitney_on_hand_computed_values():
    # U = 0, mean 8, variance 4 x 4 x 9 / 12 = 12, z = 7.5 / sqrt(12) = 2.165, p = 0.0304.
    assert v3.mann_whitney([1, 2, 3, 4], [5, 6, 7, 8]) == pytest.approx(0.0304, abs=1e-4)
    # Ranks 1.5, 1.5, 3.5, 3.5: U = 0, mean 2, variance 4 / 12 x (5 - 12 / 12) = 4 / 3, z = 1.299, p = 0.1939.
    assert v3.mann_whitney([0, 0], [1, 1]) == pytest.approx(0.1939, abs=1e-4)
    assert v3.mann_whitney([1, 1, 1], [1, 1]) == 1.0
    assert v3.mann_whitney([3, 1, 4], [1, 5, 9]) == pytest.approx(v3.mann_whitney([1, 5, 9], [3, 1, 4]))


# Verdict


def test_both_models_accepted():
    results = decide(make_model("qwen"), make_model("copilot"))
    assert [r.decision for r in results.values()] == ["accepted", "accepted"]
    assert results["qwen"].test.n == 40
    assert results["qwen"].met == (True,) * 5
    assert v3.conclusion(list(results.values())) == "accepted for both models"
    assert v3.conclusion([results["qwen"]]) == "accepted"


def test_a_model_as_good_with_the_text_of_the_large_thread_is_rejected_by_threshold_4():
    tie = make_case("copilot", "data/l", r2=(1.0,) * 40, prefix="L")
    results = decide(make_model("qwen"), make_model("copilot", large=tie))
    assert results["copilot"].adjusted_p == 1.0
    assert results["copilot"].met == (True, True, True, False, True)
    assert results["copilot"].decision == "rejected"
    assert v3.conclusion(list(results.values())) == "accepted for qwen only"


def test_a_good_case_study_does_not_hide_a_bad_one():
    low = make_case(case_study="data/b", recall=(1.0,) * 32 + (0.0,) * 8, r2=(0.0,) * 40, prefix="B")
    result = decide(make_model(small=[make_case(), low]))["m"]
    assert statistics.fmean(case.recall for case in result.cases) == pytest.approx(0.9)
    assert result.met == (False, True, True, True, True)
    assert result.decision == "rejected"


@pytest.mark.parametrize(
    ("change", "failed"),
    [
        ({"precision": 0.89}, 2),
        ({"wrong": 5}, 3),  # 5 of 80 identifiers is 6.25 %, above 5 %
        ({"recall": (0.9,) * 40, "r2": (1.0,) * 40}, 5),  # 0.10 lower: the margin is reached
        ({"r2_tokens": 100}, 5),  # as many tokens as C
    ],
)
def test_threshold_2_3_or_5_alone_gives_partial_support(change, failed):
    result = decide(make_model(small=[make_case(**change)]))["m"]
    assert [number for number, met in enumerate(result.met, start=1) if not met] == [failed]
    assert result.decision == "partially supported"
    assert v3.conclusion([result]) == "rejected"


def test_holm_is_applied_over_the_models():
    # 6 positive differences: p = 2 / 64 = 0.03125, significant alone, 0.0625 once adjusted for two models.
    def model(name):
        return make_model(name, large=make_case(name, "data/l", r2=(0.9,) * 6 + (1.0,) * 34, prefix="L"))

    alone = decide(model("a"))["a"]
    assert alone.adjusted_p == pytest.approx(0.03125)
    assert alone.met[3]
    together = decide(model("a"), model("b"))
    assert together["a"].adjusted_p == pytest.approx(0.0625)
    assert not together["a"].met[3]


def test_a_significant_difference_in_favour_of_the_text_does_not_meet_threshold_4():
    worse = make_case(case_study="data/l", recall=(0.9,) * 40, r2=(1.0,) * 40, prefix="L")
    result = decide(make_model(large=worse))["m"]
    assert result.adjusted_p < 0.05
    assert not result.met[3]


# Next to the verdict


def test_non_inferiority_is_read_on_the_lower_bound():
    assert v3.NonInferiority(-0.05, -0.099, 0.0).shown
    assert not v3.NonInferiority(0.0, -0.10, 0.10).shown


def test_generalisation_compares_the_new_case_study_with_the_reference():
    same, p_value = v3.generalisation(make_case(case_study="data/b"), make_case())
    assert (same.difference, same.shown, p_value) == (0.0, True, 1.0)
    worse, _ = v3.generalisation(make_case(case_study="data/b", recall=(0.8,) * 40), make_case())
    assert worse.difference == pytest.approx(-0.2)
    assert not worse.shown


def test_page_shows_every_size_and_the_tokens():
    page = v3.render(v3.assemble(*make_model(middle=[make_case(case_study="data/mid", prefix="M")])))
    assert "| m | yes | yes | yes | yes | yes | accepted |" in page
    assert "+0.000 [+0.000, +0.000] | 100 and 400 |" in page
    for case_study in ("data/a", "data/b", "data/mid", "data/l"):
        assert f"| m | `{case_study}` | C | 40 | 1.000 [1.000, 1.000]" in page
    alone = v3.render(v3.assemble(*make_model(small=[make_case()])))
    assert "Generalisation" not in alone


# Grouping and files


def test_models_must_answer_the_same_questions_on_the_same_case_studies():
    with pytest.raises(v3.AnalysisError, match="given twice"):
        v3.group_by_model([make_case(), make_case()])
    with pytest.raises(v3.AnalysisError, match="runs missing"):
        v3.group_by_model([make_case("a"), make_case("a", "data/b"), make_case("b")])
    with pytest.raises(v3.AnalysisError, match="same questions"):
        v3.group_by_model([make_case("a"), make_case("b", prefix="Z")])


def test_the_verdict_needs_the_same_models_at_every_size():
    small, large, _ = make_model("a")
    with pytest.raises(v3.AnalysisError, match="needs small case studies and the large thread"):
        v3.assemble(small, [])
    with pytest.raises(v3.AnalysisError, match="models of the large thread"):
        v3.assemble(small, [make_case("b", "data/l", prefix="L")])
    with pytest.raises(v3.AnalysisError, match="models of the middle thread"):
        v3.assemble(small, large, [make_case("b", "data/mid", prefix="M")])
    with pytest.raises(v3.AnalysisError, match="one large thread"):
        v3.assemble(small, [*large, make_case("a", "data/l2", prefix="N")])


def test_missing_tokens_are_an_error():
    case = make_case()
    del case.runs[0]["usage"]
    with pytest.raises(v3.AnalysisError, match="input tokens missing for A00"):
        case.input_tokens("C")


def test_stored_runs_give_the_numbers_of_version_2(capsys):
    small, large = (f"{runs}:{questions}" for runs, questions in (HELDOUT, XL))
    assert v3.main([small, "--large", large, "--repetitions", "C=3,R1=3,R2=3"]) == 0
    page = capsys.readouterr().out
    for (path, questions), case_study in ((XL, "data/gpca-xl"), (HELDOUT, "data/gpca")):
        items = yaml.safe_load(questions.read_text(encoding="utf-8"))["questions"]
        summary = v3.analysis.summarize(v3.analysis.load_runs(path, items)["runs"], "C")
        row = next(line for line in page.splitlines() if f"`{case_study}` | C |" in line)
        assert f"| {statistics.fmean(summary.recall.values()):.3f} [" in row
        assert f"| {statistics.fmean(summary.precision_raw.values()):.3f} [" in row


def test_repetitions_may_differ_between_configurations(tmp_path):
    document = json.loads(HELDOUT[0].read_text(encoding="utf-8"))
    document["runs"] = [r for r in document["runs"] if r["configuration"] != "R1" or r["repetition"] == 1]
    path = tmp_path / "runs.json"
    path.write_text(json.dumps(document), encoding="utf-8")
    case = v3.load_case(path, HELDOUT[1], {"C": 3, "R1": 1, "R2": 3})
    assert len(case.runs) == 70
    with pytest.raises(v3.AnalysisError, match="H01 R1"):
        v3.load_case(path, HELDOUT[1], THREE)


@pytest.mark.parametrize(
    ("field", "value", "message"),
    [("purpose", "replication", "only a measurement"), ("fictitious", True, "fictitious"), ("case_study", "", "case")],
)
def test_only_real_measurements_of_a_named_case_study_are_read(tmp_path, field, value, message):
    document = json.loads(HELDOUT[0].read_text(encoding="utf-8"))
    document[field] = value
    path = tmp_path / "runs.json"
    path.write_text(json.dumps(document), encoding="utf-8")
    with pytest.raises(v3.AnalysisError, match=message):
        v3.load_case(path, HELDOUT[1], THREE)


def test_command_line(tmp_path, capsys):
    source = f"{HELDOUT[0]}:{HELDOUT[1]}"
    arguments = [source, "--large", f"{XL[0]}:{XL[1]}", "--repetitions"]
    out = tmp_path / "page.md"
    assert v3.main([*arguments, "qwen3-8b-ctx24k:C=3,R1=3,R2=3", "--out", str(out)]) == 0
    assert out.read_text(encoding="utf-8").startswith("## Verdict")
    assert v3.main([*arguments, "other:C=3,R1=3,R2=3"]) == 1
    assert "no --repetitions for the model qwen3-8b-ctx24k" in capsys.readouterr().err
    assert v3.main([*arguments, "C=3,R1=3"]) == 1
    assert v3.main([*arguments, "C=5,R1=3,R2=5"]) == 1
    assert v3.parse_input(r"C:\a\runs.json:C:\a\q.yaml") == (Path(r"C:\a\runs.json"), Path(r"C:\a\q.yaml"))
    with pytest.raises(SystemExit):
        v3.main(["runs.txt", "--large", source, "--repetitions", "C=3,R1=3,R2=3"])


@pytest.mark.parametrize(
    ("recorded", "code", "message"),
    [
        (3, 0, ""),
        ({"C": 3, "R1": 1, "R2": 3}, 0, ""),
        ({"C": 5, "R1": 1, "R2": 3}, 1, "runs missing or extra"),
        ({"C": 3}, 1, "give --repetitions"),
        (None, 1, "give --repetitions"),
    ],
)
def test_the_repetitions_are_read_from_the_run_file(tmp_path, capsys, recorded, code, message):
    document = json.loads(HELDOUT[0].read_text(encoding="utf-8"))
    if recorded != 3:
        document["runs"] = [r for r in document["runs"] if r["configuration"] != "R1" or r["repetition"] == 1]
    document["selection"]["repetitions"] = recorded
    path = tmp_path / "runs.json"
    path.write_text(json.dumps(document), encoding="utf-8")
    assert v3.main([f"{path}:{HELDOUT[1]}", "--large", f"{XL[0]}:{XL[1]}"]) == code
    assert message in capsys.readouterr().err


# Text of R2 cut to fit


def test_only_the_questions_answered_by_the_kept_text_are_kept(tmp_path):
    (tmp_path / "a.yaml").write_text("- A-R01\n- A-R010\n- A-R02\n", encoding="utf-8")
    items = [{"id": "Q1", "required": ["A-R01"]}, {"id": "Q2", "required": ["A-R01", "A-R02"]}]
    files = [{"path": "a.yaml", "chars": 24, "kept_chars": 17}]
    assert v3.answered_by_kept_text({"cut": True, "files": files}, items, tmp_path) == {"Q1"}
    files[0]["kept_chars"] = 0
    assert v3.answered_by_kept_text({"cut": True, "files": files}, items, tmp_path) == frozenset()
    assert v3.answered_by_kept_text({"cut": False}, items, tmp_path) is None
    files[0]["chars"] = 12
    with pytest.raises(v3.AnalysisError, match="not the file of the runs"):
        v3.answered_by_kept_text({"cut": True, "files": files}, items, tmp_path)


def test_the_page_gives_the_recall_on_the_questions_of_the_kept_text():
    large = make_case("m", "data/l", r2=(1.0,) * 10 + (0.0,) * 30, prefix="L")
    kept = dataclasses.replace(large, in_kept_text=frozenset(f"L{n:02d}" for n in range(20)))
    small, _, _ = make_model()
    page = v3.render(v3.assemble(small, [kept]))
    assert "| m | `data/l` | 20 of 40 | 1.000 | 0.500 |" in page
    assert "text given to R2" not in v3.render(v3.assemble(small, [large]))


def test_the_page_gives_the_recall_per_kind_and_the_sizes_without_the_whole_thread_questions():
    # Question 08 and the seven other whole-thread patterns fail with C on the large thread, and only them.
    recall = tuple(float(f"{n:02d}" not in v3.WHOLE_THREAD_PATTERNS) for n in range(40))
    kinds = {f"L{n:02d}": "impact" if n < 10 else "coverage" for n in range(40)}
    large = dataclasses.replace(make_case("m", "data/l", recall=recall, prefix="L"), kinds=kinds)
    small, _, _ = make_model()
    page = v3.render(v3.assemble(small, [large], [make_case("m", "data/m", prefix="M")]))
    assert "| m | `data/l` | impact | 10 | 0.800 | 0.000 | 0.500 |" in page
    assert "| m | `data/l` | 0.800 | 0.500 | 32 | 1.000 | 0.500 |" in page
    assert "| m | `data/m` | 1.000 | 0.500 | 32 | 1.000 | 0.500 |" in page
    assert "generated threads" not in v3.render(v3.assemble(small, [large]))
