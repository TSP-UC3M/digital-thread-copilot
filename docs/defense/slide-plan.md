# Defense plan

Plan of the slides of the final presentation of Thursday 2026-12-10: one message per slide, the source of every figure, and a proposed speaker per slide. The slides themselves, the demonstration clips and the question sheet are stored in this folder.

!!! warning "To decide by the team"
    The speakers below are a proposal that follows the roles of the [Team](../team.md) page (7, 7 and 6 slides). The slides and the talk are in English (decided on 2026-12-05).

## Format

Given by the course on 2026-12-05:

- PechaKucha: 20 slides of 20 seconds each, which advance on their own; 6 minutes 40 seconds in total.
- Business needs and architecture: the problem, the needs of the business, the architecture and the technical solution, briefly.
- Demonstration: how the solution works and how it covers the needs.
- The answers to the three questions of the course (one paragraph of at most five lines each) are part of the presentation: see [Answers to the course questions](course-questions.md).

Twenty seconds hold about 50 spoken words: each slide carries one sentence of title and at most one figure, table or clip.

## Slides

| # | Time | Message (title of the slide) | Content | Source of the figures | Speaker (proposal) |
| --- | --- | --- | --- | --- | --- |
| 1 | 0:00 | Changing one requirement of an infusion pump means finding everything it touches | One impact question answered by hand on the case study | [Problem statement](../00-planteamiento.md) | Ferdinand Lacroix |
| 2 | 0:20 | Engineers need trace, impact and coverage answers they can trust | Needs of the business: traceability, impact analysis, coverage gaps, drafted tests; regulated context (IEC 62304) | [Problem statement](../00-planteamiento.md) | Ferdinand Lacroix |
| 3 | 0:40 | Our hypothesis: a copilot restricted to tools over a graph cites the right artifacts | Hypothesis sentence and its four thresholds | [Problem statement](../00-planteamiento.md), [Evaluation protocol](../evaluation-protocol.md) | Ferdinand Lacroix |
| 4 | 1:00 | The digital thread of the GPCA pump: 50 artifacts | 12 requirements, 14 model elements, 12 test cases, 12 test results computed on the executable reference model (all pass) | [Case study artifacts](../case-study.md) | Elio Bonnenfant |
| 5 | 1:20 | One ontology links requirements, SysML v2 model and tests | OWL ontology aligned with OSLC RM and QM; SHACL shapes validate the graph | [Ontology](../04-ontology.md) | Elio Bonnenfant |
| 6 | 1:40 | Architecture: the model reaches the graph only through tools | Containers view (C4 level 2), hexagonal style | [Architecture](../02-architecture.md) | Ferdinand Lacroix |
| 7 | 2:00 | Eight deterministic tools and a guardrail on every answer | 5 reading tools (search, trace, impact, test results, coverage gaps) and 3 generation tools (draft test case, propose architecture, traceability report); identifiers absent from the tool results are rejected | [Architecture](../02-architecture.md), ADR-0016 | Séléné Colle Conte |
| 8 | 2:20 | The technical solution runs with one command | GitHub Copilot SDK, local model through Ollama, Chainlit web chat, Docker Compose; replay mode without a key | [Operations guide](../operations.md), ADR-0010, ADR-0011 | Séléné Colle Conte |
| 9 | 2:40 | Demonstration: the requirements of a component | Clip: GPCA-ME09 satisfies GPCA-R03, GPCA-R06, GPCA-R07 (steps 1 and 2) | [Demonstration script](demo-script.md) | Ferdinand Lacroix |
| 10 | 3:00 | Demonstration: the tests affected by a change | Clip: a change of GPCA-ME04 affects GPCA-T05, GPCA-T06, GPCA-T07, with the subgraph (steps 2 and 6) | [Demonstration script](demo-script.md) | Ferdinand Lacroix |
| 11 | 3:20 | Demonstration: a drafted test case, written only once confirmed | Clip: `/draft GPCA-R12`, draft GPCA-T13, Confirm, GPCA-T13 in the trace (steps 3 and 4) | [Demonstration script](demo-script.md) | Ferdinand Lacroix |
| 12 | 3:40 | Demonstration: a proposal of architecture from requirements | Clip: `/architecture` for GPCA-R01 to GPCA-R03, three parts as a SysML v2 snippet that parses, with Confirm (step 5) | [Demonstration script](demo-script.md) | Séléné Colle Conte |
| 13 | 4:00 | Evaluation: 20 frozen questions, 3 configurations, 180 runs | C (copilot), R1 (question alone), R2 (whole thread in the prompt); 3 repetitions | [Evaluation results](../05-evaluation.md), Setup | Elio Bonnenfant |
| 14 | 4:20 | The copilot cites no artifact that does not exist | Recall, precision, hallucination of C, R1 and R2 | [Evaluation results](../05-evaluation.md), Results per configuration | Elio Bonnenfant |
| 15 | 4:40 | Hypothesis rejected: precision and the test against R2 miss their thresholds | Table threshold, measured, verdict; replication shown apart; main threats to validity | [Evaluation results](../05-evaluation.md), Primary criterion | Elio Bonnenfant |
| 16 | 5:00 | Scrum on GitHub, every change reviewed and verified | Sprints, backlog, pull requests approved with a note, required checks, traceability matrix, AI usage log | [Product backlog](../process/backlog.md), [Traceability](../traceability.md), [AI usage](../ai-usage.md) | Séléné Colle Conte |
| 17 | 5:20 | Question 1: the role of agents in the engineering life cycle | Answer 1 | [Answers to the course questions](course-questions.md) | Séléné Colle Conte |
| 18 | 5:40 | Question 2: why Scrum when coding is solved | Answer 2 | [Answers to the course questions](course-questions.md) | Séléné Colle Conte |
| 19 | 6:00 | Question 3: three elements of an engineering process with agents, and how to measure them | Answer 3 | [Answers to the course questions](course-questions.md) | Elio Bonnenfant |
| 20 | 6:20 | Who did what, and what we would do next | Role of each member; main limits; improvements after the defense | [Team](../team.md), [Improvements after the defense](../process/v2-after-defense.md) | Séléné Colle Conte, one sentence each |

## Rules for the slides

- One message per slide, stated in its title.
- Every number on a slide is copied from a page of this site and names it; no figure is typed from memory.
- The slides advance every 20 seconds; the demonstration is shown by recorded clips of the suggested questions of the chat, which also make the backup video; together they cover the three examples of the statement (requirements of a component, tests affected by a change, proposal of architecture).
- A live demonstration after the 6 minutes 40 seconds is added only if the professor allows extra time.
- The slides, the clips and the question sheet are stored in this folder: [Slides with the clips](defense.pptx), [Backup video](backup-video.mp4), [Demonstration script](demo-script.md), [Expected questions](question-sheet.md).

## State after the defense { .v2 }

The table "Still to produce" of 2026-12-05 is replaced by the state of each item after the defense of 2026-12-10.
{ .v2 }

| Item | Step of the plan | State |
| --- | --- | --- |
| <span class="v2">Final version of the slides (`defense.pptx`)</span> | <span class="v2">K3</span> | <span class="v2">Done: the deck of the defense replaced the earlier file on 2026-12-16 (#169), with the clips unchanged; see [Presentation of version 1](v1-presentation.md)</span> |
| <span class="v2">Speakers, decided by the team</span> | <span class="v2">K3</span> | <span class="v2">Done: the speaker of each slide is in the [talk script](talk-script.md)</span> |
| <span class="v2">One timed rehearsal, recorded</span> | <span class="v2">K3</span> | <span class="v2">No record of it in the repository</span> |
