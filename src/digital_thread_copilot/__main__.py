"""Command line entry point: `python -m digital_thread_copilot` or `dtc`.

`dtc demo` runs the demonstration scenario of the copilot on the case study (plan step H7, NFR-OPS-03); `dtc serve`
starts the web chat on the same copilot (plan step H8, FR-UI-01), with the questions of the scenario suggested. The
model comes from the environment settings only (`DTC_*`, table in `digital_thread_copilot.llm`); by default it
is the replay of the recorded answers, so the scenario runs without any credential. This module is the
composition root: it is the only one that wires ingestion, the model provider and the copilot together.
"""

import argparse
import asyncio
import os
import sys
import tempfile
from pathlib import Path

from digital_thread_copilot import __version__

ROOT = Path(__file__).resolve().parents[2]
"""Root of the repository (the package is installed from `src/`, editable, as `scripts/dev.py install` does)."""

SCENARIO = ROOT / "tests" / "fixtures" / "copilot" / "smoke-questions.yaml"
"""Demonstration scenario until step J4: the 5 smoke questions of step H2."""


def build_parser() -> argparse.ArgumentParser:
    """Return the parser of the command line."""
    parser = argparse.ArgumentParser(
        prog="dtc",
        description="Engineering copilot that queries and acts on a system's digital thread.",
    )
    parser.add_argument("--version", action="version", version=f"digital-thread-copilot {__version__}")
    commands = parser.add_subparsers(dest="command", metavar="COMMAND")
    demo = commands.add_parser(
        "demo",
        help="run the demonstration scenario on the case study (replay of recorded answers by default)",
        description="Run the demonstration scenario on the case study. The model is chosen by the DTC_* "
        "environment settings only; without them, the recorded answers are replayed (no credential needed).",
    )
    demo.add_argument("--scenario", type=Path, default=SCENARIO, help="scenario file (default: %(default)s)")
    serve = commands.add_parser(
        "serve",
        help="start the web chat on the case study (replay of recorded answers by default)",
        description="Start the web chat of the copilot. The model is chosen by the DTC_* environment settings "
        "only; without them, the recorded answers are replayed and the questions of the scenario are suggested.",
    )
    serve.add_argument("--host", default="127.0.0.1", help="address to listen on (default: %(default)s)")
    serve.add_argument("--port", type=int, default=8000, help="port to listen on (default: %(default)s)")
    serve.add_argument("--scenario", type=Path, default=SCENARIO, help="suggested questions (default: %(default)s)")
    return parser


def case_study_repository(root: Path = ROOT):
    """The graph of the GPCA case study: requirements, model, test cases and recorded results."""
    import rdflib

    from digital_thread_copilot.core.graph import GraphRepository
    from digital_thread_copilot.ingest.model import ModelAdapter
    from digital_thread_copilot.ingest.pipeline import Source, ingest
    from digital_thread_copilot.ingest.requirements import RequirementsAdapter
    from digital_thread_copilot.ingest.test_cases import JUnitResultsAdapter, TestCasesAdapter

    gpca = root / "data" / "gpca"
    sources = [
        Source(RequirementsAdapter(gpca / "requirements.schema.json"), gpca / "requirements.yaml"),
        Source(ModelAdapter(), gpca / "model" / "gpca.sysml"),
        Source(TestCasesAdapter(gpca / "tests" / "test-cases.schema.json"), gpca / "tests" / "test-cases.yaml"),
        Source(JUnitResultsAdapter(), gpca / "tests" / "results" / "results-2026-11-29.xml"),
    ]
    shapes = rdflib.Graph().parse(root / "shapes" / "digital-thread-shapes.ttl", format="turtle")
    ontology = rdflib.Graph().parse(root / "ontology" / "digital-thread.ttl", format="turtle")
    repository = GraphRepository()
    ingest(sources, repository, shapes, ontology)
    return repository


def model_label(model) -> str:
    """Name of the model for the report; for a replay, the models that recorded the answers."""
    recordings = getattr(model, "recordings", None)
    if recordings is None:
        return model.name
    recorded = sorted({recording.get("model", "unknown") for recording in recordings.values()})
    return f"replay of recorded answers ({', '.join(recorded) or 'none'})"


def demo(scenario: Path) -> int:
    """Run the scenario through the agent and the guardrail; return 0 when every step passes."""
    from digital_thread_copilot.copilot.demo import load_scenario, report, run_scenario

    guardrail, model = copilot()
    outcomes = asyncio.run(run_scenario(guardrail.answer, load_scenario(scenario)))
    print(report(outcomes, model_label(model)))
    return 0 if all(outcome.passed for outcome in outcomes) else 1


def copilot():
    """The agent on the case study behind the guardrail, and the model chosen by the environment."""
    from digital_thread_copilot.copilot.agent import Agent
    from digital_thread_copilot.copilot.guardrail import Guardrail
    from digital_thread_copilot.llm import model_from_environment

    model = model_from_environment()
    return Guardrail(Agent(case_study_repository(), model).answer), model


def serve(host: str, port: int, scenario: Path) -> int:
    """Start the web chat; it runs until the process is stopped. Chainlit keeps its files in `DTC_UI_ROOT`."""
    from digital_thread_copilot.copilot.demo import load_scenario
    from digital_thread_copilot.ui.server import serve as serve_chat

    guardrail, _ = copilot()
    app_root = Path(os.environ.get("DTC_UI_ROOT", Path(tempfile.gettempdir()) / "digital-thread-copilot-chat"))
    serve_chat(guardrail.answer, [step.question for step in load_scenario(scenario)], host, port, app_root)
    return 0


def main(argv: list[str] | None = None) -> int:
    """Run the command line and return the process exit code."""
    parser = build_parser()
    arguments = parser.parse_args(argv)
    if arguments.command == "demo":
        return demo(arguments.scenario)
    if arguments.command == "serve":
        return serve(arguments.host, arguments.port, arguments.scenario)
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
