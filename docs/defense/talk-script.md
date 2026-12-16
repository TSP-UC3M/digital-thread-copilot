# Talk script of the defense

Talk of the defense of 2026-12-10, a PechaKucha of 20 slides of 20 seconds (6 min 40 s), about 35 words per slide; the same text is in the speaker notes of the slides ([defense.pptx](defense.pptx)). Speakers as decided by the team.

## 1. One requirement of an infusion pump changes. What does it touch? (0:00, Ferdinand Lacroix)

Imagine one requirement of an infusion pump changes. Which model parts, which tests, which results does it touch? Today an engineer answers by searching the documents by hand, and a missed link means an untested change in a safety-critical device.

## 2. Engineers need answers they can trust (0:20, Ferdinand Lacroix)

To avoid that, engineers need four answers: what traces to what, what a change impacts, what is not covered by tests, and a first draft of the missing test. Medical device software is regulated, so every answer must point to real artifacts.

## 3. Hypothesis: a copilot restricted to tools over a graph cites the right artifacts (0:40, Ferdinand Lacroix)

Our hypothesis: an LLM copilot that can only use deterministic tools over a knowledge graph cites the right artifacts, with a recall and a precision of at least 0.90, at most 5 % hallucination, and a better recall than the same model reading the whole thread.

## 4. The digital thread of the GPCA pump: 50 linked artifacts (1:00, Elio Bonnenfant)

We built the digital thread of the GPCA infusion pump, a public case study: 12 requirements, 14 SysML v2 model elements, 12 test cases, and 12 results computed on a reference model. Fifty linked artifacts.

## 5. One ontology gives every link a meaning (1:20, Elio Bonnenfant)

An OWL ontology, aligned with the OSLC vocabularies for requirements and quality management, gives every artifact a type and every link a meaning: satisfies, verifies, reports on. SHACL shapes check the whole graph at every build.

## 6. The model reaches the graph only through tools (1:40, Ferdinand Lacroix)

So, how does it work? The engineer talks to a web chat. At start, the application builds the RDF graph from the repository files. The language model never reads the graph: it can only call tools. The same code runs with a live model or a recorded replay.

## 7. Eight deterministic tools, one guardrail (2:00, Séléné Colle Conte)

Eight deterministic tools: five read the graph, like trace, impact and coverage gaps; three generate, like a draft test case or an architecture. And a guardrail rejects any identifier that no tool returned.

## 8. The whole system starts with one command (2:20, Séléné Colle Conte)

Technically: the GitHub Copilot SDK drives the agent, a local qwen3 model runs through Ollama, Chainlit serves the chat, and Docker Compose starts everything with one command. A replay mode runs without any key.

## 9. The requirements of a component (2:40, Ferdinand Lacroix)

First example of the statement: which requirements does this component take care of? For the flow sensor GPCA-ME09, the copilot answers R03, R06 and R07, read from the graph by its tools. Every identifier is a link to its artifact.

## 10. The tests affected by a change (3:00, Ferdinand Lacroix)

Second example: which tests does a change affect? If component ME04 changes, the copilot answers T05, T06 and T07, and shows the subgraph that links them to the component through its requirements.

## 11. A drafted test, written only once confirmed (3:20, Ferdinand Lacroix)

And what is not covered? Requirement R12 had no test. The copilot drafts test case T13, checked against the schema. Nothing is written until the engineer clicks Confirm; then it is written, logged, and the graph knows it: the trace of R12 now lists T13.

## 12. A proposal of architecture from requirements (3:40, Séléné Colle Conte)

Third example of the statement: propose an architecture from these requirements. The copilot reads them, proposes three parts that satisfy them, and checks the SysML v2 snippet with the parser before showing it. Again, nothing is written without Confirm.

## 13. 20 frozen questions, 3 configurations, 180 runs (4:00, Elio Bonnenfant)

We evaluated it with 20 questions frozen before any run, on three configurations: the copilot, the model with the question alone, and the model with the whole thread in its prompt. Three repetitions: 180 runs.

## 14. The copilot cites no artifact that does not exist (4:20, Elio Bonnenfant)

The copilot cites no identifier that does not exist: 0 % against 81.2 % for the model alone and 1 % with the whole thread. Recall 0.900, precision 0.768, and about 30 seconds per question on average, against 89 for R2.

## 15. Hypothesis rejected: 2 of 4 thresholds met (4:40, Elio Bonnenfant)

Two thresholds are met, two are not: precision is 0.768, under 0.90, and the gain in recall over R2 is not significant. By the rule we fixed before the runs, the hypothesis is rejected, and we report it as it is.

## 16. Scrum on GitHub: every change reviewed (5:00, Séléné Colle Conte)

The process: four one-week sprints on GitHub, 63 issues, every change through a pull request approved by another member with a note, seven required checks, a traceability matrix and a log of every use of AI.

## 17. Q1. Agents assist every phase; the engineer decides (5:20, Séléné Colle Conte)

Agents will assist every phase, not replace it: they retrieve, trace and draft; the engineer confirms every write. But only through tools: our copilot invents no identifier, against 81.2 % without tools.

## 18. Q2. Scrum matters where the bottleneck now is (5:40, Séléné Colle Conte)

When code is cheap, the bottleneck becomes deciding what to build and checking it. Scrum keeps a backlog, reviews against the needs, and a second approval. Estimation moves to review and verification effort. AI sped up our preparation, never our merges.

## 19. Q3. Three elements, each with its measure (6:00, Elio Bonnenfant)

Three elements, each measured. Grounding: precision, recall and hallucination rate. Human control: share of agent output reviewed, and defects after merge. Reproducible evaluation: frozen questions and baselines, judged by thresholds and a statistical test.

## 20. Who did what, and what comes next (6:20, Séléné Colle Conte, one sentence each)

Ferdinand led the team and the copilot, Elio the data and evaluation, Séléné the process and guardrails. Limit: one small case study. Next: a thread too large for the prompt, where the graph should pay off. Thank you.
