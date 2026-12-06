# Demonstration script

Script of the demonstration of the defense, taken from the end-to-end scenario of plan step J4 (`tests/functional/test_copilot_scenario.py`), which runs its 7 steps in continuous integration. In the PechaKucha it is shown by four recorded clips of 20 seconds at most (slides 9 to 12 of the [defense plan](slide-plan.md)); the backup video of at most 3 minutes shows every question suggested by the chat.

The clips cover the three examples of the statement of topic 10: the requirements of a component, the tests affected by a change, and a proposal of architecture from requirements.

## Before recording

- Start the web chat on the GPCA case study from `main`, in replay mode, with no credential: `docker compose up --build --wait`, then open <http://localhost:8000/>. Only the questions suggested by the chat are used: their answers are recorded, so every take gives the same answer.
- The chat works on a copy of the case study: a confirmed write never changes `data/gpca`. Restart the service before each take of a write (`docker compose down`, then the command above) so that the first draft is again `GPCA-T13`.
- To show that the whole scenario passes, for both sets of recordings (qwen3:8b and GitHub Copilot `auto`): `python -m pytest -m functional tests/functional/test_copilot_scenario.py -v`.

## Steps of the scenario

| Step | Expected result of topic 10 | What is typed or run | What the panel sees |
| --- | --- | --- | --- |
| 1 | Connected to the repository | `docker compose up --build --wait`; the chat opens on the GPCA case study | The graph holds the 12 requirements, 14 part definitions and 12 test cases of the files; the 12 test cases are run on the executable reference model and all pass (decision T7-A) |
| 2 | Queries on requirements, model and tests | Suggested questions "Component GPCA-ME09: which requirements is it responsible for?" then "If component GPCA-ME04 changes, which test cases are affected?" | GPCA-R03, GPCA-R06, GPCA-R07; then GPCA-T05, GPCA-T06, GPCA-T07; each identifier a link, with the subgraph of the answer |
| 3 | Artifact generation | Suggested command `/draft GPCA-R12` | A draft test case GPCA-T13 (given, when, then) that passes the schema of the test case file, shown with **Confirm** and **Cancel** before any write |
| 4 | Action through a tool | **Confirm**, then the suggested question "Is requirement GPCA-R12 verified by any test case?" | GPCA-T13 written to the working copy and logged; the copy is ingested again; the unfolded step `test_results GPCA-R12` lists GPCA-T13 (decision H8-W2) |
| 5 | Architecture proposal from requirements | Suggested command `/architecture Propose an architecture for GPCA-R01, GPCA-R02 and GPCA-R03.` | Three parts GPCA-ME19 to GPCA-ME21 that satisfy the three requirements, as a SysML v2 snippet that parses with 0 error, shown with **Confirm** and **Cancel** (plan step H5; answer recorded with GitHub Copilot `auto`, decision H5-REC) |
| 6 | Grounded answer | Any of the questions above | Every identifier cited exists in the graph and comes from a tool result of the same answer; a question that no artifact supports gets "No supporting artifact found." |
| 7 | Traceability chain | Suggested question "Which test case verifies GPCA-R05, and what is its last recorded result?" | GPCA-R05, satisfied by GPCA-ME04, verified by GPCA-T06, last result GPCA-T06-RES passed (run on the reference model) |

## Clips of the slides

| Slide | Clip (at most 20 s) | Steps | What the speaker says, in short |
| --- | --- | --- | --- |
| 9 | The question on GPCA-ME09: three requirements, each a link | 1, 2 | One question gives the requirements of a component, from the graph |
| 10 | The question on a change of GPCA-ME04: three test cases and the subgraph | 2, 6 | Before a change, the engineer sees which tests it touches |
| 11 | `/draft GPCA-R12`, the draft GPCA-T13, **Confirm**, then the subgraph of the suggested question on GPCA-R12: GPCA-T13 verifies it | 3, 4 | The copilot drafts the missing test; nothing is written until the engineer confirms; the graph then knows it |
| 12 | `/architecture` with the suggested request: the three parts and the SysML v2 snippet, with **Confirm** | 5 | From requirements, a proposal of architecture checked by the SysML v2 parser before it is shown |

The clips are in the slides, [defense.pptx](defense.pptx). They were recorded in replay mode on `main` on 2026-12-06, cropped to the chat, without sound. In replay mode the text of a recorded answer does not change after a confirmed write: the tool steps and the subgraph are computed on the new graph, so clip 11 ends on the subgraph, not on the recorded text.

The backup video, [backup-video.mp4](backup-video.mp4) (104 s), shows the seven suggested questions in the order of the chat, in one take, with the two confirmations; one cut removes 24 s of unfolded tool results of the architecture proposal.

## Still to decide

- Live demonstration after the 6 minutes 40 seconds: only if the professor allows extra time; the clips stay the backup.
