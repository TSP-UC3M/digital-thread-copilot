"""Statistics of version 3 of the evaluation (plan step V3-1): two case studies, two models, one verdict each.

Reads run files of the format `dtc-eval-runs/1` (eval/run.py) and reuses the metrics and the exact Wilcoxon test
of eval/analysis.py, whose pages of versions 1 and 2 are not changed. The unit of analysis is the question: the
repetitions of a question are averaged first, because they are not independent observations.

For each model:

- thresholds 1 to 3 (recall, precision, hallucination) are read on each case study apart, and must hold on each;
- threshold 4 (recall of C higher than R2) is one Wilcoxon signed-rank test over the questions of all the case
  studies; the p-values of the models are adjusted together by Holm;
- reported next to the verdict, never in it: intervals, effect size, the non-inferiority of C to R2 with the
  input tokens of both, and the generalisation from the first case study to the second.

    python eval/analysis_v3.py --repetitions C=3,R1=3,R2=3 \\
        RUNS_A.json:QUESTIONS_A.yaml RUNS_B.json:QUESTIONS_B.yaml [--out PAGE.md]

The first case study named on the command line is the reference of the generalisation test.
"""

import argparse
import importlib.util
import json
import math
import random
import statistics
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType

import yaml


def _load_analysis() -> ModuleType:
    """eval/ is a folder of scripts, not a package: load eval/analysis.py by its path, once."""
    name = "dtc_eval_analysis"
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name("analysis.py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


analysis = _load_analysis()
AnalysisError = analysis.AnalysisError
Summary = analysis.Summary

MARGIN = 0.10
"""Non-inferiority margin on recall (decision of Ferdinand Lacroix, 2026-12-19)."""
RESAMPLES = 10_000
SEED = 20261222
Z95 = statistics.NormalDist().inv_cdf(0.975)


# Statistics


def wilson_interval(successes: int, total: int) -> tuple[float, float]:
    """Wilson 95 % interval of a proportion; the whole range when nothing was observed."""
    if not 0 <= successes <= total:
        raise ValueError(f"{successes} of {total} is not a proportion")
    if total == 0:
        return 0.0, 1.0
    rate, square = successes / total, Z95**2
    centre = (rate + square / (2 * total)) / (1 + square / total)
    half = Z95 * math.sqrt(rate * (1 - rate) / total + square / (4 * total**2)) / (1 + square / total)
    # At 0 and at `total` the bound is exact; the rounding of the formula could leave it just inside.
    low = 0.0 if successes == 0 else centre - half
    high = 1.0 if successes == total else centre + half
    return low, high


def bootstrap_mean_interval(
    values: Sequence[float], resamples: int = RESAMPLES, seed: int = SEED
) -> tuple[float, float]:
    """Percentile 95 % interval of a mean, resampling the questions."""
    generator = random.Random(seed)
    n = len(values)
    means = [statistics.fmean(generator.choices(values, k=n)) for _ in range(resamples)]
    return analysis.quantile(means, 0.025), analysis.quantile(means, 0.975)


def bootstrap_difference_interval(
    new: Sequence[float], reference: Sequence[float], resamples: int = RESAMPLES, seed: int = SEED
) -> tuple[float, float]:
    """Percentile 95 % interval of mean(new) - mean(reference), two independent sets of questions."""
    generator = random.Random(seed)
    differences = [
        statistics.fmean(generator.choices(new, k=len(new)))
        - statistics.fmean(generator.choices(reference, k=len(reference)))
        for _ in range(resamples)
    ]
    return analysis.quantile(differences, 0.025), analysis.quantile(differences, 0.975)


def mann_whitney(a: Sequence[float], b: Sequence[float]) -> float:
    """Two-sided p-value of the Mann-Whitney test: normal approximation, ties and continuity corrected."""
    n, m = len(a), len(b)
    pooled = [*a, *b]
    ranks = analysis.midranks(pooled)
    u = sum(ranks[:n]) - n * (n + 1) / 2
    ties: dict[float, int] = {}
    for rank in ranks:
        ties[rank] = ties.get(rank, 0) + 1
    size = n + m
    variance = n * m / 12 * (size + 1 - sum(t**3 - t for t in ties.values()) / (size * (size - 1)))
    if variance <= 0:  # every value equal
        return 1.0
    z = max(0.0, abs(u - n * m / 2) - 0.5) / math.sqrt(variance)
    return min(1.0, 2 * (1 - statistics.NormalDist().cdf(z)))


# Runs


@dataclass(frozen=True)
class CaseRuns:
    """Checked runs of one model on one case study."""

    model: str
    case_study: str
    runs: list[dict]
    summaries: dict[str, Summary]

    def hallucinated(self, configuration: str = "C") -> tuple[int, int]:
        """Hallucinated and cited identifiers of the raw answers."""
        mine = [run for run in self.runs if run["configuration"] == configuration]
        return sum(run["hallucinated_raw"] for run in mine), sum(run["cited_raw"] for run in mine)

    def recall_differences(self) -> list[float]:
        return analysis.paired(self.summaries["C"].recall, self.summaries["R2"].recall)

    def input_tokens(self, configuration: str) -> list[float] | None:
        """Mean input tokens per run of each question; None when a run does not store them."""
        by_question: dict[str, list[int]] = {}
        for run in self.runs:
            if run["configuration"] != configuration:
                continue
            tokens = [call.get("input_tokens") for call in (run.get("usage") or {}).get("calls") or []]
            if not tokens or None in tokens:
                return None
            by_question.setdefault(run["question"], []).append(sum(tokens))
        return [statistics.fmean(values) for _, values in sorted(by_question.items())]


def load_case(path: Path, questions: Path, repetitions: Mapping[str, int]) -> CaseRuns:
    """Read one run file; raise AnalysisError when it is incomplete, or not a measurement."""
    items = yaml.safe_load(questions.read_text(encoding="utf-8"))["questions"]
    document = analysis.load_runs(path, items, dict(repetitions))
    if document.get("purpose", "measurement") != "measurement":
        raise AnalysisError(f"{path}: purpose is {document['purpose']!r}, only a measurement enters the verdict")
    if document["fictitious"]:
        raise AnalysisError(f"{path} holds fictitious runs")
    if not document.get("case_study"):
        raise AnalysisError(f"{path}: case_study missing")
    runs = document["runs"]
    summaries = {name: analysis.summarize(runs, name) for name in analysis.CONFIGURATIONS}
    return CaseRuns(document["model"], document["case_study"], runs, summaries)


def group_by_model(cases: Sequence[CaseRuns]) -> dict[str, list[CaseRuns]]:
    """Cases of each model; every model must have the same case studies and the same questions."""
    models: dict[str, list[CaseRuns]] = {}
    for case in cases:
        if case.case_study in [other.case_study for other in models.get(case.model, [])]:
            raise AnalysisError(f"{case.model} on {case.case_study} given twice")
        models.setdefault(case.model, []).append(case)
    order = list(dict.fromkeys(case.case_study for case in cases))
    contents = set()
    for name, mine in models.items():
        mine.sort(key=lambda case: order.index(case.case_study))
        if [case.case_study for case in mine] != order:
            raise AnalysisError(f"{name}: runs missing for a case study")
        contents.add(tuple(tuple(case.summaries["C"].recall) for case in mine))
    if len(contents) > 1:
        raise AnalysisError("the models did not answer the same questions")
    return models


# Verdict


@dataclass(frozen=True)
class CaseThresholds:
    """Thresholds 1 to 3 of one case study."""

    case_study: str
    recall: float
    precision: float
    hallucination: float

    @property
    def met(self) -> tuple[bool, bool, bool]:
        return (
            self.recall >= analysis.RECALL_THRESHOLD,
            self.precision >= analysis.PRECISION_THRESHOLD,
            self.hallucination <= analysis.HALLUCINATION_THRESHOLD,
        )


@dataclass(frozen=True)
class ModelVerdict:
    """The four thresholds of one model."""

    model: str
    cases: tuple[CaseThresholds, ...]
    difference: float
    test: analysis.Wilcoxon
    adjusted_p: float

    @property
    def superior(self) -> bool:
        """Threshold 4."""
        return self.difference > 0 and self.adjusted_p < analysis.LEVEL

    @property
    def decision(self) -> str:
        """Rule of section 5 of the protocol, where thresholds 1 to 3 hold only if they hold on every case."""
        recall, precision, hallucination = (all(case.met[i] for case in self.cases) for i in range(3))
        if not recall or not self.superior:
            return "rejected"
        return "accepted" if precision and hallucination else "partially supported"


def verdicts(models: Mapping[str, Sequence[CaseRuns]]) -> list[ModelVerdict]:
    """One verdict per model; Holm over the models on the p-value of threshold 4."""
    pooled = {name: [d for case in cases for d in case.recall_differences()] for name, cases in models.items()}
    tests = {name: analysis.wilcoxon(differences) for name, differences in pooled.items()}
    adjusted = dict(zip(tests, analysis.holm([test.p_value for test in tests.values()]), strict=True))
    return [
        ModelVerdict(
            name,
            tuple(
                CaseThresholds(
                    case.case_study,
                    Summary.mean(case.summaries["C"].recall),
                    Summary.mean(case.summaries["C"].precision_raw),
                    case.summaries["C"].pooled_hallucination_raw,
                )
                for case in cases
            ),
            statistics.fmean(pooled[name]),
            tests[name],
            adjusted[name],
        )
        for name, cases in models.items()
    ]


def conclusion(results: Sequence[ModelVerdict]) -> str:
    """The sentence fixed before the runs: accepted for every model, for some (named), or rejected."""
    accepted = [result.model for result in results if result.decision == "accepted"]
    if len(accepted) == len(results):
        return "accepted for both models" if len(results) == 2 else "accepted for every model"
    if accepted:
        return (
            f"accepted for one model only ({accepted[0]})"
            if len(accepted) == 1
            else (f"accepted for some models ({', '.join(accepted)})")
        )
    return "rejected"


# Reported next to the verdict


@dataclass(frozen=True)
class NonInferiority:
    """Difference of mean recall with its 95 % interval, read against the margin."""

    difference: float
    low: float
    high: float

    @property
    def shown(self) -> bool:
        return self.low > -MARGIN


def generalisation(new: CaseRuns, reference: CaseRuns) -> tuple[NonInferiority, float]:
    """Recall of C on another case study against the reference one, and the Mann-Whitney p-value."""
    a, b = (list(case.summaries["C"].recall.values()) for case in (new, reference))
    result = NonInferiority(statistics.fmean(a) - statistics.fmean(b), *bootstrap_difference_interval(a, b))
    return result, mann_whitney(a, b)


def not_worse_than_text(cases: Sequence[CaseRuns]) -> NonInferiority:
    """Recall of C against R2 on the same questions, all case studies together."""
    differences = [d for case in cases for d in case.recall_differences()]
    return NonInferiority(statistics.fmean(differences), *bootstrap_mean_interval(differences))


# Page


def _interval(low: float, high: float, sign: str = "") -> str:
    return f"[{low:{sign}.3f}, {high:{sign}.3f}]"


def _yes(value: bool) -> str:
    return "yes" if value else "no"


def render(models: Mapping[str, Sequence[CaseRuns]]) -> str:
    """Tables of the results, in Markdown."""
    results = verdicts(models)
    percent, format_p = analysis.percent, analysis.format_p
    lines = [
        "## Verdict",
        "",
        f"**Hypothesis: {conclusion(results)}.**",
        "",
        "| Model | Thresholds 1 to 3 on every case study | Recall, C - R2 | p | Holm-adjusted p | Threshold 4 | "
        "Decision |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    lines += [
        f"| {r.model} | {_yes(all(all(case.met) for case in r.cases))} | {r.difference:+.3f} | "
        f"{format_p(r.test.p_value)} | {format_p(r.adjusted_p)} | {_yes(r.superior)} | {r.decision} |"
        for r in results
    ]
    lines += [
        "",
        "## Results per case study",
        "",
        "Means over the questions with their bootstrap 95 % interval; hallucination pooled, with its Wilson 95 % "
        "interval. The thresholds are read on the values, not on the bounds.",
        "",
        "| Model | Case study | Configuration | Questions | Recall | Precision, raw | Hallucination, raw |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for name, cases in models.items():
        for case in cases:
            for configuration, summary in case.summaries.items():
                recall, precision = list(summary.recall.values()), list(summary.precision_raw.values())
                wrong, cited = case.hallucinated(configuration)
                low, high = wilson_interval(wrong, cited)
                rate = f"{percent(wrong / cited)} [{percent(low)}, {percent(high)}]" if cited else "no identifier cited"
                lines.append(
                    f"| {name} | `{case.case_study}` | {configuration} | {len(recall)} | "
                    f"{statistics.fmean(recall):.3f} {_interval(*bootstrap_mean_interval(recall))} | "
                    f"{statistics.fmean(precision):.3f} {_interval(*bootstrap_mean_interval(precision))} | {rate} |"
                )
    lines += [
        "",
        "## Recall of C against R2 on each case study (descriptive)",
        "",
        "| Model | Case study | Mean difference, 95 % interval | Rank-biserial correlation | Zero differences | "
        "p, not adjusted |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for name, cases in models.items():
        for case in cases:
            differences = case.recall_differences()
            test = analysis.wilcoxon(differences)
            lines.append(
                f"| {name} | `{case.case_study}` | {statistics.fmean(differences):+.3f} "
                f"{_interval(*bootstrap_mean_interval(differences), '+')} | {test.rank_biserial:+.3f} | "
                f"{test.zeros} of {len(differences)} | {format_p(test.p_value)} |"
            )
    lines += [
        "",
        "## Is C at least as good as R2, with less text? (outside the verdict)",
        "",
        f"Non-inferior when the lower bound of the interval is above -{MARGIN:.2f}.",
        "",
        "| Model | Recall, C - R2, 95 % interval | Non-inferior | Input tokens per question, C | R2 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for name, cases in models.items():
        result = not_worse_than_text(cases)
        cells = []
        for configuration in ("C", "R2"):
            tokens = [case.input_tokens(configuration) for case in cases]
            known = None not in tokens
            cells.append(f"{statistics.fmean(t for group in tokens for t in group):,.0f}" if known else "not stored")
        lines.append(
            f"| {name} | {result.difference:+.3f} {_interval(result.low, result.high, '+')} | "
            f"{_yes(result.shown)} | {cells[0]} | {cells[1]} |"
        )
    if any(len(cases) > 1 for cases in models.values()):
        lines += [
            "",
            "## Generalisation to another case study (outside the verdict)",
            "",
            f"Recall of C, new case study minus reference; shown when the lower bound is above -{MARGIN:.2f}.",
            "",
            "| Model | New | Reference | Difference, 95 % interval | Generalisation shown | Mann-Whitney p |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
        for name, (reference, *others) in models.items():
            for case in others:
                result, p_value = generalisation(case, reference)
                lines.append(
                    f"| {name} | `{case.case_study}` | `{reference.case_study}` | {result.difference:+.3f} "
                    f"{_interval(result.low, result.high, '+')} | {_yes(result.shown)} | {format_p(p_value)} |"
                )
    return "\n".join(lines) + "\n"


def parse_repetitions(text: str) -> dict[str, int]:
    """`C=5,R1=3,R2=5`, every configuration once."""
    pairs = [part.split("=") for part in text.split(",")]
    if sorted(pair[0] for pair in pairs) != sorted(analysis.CONFIGURATIONS) or any(
        len(pair) != 2 or not pair[1].isdigit() or int(pair[1]) < 1 for pair in pairs
    ):
        raise argparse.ArgumentTypeError(f"{text!r}: expected a number for each configuration, as C=5,R1=3,R2=5")
    return {name: int(number) for name, number in pairs}


def parse_input(text: str) -> tuple[Path, Path]:
    """`RUNS.json:QUESTIONS.yaml`, split after `.json`, so that a Windows drive letter is kept."""
    marker = text.find(".json:")
    if marker < 0:
        raise argparse.ArgumentTypeError(f"{text!r}: expected RUNS.json:QUESTIONS.yaml")
    end = marker + len(".json")
    return Path(text[:end]), Path(text[end + 1 :])


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("inputs", nargs="+", type=parse_input, metavar="RUNS.json:QUESTIONS.yaml")
    parser.add_argument(
        "--repetitions",
        action="append",
        required=True,
        metavar="[MODEL:]C=5,R1=3,R2=5",
        help="repetitions per configuration; with MODEL: in front, for this model only",
    )
    parser.add_argument("--out", type=Path, help="file to write (default: standard output)")
    args = parser.parse_args(argv)
    try:
        default, per_model = None, {}
        for text in args.repetitions:
            model, _, numbers = text.rpartition(":")
            if model:
                per_model[model] = parse_repetitions(numbers)
            else:
                default = parse_repetitions(numbers)
        cases = []
        for runs, questions in args.inputs:
            model = _model_of(runs)
            repetitions = per_model.get(model, default)
            if repetitions is None:
                raise AnalysisError(f"no --repetitions for the model {model}")
            cases.append(load_case(runs, questions, repetitions))
        page = render(group_by_model(cases))
    except (AnalysisError, argparse.ArgumentTypeError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    if args.out:
        args.out.write_text(page, encoding="utf-8")
    else:
        print(page, end="")
    return 0


def _model_of(path: Path) -> str:
    return str(json.loads(path.read_text(encoding="utf-8")).get("model"))


if __name__ == "__main__":
    raise SystemExit(main())
