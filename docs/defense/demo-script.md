# Demonstration script

Script of the demonstration of the defense, taken from the end-to-end scenario of plan step J4 (`tests/functional/test_copilot_scenario.py`, #155). In the PechaKucha it is shown by four recorded clips of 20 seconds (slides 9 to 12 of the [defense plan](slide-plan.md)); the same clips, put together, are the backup video of at most 3 minutes.

## Before recording

- Start the web chat on the GPCA case study: `docker compose up` (or `dtc serve` where it runs natively), replay mode, no credential. The answers are the recorded ones, so every take gives the same answer.
- To show that the whole scenario passes, for the three sets of recordings (qwen3:8b, qwen2.5:7b, Copilot `auto`): `python -m pytest -m functional tests/functional/test_copilot_scenario.py -v`.

## Steps of the scenario

| Step | Expected result of topic 10 | What is typed or run | What the panel sees |
| --- | --- | --- | --- |
| 1 | Connected to the repository | `dtc serve` (web chat) starts on the GPCA case study | The chat opens; the graph holds the 12 requirements, 14 part definitions, 12 test cases and 12 recorded results of the files |
| 2 | Queries on requirements, model and tests | "Component GPCA-ME09: which requirements is it responsible for?" then "If component GPCA-ME04 changes, which test cases are affected?" | GPCA-R03, GPCA-R06, GPCA-R07; then GPCA-T05, GPCA-T06, GPCA-T07, each a link, with the subgraph of the answer |
| 3 | Artifact generation | "Is requirement GPCA-R12 verified by any test case?", then the draft of a test case for GPCA-R10 | No test case for GPCA-R12; a draft test case GPCA-T13 (given, when, then) that passes the schema, shown before any write |
| 4 | Action through a tool | The engineer confirms the draft (command line or test, not the web chat: decision H8-W), then a new ingestion | GPCA-T13 written to the test case file and logged as "confirmed"; GPCA-R10 no longer uncovered |
| 5 | Grounded answer | Any of the questions above | Every identifier cited exists in the graph and comes from a tool result; a question without supporting artifact gets "No supporting artifact found." |
| 6 | Traceability chain | "Which test case verifies GPCA-R05, and what is its last recorded result?" | GPCA-R05, satisfied by GPCA-ME04, verified by GPCA-T06, result GPCA-T06-RES (not run: no executable model, decision T1-FD) |

## Clips of the slides

| Slide | Clip (at most 20 s) | Steps | What the speaker says, in short |
| --- | --- | --- | --- |
| 9 | The question of step 6 typed in the chat, the chain R05, ME04, T06, T06-RES appears with its links | 1, 6 | One question gives the whole chain from a requirement to its last result; every identifier is a link to its artifact |
| 10 | The two questions of step 2: requirements of GPCA-ME09, then the test cases affected by a change of GPCA-ME04, with the subgraph | 2 | Before a change, the engineer sees which requirements and tests it touches |
| 11 | The coverage question of step 3 (GPCA-R12 has no test case), the draft GPCA-T13, then the line of the test that confirms it and ingests it again | 3, 4 | The copilot finds the gap, drafts the test case; nothing is written until the engineer confirms |
| 12 | A question with no supporting artifact, answered "No supporting artifact found." | 5 | When the graph does not support an answer, the copilot says so instead of inventing one |

## Still to decide

- Where the clips and the backup video are stored (the repository, or a release asset if they are large): to decide with Ferdinand Lacroix.
- Live demonstration after the 6 minutes 40 seconds: only if the professor allows extra time; the clips stay the backup.
