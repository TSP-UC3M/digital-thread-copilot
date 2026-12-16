# Expected questions

Questions the panel may ask after the presentation. For each one: the answer to say, written to be spoken in about 20 seconds (40 to 50 words), and the page that holds the evidence if the panel asks for more. Thirteen questions come from the question bank kept during the project; the others are about the result of the evaluation and the work added before the feature freeze. Every figure is copied from the page named under the answer.

!!! note "To review by the team"
    Each member reads the answers of the part he or she presents, corrects them, and says them aloud once before the rehearsal.

## Problem and approach

### 1. Why not paste all the artifacts into ChatGPT?

That is exactly our reference configuration R2: the same model with the whole thread in its prompt. We measured it. R2 reaches a recall of 0.811 and a precision of 0.582; the copilot 0.900 and 0.768. The copilot is higher on both, but the difference in recall is not significant.

Evidence: [Evaluation results](../05-evaluation.md).

### 2. Why this case study?

The GPCA infusion pump is public and safety-critical. It comes with requirements, an architecture and verification material, which is rare in open data. We could cite every source with its licence, and an infusion pump is the kind of device where impact analysis really matters.

Evidence: [Case study artifacts](../case-study.md), `data/gpca/PROVENANCE.md`.

### 3. How did you select the state of the art?

We froze a search protocol before running the queries, searched two databases, and screened 53 records on title and abstract. A second member screened a random 20 % independently. Then we assessed the full texts. Every deviation from the protocol is declared on the page.

Evidence: [State of the art](../01-state-of-the-art/index.md).

### 4. Which standards do you use?

SysML v2 textual notation for the model, ReqIF for requirements, OWL 2 and SHACL for the ontology and its validation, SPARQL for queries, OSLC RM and QM for alignment, JUnit XML for test results, ISO 42010 for the architecture description and MADR for our decision records.

Evidence: [Architecture](../02-architecture.md), [Ontology](../04-ontology.md).

### 25. Why cite IEC 62304? Is your copilot compliant?

IEC 62304 is the international standard for the life cycle of medical device software. It requires traceability: each requirement linked to its design, its tests and their results, with evidence. We cite it to justify the need, not as a claim: our copilot is a prototype, not certified.

Evidence: [Problem statement](../00-planteamiento.md).

## Architecture and technology

### 5. How do you prevent hallucinated artifacts?

Two barriers. First, the model never sees the graph directly: it can only call deterministic tools. Second, a guardrail checks every identifier in the answer; if an identifier did not come from a tool result in that answer, it is rejected. In the evaluation, the copilot cited no identifier that does not exist.

Evidence: [ADR-0016](../adr/0016-guardrail-against-ungrounded-identifiers.md), [Evaluation results](../05-evaluation.md).

### 6. The course says RDF is not for developers. Why RDF?

Developers never write RDF here. The ingestion adapters produce it from the usual files, and the copilot reaches it only through tools. What RDF gives us is SHACL validation, which plays the role of OSLC resource shapes, SPARQL queries, and the OSLC vocabulary for alignment with other tools.

Evidence: [ADR-0003](../adr/0003-graph-store-rdflib.md), [ADR-0018](../adr/0018-ontology-vocabulary-oslc-mapping.md).

### 7. How does your work relate to the SysML v2 API?

We parse the SysML v2 textual notation directly from the files. The SysML v2 API would simply be another input adapter in our architecture: the graph and the tools would not change. We did not build it, because the files were enough for the case study.

Evidence: [ADR-0004](../adr/0004-sysml-v2-parsing.md).

### 8. Why not expose the tools as an MCP server?

It is possible and cheap. The tools are a port of our hexagonal architecture, so an MCP server would be one more adapter in front of the same tools. We kept it out of scope to finish the evaluation first; it is a natural next step.

Evidence: [ADR-0017](../adr/0017-architectural-style-and-design-patterns.md), [ADR-0002](../adr/0002-agent-stack-github-copilot-sdk.md).

### 9. How can an evaluator run it?

With one command: Docker Compose builds, tests and starts the web chat. No account or key is needed, because a replay mode answers from recorded model calls. With a key, the same system runs against a live model.

Evidence: [Operations guide](../operations.md), [ADR-0010](../adr/0010-llm-access-and-replay-mode.md), [ADR-0011](../adr/0011-packaging-docker-compose.md).

### 10. And the proposal of architecture from requirements, in the statement?

It is built. The command `/architecture` reads the requirements with the tools, proposes parts that satisfy them, and writes a SysML v2 snippet that must parse with zero error before it is shown; nothing is written until the engineer confirms. Limits: structural only, parts and satisfy links, and our local 8B model could not produce it.

Evidence: [User guide](../user-guide.md); plan step H5; decisions H5-T, H5-REC and T1-FG; `src/digital_thread_copilot/core/tools/propose_architecture.py`.

### 11. Why does core import sysmlpy?

The proposal tool checks its snippet with the SysML v2 parser, so core uses it as an analysis library, like rdflib for the graph. Our dependency rule only forbids core to import the other parts of the project, and import-linter checks that rule in continuous integration.

Evidence: [ADR-0017](../adr/0017-architectural-style-and-design-patterns.md); `pyproject.toml`, section `tool.importlinter`.

### 26. Why does the model never read the graph, only call tools? Was it imposed?

Our choice and our hypothesis; the statement asks for grounded answers and actions through tools. Through tools, the model cannot invent an artifact, queries are exact and repeatable, and the thread need not fit in the prompt. The price: the model must choose the right tool, and it must exist.

Evidence: [Problem statement](../00-planteamiento.md), [Architecture](../02-architecture.md), [ADR-0016](../adr/0016-guardrail-against-ungrounded-identifiers.md).

### 27. What do you call a copilot?

An assistant that works beside the engineer, like the co-pilot of a plane: it answers, proposes and acts on request, but the engineer decides. Ours answers from the graph through tools, cites the identifiers of its sources, and writes nothing without confirmation.

Evidence: [Problem statement](../00-planteamiento.md).

## Evaluation

### 12. Your hypothesis is rejected. Is that a failure?

No, it is a result. Precision is 0.768 against a threshold of 0.90, and the recall is not significantly higher than R2. We fixed the thresholds and the decision rule before any run, so we report the rejection as it is, with every threshold and the threats to validity.

Evidence: [Evaluation results](../05-evaluation.md).

### 13. So what does the copilot bring?

Grounding and speed. None of the identifiers it cites is invented, against 81.2 % invented for the same model given the question alone, and 1.0 % with the whole thread in the prompt. It also answers in 26 seconds against 67 for R2, median per question.

Evidence: [Evaluation results](../05-evaluation.md), Discussion.

### 14. Why is the difference with R2 not significant?

Twenty questions give low statistical power, and on 12 of the 20 questions both configurations reach exactly the same recall, so the test drops them. The result is inconclusive: it is not evidence that there is no difference.

Evidence: [Evaluation results](../05-evaluation.md), Paired test.

### 15. Would R2 still work on a real project?

On our case study the whole thread uses 30.7 % of the context of the model. By projection, not measured, it would stop fitting at about 3.3 times the case study, roughly 39 requirements. The copilot sends at most 1,176 tokens per call, whatever the size of the thread.

Evidence: [Evaluation results](../05-evaluation.md), Size of the prompts.

### 16. The replication gives better figures. Why not use it?

Because it is not the configuration we committed to. The provider chose the model for each call, it was not pinned, and the settings differed. We decided before the runs that a replication is reported apart and never decides the hypothesis, so we kept that rule.

Evidence: [Evaluation results](../05-evaluation.md), Replication; [ADR-0015](../adr/0015-evaluation-model.md).

### 17. You wrote the questions and the answers yourselves. Is that fair?

It is a threat to validity, and we name it. To limit it, the questions were frozen by a tag before any run, reviewed by a member who did not write them, and the reference answers are derived by a script from the reference links, not written by hand.

Evidence: [Evaluation results](../05-evaluation.md), Threats to validity.

### 18. What is the difference between verification and validation in your project?

Verification: every requirement has tests that run in continuous integration, and the traceability matrix shows the result. Validation: we test whether the system meets its purpose, with the hypothesis on reference questions and the end-to-end scenario you saw in the demonstration.

Evidence: [Traceability](../traceability.md), [Evaluation protocol](../evaluation-protocol.md), [Demonstration script](demo-script.md).

### 19. Why does the copilot fail on Q16 and Q20?

Both questions ask to count the tests of each requirement: more than one, exactly one. None of our tools counts. The copilot called the coverage gaps tool, which lists the requirements with no test, and then said it had no supporting artifact, or misused those identifiers. R2, with the whole text, could count.

Evidence: `eval/runs/measurement.json` (answers and tool calls of Q16 and Q20, configuration C); [Evaluation results](../05-evaluation.md).

### 20. Why did it not call trace on each requirement?

In all 60 runs of the copilot, the model made exactly one tool call. Our instruction asks it to call a tool before answering, not to plan several calls, and the 8-billion-parameter model ran with reasoning off. A counting tool, then an agent allowed to plan several calls, are our first improvements.

Evidence: `eval/runs/measurement.json`; system message in `src/digital_thread_copilot/copilot/agent.py`; [Improvements after the defense](../process/v2-after-defense.md).

### 21. Does the guardrail stop wrong answers?

No: it stops invented identifiers, not real ones used wrongly. In Q20 the copilot cited GPCA-R10 and GPCA-R12 as verified by exactly one test; both exist, but no test verified them in the case study. The guardrail let them through, which is one reason why precision is 0.768.

Evidence: [ADR-0016](../adr/0016-guardrail-against-ungrounded-identifiers.md); `eval/runs/measurement.json`.

### 28. So R2 is as good as the copilot?

On this small case, almost: C is better on every mean, but no difference is significant with 20 questions, and with another model they tie. The difference is scale: R2 sends the whole thread, 30 % of the context; C under 5 %, which should not grow with the thread.

Evidence: [Evaluation results](../05-evaluation.md), sections "Secondary comparisons", "Size of the prompts and scaling" and "Replication".

### 29. Why was reasoning turned off? Would it not have helped?

We decided it after the spike of 2026-11-16: with reasoning on, the model skipped one tool call in three. And the 180 runs already took about one night on one computer. Whether reasoning would help it plan several calls was not measured: it is a fair improvement to test.

Evidence: [ADR-0015](../adr/0015-evaluation-model.md), decision of 2026-11-16; [Evaluation protocol](../evaluation-protocol.md), section 3.

## Process and team

### 22. How did you use generative AI?

In two places. In the process, for drafts, reviews, screening assistance and code proposals; every use is listed with how a member checked it. In the system, as the model of the copilot. Decisions and approvals stayed with the members.

Evidence: [AI usage](../ai-usage.md).

### 23. Who did what?

Each block of the plan has an owner and a reviewer, and every pull request shows its author and an approval by another member with a note. In short: the copilot and the state of the art for Ferdinand, data, ontology and evaluation for Elio, process, CI and guardrails for Séléné.

Evidence: [Team](../team.md), [Product backlog](../process/backlog.md).

### 24. How did you apply Scrum?

Four one-week sprints. Each step of the plan is a GitHub issue with a sprint label and a milestone; each sprint has a review and a retrospective. Every change goes through a pull request reviewed by another member, and the backlog is exported into the repository.

Evidence: [Process](../process/index.md), [Product backlog](../process/backlog.md).
