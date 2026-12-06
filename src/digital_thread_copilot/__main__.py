"""Command line entry point: `python -m digital_thread_copilot` or `dtc`.

`dtc demo` runs the demonstration scenario of the copilot on the case study (plan step H7, NFR-OPS-03); `dtc serve`
starts the web chat on the same copilot (plan step H8, FR-UI-01), with the questions of the scenario suggested. The
model comes from the environment settings only (`DTC_*`, table in `digital_thread_copilot.llm`); by default it
is the replay of the recorded answers, so the scenario runs without any credential. This module is the
composition root: it is the only one that wires ingestion, the model provider and the copilot together.
"""

import argparse
import asyncio
import importlib.util
import os
import shutil
import sys
import tempfile
from pathlib import Path

from digital_thread_copilot import __version__

ROOT = Path(__file__).resolve().parents[2]
"""Root of the repository (the package is installed from `src/`, editable, as `scripts/dev.py install` does)."""

SCENARIO = ROOT / "tests" / "fixtures" / "copilot" / "smoke-questions.yaml"
"""Demonstration scenario until step J4: the 5 smoke questions of step H2."""

RESULTS = Path("tests") / "results" / "results-computed.xml"
"""Test results of the case study ingested by the copilot, relative to the folder of the case study: computed by
`python scripts/gpca_run_tests.py` on the executable reference model (decision T7-A). The recorded file
`results-2026-11-29.xml` stays as the record of the measured evaluation runs (`eval/run.py`)."""

REFERENCE_MODEL = Path("reference_model") / "runner.py"
"""Runner of the test cases on the executable reference model of the pump, relative to the folder of the case study."""


GPCA = ROOT / "data" / "gpca"
"""Files of the case study; `dtc serve` reads a copy of them and never writes here (decision H8-W2)."""

DRAFT_STARTER = "/draft GPCA-R12"
"""Suggested in the web chat after the questions of the scenario: GPCA-R12 has no test case (scenario step 3)."""

ARCHITECTURE_STARTER = "/architecture Propose an architecture for GPCA-R01, GPCA-R02 and GPCA-R03."
"""Suggested last: the request of plan step H5 whose answer is recorded (tests/fixtures/replay/architecture-H5.json)."""


class CaseStudyCopy:
    """The working copy of the case study served by the web chat (decision H8-W2, FR-GRD-02).

    At start the folder `data/gpca` is copied to `folder` (a previous copy there is replaced) and the graph is
    ingested from the copy. A proposal confirmed in the chat is written to the copy through `Commands.run`; the copy
    is then ingested again and the agent rebuilt on the new graph, so that the tools of the next question see the
    new artifact. A cancelled proposal writes nothing. `data/gpca` is never written.
    """

    def __init__(self, folder: Path, model, source: Path = GPCA) -> None:
        from digital_thread_copilot.copilot.commands import Commands

        if folder.resolve() == source.resolve():
            raise ValueError("the working copy must not be the case study itself")
        if folder.exists():
            shutil.rmtree(folder)
        shutil.copytree(source, folder)
        self.folder = folder
        self._model = model
        self._confirmed = False
        self.commands = Commands(lambda command: self._confirmed)
        self._load()

    def _load(self) -> None:
        from digital_thread_copilot.copilot.agent import Agent
        from digital_thread_copilot.copilot.guardrail import Guardrail
        from digital_thread_copilot.copilot.proposals import generation_profile

        self.repository = case_study_repository(gpca=self.folder)
        self._guardrail = Guardrail(Agent(self.repository, self._model).answer)
        # the profile reads the model and the schema of the copy when it is built: rebuilt after every write
        profile = generation_profile(self.folder)
        self._generation = Guardrail(Agent(self.repository, self._model, profile=profile).answer)

    @property
    def test_cases_file(self) -> Path:
        return self.folder / "tests" / "test-cases.yaml"

    async def ask(self, question: str):
        """Answer with the agent on the current graph of the copy, behind the guardrail."""
        return await self._guardrail.answer(question)

    async def ask_generation(self, question: str):
        """Answer with the profile `generation` of the agent on the copy (plan step H5), behind the same guardrail."""
        return await self._generation.answer(question)

    def draft(self, requirement: str):
        """Draft a test case for `requirement` on the current graph; nothing is written (plan step H4)."""
        from digital_thread_copilot.copilot.proposals import propose_test_case

        return propose_test_case(self.repository, requirement, self.test_cases_file)

    def decide(self, command, confirmed: bool) -> bool:
        """Run `command` with the answer of the engineer; after a write, ingest the copy again and rebuild the agent."""
        self._confirmed = confirmed
        try:
            written = self.commands.run(command)
        finally:
            self._confirmed = False
        if written:
            self._load()
        return written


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


def case_study_repository(root: Path = ROOT, gpca: Path | None = None):
    """The graph of the GPCA case study: requirements, model, test cases and computed results.

    `gpca` is the folder of the files of the case study (default `data/gpca` of `root`); `dtc serve` gives its copy.
    The results file and the reference model are read under `gpca`, and the tool `test_results` of this graph runs
    the test cases on that reference model (decision T7-A).
    """
    import rdflib

    from digital_thread_copilot.core.graph import GraphRepository
    from digital_thread_copilot.core.tools import test_results
    from digital_thread_copilot.ingest.model import ModelAdapter
    from digital_thread_copilot.ingest.pipeline import Source, ingest
    from digital_thread_copilot.ingest.requirements import RequirementsAdapter
    from digital_thread_copilot.ingest.test_cases import JUnitResultsAdapter, TestCasesAdapter

    gpca = root / "data" / "gpca" if gpca is None else gpca
    sources = [
        Source(RequirementsAdapter(gpca / "requirements.schema.json"), gpca / "requirements.yaml"),
        Source(ModelAdapter(), gpca / "model" / "gpca.sysml"),
        Source(TestCasesAdapter(gpca / "tests" / "test-cases.schema.json"), gpca / "tests" / "test-cases.yaml"),
        Source(JUnitResultsAdapter(), gpca / RESULTS),
    ]
    shapes = rdflib.Graph().parse(root / "shapes" / "digital-thread-shapes.ttl", format="turtle")
    ontology = rdflib.Graph().parse(root / "ontology" / "digital-thread.ttl", format="turtle")
    repository = GraphRepository()
    ingest(sources, repository, shapes, ontology)
    return test_results.bind(repository, ReferenceModelExecutor(gpca))


class ReferenceModelExecutor:
    """Adapter of the port `TestExecutor`: runs test cases on the executable reference model of the case study."""

    name = "gpca-reference-model"

    def __init__(self, gpca: Path = GPCA) -> None:
        spec = importlib.util.spec_from_file_location("gpca_reference_model_runner", gpca / REFERENCE_MODEL)
        module = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = module
        spec.loader.exec_module(module)
        self._runner = module

    def execute(self, test_cases):
        return self._runner.execute(test_cases)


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
    """Start the web chat; it runs until the process is stopped.

    Chainlit keeps its files in `DTC_UI_ROOT`; the chat serves the copy of the case study in `DTC_UI_ROOT/gpca`.
    """
    from digital_thread_copilot.copilot.demo import load_scenario
    from digital_thread_copilot.llm import model_from_environment
    from digital_thread_copilot.ui.server import serve as serve_chat

    app_root = Path(os.environ.get("DTC_UI_ROOT", Path(tempfile.gettempdir()) / "digital-thread-copilot-chat"))
    workspace = CaseStudyCopy(app_root / "gpca", model_from_environment())
    starters = [step.question for step in load_scenario(scenario)] + [DRAFT_STARTER, ARCHITECTURE_STARTER]
    serve_chat(workspace.ask, starters, host, port, app_root, workspace)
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
