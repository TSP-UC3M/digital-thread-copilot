# Sprint 2: 2026-11-23 to 2026-11-29

## Goal

Digital thread of the GPCA case study in the graph, deterministic tools working.

Capacity: 12 hours per member, 36 hours for the team. Planned must load: 51 hours, of which 32.5 hours of steps planned for sprint 2 and 18.5 hours of issues carried over from sprint 1. C3 (3 hours) is a should step and C4 (3 hours) was done in sprint 1: neither is in these totals.

## Issues committed

The issues committed are those with the label `sprint:2`. Planned hours are those of the plan of the group (scenario S2, 2026-11-15); for an issue carried over from sprint 1, they are the same hours as in the record of sprint 1, not new hours. "State at the review" is read on GitHub on 2026-11-29.

| Issue | Step | Owner | Planned (h) | From | State at the review |
| --- | --- | --- | --- | --- | --- |
| #15 | A2 Objectives validated by the professor | Ferdinand | 1.5 | Sprint 1 | Open: validated orally on 2026-11-19; written confirmation asked by mail on 2026-11-22, no reply |
| #16 | A3 References verified | Ferdinand | 3 | Sprint 1 | Open: the 9 selected works verified in #93; entries dated 2026 of the former candidate list not checked |
| #17 | A4 Search in two databases | Ferdinand | 2 | Sprint 1 | Done (#93, #95) |
| #18 | A5 Three closest works read in full | all | 4.5 | Sprint 1 | Done (#94) |
| #19 | A6 Problem statement finalised | Ferdinand | 2 | Sprint 1 | Open: OE1 to change to "at least 8 works", comparison table to complete with the 9 works |
| #20 | A7 Tag `v0.1-planteamiento` | Ferdinand | 0.5 | Sprint 1 | Open: after A6 and the written validation |
| #24 | B3 Team leader and roles | Séléné | 1 | Sprint 1 | Open: roles merged (#90); owners per block to align with the code owners |
| #29 | C1 Project requirements in the repository | Elio | 2 | Sprint 1 | Open: draft, not merged |
| #31 | C3 Spec-driven development with OpenSpec (should) | Séléné | 3 (should) | Sprint 2 | Closed as not planned on 2026-11-29 (decision of the team) |
| #32 | C4 Architecture | Ferdinand | 3 | Sprint 2 | Done in sprint 1 (#82) |
| #33 | D1 Provenance of the case study sources | Elio | 1 | Sprint 1 | Open: prepared, not merged |
| #34 | D2 Requirements of the case study | Elio | 1.5 | Sprint 2 | Open: draft, not merged |
| #35 | D3 SysML v2 model | Elio | 3.5 | Sprint 2 | Open: draft, not merged |
| #36 | D4 Test cases | Elio | 2.5 | Sprint 2 | Open: draft, not merged |
| #37 | D5 Reference trace set | Elio | 1 | Sprint 2 | Open: draft, not merged |
| #38 | E1 Ontology | Elio | 3.5 | Sprint 2 | Open: draft, not merged |
| #39 | E2 Shapes | Elio | 2 | Sprint 2 | Open: draft, not merged |
| #46 | F7 Traceability matrix | Séléné | 2.5 | Sprint 2 | Open: first part merged in sprint 1 (#78); the gate on must requirements is not in place |
| #47 | G1 Ingestion of the requirements | Elio | 2 | Sprint 2 | Open: not merged |
| #48 | G2 Ingestion of the SysML v2 model | Elio | 4 | Sprint 2 | Open: not merged |
| #49 | G3 Ingestion of the test cases and results | Elio | 2 | Sprint 2 | Open: not merged |
| #52 | H1 Deterministic tools | Ferdinand | 5 | Sprint 2 | Open: not merged (waits for G1 to G3) |
| #61 | I1 Reference questions | Elio | 3 | Sprint 2 | Open: not merged |
| #72 | K3 Defense, sprint 1 part | all | 1 | Sprint 1 | Open: slide plan merged (#91) |

Result: 2 of the 24 issues are closed during the sprint (A4 and A5, 6.5 of the 51 planned must hours); C4 had been closed in sprint 1 and C3 is closed as not planned. "Draft" means a file prepared in the working folder of the team, not yet in a pull request.

## Issues done

| Issue | Step | Pull request | Closed on |
| --- | --- | --- | --- |
| #18 | A5 | #94 | 2026-11-29 |
| #17 | A4 | #93, #95 | 2026-11-29 |

Merged during the sprint: #93 (full-text assessment and selection of 9 works, part of A3 and A4), #94 (reading notes of the three closest works), #95 (sensitivity screening of the records dated 2027). The three pull requests were merged on 2026-11-29, the last day of the sprint.

## Hours planned and spent

| Member | Capacity (h) | Planned (h) | Spent (h) |
| --- | --- | --- | --- |
| Ferdinand Lacroix | 12 | 14 | 15.75 |
| Séléné Colle Conte | 12 | 3.5 | 8.25 |
| Elio Bonnenfant | 12 | 28 | 4.75 |
| Shared (A5, K3) | | 5.5 | |
| Team | 36 | 51 | 28.75 |

Planned hours are the sum of the committed must issues per owner; A5 and K3 are shared and counted on their own row. Hours spent are those of the team's hours log, partly estimated: 20.25 hours are estimates made from the files produced and the reading minutes recorded in the full-text assessment, and 8.5 hours were declared by Ferdinand Lacroix for himself or for the team. The rows of Séléné Colle Conte and Elio Bonnenfant are to be attested by them. Almost all the hours spent went to block A (full-text assessment, other methods, reading notes, sensitivity screening). The time of the AI assistant is not counted as member time; its use is listed in [AI usage](../ai-usage.md).

## Check of the dated fallback rules

| Rule | Check date | Condition | Result |
| --- | --- | --- | --- |
| Block C | 2026-11-25 | C1 or C4 not merged | Triggered: C1 not merged. The reduction (C4 with 2 views instead of 3) has no effect: C4 was merged in sprint 1 with 4 views |
| Block D | 2026-11-27 | D4 test cases not runnable by one command | Triggered: test results are recorded only (option b of decision T7); the test execution tool of H1 reads the recorded results |
| Block E | 2026-11-27 | E1 not merged | Triggered: 5 competency questions instead of 10 |
| Block I | 2026-11-27 | Fewer than 3 external participants confirmed | Triggered: no participant outside the group confirmed. I3 is dropped and the secondary criterion of the hypothesis is reported as not measured (option c of decision T9); the manual comparison is listed among the [improvements after the defense](v2-after-defense.md) |
| Block G | 2026-11-29 | G1, G2 or G3 not merged | Triggered: G2 limited to parts and satisfy relationships |

Block H is checked on 2026-12-01, in sprint 3.

## Review

Done: the full-text assessment of the state of the art, with the selection of 9 works, the assessment of the candidates found by other methods, the sensitivity screening of the records dated 2027 and the reading notes of the three closest works. A snowballing of one level was started and is on hold.

Not done: the sprint goal is not met. No step of the case study data (D1 to D5), of the ontology and shapes (E1, E2), of the ingestion (G1 to G3), of the deterministic tools (H1) or of the reference questions (I1) was merged; C1 and the gate of F7 were not merged either. Block A is still open on A2 (written confirmation), A3, A6 and A7.

Decided at the review (2026-11-29): the steps C1, G1 to G4 and H1 to H9 start on the oral validation of 2026-11-19, while the written confirmation is still awaited; the case study keeps at least 12 requirements and 12 test cases; C3 is abandoned, the reference-tool requirement of the statement resting on the GitHub Copilot SDK inside the system.

Moves to sprint 3: A2, A3, A6, A7, B3, C1, D1 to D5, E1, E2, F7, G1 to G3, H1, I1 and K3 (issues #15, #16, #19, #20, #24, #29, #33 to #39, #46 to #49, #52, #61, #72). J2, L0 and B6 continue in every sprint. Sprint 3 is replanned before the check of block H on 2026-12-01.

Actions of the retrospective of sprint 1: the note in each approval is a rule of `CONTRIBUTING.md` since #88, with dated comments added on the earlier pull requests; the committed issues carried over from block A were worked first, and the issues of blocks C to I were not merged.

## After the review (2026-11-29 evening)

Merged after the review, on the last day of the sprint (the review above is not rewritten):

| Pull request | Content | Issue closed |
| --- | --- | --- |
| #97 | Provenance and licence of the GPCA sources (D1) | #33 |
| #98 | Comparison table of the state of the art, objective OE1 (A3, A6) | #16, #19 |
| #99 | Block owners aligned with the code owners, list of improvements after the defense extended (B3) | #24 |
| #100 | Dependencies of the graph: rdflib, pySHACL, jsonschema, import-linter | none |
| #101 | SysML v2 parser for the case study model (dependencies of D3) | none |
| #102 | Digital thread ontology (E1) | #38 |
| #103 | SHACL shapes (E2) | #39 |
| #104 | Project requirements baseline (C1) | #29 |
| #105 | Graph repository, ingestion pipeline and import contracts (first part of G1) | none |
| #106 | Shapes: one description per test result (follow-up of E2) | none |
| #107 | Python 3.12 required, two fixes of the process pages | none |

Also closed: #15 (A2, on the two oral confirmations of the professor) and #20 (A7, tag `v0.1-planteamiento` on the merge of #98). With the 2 issues closed before the review, 11 of the 24 committed issues are closed at the end of the sprint. The hours of the evening are not in the table of hours above.

## Retrospective

The line is the same for the three members (2026-11-29).

| What went well | What to change | Action | Owner | Due |
| --- | --- | --- | --- | --- |
| The plan, the follow-up and the list of steps to do | The volume of work, and the intermediate steps added during the work without being known in advance | Each step gets a time box equal to its planned hours. When a step reaches it, its owner stops and decides with the leader: cut, or move the extra to the list of [improvements after the defense](v2-after-defense.md) | Ferdinand | 2026-12-06 |

Facts of the sprint that the team may want to discuss (not conclusions):

- About 28.75 hours were spent for 36 of capacity, almost all on block A, which was committed but carried over from sprint 1.
- The planned load per member was very unequal: 28 hours for Elio Bonnenfant, 14 for Ferdinand Lacroix, 3.5 for Séléné Colle Conte, plus 5.5 shared.
- The three pull requests of the sprint were merged on its last day.
- Several rules of the full-text assessment were fixed during the work: the ceiling of second readings, the arbitration of disagreements, and the scope of the rule on AI tools, specified after the use; each is declared on the state of the art and AI usage pages.
- The commit of #93 was amended and force-pushed on its branch after a failure of commitlint in continuous integration; the exception is noted on the pull request.
- Pull request #94 was merged with the approval of one member; the attestation of the third author is to follow.
