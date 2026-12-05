"""Statistical analysis of the evaluation and generator of docs/05-evaluation.md (plan step I4).

Written before the runs, as section 6 of docs/evaluation-protocol.md asks, and run on the frozen result
files. Pure Python: no dependency beyond PyYAML, so that the numbers can be regenerated anywhere.

Input: one JSON file of runs (format `dtc-eval-runs/1`), one record per run with the metrics of that run as
computed by the evaluation command (step I2, FR-EVAL-01):

    {"format": "dtc-eval-runs/1", "fictitious": false,
     "model": "...", "model_version": "...", "provider": "...", "reasoning": "...", "sdk_version": "...",
     "commit": "...", "freeze_tag": "...", "order_seed": 1, "started": "...", "finished": "...",
     "excluded": [{"question": "Q09", "reason": "..."}], "deviations": ["..."],
     "secondary": {"measured": false, "participants": 0},
     "runs": [{"question": "Q01", "configuration": "C", "repetition": 1,
               "recall": 1.0, "precision_raw": 1.0, "precision_guarded": 1.0,
               "cited_raw": 2, "hallucinated_raw": 0, "cited_guarded": 2, "hallucinated_guarded": 0,
               "seconds": 12.3}, ...]}

`precision_guarded`, `cited_guarded` and `hallucinated_guarded` are null outside configuration C. The setup
fields from `model_version` to `finished` are required unless `fictitious` is true (protocol, sections 3 and 9).
`excluded` lists the questions found wrong after the freeze (protocol, section 2, rule 3): their runs are
dropped from every configuration. `excluded` and `deviations` are optional and listed on the page.
Other fields (raw answers, tool calls, tokens) may be present and are ignored.

A replication (`"purpose": "replication"`, same format) is read only through `--replication`: it gets a
descriptive table of its own on the page and never enters the verdict (ADR-0015). A file with this purpose
given as the main runs is refused.

Usage:
    python eval/analysis.py RUNS.json [--replication REPLICATION.json] [--out docs/05-evaluation.md] [--check]
"""

import argparse
import itertools
import json
import random
import statistics
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = ROOT / "eval" / "questions.yaml"
PAGE = ROOT / "docs" / "05-evaluation.md"
FORMAT = "dtc-eval-runs/1"
CONFIGURATIONS = ("C", "R1", "R2")
REPETITIONS = 3
LEVEL = 0.05
RECALL_THRESHOLD = 0.90
PRECISION_THRESHOLD = 0.90
HALLUCINATION_THRESHOLD = 0.05
BOOTSTRAP_RESAMPLES = 10_000
BOOTSTRAP_SEED = 20261208
EPSILON = 1e-12
SETUP_FIELDS = (
    "model",
    "model_version",
    "provider",
    "reasoning",
    "sdk_version",
    "commit",
    "freeze_tag",
    "order_seed",
    "started",
    "finished",
)
GUARDED_FIELDS = ("precision_guarded", "cited_guarded", "hallucinated_guarded")
PROPORTION_FIELDS = ("recall", "precision_raw", "precision_guarded")
COUNT_FIELDS = ("cited_raw", "hallucinated_raw", "cited_guarded", "hallucinated_guarded")
RUN_FIELDS = ("question", "configuration", "repetition", *PROPORTION_FIELDS, *COUNT_FIELDS, "seconds")

THREATS = (
    (
        "Conclusion",
        "20 questions give low power, and ceiling effects (many recalls at 1) reduce it further.",
        "Power stated before the runs (protocol, section 6); effect size and interval reported; a "
        "non-significant result is called inconclusive.",
    ),
    (
        "Conclusion",
        "Several metrics and comparisons.",
        "One primary metric decides; the other comparisons are adjusted by Holm and called exploratory.",
    ),
    (
        "Conclusion",
        "Answers vary from run to run and the SDK exposes no temperature or seed.",
        "3 repetitions per question; variability reported below.",
    ),
    (
        "Internal",
        "Questions and reference answers are written by the team that builds the copilot.",
        "Frozen by a tag before any run; reviewed by a non-author; derived from the reference links by script.",
    ),
    (
        "Internal",
        "Wording of one question (Q09) proposed by an AI assistant and accepted by its author; English of the "
        "others corrected by the assistant: possible bias towards the sentence patterns of an LLM.",
        "Every question designed and validated by the members; reference answers derived by script.",
    ),
    (
        "Internal",
        "The tools may be tuned on the evaluation questions.",
        "Smoke questions used in development are separate from the 20 evaluation questions.",
    ),
    (
        "Internal",
        "Provider drift during the runs.",
        "Runs in an order drawn at random with a recorded seed; dates recorded.",
    ),
    (
        "Construct",
        "Citing the right identifiers is not the same as a useful answer.",
        "Stated as a limit; the manual baseline was meant to give a second view and was not measured.",
    ),
    (
        "Construct",
        "The guardrail changes precision and the hallucination rate.",
        "Thresholds read on the raw answer of the agent; values after the guardrail reported next to them.",
    ),
    (
        "External",
        "One small case study, written in part by the team, which fits entirely in the context of R2.",
        "No claim beyond this case; the scaling argument belongs to the discussion, not to the criterion.",
    ),
    (
        "External",
        "One model and one provider.",
        "Stated as a limit; a replication with another model is reported only if the team runs it.",
    ),
)
"""Threats to validity, after Wohlin et al. (protocol, section 8)."""


class AnalysisError(ValueError):
    """The run file is incomplete or inconsistent with the frozen questions."""


# Statistics


def midranks(values: list[float]) -> list[float]:
    """Ranks of `values` from 1, ties sharing the mean of their ranks."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0] * len(values)
    start = 0
    while start < len(order):
        end = start
        while end + 1 < len(order) and abs(values[order[end + 1]] - values[order[start]]) <= EPSILON:
            end += 1
        for position in range(start, end + 1):
            ranks[order[position]] = (start + end) / 2 + 1
        start = end + 1
    return ranks


@dataclass(frozen=True)
class Wilcoxon:
    """Wilcoxon signed-rank test, two-sided, exact, zero differences dropped."""

    n: int
    zeros: int
    w_plus: float
    w_minus: float
    p_value: float

    @property
    def rank_biserial(self) -> float:
        """Matched-pairs rank-biserial correlation, (W+ - W-) / (W+ + W-); 0 without non-zero difference."""
        total = self.w_plus + self.w_minus
        return 0.0 if total == 0 else (self.w_plus - self.w_minus) / total


def wilcoxon(differences: list[float]) -> Wilcoxon:
    """Exact null distribution of W+ over the 2^n sign assignments of the (mid)ranks, by counting sums."""
    nonzero = [d for d in differences if abs(d) > EPSILON]
    zeros = len(differences) - len(nonzero)
    ranks = midranks([abs(d) for d in nonzero])
    w_plus = sum(r for r, d in zip(ranks, nonzero, strict=True) if d > 0)
    w_minus = sum(ranks) - w_plus
    if not nonzero:
        return Wilcoxon(0, zeros, 0.0, 0.0, 1.0)
    doubled = [round(2 * r) for r in ranks]  # midranks are multiples of 0.5
    total = sum(doubled)
    counts = [0] * (total + 1)
    counts[0] = 1
    for rank in doubled:
        for value in range(total, rank - 1, -1):
            counts[value] += counts[value - rank]
    observed = abs(2 * round(2 * w_plus) - total)
    extreme = sum(count for value, count in enumerate(counts) if abs(2 * value - total) >= observed)
    return Wilcoxon(len(nonzero), zeros, w_plus, w_minus, min(1.0, extreme / 2 ** len(nonzero)))


def sign_flip_p_value(differences: list[float]) -> float:
    """Exact two-sided sign-flip permutation test on the mean difference (meet in the middle)."""
    if not differences:
        return 1.0
    observed = abs(sum(differences)) - 1e-9

    def sums(values: list[float]) -> list[float]:
        return sorted(sum(s * v for s, v in zip(signs, values, strict=True)) for signs in _signs(len(values)))

    half = len(differences) // 2
    left, right = sums(differences[:half]), sums(differences[half:])
    extreme = 0
    for x in left:
        extreme += len(right) - bisect_left(right, observed - x)  # x + y >= observed
        extreme += bisect_right(right, -observed - x)  # x + y <= -observed
    if observed < 0:  # every sum is extreme; the two counts above overlap
        extreme = len(left) * len(right)
    return min(1.0, extreme / (len(left) * len(right)))


def _signs(n: int):
    return itertools.product((1, -1), repeat=n)


def quantile(values: list[float], q: float) -> float:
    """Quantile with linear interpolation between order statistics (the default of most packages)."""
    ordered = sorted(values)
    position = (len(ordered) - 1) * q
    low = int(position)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (position - low)


def bootstrap_median_interval(
    differences: list[float], resamples: int = BOOTSTRAP_RESAMPLES, seed: int = BOOTSTRAP_SEED
) -> tuple[float, float]:
    """Percentile 95 % interval of the median of the differences, resampling the questions."""
    generator = random.Random(seed)
    n = len(differences)
    medians = [statistics.median(generator.choices(differences, k=n)) for _ in range(resamples)]
    return quantile(medians, 0.025), quantile(medians, 0.975)


def format_p(p: float) -> str:
    """A p-value with 4 decimals, or "< 0.0001"."""
    return "< 0.0001" if p < 0.0001 else f"{p:.4f}"


def percent(value: float) -> str:
    """A rate as a percentage with one decimal and a space before the sign, as in the protocol."""
    return f"{100 * value:.1f} %"


def holm(p_values: list[float]) -> list[float]:
    """Holm step-down adjustment, in the order of `p_values`."""
    m = len(p_values)
    order = sorted(range(m), key=lambda i: p_values[i])
    adjusted = [0.0] * m
    running = 0.0
    for step, index in enumerate(order):
        running = max(running, min(1.0, (m - step) * p_values[index]))
        adjusted[index] = running
    return adjusted


# Metrics per question and configuration


@dataclass(frozen=True)
class Summary:
    """Values of one configuration: per question means, pooled hallucination, variability."""

    recall: dict[str, float]
    precision_raw: dict[str, float]
    precision_guarded: dict[str, float]
    hallucination_raw: dict[str, float]
    pooled_hallucination_raw: float
    pooled_hallucination_guarded: float | None
    mean_seconds: float
    unstable_questions: int
    max_recall_range: float

    @staticmethod
    def mean(values: dict[str, float]) -> float:
        return statistics.fmean(values.values()) if values else float("nan")


def _is_number(value) -> bool:
    return isinstance(value, int | float) and not isinstance(value, bool)


def _check_run(run: dict) -> None:
    """Fields, nulls and ranges of one run; raise AnalysisError."""
    missing = [field for field in RUN_FIELDS if field not in run]
    where = f"run {run.get('question')} {run.get('configuration')} {run.get('repetition')}"
    if missing:
        raise AnalysisError(f"{where}: missing field {', '.join(missing)}")
    if run["configuration"] not in CONFIGURATIONS:
        raise AnalysisError(f"unknown configuration {run['configuration']!r}")
    guarded = run["configuration"] == "C"
    for field in GUARDED_FIELDS:
        if guarded != (run[field] is not None):
            raise AnalysisError(f"{where}: {field} must be {'given' if guarded else 'null'} in this configuration")
    for field in PROPORTION_FIELDS:
        value = run[field]
        if value is not None and not (_is_number(value) and 0 <= value <= 1):
            raise AnalysisError(f"{where}: {field} must be between 0 and 1")
    for field in COUNT_FIELDS:
        value = run[field]
        if value is not None and not (isinstance(value, int) and not isinstance(value, bool) and value >= 0):
            raise AnalysisError(f"{where}: {field} must be a non-negative integer")
    for kind in ("raw", "guarded"):
        if (guarded or kind == "raw") and run[f"hallucinated_{kind}"] > run[f"cited_{kind}"]:
            raise AnalysisError(f"{where}: hallucinated_{kind} is larger than cited_{kind}")
    if not (_is_number(run["seconds"]) and run["seconds"] >= 0):
        raise AnalysisError(f"{where}: seconds must be a non-negative number")


def load_runs(path: Path, questions: list[dict]) -> dict:
    """Read and check the run file against the frozen questions; raise AnalysisError.

    Returns the document with the runs of the excluded questions removed.
    """
    document = json.loads(path.read_text(encoding="utf-8"))
    if document.get("format") != FORMAT:
        raise AnalysisError(f"{path}: format must be {FORMAT!r}")
    if not isinstance(document.get("fictitious"), bool):
        raise AnalysisError(f"{path}: fictitious must be true or false")
    if not document["fictitious"]:
        absent = [field for field in SETUP_FIELDS if document.get(field) in (None, "")]
        if absent:
            raise AnalysisError(f"{path}: setup field missing: {', '.join(absent)} (protocol, sections 3 and 9)")
    all_ids = [question["id"] for question in questions]
    excluded = document.get("excluded", [])
    for item in excluded:
        if item.get("question") not in all_ids or not str(item.get("reason", "")).strip():
            raise AnalysisError(f"excluded question {item!r} needs a known identifier and a reason")
    excluded_ids = {item["question"] for item in excluded}
    ids = [q for q in all_ids if q not in excluded_ids]
    if not ids:
        raise AnalysisError("every question is excluded")
    seen = defaultdict(set)
    kept = []
    for run in document["runs"]:
        _check_run(run)
        if run["question"] in excluded_ids:
            continue
        kept.append(run)
        if run["question"] not in ids:
            raise AnalysisError(f"unknown question {run['question']!r}")
        if run["configuration"] not in CONFIGURATIONS:
            raise AnalysisError(f"unknown configuration {run['configuration']!r}")
        key = (run["question"], run["configuration"])
        if run["repetition"] in seen[key]:
            raise AnalysisError(f"repetition {run['repetition']} of {key} given twice")
        seen[key].add(run["repetition"])
    missing = [f"{q} {c}" for q in ids for c in CONFIGURATIONS if seen[(q, c)] != set(range(1, REPETITIONS + 1))]
    if missing:
        raise AnalysisError(f"runs missing or extra for: {', '.join(missing)}")
    return {**document, "runs": kept}


REPLICATION = "replication"
"""Value of the field `purpose` of a replication run file (ADR-0015, decision I2-REP)."""


def load_measurement(path: Path, questions: list[dict]) -> dict:
    """The run file that decides the hypothesis; a replication is refused (ADR-0015)."""
    document = load_runs(path, questions)
    if document.get("purpose") == REPLICATION:
        raise AnalysisError(f"{path} is a replication: it never decides the hypothesis; give it with --replication")
    return document


def load_replication(path: Path, questions: list[dict]) -> dict:
    """A replication run file, checked like the measurement; its purpose must be `replication`."""
    document = load_runs(path, questions)
    if document.get("purpose") != REPLICATION:
        raise AnalysisError(f"{path}: purpose must be {REPLICATION!r} for --replication")
    return document


def replication_section(replication: dict, measurement: dict, source: str) -> list[str]:
    """Descriptive table of a replication, apart from the verdict (ADR-0015): no test, no threshold."""
    runs = replication["runs"]
    served: dict[str, int] = defaultdict(int)
    for run in runs:
        for model in (run.get("usage") or {}).get("served_models", []):
            served[model] += 1

    def counts(configuration: str, kind: str) -> str:
        mine = [run for run in runs if run["configuration"] == configuration]
        cited = sum(run[f"cited_{kind}"] for run in mine)
        hallucinated = sum(run[f"hallucinated_{kind}"] for run in mine)
        return f"{hallucinated} of {cited}"

    summaries = {c: summarize(runs, c) for c in CONFIGURATIONS}
    c = summaries["C"]
    lines = [
        "## Replication with another model (does not decide the hypothesis)",
        "",
        f"Generated from `{source}` ({len(runs)} runs, {replication.get('started', 'not given')} to "
        f"{replication.get('finished', 'not given')}). Reported apart and never in the verdict (ADR-0015); "
        "descriptive only, no test.",
        "",
        "| Configuration | Mean recall | Mean precision | Hallucinated of cited identifiers |",
        "| --- | --- | --- | --- |",
        f"| C, raw answer | {Summary.mean(c.recall):.3f} | {Summary.mean(c.precision_raw):.3f} | "
        f"{counts('C', 'raw')} |",
        f"| C, after the guardrail | {Summary.mean(c.recall):.3f} | {Summary.mean(c.precision_guarded):.3f} | "
        f"{counts('C', 'guarded')} |",
    ]
    for name in ("R1", "R2"):
        s = summaries[name]
        lines.append(
            f"| {name} | {Summary.mean(s.recall):.3f} | {Summary.mean(s.precision_raw):.3f} | {counts(name, 'raw')} |"
        )

    def get(document: dict, field: str) -> str:
        return str(document.get(field) or "not given")

    model = get(replication, "model")
    chosen = ", chosen by GitHub Copilot for each call" if model == "auto" else ""
    served_text = ", ".join(f"{name} ({n} runs)" for name, n in sorted(served.items(), key=lambda kv: -kv[1]))
    lines += [
        "",
        "Recall is read on the raw answer in both rows of C.",
        "",
        f"- Model `{model}`: {replication.get('model_version', 'version not given')}{chosen}"
        + (f"; served by {served_text}, as reported by the SDK." if served_text else "."),
        f"- API `{get(replication, 'wire_api')}` (measurement: `{get(measurement, 'wire_api')}`); "
        f"reasoning: {get(replication, 'reasoning')} (measurement: {get(measurement, 'reasoning')}).",
        "- This is therefore not the configuration of the measurement: the same questions, configurations, "
        "repetitions and harness, with another model and other settings.",
        "",
    ]
    return lines


def summarize(runs: list[dict], configuration: str) -> Summary:
    mine = [run for run in runs if run["configuration"] == configuration]
    by_question = defaultdict(list)
    for run in mine:
        by_question[run["question"]].append(run)

    def means(field: str) -> dict[str, float]:
        return {
            q: statistics.fmean(run[field] for run in rs)
            for q, rs in sorted(by_question.items())
            if all(run[field] is not None for run in rs)
        }

    def rate(run: dict, kind: str) -> float:
        cited = run[f"cited_{kind}"]
        return 0.0 if not cited else run[f"hallucinated_{kind}"] / cited

    def pooled(kind: str) -> float | None:
        if any(run[f"cited_{kind}"] is None for run in mine):
            return None
        cited = sum(run[f"cited_{kind}"] for run in mine)
        return 0.0 if cited == 0 else sum(run[f"hallucinated_{kind}"] for run in mine) / cited

    ranges = {q: max(r["recall"] for r in rs) - min(r["recall"] for r in rs) for q, rs in by_question.items()}
    return Summary(
        recall=means("recall"),
        precision_raw=means("precision_raw"),
        precision_guarded=means("precision_guarded"),
        hallucination_raw={q: statistics.fmean(rate(r, "raw") for r in rs) for q, rs in sorted(by_question.items())},
        pooled_hallucination_raw=pooled("raw"),
        pooled_hallucination_guarded=pooled("guarded"),
        mean_seconds=statistics.fmean(run["seconds"] for run in mine),
        unstable_questions=sum(1 for value in ranges.values() if value > EPSILON),
        max_recall_range=max(ranges.values()),
    )


def paired(a: dict[str, float], b: dict[str, float]) -> list[float]:
    """Differences a - b per question, in the order of the question identifiers."""
    return [a[q] - b[q] for q in sorted(a)]


# Verdict


@dataclass(frozen=True)
class Threshold:
    number: int
    name: str
    measured: str
    met: bool
    note: str = ""

    @property
    def verdict(self) -> str:
        return "accepted" if self.met else "rejected"


def thresholds(c: Summary, r2: Summary, test: Wilcoxon) -> list[Threshold]:
    recall, precision = Summary.mean(c.recall), Summary.mean(c.precision_raw)
    hallucination = c.pooled_hallucination_raw
    difference = recall - Summary.mean(r2.recall)
    significant = difference > 0 and test.p_value < LEVEL
    note = "" if significant else "not significant: inconclusive, not evidence of no difference (protocol, section 6)"
    return [
        Threshold(1, f"Mean recall of C at least {RECALL_THRESHOLD:.2f}", f"{recall:.3f}", recall >= RECALL_THRESHOLD),
        Threshold(
            2,
            f"Mean precision of C, raw answer, at least {PRECISION_THRESHOLD:.2f}",
            f"{precision:.3f}",
            precision >= PRECISION_THRESHOLD,
        ),
        Threshold(
            3,
            f"Pooled hallucination rate of C, raw answer, at most {100 * HALLUCINATION_THRESHOLD:g} %",
            percent(hallucination),
            hallucination <= HALLUCINATION_THRESHOLD,
        ),
        Threshold(
            4,
            f"Recall of C higher than R2, Wilcoxon p < {LEVEL}",
            f"difference {difference:+.3f}, p = {format_p(test.p_value)}",
            significant,
            note,
        ),
    ]


def decision(results: list[Threshold]) -> str:
    """Protocol, section 5: accepted when 1 to 4 hold; rejected when 4 fails or recall is under its threshold."""
    met = {t.number: t.met for t in results}
    if all(met.values()):
        return "accepted"
    if not met[1] or not met[4]:
        return "rejected"
    return "partially supported"


# Page


def render(document: dict, questions: list[dict], source: str, replication: tuple[dict, str] | None = None) -> str:
    runs = document["runs"]
    summaries = {c: summarize(runs, c) for c in CONFIGURATIONS}
    c, r1, r2 = summaries["C"], summaries["R1"], summaries["R2"]
    differences = paired(c.recall, r2.recall)
    test = wilcoxon(differences)
    low, high = bootstrap_median_interval(differences)
    results = thresholds(c, r2, test)
    verdict = decision(results)
    secondary = document.get("secondary", {"measured": False, "participants": 0})
    excluded = document.get("excluded", [])
    excluded_ids = {item["question"] for item in excluded}
    analysed = [question for question in questions if question["id"] not in excluded_ids]
    kinds = defaultdict(int)
    for question in analysed:
        kinds[question["kind"]] += 1
    counts = ", ".join(f"{n} {k}" for k, n in sorted(kinds.items()))
    questions_cell = f"{len(analysed)} ({counts})" + (
        f"; {len(excluded)} excluded of {len(questions)}, see the deviations" if excluded else ""
    )

    def setup(field: str) -> str:
        value = document.get(field)
        return "not given" if value in (None, "") else str(value)

    lines = ["# Evaluation results", ""]
    if document.get("fictitious"):
        lines += [
            '!!! danger "Fictitious data"',
            "    This page was generated from fictitious runs, to check the analysis script before the real "
            "runs. None of these numbers is a measurement.",
            "",
        ]
    lines += [
        f"This page is generated by `python eval/analysis.py` from `{source}`; do not edit it by hand. "
        "The method is the one of the [evaluation protocol](evaluation-protocol.md).",
        "",
        "## Setup",
        "",
        "| Item | Value |",
        "| --- | --- |",
        f"| Model | {setup('model')} |",
        f"| Model version or digest | {setup('model_version')} |",
        f"| Provider | {setup('provider')} |",
        f"| Reasoning setting | {setup('reasoning')} |",
        f"| SDK version | {setup('sdk_version')} |",
        f"| Commit of the code | {setup('commit')} |",
        f"| Freeze tag | {setup('freeze_tag')} |",
        f"| Runs from, to | {setup('started')}, {setup('finished')} |",
        f"| Seed of the run order | {setup('order_seed')} |",
        f"| Questions | {questions_cell} |",
        f"| Configurations | {', '.join(CONFIGURATIONS)} |",
        f"| Repetitions per question and configuration | {REPETITIONS} |",
        f"| Runs | {len(runs)} |",
        f"| Participants of the manual baseline | {secondary.get('participants', 0)} |",
        "",
        "## Primary criterion",
        "",
        "| # | Threshold | Measured | Verdict |",
        "| --- | --- | --- | --- |",
    ]
    for t in results:
        verdict_cell = t.verdict + (f" ({t.note})" if t.note else "")
        lines.append(f"| {t.number} | {t.name} | {t.measured} | {verdict_cell} |")
    held = [str(t.number) for t in results if t.met]
    failed = [str(t.number) for t in results if not t.met]
    lines += [
        "",
        f"**Decision on the hypothesis: {verdict}.** Thresholds met: {', '.join(held) or 'none'}; "
        f"not met: {', '.join(failed) or 'none'} (rule of the protocol, section 5).",
        "",
        "## Paired test of recall, C against R2",
        "",
        "| Item | Value |",
        "| --- | --- |",
        f"| Questions | {len(differences)} |",
        f"| Zero differences, dropped by the test | {test.zeros} |",
        f"| W+ and W- | {test.w_plus:g} and {test.w_minus:g} |",
        f"| Wilcoxon signed-rank, two-sided, exact p | {format_p(test.p_value)} |",
        f"| Sign-flip permutation test, exact p (sensitivity) | {format_p(sign_flip_p_value(differences))} |",
        f"| Rank-biserial correlation | {test.rank_biserial:+.3f} |",
        f"| Median difference, bootstrap 95 % interval | {statistics.median(differences):+.3f} "
        f"[{low:+.3f}, {high:+.3f}] ({BOOTSTRAP_RESAMPLES} resamples, seed {BOOTSTRAP_SEED}) |",
        "",
        "## Results per configuration",
        "",
        "| Configuration | Mean recall | Mean precision, raw | Pooled hallucination, raw | Mean time (s) |",
        "| --- | --- | --- | --- | --- |",
    ]
    for name, s in summaries.items():
        lines.append(
            f"| {name} | {Summary.mean(s.recall):.3f} | {Summary.mean(s.precision_raw):.3f} | "
            f"{percent(s.pooled_hallucination_raw)} | {s.mean_seconds:.1f} |"
        )
    guarded = c.pooled_hallucination_guarded
    lines += [
        "",
        f"After the guardrail, configuration C: mean precision {Summary.mean(c.precision_guarded):.3f}, pooled "
        f"hallucination rate {'not given' if guarded is None else percent(guarded)}. The thresholds are read "
        "on the raw answer (protocol, section 5).",
        "",
        "## Secondary comparisons (exploratory)",
        "",
        "Wilcoxon signed-rank tests on the per question means, p-values adjusted by the Holm procedure.",
        "",
        "| Comparison | Mean difference | p | Holm-adjusted p |",
        "| --- | --- | --- | --- |",
    ]
    comparisons = [
        ("Precision, raw, C - R2", paired(c.precision_raw, r2.precision_raw)),
        ("Hallucination rate, raw, C - R2", paired(c.hallucination_raw, r2.hallucination_raw)),
        ("Recall, C - R1", paired(c.recall, r1.recall)),
        ("Precision, raw, C - R1", paired(c.precision_raw, r1.precision_raw)),
        ("Hallucination rate, raw, C - R1", paired(c.hallucination_raw, r1.hallucination_raw)),
    ]
    p_values = [wilcoxon(d).p_value for _, d in comparisons]
    for (name, d), p, adjusted in zip(comparisons, p_values, holm(p_values), strict=True):
        lines.append(f"| {name} | {statistics.fmean(d):+.3f} | {format_p(p)} | {format_p(adjusted)} |")
    lines += [
        "",
        "## Variability",
        "",
        "| Configuration | Questions whose 3 recalls differ | Largest range of recall |",
        "| --- | --- | --- |",
    ]
    for name, s in summaries.items():
        lines.append(f"| {name} | {s.unstable_questions} | {s.max_recall_range:.3f} |")
    lines.append("")
    if replication is not None:
        lines += replication_section(replication[0], document, replication[1])
    lines += ["## Deviations from the protocol", ""]
    deviations = [f"{item['question']} excluded from every configuration: {item['reason']}" for item in excluded]
    deviations += list(document.get("deviations", []))
    lines += [f"- {text}" for text in deviations] or ["None."]
    lines += ["", "## Secondary criterion: manual baseline", ""]
    if secondary.get("measured"):
        lines.append("See the record of step I3.")
    else:
        lines.append(
            "Not measured: the manual baseline was not run, so the secondary criterion is reported as not "
            "measured (protocol, section 7). The verdict does not depend on it."
        )
    lines += [
        "",
        "## Threats to validity",
        "",
        "Classified after Wohlin et al. (protocol, section 8).",
        "",
        "| Type | Threat | Handling |",
        "| --- | --- | --- |",
    ]
    lines += [f"| {kind} | {threat} | {handling} |" for kind, threat, handling in THREATS]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("runs", type=Path, help="JSON file of the runs (format dtc-eval-runs/1)")
    parser.add_argument("--out", type=Path, default=PAGE, help="page to write (default: docs/05-evaluation.md)")
    parser.add_argument("--check", action="store_true", help="fail if the page differs from the generated one")
    parser.add_argument(
        "--replication", type=Path, help="JSON file of a replication, shown apart and never in the verdict"
    )
    args = parser.parse_args(argv)
    questions = yaml.safe_load(QUESTIONS.read_text(encoding="utf-8"))["questions"]
    try:
        document = load_measurement(args.runs, questions)
        replication = None
        if args.replication is not None:
            replication = (load_replication(args.replication, questions), _source(args.replication))
    except AnalysisError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    source = _source(args.runs)
    page = render(document, questions, source, replication)
    if args.check:
        current = args.out.read_text(encoding="utf-8") if args.out.exists() else ""
        if current != page:
            command = f"python eval/analysis.py {args.runs}" + (
                f" --replication {args.replication}" if args.replication else ""
            )
            print(f"{args.out} is not up to date: run {command}", file=sys.stderr)
            return 1
        return 0
    args.out.write_text(page, encoding="utf-8")
    print(f"Wrote {args.out}")
    return 0


def _source(path: Path) -> str:
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return path.name


if __name__ == "__main__":
    raise SystemExit(main())
