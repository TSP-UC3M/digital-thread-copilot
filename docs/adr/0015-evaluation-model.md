---
status: accepted
date: 2026-12-03
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Model used for the evaluation runs

## Context and Problem Statement

The evaluation needs 180 live runs (20 questions, 3 configurations, 3 repetitions) with one model, version and parameter set. The spike measured about 3800 input and 80 output tokens per copilot run; the token cost of 180 runs is far below 2 EUR for small paid models, but paid keys ask for a minimum credit of about 5 USD (stated by Ferdinand, not checked).

## Decision Drivers

- Same model for the three configurations.
- A reader should be able to repeat the measurement.
- Tool calling must be reliable enough to measure the approach and not the model's weakness.

## Considered Options

- Paid key for all runs
- Local model for the main evaluation (`qwen3:8b`, reasoning off, pinned digest), paid key only for a replication
- Copilot Free
- Paid key for the main evaluation and the participant sessions, local model for development, CI and a keyless replication

## Decision Outcome

Chosen option: "Local model for the main evaluation (`qwen3:8b`, reasoning off, pinned digest)", decided by Ferdinand Lacroix on 2026-12-03 (decision B-EV-D), because it costs nothing, any reader can repeat the 180 runs without a key or an account, and it is the model already used for the recordings of the copilot (plan step H2), so one model runs from development to the measurement. The 180 runs use `qwen3-8b-ctx24k`, created from `eval/Modelfile`: `qwen3:8b` (digest `500a1f067a9f`) with a context length of 24576 tokens (digest of the variant `ce6b07d5de53`; the weights are the same). It is served by Ollama on Ferdinand Lacroix's computer, through the GitHub Copilot SDK with the Ollama endpoint as provider, with reasoning effort `none` through the API `responses` of the SDK (`DTC_WIRE_API=responses`): the check runs of the harness showed that through the API `completions` the SDK does not pass the reasoning setting to Ollama, so Qwen3 reasons at every call, while Ollama called directly honours it (Ferdinand Lacroix, 2026-12-03). The context length is set in the model because Ollama, through its OpenAI-compatible endpoint, cuts every prompt to its context length (4096 tokens by default) without any error, and a request cannot change it: the artifacts given to configuration R2 are about 9000 tokens, and configuration C adds tool results at each call. 24576 rather than 16384 leaves room for a reasoning that is not switched off (Ferdinand Lacroix, 2026-12-03). C, R1 and R2 use the same model, so the same context length. The fourth option is not taken: its minimum credit is above the 2 EUR threshold of the evaluation budget.

A replication is optional: after the main runs, with the GitHub Copilot login of a member and a model included in the plan (no premium request), only if the quota is checked first. It is reported apart, with the model name, the date and "version not pinned", and never decides the hypothesis.

### Consequences

- Good, because the measurement is free and repeatable: the digest pins the weights, the context length is in the repository (`eval/Modelfile`, one `ollama create`), and the other settings are environment settings of the copilot.
- Good, because a truncated prompt cannot pass unseen: the harness refuses a model whose context length is not 24576, and stops when the server loads it with another one.
- Good, because the evaluation measures the same weights as the recordings, the continuous integration and the demonstration.
- Bad, because the measured runs differ from the recordings of plan step H2 in three points: the name of the model (`qwen3:8b`; both names and both digests are recorded), the API of the SDK (`completions` for the recordings) and the reasoning (active in the recordings, because the setting `none` was lost on that API). The demonstration replays the recordings and is never measured.
- Bad, because a small local model calls tools less reliably than a large hosted one: a missed threshold may say more about the model than about the approach. The evaluation protocol lists "one model and one provider" as a threat to external validity.
- Bad, because the runs are slow on a CPU: the 180 runs take about one night on one computer, so they start only when the harness (plan step I2) and the guardrail (plan step H3) are merged.

### Confirmation

Section 3 of `docs/evaluation-protocol.md` names the model, its digests, the context length, the provider and the reasoning setting before the freeze of the protocol. Every run file records them (`eval/analysis.py` refuses a real run file without them), with the version of Ollama and the context length of the loaded model; the harness `eval/run.py` refuses another context length. During the check runs of the harness, the log of the Ollama server is searched for `truncating input prompt`.

## Pros and Cons of the Options

### Paid key for all runs

- Good, because: Stronger model; fast runs.
- Bad, because: Minimum credit to buy; a reader needs a key to repeat.

### Local model for the main evaluation (`qwen3:8b`, reasoning off, pinned digest), paid key only for a replication

- Good, because: No key; repeatable by anyone.
- Bad, because: Slow on CPU; weaker tool calling (1 tool call skipped in 3 with reasoning on).

### Copilot Free

- Good, because: No cost.
- Bad, because: The model is not chosen by us: rejected.

### Paid key for the main evaluation and the participant sessions, local model for development, CI and a keyless replication

- Good, because: Best answers where they are measured; replication without key.
- Bad, because: Minimum credit shared by the three members.

## More Information

- Decision identifier in the project plan: B-EV. Submitted to the team on 2026-11-16; decided on 2026-12-03 (B-EV-D).
- Requirements concerned: FR-EVAL-01. Identifiers are those of the project requirements v3 of Practica 1; they are rebaselined in step C1.
- Analysis: working notes of 2026-11-16 on the budget of the evaluation. Reasoning is off in the evaluation unless decided otherwise (decision of 2026-11-16 after the spike).
