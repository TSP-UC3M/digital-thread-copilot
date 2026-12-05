# Answers to the course questions

The course asks three questions, to answer in the presentation of 2026-12-10 with one paragraph of at most five lines each, justifying the position taken. The answers below rest on what the project measured and did.

!!! warning "Drafts, to decide by the team"
    These paragraphs are drafts. The position stated in each answer is the team's to choose; each member reads, corrects or rewrites them before they go on slides 17 to 19.

## 1. The role of agents in the software and systems engineering life cycle

Agents will assist every phase of the life cycle rather than replace it: they retrieve, trace, check and draft, while the engineer decides and confirms every write. They are reliable only when they act through deterministic tools on the versioned artifacts: our copilot cites 0.0 % identifiers that do not exist, against 81.2 % for the same model without its tools.

Evidence: [Evaluation results](../05-evaluation.md), [ADR-0016](../adr/0016-guardrail-against-ungrounded-identifiers.md).

## 2. Why, and for what, a Scrum-like method once coding is solved

Because the bottleneck moves from writing code to deciding what to build and checking that it is right. Scrum keeps a prioritized backlog, short sprints that end with a review against the needs, and a definition of done with tests and the approval of a second person. Estimation moves to review and verification effort: in our project, AI sped up the preparation, never the merges.

Evidence: [Process](../process/index.md), [Product backlog](../process/backlog.md), [AI usage](../ai-usage.md).

## 3. The three most relevant elements of an engineering process based on AI and agents, and how to measure them

Grounding: agents act only through tools on the single source of truth, measured by precision, recall and hallucination rate against frozen reference answers. Human control: confirmed writes and reviewed changes, measured by the share of agent output reviewed and the defects found after the merge. Reproducible evaluation: frozen questions, repeated runs and baselines, judged against thresholds with a statistical test.

Evidence: [Evaluation protocol](../evaluation-protocol.md), [Evaluation results](../05-evaluation.md), [Traceability](../traceability.md).
