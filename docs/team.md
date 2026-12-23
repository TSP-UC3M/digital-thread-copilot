# Team

Project 10 of the course Digitization of Complex Systems Engineering (UC3M, 2026-2027): engineering copilot based on the digital thread.

## Members and roles

| Member | GitHub | Role |
| --- | --- | --- |
| Ferdinand Lacroix | `Froostiez` | Team leader; copilot (agent, tools, interface); state of the art |
| Séléné Colle Conte | `Selen-e` | Process and CI/CD; guardrails of the copilot |
| Elio Bonnenfant | `ebonnenfant` | Data, ontology and ingestion; evaluation and statistical analysis |

The leader was named on 2026-11-15. The copilot and the evaluation are shared between the three members at the level of the steps; the assignee of each issue is its owner.

## Responsibility per block of the plan

Each block has one owner, who answers for its deliverables, and one reviewer, who approves its pull requests with a note (see [CONTRIBUTING](https://github.com/TSP-UC3M/digital-thread-copilot/blob/main/CONTRIBUTING.md), rule 10). A pull request is never merged without the approval of a teammate who is not its author. The folders are those of `.github/CODEOWNERS`, which follows this table: GitHub asks their owners for a review. <span class="v3">Since 2026-12-16 the project has a single maintainer: a review is welcome but no longer required, and the checks must pass.</span>

| Block | Content | Owner | Reviewer | Folders (code owners) |
| --- | --- | --- | --- | --- |
| A | Problem statement and state of the art | Ferdinand Lacroix | Elio Bonnenfant | `docs/00-planteamiento*`, `docs/01-state-of-the-art/`, `docs/reading-notes/`, `references/` |
| B | Scrum process on GitHub | Séléné Colle Conte | Ferdinand Lacroix | `docs/process/`, `.github/` |
| C | Requirements, decisions, architecture | Ferdinand Lacroix | Elio Bonnenfant | `docs/adr/`, `docs/02-architecture.md`; `requirements/` (C1) |
| D | Case study data | Elio Bonnenfant | Ferdinand Lacroix | `data/`, `src/digital_thread_copilot/export/` |
| E | Ontology and shapes | Elio Bonnenfant | Ferdinand Lacroix | `ontology/`, `shapes/` |
| F | Skeleton, CI/CD, quality | Séléné Colle Conte | Ferdinand Lacroix | `scripts/`, `tests/`, `.github/workflows/`, `Dockerfile`, `compose.yaml` |
| G | Ingestion | Elio Bonnenfant | Ferdinand Lacroix | `src/digital_thread_copilot/ingest/` |
| H | Tools and copilot | Ferdinand Lacroix | Elio Bonnenfant | `src/` |
| I | Evaluation of the hypothesis | Elio Bonnenfant | Ferdinand Lacroix | `eval/`, `docs/05-evaluation.md`, `docs/evaluation-protocol.md` |
| J | Documentation and final verification and validation | Séléné Colle Conte | Ferdinand Lacroix | `docs/` (shared by the three members) |
| K | Delivery and defense | Séléné Colle Conte | Ferdinand Lacroix | `docs/defense/` |

Exceptions inside a block, by step: the project requirements (C1) are owned by Elio Bonnenfant; the ingestion of the requirements (G1) and of the test cases and results (G3) by Séléné Colle Conte since the replanning of sprint 3 (2026-11-29); the guardrails (H3) by Séléné Colle Conte; the generation of draft test cases (H4) by Elio Bonnenfant; the metrics harness (I2) by Séléné Colle Conte; the final competition (K4) by Elio Bonnenfant; the defense (K3) by the three members. The assignee of each issue is the owner of its step.

### How the work is prepared

From 2026-11-29, the steps of the plan are prepared in parallel, each by a working session of a generative AI assistant (Claude, Anthropic) dedicated to one group of steps: case study data, ontology and shapes, requirements and traceability, ingestion and tools, reference questions, copilot, delivery, evaluation, documentation and defense. Each session works in its own copy of the repository (a git worktree) and writes only the files of its steps, so that two sessions never change the same file. All sessions follow one written rule set: the order between steps, the checks to run before a push, the format of commits and pull requests, and the rule that every use of AI is declared on the [AI usage](ai-usage.md) page. A coordination session keeps the decisions, the plan and the status, and answers the questions that concern more than one group. From 2026-12-03, Elio Bonnenfant also prepares his steps in his own assistant session on his computer, under the same rule set.

The members keep every decision and every check: they choose between the options a session proposes, read what it prepared, run the local checks, commit and push each pull request from their own account, and approve the pull requests of the others with a note that states what they checked, as for any other pull request. A session never approves anything. The decisions taken this way are recorded with the name of the member who took them.

## Planning objects

Labels, milestones and the backlog are defined as files (`.github/labels.json`, `.github/backlog.json`) and applied by `scripts/github_setup.py` and by the `labels` workflow. One issue exists per step of the plan, with its sprint, its priority, its milestone and its owner.

| Sprint | Dates | Goal |
| --- | --- | --- |
| 1 | 2026-11-16 to 2026-11-22 | Problem statement closed, process in place, decisions taken, skeleton with CI |
| 2 | 2026-11-23 to 2026-11-29 | Digital thread of the case study in the graph, deterministic tools |
| 3 | 2026-11-30 to 2026-12-06 | Copilot, evaluation runs, packaging; feature freeze on 2026-12-06 |
| 4 | 2026-12-07 to 2026-12-10 | Final verification and validation, documentation, delivery, defense |
