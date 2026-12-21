---
status: v2
---

# Expected questions of version 2

Questions likely to be asked about version 2, with the answer to say in about 20 seconds and the evidence behind
it, in the style of the [expected questions](question-sheet.md) of the defense. Every figure is copied from a run
file of `eval/runs/` or from the page named under the answer; round 2 has no results page yet, so its figures
come from its run files (`v2r2-measurement.json`, `v2r2-heldout.json`, pull request #207) and from the
[presentation of version 2](v2-presentation.md).

## Version 2 in short

### 1. What is version 2, in one sentence?

The same copilot, improved after the defense on the questions where version 1 failed, and measured again with the
protocol of version 1. On the 20 frozen questions it now meets the 4 thresholds; on 10 new held-out questions, 2
of 4; on a case study five times larger, 4 of 4.

Evidence: [Presentation of version 2](v2-presentation.md).

### 2. What are round 1 and round 2?

Two measurement campaigns with the same protocol. Round 1 (2026-12-17, 300 runs, #180): better tool descriptions,
the tool `coverage_matrix`, worked examples, a filter on `impact`. Round 2 (2026-12-18, 270 runs, #207) adds one
agent that chooses its tools and two reading tools. Round 1 raised precision; round 2 met the thresholds. The grown case study (scenario B) is a third measurement, apart (B6).

Evidence: [Results of version 2](../evaluation/v2-results.md) (round 1); `eval/runs/v2r2-measurement.json` (round 2).

### 3. What changed in the agent?

Tool descriptions that say when to call a tool several times, a tool that counts the tests of every
requirement, three worked examples in the system message, then one agent that answers, drafts a test or
proposes an architecture by itself. The model, the guardrail, the metrics and the thresholds did not change.

Evidence: [Results of version 2](../evaluation/v2-results.md), section "What changed in the agent".

## Results

### 4. So the hypothesis is verified now?

On the frozen questions, yes: recall 1.000, precision 0.976, no invented identifier, and better than R2 with
p = 0.0156. But we knew those questions while improving the agent. On the held-out questions, never seen, it is
still rejected. On the grown case study it is accepted. So: verified, except on unseen questions.

Evidence: `eval/runs/v2r2-measurement.json`, `eval/runs/v2r2-heldout.json`; [Results on the grown case study](../evaluation/v2-scale-results.md).

### 5. Why is the recall on the held-out questions under 0.90?

It is 0.833. Seven of the ten questions are perfect. H09 fails in its 3 runs: the agent finds the right
requirements with `trace`, then asks `coverage_matrix` about R01 to R03, the identifiers of the worked examples,
instead of the ones it just found. H09 alone costs 0.10 of recall. Chained questions stay the weak point.

Evidence: `eval/runs/v2r2-heldout.json` (runs of H09, configuration C).

### 6. Why is the gain over R2 not significant on the held-out questions?

Ten questions give a paired test very little power: the recall of C is 0.318 higher than R2, but p = 0.0742. It
is inconclusive, not evidence of no difference. A larger held-out set, frozen before any run, is the first step
of the next version.

Evidence: `eval/runs/v2r2-heldout.json`; [Evaluation protocol](../evaluation-protocol.md), section 5.

### 7. What does the grown case study show?

The thread grows to 60 requirements, about 1.2 times the context of the model, so R2 only receives 62.1 % of it.
The copilot keeps a recall of 0.907 and a precision of 0.927; R2 falls to 0.476. The gain is +0.432, p = 0.0005:
past the size of the prompt, the graph makes the difference.

Evidence: [Results on the grown case study](../evaluation/v2-scale-results.md).

### 8. Is it fair to cut the thread given to R2?

It is the situation we wanted to test: on a real project the thread does not fit in the prompt. The harness cuts
the text to the context and records the share sent. On the small case study, where the whole thread fits, R2
reaches a recall of 0.837 against 1.000 for the copilot in round 2.

Evidence: [Results on the grown case study](../evaluation/v2-scale-results.md); `eval/runs/v2r2-measurement.json`.

### 9. Does the copilot still invent nothing?

Yes: 0.0 % of invented identifiers at every round and on every set of questions. The same model without its
tools invents 74 to 83 % of what it cites on the frozen questions. The price is time: 47.7 seconds per question
against 30.1 in version 1, because the agent now makes several calls.

Evidence: `eval/runs/measurement.json`, `v2-measurement.json`, `v2r2-measurement.json`.

### 10. Is round 2 better than round 1?

On the thresholds, yes: round 1 is rejected, round 2 accepted on the frozen questions. Question by question, the
difference is not significant, p = 0.25 on both sets. That test was not in the protocol, so we report it as
exploratory.

Evidence: pull request #207; [Presentation of version 2](v2-presentation.md).

## Method and validity

### 11. Did you tune the agent on the test questions?

On the frozen ones, partly: Q16 and Q20 led us to the counting tool, so the frozen result can be optimistic. That
is why we wrote 10 held-out questions, frozen by their SHA-256 before any run of version 2 and never used to
tune the agent. They are the fairest test, and we report them first.

Evidence: `eval/questions-heldout.yaml`; [Results of version 2](../evaluation/v2-results.md), section "10 held-out questions".

### 12. Who wrote the new questions?

An AI assistant, from the reference links only, before any run on them; the reference answers are derived by a
script, not by hand. Ferdinand Lacroix reviewed the held-out and grown questions after the runs; the review is
recorded apart so that the frozen files keep their hash. The vehicle questions are not reviewed yet.

Evidence: `eval/question-reviews.yaml`; [Protocol of the grown case study](../evaluation/v2-scale-protocol.md).

### 13. What do you mean by "the 9-tool agent"?

The measured agent has 9 tools, the reading tools of the evaluation. The agent of the web chat has 11: it adds
drafting a test case and proposing an architecture, which the evaluation questions do not need. So the chat agent
is not measured, and we say so.

Evidence: `src/digital_thread_copilot/core/tools/__init__.py`; pull request #207.

### 14. And the second case study?

The Simple Vehicle Model of SysML v2: 7 requirements, 5 test cases and 8 questions. The copilot runs on it with
no change of code, which shows it is not tied to the pump. It is tested in continuous integration, not measured.

Evidence: `data/svm`; pull request #208.

## Technology

### 15. Why not force the model to call a tool?

We checked it in a spike: the GitHub Copilot SDK has no `tool_choice` setting, its runtime does not send the
field, and Ollama ignores it anyway. So we guided the model instead: tool descriptions, a counting tool and worked
examples in the system message.

Evidence: [Spike: forcing a tool call](../process/v2-tool-choice-spike.md).

### 16. Why only qwen3:8b on Ollama, and not a GitHub Copilot model?

Everything runs through the GitHub Copilot SDK, with Ollama as provider. A local model is free, pinned by its
digest, and anyone can repeat the runs without an account. With a free Copilot plan the SDK only offers `auto`,
chosen by Copilot and not pinned. A Copilot model can be a replication, reported apart.

Evidence: [ADR-0015](../adr/0015-evaluation-model.md).

### 17. What would you do next?

A larger held-out set, frozen before any run, for a test with enough power; the review of the vehicle questions;
a replication with another model; and the reasoning setting turned on, which we never measured.

Evidence: [Presentation of version 2](v2-presentation.md); [Results of version 2](../evaluation/v2-results.md), section "Not measured".
