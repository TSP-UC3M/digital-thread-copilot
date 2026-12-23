# digital-thread-copilot

Generative AI engineering copilot that queries and acts on a system's digital thread (requirements, SysML v2 model and tests) represented as a knowledge graph.

**Documentation:** https://tsp-uc3m.github.io/digital-thread-copilot/ (English, French and Spanish)

![The web chat answers a question on the flow sensor of an infusion pump: trace, cited artifacts and picture of the links](docs/images/web-chat-subgraph-trace.png)

The language model never reads the project files. It calls fixed tools on a knowledge graph of the artifacts, and an identifier that no tool returned is rejected.

## Try it

With Docker, from the root of the repository:

```bash
docker compose up --build --wait
```

Then open <http://localhost:8000/>. By default the chat replays recorded answers: it needs no account, no key and no language model. See the [user guide](docs/user-guide.md) and, for a live model or an installation without Docker, the [operations guide](docs/operations.md).

## Results

Version 2, with the model qwen3:8b on a local computer:

| Questions | Recall | Precision | Hypothesis |
| --- | --- | --- | --- |
| 20 frozen questions, infusion pump with 12 requirements | 1.000 | 0.976 | Accepted |
| 20 questions, the same pump grown to 60 requirements | 0.907 | 0.927 | Accepted |
| 10 held-out questions, never used to tune the agent | 0.833 | 0.906 | **Not accepted** |

The 20 frozen questions also served to correct the agent, so their figures may be optimistic. The held-out questions are few, and every question is about one infusion pump. The method and the full figures are in the [results of version 2](docs/evaluation/v2-results.md).

## Versions

| Version | State |
| --- | --- |
| [`v1.0.0`](https://github.com/TSP-UC3M/digital-thread-copilot/releases/tag/v1.0.0) | Delivered and defended on 2026-12-10; hypothesis rejected |
| [`v2.0.0`](https://github.com/TSP-UC3M/digital-thread-copilot/releases/tag/v2.0.0) | Released on 2026-12-20 |
| Version 3 | Runs in progress, no result yet ([protocol](docs/evaluation/v3-protocol.md)) |

## Hypothesis

If traceability, impact and coverage questions on a digital thread are answered by an LLM copilot restricted to deterministic tools over a knowledge graph of the artifacts, then its answers cite the correct artifacts with a recall and a precision of at least 0.90 and a hallucination rate of at most 5 %, and with a significantly higher recall than the same LLM given all the artifacts as text in its context, without graph or tools (paired test on the same questions, p < 0.05).

## General objective

Develop a generative AI engineering copilot that queries and acts on a digital thread represented as a knowledge graph, so that traceability and impact questions are answered quickly, exhaustively and grounded in the project's artifacts.

## Specific objectives

| ID | Objective |
| --- | --- |
| OE1 | Analyze the state of the art on digital threads, knowledge graphs and LLMs applied to MBSE |
| OE2 | Design the system architecture and the digital thread ontology |
| OE3 | Implement the ingestion of artifacts into the knowledge graph |
| OE4 | Implement the copilot with deterministic tools and guardrails |
| OE5 | Evaluate the hypothesis with a set of reference questions |

Full problem statement: [docs/00-planteamiento.md](docs/00-planteamiento.md)

## Team

- Ferdinand Lacroix
- Elio Bonnenfant
- Séléné Colle Conte

Course: Digitalización de Ingeniería de Sistemas Complejos, UC3M (2026-2027)

## Workflow

- `main` is protected: every change goes through a pull request with passing checks.
- One branch per task, named `<type>/<short-description>` (for example `feat/graph-ingestion`).
- Commit messages and pull request titles follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/); pull requests are squash-merged.
- Issues are linked to a milestone (OE1 to OE5).

See [CONTRIBUTING.md](CONTRIBUTING.md) for the development setup and the full workflow, and [STANDARDS.md](STANDARDS.md) for the quality, security and performance limits.
