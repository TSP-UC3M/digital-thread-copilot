# Sprint 3: 2026-11-30 to 2026-12-06

## Goal

Copilot, guardrails, web chat, packaging and evaluation runs, before the feature freeze of 2026-12-06.

Capacity: the replanning of 2026-11-29 (decision RP3-A, scenario A) assumed 54 hours for the team up to 2026-12-10, about 18 hours per member in sprint 3, for more than 75 hours of must work left; the reductions of the fallback rules C, D, E, G and I, then H, J and K, were applied to fit it (see below).

This record is written on 2026-12-05 in the evening, the day before the review of 2026-12-06.

## Issues committed

The issues committed are those with the label `sprint:3`. Owner is the assignee on GitHub. Planned hours are those of the plan of the group (scenario S2, 2026-11-15), the same hours as in the earlier records for an issue carried over. "State" is read on 2026-12-05, 23:45.

| Issue | Step | Owner | Planned (h) | State |
| --- | --- | --- | --- | --- |
| #15 | A2 Objectives validated by the professor | Ferdinand | 1.5 | Closed on 2026-11-29 (A2-O), before the sprint |
| #16 | A3 References verified | Ferdinand | 3 | Closed by #98 on 2026-11-29, before the sprint |
| #19 | A6 Problem statement finalised | Ferdinand | 2 | Closed by #98 on 2026-11-29, before the sprint |
| #20 | A7 Tag `v0.1-planteamiento` | Ferdinand | 0.5 | Closed on 2026-11-29, before the sprint |
| #24 | B3 Team leader and roles | Séléné | 1 | Closed by #99 on 2026-11-29, before the sprint |
| #27 | B6 Scrum evidence for each sprint | Séléné | 2 | Open: continues in sprint 4 (this record) |
| #29 | C1 Project requirements in the repository | Elio | 2 | Closed by #104 on 2026-11-29, before the sprint |
| #34 | D2 Requirements of the case study | Elio | 1.5 | Done (#109) |
| #35 | D3 SysML v2 model | Elio | 3.5 | Done (#111) |
| #36 | D4 Test cases | Elio | 2.5 | Done (#113) |
| #37 | D5 Reference trace set | Elio | 1 | Done (#114) |
| #38 | E1 Ontology | Elio | 3.5 | Closed by #102 on 2026-11-29, before the sprint |
| #39 | E2 Shapes | Elio | 2 | Closed by #103 on 2026-11-29, before the sprint |
| #42 | F3 Code quality metrics | Séléné | 1.5 | Done in sprint 1 |
| #43 | F4 Build and run on a clean machine | Séléné | 3.5 | Done (#127) |
| #44 | F5 Package and distribute on release | Séléné | 2 | Done (#127, merged into F4 by RP3-A) |
| #45 | F6 Scan for secrets and vulnerable dependencies (should) | Séléné | should | Done in sprint 1 |
| #46 | F7 Traceability matrix | Séléné | 2.5 | Done (#121) |
| #47 | G1 Ingestion of the requirements | Séléné | 2 | Done (#105, #116) |
| #48 | G2 Ingestion of the SysML v2 model | Elio | 4 | Done (#120), limited to parts and satisfy relationships (T1-FG) |
| #49 | G3 Ingestion of the test cases and results | Séléné | 2 | Done (#125) |
| #50 | G4 Re-ingestion when an artifact changes (should) | Elio | should | Closed, not done: on the page of improvements after the defense |
| #52 | H1 Deterministic tools | Ferdinand | 5 | Done (#128) |
| #53 | H2 Agent that selects tools and cites artifacts | Ferdinand | 5.5 | Done (#129, #130) |
| #54 | H3 Guardrails | Séléné | 3.5 | Done (#136), 3 of 5 tests (H3-T) |
| #55 | H4 Draft test case for an uncovered requirement | Elio | 3 | Done (#132, #148) |
| #56 | H5 SysML v2 snippets and traceability reports (should) | Elio | should | Closed, not done: on the page of improvements after the defense |
| #57 | H6 Baseline configuration, same LLM without the graph | Ferdinand | 1 | Done (#131) |
| #58 | H7 Runnable without credentials, second model | Séléné | 3 | Done (#137, #142; #144) |
| #59 | H8 Web chat | Ferdinand | 3 | Done (#138, #140; finishings #147) |
| #60 | H9 Queried subgraph and end-to-end trace (should) | Elio | should | Done (#150) |
| #61 | I1 Reference questions | Elio | 3 | Done (#126, tag `eval-questions-v1`) |
| #62 | I2 Metrics for the copilot and the LLM without the graph | Séléné | 4.5 | Done (#139; runs #141, replication #145, #146) |
| #63 | I3 Manual baseline with participants outside the group | Elio | 4 | Closed, not done: trigger of block I (T1-FI); on the page of improvements after the defense |
| #66 | J2 AI usage log | Séléné | 1 | Open: continues in sprint 4 |
| #72 | K3 Defense and panel vote | all | 5 | Open: sprint 4 |
| #73 | K4 Final competition | Elio | 1.5 | Done (#155, decision K4-SCOPE) |
| #76 | L0 Coordination | Ferdinand | 3.5 | Open: continues in sprint 4 |

Result: of the 38 issues labelled `sprint:3`, 8 had already been closed on 2026-11-29 (after the review of sprint 2) and 2 in sprint 1; 21 are done during the sprint; 3 should or must steps are closed without being done and listed on the [improvements after the defense](v2-after-defense.md) (G4, H5, I3); 4 continue in sprint 4 (B6, J2, K3, L0). Planned must hours of the committed issues: 90.

## Done after the sprint goal

Steps of sprint 4 done early, on 2026-12-05: I4 (#134, #149, #152, issue #64 closed by hand), J1 (#91, #154, issue #65 closed by hand), J3 (#156, closes #67) and J4 (#155, closes #68). The page of improvements after the defense was updated in #153.

## Hours planned and spent

| Member | Spent (h) |
| --- | --- |
| Ferdinand Lacroix | 32 |
| Séléné Colle Conte | 28.5 |
| Elio Bonnenfant | 17 |
| Team | 77.5 |

Hours spent are declared: counted by Ferdinand Lacroix for himself and asked by him to Séléné Colle Conte and Elio Bonnenfant (2026-12-05). They include the steps of sprint 4 done early. The time of the AI assistant is not counted as member time; its use is listed in [AI usage](../ai-usage.md).

## Check of the dated fallback rules

| Rule | Check date | Condition | Result |
| --- | --- | --- | --- |
| Block H | 2026-12-01 | H1 not merged | Triggered (T1-FH): H2 without refinements, H3 with 3 of its 5 tests, H7 replay limited to the demonstration scenario, H8 as a minimal chat (its finishings were added later by #147); each reduction is on the page of improvements after the defense |
| Block J | 2026-12-06 | J4 scenario not passing in CI | Applied in advance by RP3-A: J1 without generated API reference, J3 and J5 in one report. J4 passes in CI since #155 |
| Block K | 2026-12-06 | Feature freeze not reached | Applied in advance by RP3-A: K3 with one timed rehearsal and a shorter question sheet |

## Review

Done: the whole chain of the project, from the data of the case study to the graph, the deterministic tools, the copilot with its guardrails, the configuration without the graph, the web chat with the view of the subgraph, the build on a clean machine, the evaluation of 180 measured runs and its replication, the interpretation of the results, the verification report and the end-to-end scenario. Verdict of the evaluation: the hypothesis is rejected on threshold 2 (precision), see [Results](../05-evaluation.md).

Not done: G4, H5 and I3 (page of improvements after the defense); the confirmed write of a drafted test case is tested (FR-GRD-02, #148) but not offered in the web chat (decision H8-W); FR-GRD-04 and NFR-SEC-02 keep their placeholder tests (T1-FH); three must requirements wait for an analysis or an inspection by a member ([Verification report](../verification-report.md)).

Sprint goal: met, in the view of the team (2026-12-05).

Moves to sprint 4: B6, J2, K3 and L0, with the steps of sprint 4: J5, K1, K2, K5 and K6.

Action of the retrospective of sprint 2 (a time box per step, then cut or move to the page of improvements after the defense): applied through decision V2-RULE (2026-12-01); every reduction of the sprint is listed on that page.

## Retrospective

The line is the same for Ferdinand Lacroix and Séléné Colle Conte (2026-12-05); the line of Elio Bonnenfant is to follow.

| What went well | What to change | Action | Owner | Due |
| --- | --- | --- | --- | --- |
| Better than sprints 1 and 2, more concrete | The results are not very conclusive; little to see on screen; the most interesting parts were left to the page of improvements after the defense | No action proposed: more time would have been needed | none | none |

Facts of the sprint that the team may want to discuss (not conclusions):

- 45 pull requests were merged from 2026-11-30 to 2026-12-05, all prepared with parallel sessions of the AI assistant, one per group of steps.
- Pull request #151 was opened from the wrong account and with a commit that broke the rules on AI attribution; it was closed, replaced by #152, and every pull request now goes through a checking script (decision PR-SCRIPT).
- All the features kept for the delivery were merged by 2026-12-05, the day before the feature freeze.
