---
status: v2
---

# Results of version 2

Measured runs of version 2 (scenario A, agent quality on aggregate questions), compared with the delivered
version `v1.0.0`. Same [evaluation protocol](../evaluation-protocol.md), same model and settings, same 20 frozen
reference questions, plus 10 held-out questions written and frozen before any run of version 2. Every number on
this page comes from one of the run files below; the values were computed once with the functions of
`eval/analysis.py` and written here by hand. The runs are frozen, so the values do not change.

## What changed in the agent

| Change | Where |
| --- | --- |
| Each tool description says when to call the tool several times (the coverage-first sentence of `test_results` stays first) | `core/tools/*.py`, plan step A1 |
| New tool `coverage_matrix`: the test cases of every requirement, counted, with their recorded results | `core/tools/coverage_matrix.py`, plan step A2 |
| The system message keeps the text of `v1.0.0`, then a rule on several calls and 3 worked examples with fictional identifiers; `coverage_matrix` is the sixth default tool | `copilot/agent.py`, plan step A3 |
| `impact` takes an optional `kinds` input and returns only the affected lists of those kinds | `core/tools/impact.py`, plan step X1 |

Not changed: the model and its settings, the guardrail, the graph and the case study, the metrics and the
thresholds. `tool_choice` set to `required` is not used: the spike of plan step A0 found that the GitHub Copilot
SDK 1.0.34 does not pass it on.

## Setup

| Item | `v1.0.0` | Version 2 |
| --- | --- | --- |
| Run file, 20 frozen questions | `eval/runs/measurement.json` | `eval/runs/v2-measurement.json` |
| Run file, 10 held-out questions | `eval/runs/v1.0.0-heldout-C.json` (C only) | `eval/runs/v2-heldout.json` |
| Commit of the code | `7639a12` | `4bf8858` |
| Model | qwen3-8b-ctx24k (qwen3:8b `500a1f067a9f`, context 24,576 tokens), reasoning `none` | same |
| Provider | Ollama 0.40.18 | Ollama 0.40.21 |
| Runs of the frozen questions | 2026-12-03 to 2026-12-04, 180 runs | 2026-12-17, 180 runs |
| Runs of the held-out questions | 2026-12-17, 30 runs | 2026-12-17, 90 runs |

R1 and R2 do not depend on the agent; they were measured again so that each run file holds the three
configurations and both sides use the same server. No run was excluded and no deviation was recorded in the run
files.

## 20 frozen reference questions

Mean over the questions of the mean of the 3 repetitions; hallucination rate pooled over the cited identifiers
(protocol, section 4).

| Configuration | Recall `v1.0.0` | Recall v2 | Precision, raw, `v1.0.0` | Precision, raw, v2 | Hallucination, raw, `v1.0.0` | Hallucination, raw, v2 | Mean time `v1.0.0` (s) | Mean time v2 (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C | 0.900 | 0.896 | 0.768 | 0.898 | 0.0 % | 0.0 % | 30.1 | 51.5 |
| R1 | 0.156 | 0.164 | 0.079 | 0.089 | 81.2 % | 74.3 % | 16.8 | 26.3 |
| R2 | 0.811 | 0.787 | 0.582 | 0.588 | 1.0 % | 0.0 % | 88.7 | 93.4 |

After the guardrail, the precision of C is 0.914 in version 2 (0.768 at `v1.0.0`).

Primary criterion of the protocol (section 5), version 2, configuration C:

| # | Threshold | `v1.0.0` | Version 2 |
| --- | --- | --- | --- |
| 1 | Mean recall of C at least 0.90 | 0.900, met | 0.896, not met |
| 2 | Mean precision of C, raw answer, at least 0.90 | 0.768, not met | 0.898, not met |
| 3 | Pooled hallucination rate of C, raw answer, at most 5 % | 0.0 %, met | 0.0 %, met |
| 4 | Recall of C higher than R2, Wilcoxon p < 0.05 | +0.089, p = 0.7109, not met | +0.108, p = 0.4082, not met |

The decision on the hypothesis stays **rejected** in version 2: threshold 3 is met, thresholds 1, 2 and 4 are not.

Per kind of question, configuration C:

| Kind | Questions | Recall `v1.0.0` | Recall v2 | Precision, raw, `v1.0.0` | Precision, raw, v2 |
| --- | --- | --- | --- | --- | --- |
| Traceability | 7 | 1.000 | 1.000 | 1.000 | 1.000 |
| Impact | 7 | 1.000 | 1.000 | 0.694 | 1.000 |
| Coverage | 6 | 0.667 | 0.653 | 0.583 | 0.659 |

Questions whose mean recall or precision of C changed:

| Question | Kind | Recall `v1.0.0` | Recall v2 | Precision `v1.0.0` | Precision v2 |
| --- | --- | --- | --- | --- | --- |
| Q08 | impact | 1.000 | 1.000 | 0.143 | 1.000 |
| Q09 | impact | 1.000 | 1.000 | 0.800 | 1.000 |
| Q11 | impact | 1.000 | 1.000 | 0.733 | 1.000 |
| Q12 | impact | 1.000 | 1.000 | 0.182 | 1.000 |
| Q19 | coverage | 1.000 | 0.667 | 0.500 | 0.288 |
| Q20 | coverage | 0.000 | 0.250 | 0.000 | 0.667 |

Paired comparison of C, version 2 against `v1.0.0`, per question (exploratory, not a criterion of the protocol):
recall differs on 2 of the 20 questions (Wilcoxon signed-rank, exact p = 1.0000); raw precision differs on 6
(mean difference +0.130, exact p = 0.0938).

## 10 held-out questions

Written and frozen by SHA-256 (`049382ce...8a3c`) before any run of version 2, never used to tune the agent.
No run of `v1.0.0` existed on them: its configuration C was run on 2026-12-17 with the code of the tag and the
harness of version 2, which is why the commit field of that run file reads `7f023a4 (uncommitted changes)`.

| Configuration | Recall | Precision, raw | Hallucination, raw | Mean time (s) |
| --- | --- | --- | --- | --- |
| C of `v1.0.0` | 0.533 | 0.613 | 0.0 % | 42.0 |
| C of version 2 | 0.633 | 0.682 | 0.0 % | 56.5 |
| R1 | 0.111 | 0.032 | 79.7 % | 15.0 |
| R2 | 0.576 | 0.749 | 2.3 % | 94.4 |

| Kind | Questions | Recall of C, `v1.0.0` | Recall of C, v2 | Precision of C, `v1.0.0` | Precision of C, v2 |
| --- | --- | --- | --- | --- | --- |
| Traceability | 4 | 0.583 | 0.583 | 0.583 | 0.583 |
| Impact | 3 | 1.000 | 1.000 | 0.933 | 1.000 |
| Coverage | 3 | 0.000 | 0.333 | 0.333 | 0.496 |

The whole gain of recall comes from one question, H10 (requirements satisfied by GPCA-ME09 and verified by
exactly one test): 0.000 at `v1.0.0`, 1.000 in version 2. Recall of C against R2 in version 2: +0.057,
Wilcoxon exact p = 0.5781, not significant.

## What the run files show

- **Several tool calls.** At `v1.0.0` each of the 60 runs of C on the frozen questions made exactly one tool
  call. In version 2, 13 of 60 made more than one (up to 12), and 14 of the 30 runs on the held-out questions.
  The new tool was called 48 times on the frozen questions, 17 of them refused by the input check of the tool.
- **Impact questions.** Every call of `impact` in version 2 passed `kinds` (18 of 18 on the frozen questions).
  The answers no longer cite every list of the impact, and the precision of the impact questions went from 0.694
  to 1.000 with the same recall.
- **Counting questions are still the weak point.** Q16 (requirements verified by more than one test) keeps a
  recall of 0.000: in 2 of its 3 runs the output of `coverage_matrix` listed GPCA-R04 and GPCA-R06 with two test
  cases each, and the answer still said that no requirement has more than one. The model never called the tool
  without `ids` (all requirements); it asked for 1 to 3 requirements at a time (5 once), sometimes with `"all"`,
  an empty list or identifiers that do not exist, which the tool refuses. Q19 lost recall in one of its 3 runs, where the answer was "No supporting
  artifact found".
- **Time.** The mean time of C went from 30.1 s to 51.5 s per question on the frozen questions (median 26.3 s to
  33.3 s), from the longer system message and the extra calls.

## Not measured

- The agent with the reasoning setting on, and with GitHub Copilot `auto`: no measured run in version 2.
- The secondary criterion (manual baseline): not measured, as at `v1.0.0`.
- Whether the change of Ollama from 0.40.18 to 0.40.21 moves the results: not measured; R1 and R2, which do not
  depend on the agent, moved by at most 0.024 in recall.
