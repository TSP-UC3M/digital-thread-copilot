"""Unit tests of the statistical analysis of the evaluation (plan step I4, docs/evaluation-protocol.md section 6).

Each statistic is checked on a hand-computed example and, for the exact tests, against a brute-force
enumeration of the sign assignments. The page generator runs on fictitious runs
(tests/fixtures/eval/fictitious-runs.json): invented values, never measurements.
"""

import copy
import importlib.util
import itertools
import json
import random
import statistics
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("analysis", ROOT / "eval" / "analysis.py")
analysis = importlib.util.module_from_spec(spec)
spec.loader.exec_module(analysis)

FICTITIOUS = ROOT / "tests" / "fixtures" / "eval" / "fictitious-runs.json"
QUESTIONS = yaml.safe_load((ROOT / "eval" / "questions.yaml").read_text(encoding="utf-8"))["questions"]


def brute_force_wilcoxon(differences):
    nonzero = [d for d in differences if d != 0]
    ranks = analysis.midranks([abs(d) for d in nonzero])
    total = sum(ranks)
    observed = abs(sum(r for r, d in zip(ranks, nonzero, strict=True) if d > 0) - total / 2)
    signs = list(itertools.product((0, 1), repeat=len(nonzero)))
    extreme = sum(1 for s in signs if abs(sum(r for r, k in zip(ranks, s, strict=True) if k) - total / 2) >= observed)
    return extreme / len(signs)


def brute_force_sign_flip(differences):
    observed = abs(sum(differences))
    signs = list(itertools.product((1, -1), repeat=len(differences)))
    sums = [abs(sum(s * d for s, d in zip(flip, differences, strict=True))) for flip in signs]
    return sum(1 for value in sums if value >= observed - 1e-9) / len(signs)


def test_midranks_share_the_mean_rank_of_ties():
    assert analysis.midranks([0.5, 0.2, 0.5, 1.0]) == [2.5, 1.0, 2.5, 4.0]


def test_wilcoxon_on_three_positive_differences():
    # Ranks 1, 2, 3; W+ = 6; only the sums 0 and 6 are as extreme: 2 of 8 sign assignments.
    result = analysis.wilcoxon([0.1, 0.2, 0.3])
    assert (result.n, result.zeros, result.w_plus, result.w_minus) == (3, 0, 6, 0)
    assert result.p_value == pytest.approx(0.25)
    assert result.rank_biserial == 1


def test_wilcoxon_needs_six_differences_in_the_same_direction_to_reach_the_level():
    # Protocol, section 6: the exact test cannot reach 0.05 with fewer than 6 non-zero differences.
    assert analysis.wilcoxon([0.1, 0.2, 0.3, 0.4, 0.5]).p_value == pytest.approx(2 / 32)
    assert analysis.wilcoxon([0.1, 0.2, 0.3, 0.4, 0.5, 0.6]).p_value == pytest.approx(2 / 64)


def test_wilcoxon_drops_zero_differences_and_counts_them():
    result = analysis.wilcoxon([0.0, 0.1, 0.0, -0.2, 0.3])
    assert (result.n, result.zeros) == (3, 2)
    assert (result.w_plus, result.w_minus) == (4, 2)
    assert result.rank_biserial == pytest.approx(1 / 3)


def test_wilcoxon_without_non_zero_difference_is_not_significant():
    result = analysis.wilcoxon([0.0, 0.0])
    assert (result.n, result.zeros, result.p_value, result.rank_biserial) == (0, 2, 1.0, 0.0)


@pytest.mark.parametrize("seed", range(20))
def test_wilcoxon_equals_the_enumeration_of_signs_with_ties(seed):
    generator = random.Random(seed)
    differences = [generator.choice([-1, 1]) * generator.choice([0, 1 / 3, 0.5, 2 / 3, 1]) for _ in range(10)]
    assert analysis.wilcoxon(differences).p_value == pytest.approx(brute_force_wilcoxon(differences))


@pytest.mark.parametrize("seed", range(20))
def test_sign_flip_equals_the_enumeration_of_signs(seed):
    generator = random.Random(seed)
    differences = [generator.choice([-1, 1]) * generator.choice([0, 0.25, 0.5, 1]) for _ in range(9)]
    assert analysis.sign_flip_p_value(differences) == pytest.approx(brute_force_sign_flip(differences))


def test_sign_flip_on_three_positive_differences():
    assert analysis.sign_flip_p_value([1, 2, 3]) == pytest.approx(0.25)
    assert analysis.sign_flip_p_value([0, 0]) == 1.0


def test_holm_adjustment():
    # Sorted: 0.01 x 3 = 0.03; 0.03 x 2 = 0.06; 0.04 x 1 = 0.04, raised to 0.06 (step-down).
    assert analysis.holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])
    assert analysis.holm([0.5, 0.6]) == pytest.approx([1.0, 1.0])


def test_quantile_interpolates_between_order_statistics():
    assert analysis.quantile([0.1, 0.5, 0.2, 0.9], 0.025) == pytest.approx(0.1075)
    assert analysis.quantile([1, 2, 3], 0.5) == 2


def test_bootstrap_interval_is_reproducible_and_contains_the_median():
    differences = [0.0, 0.1, 0.2, 0.3, 0.5, 0.0, 0.4]
    first = analysis.bootstrap_median_interval(differences, resamples=2000)
    assert first == analysis.bootstrap_median_interval(differences, resamples=2000)
    assert first[0] <= statistics.median(differences) <= first[1]


def threshold_results(recall, precision, hallucination, difference, p_value):
    names = [f"Q{n:02d}" for n in range(1, 21)]

    def summary(recall_value, precision_value, pooled):
        return analysis.Summary(
            recall=dict.fromkeys(names, recall_value),
            precision_raw=dict.fromkeys(names, precision_value),
            precision_guarded={},
            hallucination_raw={},
            pooled_hallucination_raw=pooled,
            pooled_hallucination_guarded=None,
            mean_seconds=1.0,
            unstable_questions=0,
            max_recall_range=0.0,
        )

    test = analysis.Wilcoxon(20, 0, 0, 0, p_value)
    return analysis.thresholds(summary(recall, precision, hallucination), summary(recall - difference, 0, 0), test)


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        ((0.95, 0.95, 0.01, 0.10, 0.01), "accepted"),
        ((0.95, 0.85, 0.01, 0.10, 0.01), "partially supported"),
        ((0.95, 0.95, 0.08, 0.10, 0.01), "partially supported"),
        ((0.85, 0.95, 0.01, 0.10, 0.01), "rejected"),
        ((0.95, 0.95, 0.01, 0.10, 0.20), "rejected"),
        ((0.95, 0.95, 0.01, -0.10, 0.01), "rejected"),
    ],
)
def test_decision_follows_section_5_of_the_protocol(values, expected):
    assert analysis.decision(threshold_results(*values)) == expected


def test_each_threshold_has_its_own_verdict_and_a_non_significant_test_is_called_inconclusive():
    results = threshold_results(0.95, 0.85, 0.01, 0.02, 0.30)
    assert [t.verdict for t in results] == ["accepted", "rejected", "accepted", "rejected"]
    assert "inconclusive" in results[3].note
    assert results[0].measured == "0.950"


def test_the_thresholds_are_inclusive():
    results = threshold_results(0.90, 0.90, 0.05, 0.10, 0.01)
    assert all(t.met for t in results)


@pytest.fixture(scope="module")
def runs():
    return json.loads(FICTITIOUS.read_text(encoding="utf-8"))


def test_the_fixture_is_marked_fictitious_and_complete(runs, tmp_path):
    assert runs["fictitious"] is True
    assert len(runs["runs"]) == len(QUESTIONS) * 3 * 3
    assert analysis.load_runs(FICTITIOUS, QUESTIONS) == runs


@pytest.mark.parametrize(
    ("change", "message"),
    [
        (lambda d: d["runs"].pop(), "missing"),
        (lambda d: d["runs"].append(dict(d["runs"][0])), "given twice"),
        (lambda d: d["runs"][0].update(question="Q99"), "unknown question"),
        (lambda d: d["runs"][0].update(configuration="R3"), "unknown configuration"),
        (lambda d: d.update(format="other"), "format"),
        (lambda d: d["runs"][0].pop("recall"), "missing field recall"),
        (lambda d: d["runs"][0].update(recall=1.5), "between 0 and 1"),
        (lambda d: d["runs"][0].update(cited_raw=-1), "non-negative integer"),
        (lambda d: d["runs"][0].update(hallucinated_raw=9), "larger than cited_raw"),
        (lambda d: d["runs"][0].update(precision_guarded=None), "must be given"),
        (lambda d: d["runs"][1].update(cited_guarded=1), "must be null"),
        (lambda d: d["runs"][0].update(seconds="12"), "seconds"),
        (lambda d: d.update(fictitious=False, provider=""), "setup field missing: provider"),
        (lambda d: d.update(excluded=[{"question": "Q09", "reason": ""}]), "needs a known identifier"),
    ],
)
def test_an_incomplete_or_inconsistent_run_file_is_refused(runs, tmp_path, change, message):
    broken = copy.deepcopy(runs)
    change(broken)
    path = tmp_path / "runs.json"
    path.write_text(json.dumps(broken), encoding="utf-8")
    with pytest.raises(analysis.AnalysisError, match=message):
        analysis.load_runs(path, QUESTIONS)


def test_pooled_hallucination_counts_identifiers_not_runs(runs):
    summary = analysis.summarize(runs["runs"], "C")
    mine = [run for run in runs["runs"] if run["configuration"] == "C"]
    expected = sum(r["hallucinated_raw"] for r in mine) / sum(r["cited_raw"] for r in mine)
    assert summary.pooled_hallucination_raw == pytest.approx(expected)
    assert len(summary.recall) == 20


def test_the_page_has_every_item_asked_by_step_i4(runs):
    page = analysis.render(runs, QUESTIONS, "tests/fixtures/eval/fictitious-runs.json")
    assert '!!! danger "Fictitious data"' in page
    assert "| Questions | 20 (6 coverage, 7 impact, 7 traceability) |" in page
    assert "| Participants of the manual baseline | 0 |" in page
    table = [line for line in page.splitlines() if line.startswith(("| 1 |", "| 2 |", "| 3 |", "| 4 |"))]
    assert len(table) == 4
    assert all(line.split("|")[4].strip().split()[0] in {"accepted", "rejected"} for line in table)
    assert "**Decision on the hypothesis: " in page
    assert "Not measured" in page
    threats = page.split("## Threats to validity")[1]
    assert threats.count("\n| Conclusion |") + threats.count("\n| Internal |") >= 4
    assert len(analysis.THREATS) >= 4


def test_the_page_is_regenerated_identically_and_check_mode_detects_a_stale_page(tmp_path):
    out = tmp_path / "05-evaluation.md"
    assert analysis.main([str(FICTITIOUS), "--out", str(out)]) == 0
    first = out.read_text(encoding="utf-8")
    assert analysis.main([str(FICTITIOUS), "--out", str(out), "--check"]) == 0
    out.write_text(first.replace("accepted", "rejected"), encoding="utf-8")
    assert analysis.main([str(FICTITIOUS), "--out", str(out), "--check"]) == 1
    analysis.main([str(FICTITIOUS), "--out", str(out)])
    assert out.read_text(encoding="utf-8") == first


def test_the_published_page_is_not_generated_from_fictitious_runs():
    page = (ROOT / "docs" / "05-evaluation.md").read_text(encoding="utf-8")
    assert "Fictitious data" not in page


def test_an_excluded_question_is_dropped_from_every_configuration_and_listed(runs, tmp_path):
    # Protocol, section 2, rule 3: a question found wrong after the freeze is excluded, with the reason.
    changed = copy.deepcopy(runs)
    changed["excluded"] = [{"question": "Q09", "reason": "fictitious reason"}]
    changed["deviations"] = ["fictitious deviation"]
    path = tmp_path / "runs.json"
    path.write_text(json.dumps(changed), encoding="utf-8")
    document = analysis.load_runs(path, QUESTIONS)
    assert len(document["runs"]) == 19 * 3 * 3
    assert all(run["question"] != "Q09" for run in document["runs"])
    page = analysis.render(document, QUESTIONS, "runs.json")
    assert "; 1 excluded of 20, see the deviations |" in page
    assert "| Questions | 19 |" in page
    assert "- Q09 excluded from every configuration: fictitious reason" in page
    assert "- fictitious deviation" in page


def test_a_real_run_file_names_its_setup(runs):
    page = analysis.render(runs, QUESTIONS, "runs.json")
    for row in (
        "Model version or digest",
        "Provider",
        "Reasoning setting",
        "SDK version",
        "Commit of the code",
        "Runs from, to",
        "Seed of the run order",
    ):
        assert f"| {row} | " in page
    assert "## Deviations from the protocol\n\nNone." in page
    assert "at most 5 % |" in page


def replication_of(runs: dict) -> dict:
    """The fictitious runs relabelled as a replication with another model and other settings."""
    return {**copy.deepcopy(runs), "purpose": "replication", "model": "auto", "wire_api": "completions"}


def test_a_replication_is_refused_as_the_runs_that_decide(runs, tmp_path):
    path = tmp_path / "replication.json"
    path.write_text(json.dumps(replication_of(runs)), encoding="utf-8")
    with pytest.raises(analysis.AnalysisError, match="never decides the hypothesis"):
        analysis.load_measurement(path, QUESTIONS)
    assert analysis.main([str(path), "--out", str(tmp_path / "page.md")]) == 2


def test_only_a_replication_is_accepted_with_the_replication_option(runs, tmp_path):
    with pytest.raises(analysis.AnalysisError, match="purpose must be 'replication'"):
        analysis.load_replication(FICTITIOUS, QUESTIONS)


def test_the_replication_has_its_own_table_and_leaves_the_verdict_unchanged(runs):
    source = "tests/fixtures/eval/fictitious-runs.json"
    without = analysis.render(runs, QUESTIONS, source)
    replication = replication_of(runs)
    with_it = analysis.render(runs, QUESTIONS, source, (replication, "eval/runs/replication.json"))
    section = with_it.split("## Replication with another model (does not decide the hypothesis)")[1]
    section = section.split("## Deviations from the protocol")[0]
    assert without == with_it.replace(
        "## Replication with another model (does not decide the hypothesis)" + section, ""
    )
    c = [run for run in replication["runs"] if run["configuration"] == "C"]
    cited, hallucinated = sum(r["cited_raw"] for r in c), sum(r["hallucinated_raw"] for r in c)
    assert f"| C, raw answer | {analysis.Summary.mean(analysis.summarize(c, 'C').recall):.3f} |" in section
    assert f"| {hallucinated} of {cited} |" in section
    assert "never in the verdict (ADR-0015)" in section
    assert "API `completions` (measurement: `not given`)" in section
    assert "chosen by GitHub Copilot" in section


def test_the_published_page_shows_the_stored_replication_apart():
    page = (ROOT / "docs" / "05-evaluation.md").read_text(encoding="utf-8")
    verdict, rest = page.split("## Replication with another model (does not decide the hypothesis)")
    assert "eval/runs/replication-copilot-auto.json" in rest
    assert "replication-copilot-auto" not in verdict
    assert (
        analysis.main(
            [
                str(ROOT / "eval" / "runs" / "measurement.json"),
                "--replication",
                str(ROOT / "eval" / "runs" / "replication-copilot-auto.json"),
                "--out",
                str(ROOT / "docs" / "05-evaluation.md"),
                "--check",
            ]
        )
        == 0
    )
