---
status: v2
---

# Evaluation protocol of the grown case study

Addendum of version 2 to the [evaluation protocol](../evaluation-protocol.md), plan step B5 (scenario B,
scale). Question: does the copilot (configuration C) keep its recall and precision when the digital thread no
longer fits in the context of the model of configuration R2? Everything that this page does not change is the
protocol of version 1.0.0: same metrics, thresholds, paired test, repetitions and model. No run has been made on
the grown case study; this page is written and frozen before any run.

## 1. What changes

| Item | Version 1.0.0 | Grown case study (this page) |
| --- | --- | --- |
| Case study | `data/gpca`: 12 requirements, 18 model elements, 12 test cases | `data/gpca-xl`: 60 requirements, 31 model elements, 57 test cases; the first 12, 18 and 12 are those of `data/gpca`, unchanged |
| Reference links | `data/gpca/gold-links.csv` | `data/gpca-xl/gold-links.csv`, 282 links (141 satisfies, 58 verifies, 83 depends-on) |
| Untested requirements | 2 | 11 (`untested_on_purpose` of `data/gpca-xl/tests/test-cases.yaml`) |
| Test results | `results-2026-11-29.xml` | `results-computed.xml`, computed by the reference model of `data/gpca-xl/reference_model/` |
| Questions | `eval/questions.yaml`, Q01 to Q20 | `eval/questions-xl.yaml`, X01 to X20 (section 3) |
| R2 | Question and the text of all artifacts | Question and as much of the text of the artifacts as fits (section 4) |

`data/gpca` is not changed, so the frozen evaluation of version 1.0.0 stays reproducible.

## 2. Size of the thread

| Item | Value | Source |
| --- | --- | --- |
| Context of the model of R2 | 24,576 tokens | [evaluation protocol](../evaluation-protocol.md), section 3 |
| Characters of the 4 files given to R2, `data/gpca-xl` | 106,435 | counted on the files of `data/gpca-xl` (requirements, model, test cases, results) |
| Tokens of the R2 prompt on `data/gpca-xl` | not measured | measured with the Ollama server by the size meter of plan step B1, before the runs |

The growth stopped because the requirements document of the case study had no encodable requirement left,
before the planned 1.5 times the context: the estimate of plan step B4c, at about 3.5 characters per token, is
about 1.2 times the context. It is an estimate; the measured size is reported with the results.

## 3. Questions

20 questions, as in version 1: 7 traceability, 7 impact, 6 coverage. 8 are aggregate (a count, a list over a
set, or a filter over all requirements), and 12 need artifacts of both the version 1 part and the grown part.
The rules of the questions are those of section 2 of the protocol, with three differences:

- The questions were written by an AI assistant (author code `AI`) from the reference links only, after the
  last batch of data and before any run on the grown case study, and apart from the work on the agent of
  version 2 (plan steps A1 to A3). Ferdinand Lacroix reviews them after the freeze (reviewer `pending FL`).
- The reference answers are derived by script from `data/gpca-xl/gold-links.csv` with the rules of
  `eval/questions.yaml`; `tests/unit/test_eval_questions_xl.py` computes them again and fails on any difference.
- The freeze is the SHA-256 of `eval/questions-xl.yaml`, recorded in the pull request of plan step B5, then the
  tag `eval-questions-xl` on its merge commit. A change after the review gives a new SHA-256, recorded before
  any run.

The identifiers X01 to X20 never clash with Q01 to Q20 (version 1) or H01 to H10 (held-out questions of
version 2).

## 4. Configuration R2 past its context

Decision DP-B2 (a) of Ferdinand Lacroix, 2026-12-16: the harness cuts the text of the artifacts itself to what
fits in the context minus a fixed room for the answer, in the same way at every run, and records in the run file
how much of the text was kept. R2 is then "the same model given as much of the thread as fits", still a real
baseline for the paired test of section 6 of the protocol. The room for the answer and the order in which the
files are cut are fixed by plan step B1 and recorded in the run file. C and R1 are unchanged.

## 5. Runs and analysis

Same as version 1 (sections 3 to 6 of the protocol): model `qwen3-8b-ctx24k`, 3 configurations, 20 questions,
3 repetitions, 180 runs in a random order with a recorded seed; recall as the primary metric; thresholds 0.90,
0.90 and 5 %; Wilcoxon signed-rank test of C against R2 on recall. The run file is `eval/runs/v2-scale.json`
(plan step B6); the results page is written by `eval/analysis.py` (plan step B7). The verdict of version 1.0.0 is
not changed by these runs.

## 6. Threats to validity added by the grown case study

| Type | Threat | Handling |
| --- | --- | --- |
| Internal | The new requirements, model elements, test cases, reference links and the questions are all written by an AI assistant | Each new requirement text is checked against the source document by Ferdinand Lacroix (`checked_by`); the questions are reviewed by him; the reference answers are derived by script |
| Internal | The questions could favour the tools of the copilot | Written from the reference links only, without reading the work on the agent (A1 to A3) |
| Construct | The dependency links between model elements have no cycle, but some elements are hubs: a change of GPCA-ME12 (clinician interface) affects all 60 requirements and a change of GPCA-ME05 (alarm manager) or of a sensor affects 57, as in v1 where the same elements affect 9 or 10 of the 12 requirements | Stated; the impact questions use elements where the answer discriminates |
| Construct | R2 sees only part of the thread, so its misses can come from the cut and not from the model | The share of the text kept is recorded per run (section 4) |
| External | The grown thread is about 1.2 times the context of R2 (estimate), not more | Stated; a larger thread would need another source document |
