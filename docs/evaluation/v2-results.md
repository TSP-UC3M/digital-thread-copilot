---
status: v2
---

# Results of version 2

Measured runs of version 2 (scenario A, agent quality on aggregate questions), compared with the delivered
version `v1.0.0`. Same [evaluation protocol](../evaluation-protocol.md), same model and settings, same 20 frozen
reference questions, plus 10 held-out questions written and frozen before any run of version 2. Every number on
this page comes from one of the run files below; the values were computed once with the functions of
`eval/analysis.py` and written here by hand. The runs are frozen, so the values do not change.

Version 2 was measured in two rounds. Round 1 (commit `4bf8858`) is described first; round 2 (commit `98c3c16`)
adds two reading tools and one agent that chooses its own tools, and is described in the section
[Round 2](#round-2-one-agent-that-chooses-its-own-tools).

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

The decision on the hypothesis stays **rejected** in round 1 of version 2: threshold 3 is met, thresholds 1, 2 and 4 are not.
In round 2 it is accepted (section [Round 2](#round-2-one-agent-that-chooses-its-own-tools)).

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

## Round 2: one agent that chooses its own tools { .v2 }

Second measurement of version 2, on the same 20 frozen and 10 held-out questions, with the same protocol, model
and settings. The sections above are round 1. The grown case study (scenario B) is measured apart:
[results on the grown case study](v2-scale-results.md).

### What changed since round 1

| Change | Where |
| --- | --- |
| Two new reading tools: `list_artifacts` (the artifacts of one kind, filtered) and `query_graph` (read-only query of the graph) | `core/tools/list_artifacts.py`, `core/tools/query_graph.py`, plan steps X2 and X3 |
| One agent with one system message: the text of round 1, then the new tools, then when to answer, draft a test case or propose an architecture | `copilot/agent.py`, plan step X7, pull request #207 |
| The agent of the evaluation has 9 tools: the 8 reading tools and `traceability_report`. The agent of the web chat also gets `draft_test_case` and `propose_architecture` (11 tools); it is not measured | `core/tools/__init__.py` (`agent_tools`) |

### Setup

| Item | Round 2 |
| --- | --- |
| Run files | `eval/runs/v2r2-measurement.json` (20 frozen questions), `eval/runs/v2r2-heldout.json` (10 held-out questions) |
| Commit of the code | `98c3c16` (merged as `9a94eea`, pull request #207) |
| Model and provider | qwen3-8b-ctx24k, reasoning `none`, Ollama 0.40.21: same as round 1 |
| Runs | 2026-12-18 to 2026-12-19, 180 runs on the frozen questions and 90 on the held-out questions |
| Text of R2 | the whole case study (27,390 characters), not cut |

No run was excluded. One deviation is recorded: run 3 of H03 in configuration C was run again after a timeout of
1,200 s.

### 20 frozen reference questions

| Configuration | Recall `v1.0.0` | Recall round 1 | Recall round 2 | Precision, raw, round 1 | Precision, raw, round 2 | Hallucination, raw, round 2 | Mean time round 2 (s) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C | 0.900 | 0.896 | 1.000 | 0.898 | 0.976 | 0.0 % | 47.7 |
| R1 | 0.156 | 0.164 | 0.139 | 0.089 | 0.053 | 83.0 % | 26.5 |
| R2 | 0.811 | 0.787 | 0.837 | 0.588 | 0.581 | 0.0 % | 102.5 |

After the guardrail, the precision of C is 0.976 in round 2, the same as the raw answer.

Primary criterion of the protocol (section 5), configuration C:

| # | Threshold | `v1.0.0` | Round 1 | Round 2 |
| --- | --- | --- | --- | --- |
| 1 | Mean recall of C at least 0.90 | 0.900, met | 0.896, not met | 1.000, met |
| 2 | Mean precision of C, raw answer, at least 0.90 | 0.768, not met | 0.898, not met | 0.976, met |
| 3 | Pooled hallucination rate of C, raw answer, at most 5 % | 0.0 %, met | 0.0 %, met | 0.0 %, met |
| 4 | Recall of C higher than R2, Wilcoxon p < 0.05 | +0.089, p = 0.7109, not met | +0.108, p = 0.4082, not met | +0.163, p = 0.0156, met |

On the 20 frozen questions, the decision on the hypothesis is **accepted** in round 2: the four thresholds are
met.

Per kind of question, configuration C, round 2: traceability (7 questions) and impact (7) have a recall and a
precision of 1.000; coverage (6) has a recall of 1.000 and a precision of 0.921.

Questions whose mean recall or precision of C changed from round 1:

| Question | Kind | Recall round 1 | Recall round 2 | Precision round 1 | Precision round 2 |
| --- | --- | --- | --- | --- | --- |
| Q16 | coverage | 0.000 | 1.000 | 0.000 | 1.000 |
| Q19 | coverage | 0.667 | 1.000 | 0.288 | 0.524 |
| Q20 | coverage | 0.250 | 1.000 | 0.667 | 1.000 |

Paired comparison of C, round 2 against round 1, per question (exploratory, not a criterion of the protocol):
recall differs on 3 of the 20 questions (mean difference +0.104, Wilcoxon exact p = 0.2500); raw precision
differs on 3 (mean difference +0.078, exact p = 0.2500). With 3 questions that differ, the test cannot reach
p < 0.05.

### 10 held-out questions

| Configuration | Recall round 1 | Recall round 2 | Precision, raw, round 1 | Precision, raw, round 2 | Hallucination, raw, round 2 | Mean time round 2 (s) |
| --- | --- | --- | --- | --- | --- | --- |
| C | 0.633 | 0.833 | 0.682 | 0.906 | 0.0 % | 66.5 |
| R1 | 0.111 | 0.122 | 0.032 | 0.050 | 79.0 % | 12.4 |
| R2 | 0.576 | 0.516 | 0.749 | 0.721 | 0.0 % | 84.3 |

Recall of C per kind, round 2: traceability 0.917 (4 questions), impact 1.000 (3), coverage 0.556 (3).

On the held-out questions the four thresholds are not all met: recall 0.833 (threshold 1 not met), precision
0.906 (met), hallucination 0.0 % (met), recall of C against R2 +0.318 with Wilcoxon exact p = 0.0742 (threshold
4 not met). The protocol takes its decision on the 20 frozen questions; the held-out questions show how far the
gain carries to questions never used to tune the agent.

| Question | Kind | Recall round 1 | Recall round 2 | Precision round 1 | Precision round 2 |
| --- | --- | --- | --- | --- | --- |
| H03 | traceability | 0.333 | 1.000 | 0.333 | 1.000 |
| H04 | traceability | 0.000 | 0.667 | 0.000 | 0.667 |
| H08 | coverage | 0.000 | 0.833 | 0.000 | 1.000 |
| H09 | coverage | 0.000 | 0.000 | 0.556 | 0.685 |
| H10 | coverage | 1.000 | 0.833 | 0.933 | 0.711 |

### What the round 2 run files show

- **Fewer calls, the right tool.** 10 of the 60 runs of C on the frozen questions made more than one tool call
  (up to 3), against 13 in round 1 (up to 12). `coverage_matrix` was called 15 times, 6 of them refused by the
  input check of the tool, and `list_artifacts` 12 times (3 refused).
- **H09 is the remaining failure.** "How many test cases verify the requirements satisfied by GPCA-ME05? List
  them." In its 3 runs, the agent first called `trace` on GPCA-ME05 and named the right requirements (GPCA-R06,
  R07, R08, R09 and R12), then called `coverage_matrix` on GPCA-R01 and GPCA-R02 (and GPCA-R03 once), not on
  those requirements, and answered that no test result was available. It keeps a recall of 0.000; it alone
  takes 0.100 from the mean recall of C on the held-out questions.
- **Time.** The mean time of C is 47.7 s per question on the frozen questions (median 33.0 s), against 51.5 s in
  round 1.

## Not measured

- The agent with the reasoning setting on, and with GitHub Copilot `auto`: no measured run in version 2.
- The agent of the web chat (11 tools, round 2): not measured; the evaluation measures the agent with 9 tools.
- The secondary criterion (manual baseline): not measured, as at `v1.0.0`.
- Whether the change of Ollama from 0.40.18 to 0.40.21 moves the results: not measured; R1 and R2, which do not
  depend on the agent, moved by at most 0.024 in recall.
