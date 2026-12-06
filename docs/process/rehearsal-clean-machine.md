# Rehearsal on a clean machine (plan step J5)

Log of the rehearsals of the evaluator's path described in the [operations guide](../operations.md): extract the source archive of a release on a machine where the project is not installed, run the single command, and check that every action succeeds with no manual step. A failure gets one issue, closed before step K2.

## Pass 1: 2026-12-03, release v0.2.0-rc.1

| Item | Value |
| --- | --- |
| Member | Elio Bonnenfant (did not write F4) |
| Machine | Computer of Elio Bonnenfant, Ubuntu 24.04.3 LTS, x86_64, 16 logical CPUs, 14 GB of memory |
| Docker | Docker Engine 29.1.3 and Docker Compose 2.40.3 (Ubuntu packages `docker.io` and `docker-compose-v2`), installed for this pass; no image and no build cache before the pass |
| Project on the machine | A clone exists in another folder, with its own Python environment; it is not used: the archive is extracted in a new folder outside the clone, and the build runs inside the container only |
| Input | Source archive of the pre-release `v0.2.0-rc.1` (`digital-thread-copilot-0.2.0-rc.1.tar.gz`, downloaded from the GitHub Release) |
| Command | `docker compose up --build --wait`, from the extracted folder |
| Start and end | 17:10:20 to 17:12:30 (CET, UTC+1), command exit code 0 |
| Total time | 2 min 10 s, from the start of the command to the healthy service, including the download of the base image `python:3.12-slim` |
| Manual steps | 0 after the command |

### Actions

| Action | Result | Evidence in the output |
| --- | --- | --- |
| Build | Passed | Dependencies installed in the image, `OK: install` |
| Test | Passed | Lint and import contracts passed; 143 unit tests passed and 16 skipped (the placeholders of decision PAR-2); 4 functional tests passed; `OK: check` |
| Document | Passed | `mkdocs build --strict` built the site with no warning |
| Deploy | Passed | Image `digital-thread-copilot:local` built; container `copilot` created |
| Run | Passed | Service started on port 8000; `http://localhost:8000/` answered HTTP 200 with the documentation site |
| Check | Passed | The health check of `compose.yaml` passed (`Healthy`) before the command returned; `docker compose down` stopped and removed the service |

### Remarks

- Prerequisite, not a step of the project: Docker was not installed on the machine. Elio Bonnenfant installed it with `sudo apt install docker.io docker-compose-v2` and added his account to the group `docker`; the command was run in a shell that had this group (`sg docker`) instead of opening a new session.
- The commands of the pass were launched by Claude Code in the session of Elio Bonnenfant, at his request (see [AI usage](../ai-usage.md)).
- No failure: no issue opened.
- `v0.2.0-rc.1` does not contain the copilot (steps H1 and later). The service still serves the documentation only, as stated in the operations guide. The pass that closes J5 must use the release candidate of step K1, with the web chat of H8 and the replay mode of H7.

## Pass 2: 2026-12-06, release v0.9.0-rc.1

| Item | Value |
| --- | --- |
| Member | Ferdinand Lacroix (did not write F4) |
| Machine | Computer of Séléné (host `meraxes-IdeaPad-3-15ALC6`), Linux kernel `7.0.0-43-generic` (Ubuntu 24.04 build), x86_64, 16 logical CPUs, 13 GiB of memory (4.2 GiB available before the pass), 4 GiB of swap |
| Docker | Docker Desktop: Docker 29.10.0 and Docker Compose v5.7.0. Before the pass: images `hello-world:latest` and `neshkeev/hadoop:latest`, containers `hadoop` and `epic_newton` (both exited); no image and no container `digital-thread-copilot`. Build cache: not observed |
| Project on the machine | No container and no image of the project before the pass; other copies of the project on the machine: not observed. The archive is extracted in a new folder (`~/j5-pass-2/src/`) and the build runs inside the container only |
| Input | Source archive of the pre-release `v0.9.0-rc.1`, downloaded with `gh release download v0.9.0-rc.1 --repo TSP-UC3M/digital-thread-copilot --archive tar.gz` (file name: not observed) |
| Command | `docker compose up --build --wait`, from the extracted folder |
| Start and end | 17:24:23 to 17:28:43 (CET, UTC+1), command exit code 0 |
| Total time | 4 min 20 s, from the start of the command to the healthy service |
| Manual steps | 0 after the command |

### Actions

| Action | Result | Evidence in the output (`j5-pass-2-output.txt`, line numbers) |
| --- | --- | --- |
| Build | Passed | Dependencies installed in the image (line 636, `Successfully installed`), `OK: install` (line 825) |
| Test | Passed | `All checks passed!` (line 827); 445 tests passed and 2 skipped (`tests/unit/planned/test_planned_block_h.py`, reason `planned: step H3`) (lines 954 to 956); a second suite: 25 passed (line 972); `OK: check` (line 973) |
| Document | Passed | `python -m mkdocs build --strict` (line 643) built the site in `en`, `fr` and `es`; `Documentation built in 5.92 seconds` (line 999) |
| Deploy | Passed | Image `digital-thread-copilot:local` built; network `digital-thread-copilot_default` and container `digital-thread-copilot-copilot-1` created |
| Run | Passed | Container started; `http://localhost:8000/` answered HTTP 200 and served the page "Digital thread copilot" with the chat (screenshot of 17:38) |
| Check | Passed | `Container digital-thread-copilot-copilot-1 Healthy` (line 1030) before the command returned; `docker compose down` stopped and removed the container and the network (exit code 0); `docker ps -a --filter name=digital-thread-copilot` then listed no container |

### Chat check

| Question asked in the browser | Result | Answer and cited identifiers |
| --- | --- | --- |
| "Which test cases verify GPCA-R05?" (question of the procedure, typed by hand) | Failed: no answer | "There is no recorded answer for this question. In replay mode only the recorded questions have an answer: pick one of the suggested questions." No identifier cited |
| "Which test case verifies GPCA-R05, and what is its last recorded result?" (suggested question, clicked; extra observation, not a replacement of the question of the procedure) | Answered | Tool call shown: `Used test_results GPCA-R05: 1 test case (1 not-run)`. Answer: GPCA-R05 is verified by GPCA-T06; last recorded result GPCA-T06-RES, status "not-run", reason "Skipped in JUnit XML: not run: no executable model of the pump (fallback of trigger D, decision T1-FD)". Trace: GPCA-R05 -verified by-> GPCA-T06 -result-> GPCA-T06-RES (not-run), with a diagram. Cited artifacts: `GPCA-R05`, `GPCA-T06`, `GPCA-T06-RES` (screenshot of 17:39) |

Suggested questions shown under the chat bar (screenshot of 17:38):

- Component GPCA-ME09: which requirements is it responsible for?
- If component GPCA-ME04 changes, which test cases are affected?
- Which test case verifies GPCA-R05, and what is its last recorded result?
- What does a change of requirement GPCA-R03 affect? List the model... (end of the text: not observed)
- Is requirement GPCA-R12 verified by any test case?

### Remarks

- Prerequisite, not a step of the project: Docker Desktop was installed but not running. A first attempt stopped before any build with `Cannot connect to the Docker daemon at unix:///home/meraxes/.docker/desktop/docker.sock`. Docker Desktop was started, `docker info` succeeded, and the pass was run again from the start in a new folder.
- The commands of the pass were prepared by Claude (chat) and run by hand by Ferdinand Lacroix in a terminal of the machine; Claude had no access to the machine and wrote this report from a summary of the output (`summary.txt`).
- The output contains warnings that did not stop the pass: `Running pip as the 'root' user` (lines 637, 805, 824) and a notice from the Material for MkDocs team about MkDocs 2.0 (lines 975 to 988).
- The 6 actions passed. The chat check of the procedure gave no answer because the question of the procedure was wrong, not the system: in replay mode (no credential, as an evaluator runs it) only the recorded questions have an answer, and the question written by group 01 was not one of them; the chat said so and offered the recorded questions. The suggested question on GPCA-R05 was answered with its tool call, its cited artifacts and its trace. Decision of group 01 (2026-12-06): the chat check of the next passes uses a suggested question. No issue opened: no defect of the system.
- A read-only search of `GPCA-R05` in the extracted archive (`grep -rIn`, first 40 lines only) found it in `eval/questions.yaml` (lines 83 and 154) and `eval/runs/measurement.json`; the file that holds the recorded questions of the replay mode: not observed.

## Final pass: 2026-12-06, release v1.0.0-rc.1

| Item | Value |
| --- | --- |
| Member | Ferdinand Lacroix (did not write F4) |
| Machine | Computer of Séléné (host `meraxes-IdeaPad-3-15ALC6`), Linux kernel `7.0.0-43-generic` (Ubuntu 24.04 build), x86_64, 16 logical CPUs, 13 GiB of memory |
| Docker | Docker Desktop: Docker 29.10.0 and Docker Compose v5.7.0, started before the pass. Images and build cache before the pass: not observed |
| Project on the machine | The archive is extracted in a new folder (`~/j5-final/src`); the label `com.docker.compose.project.working_dir` of the container shows `/home/meraxes/j5-final/src`. The build runs inside the container only |
| Input | Source archive of the pre-release `v1.0.0-rc.1` (`digital-thread-copilot-1.0.0-rc.1.tar.gz`, 8,251,223 bytes), downloaded with `gh release download v1.0.0-rc.1 --repo TSP-UC3M/digital-thread-copilot --archive tar.gz` |
| Command | `docker compose up --build --wait`, from the extracted folder |
| Start and end | 22:38:49 to 22:43:40 (CET, UTC+1), command exit code 0 (exit code of `docker compose`, not of `tee`) |
| Total time | 4 min 51 s, from the start of the command to the healthy service |
| Manual steps | 0 after the command |

### Actions

| Action | Result | Evidence in the output (`output.txt`, line numbers) |
| --- | --- | --- |
| Build | Passed | `OK: install` (line 818) |
| Test | Passed | `All checks passed!` (line 820); 498 tests passed and 2 skipped (line 958); a second suite: 27 passed (line 975); `OK: check` (line 976) |
| Document | Passed | `Documentation built in 5.25 seconds` (line 1002) |
| Deploy | Passed | `Image digital-thread-copilot:local Built` (line 1022); container `digital-thread-copilot-copilot-1` created |
| Run | Passed | Container started; the chat served on `http://localhost:8000/` |
| Check | Passed | `Container digital-thread-copilot-copilot-1 Healthy` (line 1032) before the command returned; `docker compose down` removed the container and the network (exit code 0) |

### Chat check (replay mode)

| Step | What was sent | Result |
| --- | --- | --- |
| Suggested question | "If component GPCA-ME04 changes, which test cases are affected?" (clicked) | Tool step `impact GPCA-ME04: 0 model elements, 2 requirements, 3 test cases affected`; test cases GPCA-T05, GPCA-T06 and GPCA-T07, through GPCA-R04 and GPCA-R05; cited: GPCA-ME04, GPCA-T05, GPCA-T06, GPCA-T07, GPCA-R04, GPCA-R05 |
| `/draft GPCA-R12` | Typed | Proposal of test case GPCA-T13 "Emit an audible sound at the configured audio level", verifying GPCA-R12, with its steps; "Nothing is written until you confirm" |
| Confirm | Clicked | GPCA-T13 written to the working copy and the graph ingested again; the chat says that in replay mode the text of a recorded answer does not change and that the tool steps show the new graph |
| `/architecture` | Typed alone | No recorded answer; the chat says so and points to the suggested questions |
| `/architecture Propose an architecture for GPCA-R01, GPCA-R02 and...` | Suggested command, clicked (end of its text: not observed) | Tool steps `trace` on GPCA-R01, GPCA-R02 and GPCA-R03, then `propose_architecture` (twice); proposal of GPCA-ME19 PumpModeSelector (satisfies R01, R02, R03), GPCA-ME20 DrugFlowRegulator (R01, R02, R03) and GPCA-ME21 OutputFlowMonitor (R03) as SysML v2 for `gpca.sysml`; cited: GPCA-ME19, GPCA-ME20, GPCA-ME21, GPCA-R01, GPCA-R02, GPCA-R03 |
| Confirm | Clicked | GPCA-ME19, GPCA-ME20 and GPCA-ME21 written to the working copy and the graph ingested again |

### Remarks

- The 6 actions passed with 0 manual step, and the chat answered the suggested question, the draft and the architecture proposal, each confirmed and written to the working copy. This pass closes step J5.
- `/architecture` typed without a request has no recorded answer: in replay mode only the recorded questions answer, and the chat said so. The step of the procedure named the command without its request; the suggested command, which carries it, worked. No defect of the system: no issue opened.
- An earlier attempt the same evening is not counted: its container was started from the archive of `v0.9.0-rc.1` (label `working_dir` in another folder), because the download of `v1.0.0-rc.1` had not run. It was stopped, and the pass above was run again from a new folder.
- Two downloads failed with `HTTP 502: Server Error` from the GitHub API during the evening; the same command run again succeeded.
- The commands of the pass were prepared by Claude in the coordination session and run by hand by Ferdinand Lacroix in a terminal of the machine; Claude had no access to the machine and wrote this report from the notes of the pass (see [AI usage](../ai-usage.md)).
