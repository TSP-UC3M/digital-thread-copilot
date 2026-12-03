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
