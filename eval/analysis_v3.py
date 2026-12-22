"""Statistics of version 3 of the evaluation (plan step V3-1): small and large digital threads, one verdict per model.

Reads run files of the format `dtc-eval-runs/1` (eval/run.py) and reuses the metrics and the exact Wilcoxon test
of eval/analysis.py, whose pages of versions 1 and 2 are not changed. The unit of analysis is the question: the
repetitions of a question are averaged first, because they are not independent observations.

Five thresholds, the same for every model (decision of Ferdinand Lacroix, 2026-12-22):

- 1 to 3, recall, precision and hallucination of C: on each small case study apart, and on every one of them;
- 4, on the large thread: recall of C higher than R2, Wilcoxon signed-rank test, the p-values of the models
  adjusted together by Holm;
- 5, on the small case studies together: C not worse than R2 (margin 0.10 of recall), with fewer input tokens.

Reported next to the verdict, never in it: intervals, effect size, the generalisation from the first small case
study to the others, every size of thread side by side, and, where the text of R2 was cut, the recall on the questions
whose required identifiers are all in the text kept; the recall per kind of question; the generated threads with and
without the questions that filter the whole thread.

    python eval/analysis_v3.py --repetitions C=3,R1=3,R2=3 --large RUNS_L.json:QUESTIONS_L.yaml \\
        RUNS_A.json:QUESTIONS_A.yaml RUNS_B.json:QUESTIONS_B.yaml \\
        [--middle RUNS_M.json:QUESTIONS_M.yaml] [--out PAGE.md]

Without `--repetitions`, the numbers are those that each run file records in `selection`. Either way, a file with
runs missing or extra is refused.

The first small case study named on the command line is the reference of the generalisation test.
"""

import argparse
import importlib.util
import json
import math
import random
import re
import statistics
import sys
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass, field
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

ROOT = Path(__file__).resolve().parents[1]
MARGIN = 0.10
"""Non-inferiority margin on recall (decision of Ferdinand Lacroix, 2026-12-19)."""
WHOLE_THREAD_PATTERNS = frozenset({"08", "09", "10", "26", "33", "34", "38", "39"})
"""Numbers of the questions on the generated threads that filter the whole thread (docs/evaluation/v3-protocol.md)."""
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
    in_kept_text: frozenset[str] | None = None
    """Questions whose required identifiers are all in the text given to R2; None when that text was not cut."""
    kinds: Mapping[str, str] = field(default_factory=dict)
    """Kind of each question."""

    def mean_recall(self, configuration: str, questions: Collection[str]) -> float:
        recall = self.summaries[configuration].recall
        return statistics.fmean(recall[question] for question in questions)

    def hallucinated(self, configuration: str = "C") -> tuple[int, int]:
        """Hallucinated and cited identifiers of the raw answers."""
        mine = [run for run in self.runs if run["configuration"] == configuration]
        return sum(run["hallucinated_raw"] for run in mine), sum(run["cited_raw"] for run in mine)

    def recall_differences(self) -> list[float]:
        return analysis.paired(self.summaries["C"].recall, self.summaries["R2"].recall)

    def input_tokens(self, configuration: str) -> list[float]:
        """Mean input tokens per run of each question; raise AnalysisError when a run does not store them."""
        by_question: dict[str, list[int]] = {}
        for run in self.runs:
            if run["configuration"] != configuration:
                continue
            tokens = [call.get("input_tokens") for call in (run.get("usage") or {}).get("calls") or []]
            if not tokens or None in tokens:
                raise AnalysisError(f"{self.model} on {self.case_study}: input tokens missing for {run['question']}")
            by_question.setdefault(run["question"], []).append(sum(tokens))
        return [statistics.fmean(values) for _, values in sorted(by_question.items())]


def answered_by_kept_text(record: Mapping, items: Sequence[Mapping], root: Path = ROOT) -> frozenset[str] | None:
    """Questions whose required identifiers are all in the part of the files given to R2 (`r2_text` of a run file).

    The presence of the identifiers is checked, not that of the links between them.
    """
    if not record.get("cut"):
        return None
    kept = []
    for file in record["files"]:
        text = (root / file["path"]).read_text(encoding="utf-8").replace("\r\n", "\n").rstrip("\n")
        if len(text) != file["chars"]:
            raise AnalysisError(f"{file['path']} is not the file of the runs: {len(text)} characters")
        kept.append(text[: file["kept_chars"]])
    words = set(re.findall(r"[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+", "\n".join(kept)))
    return frozenset(item["id"] for item in items if set(item["required"]) <= words)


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
    in_kept_text = answered_by_kept_text(document.get("r2_text") or {}, items)
    kinds = {item["id"]: item["kind"] for item in items if "kind" in item}
    return CaseRuns(document["model"], document["case_study"], runs, summaries, in_kept_text, kinds)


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
class ModelRuns:
    """Runs of one model: the small case studies, the large thread, and the sizes in between."""

    name: str
    small: tuple[CaseRuns, ...]
    large: CaseRuns
    middle: tuple[CaseRuns, ...] = ()

    @property
    def cases(self) -> tuple[CaseRuns, ...]:
        """Every case study, the large thread last."""
        return (*self.small, *self.middle, self.large)


def assemble(small: Sequence[CaseRuns], large: Sequence[CaseRuns], middle: Sequence[CaseRuns] = ()) -> list[ModelRuns]:
    """The runs of each model; every model needs one large thread and the same questions as the others."""
    names = {role: group_by_model(cases) for role, cases in (("small", small), ("large", large), ("middle", middle))}
    models = list(names["small"])
    for role in ("large", "middle"):
        if (large if role == "large" else middle) and sorted(names[role]) != sorted(models):
            raise AnalysisError(f"the models of the {role} thread are not those of the small case studies")
    if not models or not large:
        raise AnalysisError("the verdict needs small case studies and the large thread")
    if any(len(cases) != 1 for cases in names["large"].values()):
        raise AnalysisError("the verdict reads one large thread")
    return [
        ModelRuns(name, tuple(names["small"][name]), names["large"][name][0], tuple(names["middle"].get(name, ())))
        for name in models
    ]


@dataclass(frozen=True)
class CaseThresholds:
    """Thresholds 1 to 3 of one small case study."""

    case_study: str
    recall: float
    precision: float
    hallucination: float

    @classmethod
    def of(cls, case: CaseRuns) -> "CaseThresholds":
        summary = case.summaries["C"]
        return cls(
            case.case_study,
            Summary.mean(summary.recall),
            Summary.mean(summary.precision_raw),
            summary.pooled_hallucination_raw,
        )

    @property
    def met(self) -> tuple[bool, bool, bool]:
        return (
            self.recall >= analysis.RECALL_THRESHOLD,
            self.precision >= analysis.PRECISION_THRESHOLD,
            self.hallucination <= analysis.HALLUCINATION_THRESHOLD,
        )


@dataclass(frozen=True)
class NonInferiority:
    """Difference of mean recall with its 95 % interval, read against the margin."""

    difference: float
    low: float
    high: float

    @property
    def shown(self) -> bool:
        return self.low > -MARGIN + analysis.EPSILON  # a bound equal to the margin does not show it


@dataclass(frozen=True)
class ModelVerdict:
    """The five thresholds of one model."""

    model: str
    cases: tuple[CaseThresholds, ...]
    difference: float
    test: analysis.Wilcoxon
    adjusted_p: float
    small: NonInferiority
    tokens: tuple[float, float]
    """Mean input tokens per question on the small case studies, C then R2."""

    @property
    def met(self) -> tuple[bool, ...]:
        """Thresholds 1 to 5; 1 to 3 hold only if they hold on every small case study."""
        quality = tuple(all(case.met[i] for case in self.cases) for i in range(3))
        superior = self.difference > 0 and self.adjusted_p < analysis.LEVEL
        return (*quality, superior, self.small.shown and self.tokens[0] < self.tokens[1])

    @property
    def decision(self) -> str:
        """Rule of section 5 of the protocol: rejected when threshold 1 or 4 fails, accepted when all hold."""
        if all(self.met):
            return "accepted"
        return "partially supported" if self.met[0] and self.met[3] else "rejected"


def verdicts(models: Sequence[ModelRuns]) -> list[ModelVerdict]:
    """One verdict per model; Holm over the models on the p-value of threshold 4."""
    differences = [model.large.recall_differences() for model in models]
    tests = [analysis.wilcoxon(values) for values in differences]
    adjusted = analysis.holm([test.p_value for test in tests])
    return [
        ModelVerdict(
            model.name,
            tuple(CaseThresholds.of(case) for case in model.small),
            statistics.fmean(values),
            test,
            p_value,
            not_worse_than_text(model.small),
            (mean_tokens(model.small, "C"), mean_tokens(model.small, "R2")),
        )
        for model, values, test, p_value in zip(models, differences, tests, adjusted, strict=True)
    ]


def conclusion(results: Sequence[ModelVerdict]) -> str:
    """The sentence fixed before the runs: accepted for every model, for some (named), or rejected."""
    accepted = [result.model for result in results if result.decision == "accepted"]
    if not accepted:
        return "rejected"
    if len(accepted) < len(results):
        return f"accepted for {', '.join(accepted)} only"
    return "accepted for both models" if len(results) == 2 else "accepted"


def not_worse_than_text(cases: Sequence[CaseRuns]) -> NonInferiority:
    """Recall of C against R2 on the same questions, all the case studies together."""
    differences = [d for case in cases for d in case.recall_differences()]
    return NonInferiority(statistics.fmean(differences), *bootstrap_mean_interval(differences))


def mean_tokens(cases: Sequence[CaseRuns], configuration: str) -> float:
    return statistics.fmean(tokens for case in cases for tokens in case.input_tokens(configuration))


def generalisation(new: CaseRuns, reference: CaseRuns) -> tuple[NonInferiority, float]:
    """Recall of C on another case study against the reference one, and the Mann-Whitney p-value."""
    a, b = (list(case.summaries["C"].recall.values()) for case in (new, reference))
    result = NonInferiority(statistics.fmean(a) - statistics.fmean(b), *bootstrap_difference_interval(a, b))
    return result, mann_whitney(a, b)


# Page


def _interval(low: float, high: float, sign: str = "") -> str:
    return f"[{low:{sign}.3f}, {high:{sign}.3f}]"


def _yes(value: bool) -> str:
    return "yes" if value else "no"


def _kinds(models: Sequence[ModelRuns]) -> list[str]:
    rows = []
    for model in models:
        for case in model.cases:
            for kind in dict.fromkeys(case.kinds.values()):
                mine = [question for question, other in case.kinds.items() if other == kind]
                means = " | ".join(f"{case.mean_recall(name, mine):.3f}" for name in analysis.CONFIGURATIONS)
                rows.append(f"| {model.name} | `{case.case_study}` | {kind} | {len(mine)} | {means} |")
    if not rows:
        return []
    head = "| Model | Case study | Kind | Questions | Recall of C | Recall of R1 | Recall of R2 |"
    rule = "| --- | --- | --- | --- | --- | --- | --- |"
    return ["", "## Recall per kind of question (descriptive)", "", head, rule, *rows]


def _sizes(models: Sequence[ModelRuns]) -> list[str]:
    """The generated threads side by side: question n of each has the same pattern."""
    if not models[0].middle:
        return []
    lines = [
        "",
        "## Same patterns on the generated threads (descriptive)",
        "",
        "The answer to a question that filters the whole thread can grow with the thread, so the means are also given "
        "without these questions.",
        "",
        "| Model | Case study | Recall of C, all | Recall of R2, all | Questions left | Recall of C | Recall of R2 |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for model in models:
        for case in (*model.middle, model.large):
            every = list(case.summaries["C"].recall)
            named = [question for question in every if question[-2:] not in WHOLE_THREAD_PATTERNS]
            values = [f"{case.mean_recall(name, some):.3f}" for some in (every, named) for name in ("C", "R2")]
            lines.append(
                f"| {model.name} | `{case.case_study}` | {values[0]} | {values[1]} | {len(named)} | "
                f"{values[2]} | {values[3]} |"
            )
    return lines


def render(models: Sequence[ModelRuns]) -> str:
    """Tables of the results, in Markdown."""
    percent, format_p = analysis.percent, analysis.format_p
    results = verdicts(models)
    lines = [
        "## Verdict",
        "",
        f"**Hypothesis: {conclusion(results)}.**",
        "",
        "| Model | 1 recall | 2 precision | 3 hallucination | 4 better on the large thread | "
        "5 as good on the small ones, less text | Decision |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    lines += [f"| {r.model} | {' | '.join(_yes(value) for value in r.met)} | {r.decision} |" for r in results]
    lines += [
        "",
        "| Model | Threshold 4: recall, C - R2 | p | Holm-adjusted p | Threshold 5: recall, C - R2, 95 % interval | "
        "Input tokens per question, C and R2 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    lines += [
        f"| {r.model} | {r.difference:+.3f} | {format_p(r.test.p_value)} | {format_p(r.adjusted_p)} | "
        f"{r.small.difference:+.3f} {_interval(r.small.low, r.small.high, '+')} | "
        f"{r.tokens[0]:,.0f} and {r.tokens[1]:,.0f} |"
        for r in results
    ]
    lines += [
        "",
        "## Results per case study",
        "",
        "Means over the questions with their bootstrap 95 % interval; hallucination pooled, with its Wilson 95 % "
        "interval. The thresholds are read on the values, not on the bounds.",
        "",
        "| Model | Case study | Configuration | Questions | Recall | Precision, raw | Hallucination, raw | "
        "Input tokens per question | Time per question (s) |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for model in models:
        for case in model.cases:
            for configuration, summary in case.summaries.items():
                recall, precision = list(summary.recall.values()), list(summary.precision_raw.values())
                wrong, cited = case.hallucinated(configuration)
                low, high = wilson_interval(wrong, cited)
                rate = f"{percent(wrong / cited)} [{percent(low)}, {percent(high)}]" if cited else "no identifier cited"
                lines.append(
                    f"| {model.name} | `{case.case_study}` | {configuration} | {len(recall)} | "
                    f"{statistics.fmean(recall):.3f} {_interval(*bootstrap_mean_interval(recall))} | "
                    f"{statistics.fmean(precision):.3f} {_interval(*bootstrap_mean_interval(precision))} | {rate} | "
                    f"{mean_tokens([case], configuration):,.0f} | {summary.mean_seconds:.1f} |"
                )
    lines += [
        "",
        "## Recall of C against R2 on each case study (descriptive)",
        "",
        "| Model | Case study | Mean difference, 95 % interval | Rank-biserial correlation | Zero differences | "
        "p, not adjusted |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for model in models:
        for case in model.cases:
            differences = case.recall_differences()
            test = analysis.wilcoxon(differences)
            lines.append(
                f"| {model.name} | `{case.case_study}` | {statistics.fmean(differences):+.3f} "
                f"{_interval(*bootstrap_mean_interval(differences), '+')} | {test.rank_biserial:+.3f} | "
                f"{test.zeros} of {len(differences)} | {format_p(test.p_value)} |"
            )
    lines += _kinds(models) + _sizes(models)
    cut = [(model, case) for model in models for case in model.cases if case.in_kept_text is not None]
    if cut:
        lines += [
            "",
            "## Questions whose answer is in the text given to R2 (outside the verdict)",
            "",
            "Where the text was cut to fit: only the questions whose required identifiers are all in the part kept.",
            "",
            "| Model | Case study | Questions | Recall of C | Recall of R2 |",
            "| --- | --- | --- | --- | --- |",
        ]
        for model, case in cut:
            values = [
                [value for question, value in case.summaries[name].recall.items() if question in case.in_kept_text]
                for name in ("C", "R2")
            ]
            means = " | ".join(f"{statistics.fmean(mine):.3f}" if mine else "none" for mine in values)
            total = len(case.summaries["C"].recall)
            lines.append(f"| {model.name} | `{case.case_study}` | {len(values[0])} of {total} | {means} |")
    if len(models[0].small) > 1:
        lines += [
            "",
            "## Generalisation to another small case study (outside the verdict)",
            "",
            f"Recall of C, new case study minus reference; shown when the lower bound is above -{MARGIN:.2f}.",
            "",
            "| Model | New | Reference | Difference, 95 % interval | Generalisation shown | Mann-Whitney p |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
        for model in models:
            reference, *others = model.small
            for case in others:
                result, p_value = generalisation(case, reference)
                lines.append(
                    f"| {model.name} | `{case.case_study}` | `{reference.case_study}` | {result.difference:+.3f} "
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
    pair = {"type": parse_input, "metavar": "RUNS.json:QUESTIONS.yaml"}
    parser.add_argument("small", nargs="+", help="small case studies, thresholds 1 to 3 and 5", **pair)
    parser.add_argument(
        "--large", nargs="+", required=True, help="large thread, one file per model, threshold 4", **pair
    )
    parser.add_argument("--middle", nargs="+", default=[], help="sizes in between, outside the verdict", **pair)
    parser.add_argument(
        "--repetitions",
        action="append",
        default=[],
        metavar="[MODEL:]C=5,R1=3,R2=5",
        help="repetitions per configuration; with MODEL: in front, for this model only (default: those that the run "
        "file records)",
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

        def load(inputs: Sequence[tuple[Path, Path]]) -> list[CaseRuns]:
            cases = []
            for runs, questions in inputs:
                model = _model_of(runs)
                repetitions = per_model.get(model, default) if args.repetitions else recorded_repetitions(runs)
                if repetitions is None:
                    raise AnalysisError(f"no --repetitions for the model {model}")
                cases.append(load_case(runs, questions, repetitions))
            return cases

        page = render(assemble(load(args.small), load(args.large), load(args.middle)))
    except (AnalysisError, argparse.ArgumentTypeError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    if args.out:
        args.out.write_text(page, encoding="utf-8")
    else:
        print(page, end="")
    return 0


def recorded_repetitions(path: Path) -> dict[str, int]:
    """Repetitions per configuration in `selection` of a run file (eval/run.py): one number, or one for each."""
    selection = json.loads(path.read_text(encoding="utf-8")).get("selection") or {}
    recorded = selection.get("repetitions")
    if isinstance(recorded, int):
        return dict.fromkeys(analysis.CONFIGURATIONS, recorded)
    if not isinstance(recorded, dict) or set(recorded) != set(analysis.CONFIGURATIONS):
        raise AnalysisError(f"{path} does not record the repetitions of every configuration: give --repetitions")
    return recorded


def _model_of(path: Path) -> str:
    return str(json.loads(path.read_text(encoding="utf-8")).get("model"))


if __name__ == "__main__":
    raise SystemExit(main())
