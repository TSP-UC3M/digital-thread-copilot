# Operations guide

How to build, test, document, deploy and start the system on a clean machine with one command (plan step F4, [ADR-0011](adr/0011-packaging-docker-compose.md), requirement NFR-OPS-01), and how a version is released (plan step F5).

!!! note "Model of the copilot"
    The service answers in replay mode by default: the recorded answers of the repository, no credential and no network. A live model is chosen with the `DTC_*` environment settings (table in `src/digital_thread_copilot/llm/__init__.py`).

## Prerequisites

- Docker with Compose v2 (Docker Desktop on Windows and macOS, Docker Engine on Linux). Nothing else: Python, the tools and the dependencies are installed inside the image.
- Port 8000 free on the machine.
- No credential is needed.

## The single command

From the root of the repository (a clone, or the source archive of a release):

```bash
docker compose up --build --wait
```

This command, with no other step:

| Action | Where |
| --- | --- |
| Build: installs the pinned tools and the package | `Dockerfile`, `python scripts/dev.py install` |
| Test: lint, import contracts, unit and functional tests | `Dockerfile`, `python scripts/dev.py check` |
| Document: builds the documentation site, warnings as errors | `Dockerfile`, `python -m mkdocs build --strict` |
| Deploy and start: runs the web chat of the copilot (`dtc serve`) on port 8000 | `compose.yaml`, `Dockerfile` |
| Check: returns once the health check of the service passes | `compose.yaml`, `healthcheck` |

A failing test or a documentation warning stops the build: the command then fails and nothing is started. The first build downloads the base image and the dependencies (a few minutes); the next ones reuse the cache.

Open <http://localhost:8000/> in a browser: the web chat of the copilot (see the [user guide](user-guide.md)). Stop the service with:

```bash
docker compose down
```

### A live model with Docker { .v3 }

`compose.yaml` passes the `DTC_*` settings of the shell, or of a file `.env` beside it, to the container. For a model served by Ollama on the same computer, write this `.env` (it is ignored by Git), then run the single command again:
{ .v3 }

```bash
DTC_LLM_MODE=live
DTC_MODEL=qwen3:8b
DTC_BASE_URL=http://host.docker.internal:11434/v1
```

Inside the container, `localhost` is the container itself: `host.docker.internal` is the name of your computer. On Linux, Ollama must also listen on the address of the Docker network (`OLLAMA_HOST`). The GitHub Copilot login of the computer is not available in the container: with Docker, a live model needs `DTC_BASE_URL`.
{ .v3 }

## Continuous integration: the clean-room job

The workflow `.github/workflows/clean-room.yml` rehearses the evaluator's path on every pull request, on every change of `main` and on every version tag: it makes an archive of the repository with `git archive` (committed files only), extracts it outside the checkout, runs the single command, then calls the health check from outside the container. The job is not a required check of the branch rules (decision of 2026-12-02, to revisit at step K1).

## Release

A version tag `v*` pushed to GitHub runs the same job; when it passes, the job `release` publishes a GitHub Release with:

- the source archive of the tag (added by GitHub);
- `digital-thread-copilot-image-<tag>.tar.gz`: the image built and tested by the job;
- `digital-thread-copilot-docs-<tag>.zip`: the documentation site, <span class="v3">built with the test results of the tagged commit</span>.

A tag with a hyphen, for example `v0.2.0-rc.1`, gives a pre-release.

To start a release: extract its source archive and run the single command above from the extracted folder. To start the published image without building it again, from the same folder:

```bash
docker load -i digital-thread-copilot-image-<tag>.tar.gz
docker compose up --wait
```

## Troubleshooting

- `port is already allocated`: another program uses port 8000; stop it, or stop a previous run with `docker compose down`.
- The build stops at a test: the output of Docker shows the failing check, as `python scripts/dev.py check` would locally.
- On Windows, the import contracts may fail locally outside Docker (an application control policy can block the compiled module of import-linter); inside the image they run on Linux.
- On Windows, `dtc serve` and the functional tests of the web chat may stop outside Docker with `DLL load failed while importing cygrpc` (an application control policy blocks grpc, pulled by Chainlit); run the chat with the single command above, which runs them on Linux (decision WIN-AC).
