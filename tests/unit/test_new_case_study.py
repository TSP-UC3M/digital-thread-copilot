"""A new case study needs its folder and nothing else in the code (plan step V3-2).

The toy case study is a copy of `data/gpca` made for the test, with another prefix (`TOY`), another system (a lamp)
and another name for its model file. Nothing in `src/`, `eval/` or `scripts/` knows it.
"""

import asyncio
import importlib.util
import re
import shutil
from pathlib import Path

import pytest

from digital_thread_copilot.__main__ import case_study_repository
from digital_thread_copilot.copilot.agent import CASE_STUDY_PREFIXES, Agent, cited_identifiers, repository_pattern
from digital_thread_copilot.copilot.guardrail import Guardrail, check
from digital_thread_copilot.copilot.proposals import copilot_profile, model_path
from digital_thread_copilot.core.graph import GraphRepository

ROOT = Path(__file__).resolve().parents[2]
TOY = "data/toy"


def _load(name, folder):
    spec = importlib.util.spec_from_file_location(f"v3_{name}", ROOT / folder / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


run = _load("run", "eval")
analysis = _load("analysis", "eval")
check_gold_links = _load("check_gold_links", "scripts")


class ScriptedModel:
    """Fake model: makes the given tool calls, then returns the given answer."""

    name = "scripted"

    def __init__(self, tool_calls: list[tuple[str, dict]], answer: str) -> None:
        self.tool_calls, self.text = tool_calls, answer

    async def run(self, question, system, tools, invoke):
        for name, arguments in self.tool_calls:
            invoke(name, arguments)
        return self.text


def _renamed(text: str) -> str:
    return re.sub(r"\bpump\b", "lamp", text.replace("GPCA-", "TOY-"))


@pytest.fixture(scope="module")
def root(tmp_path_factory) -> Path:
    """A repository root with the shapes, the ontology and the toy case study only."""
    root = tmp_path_factory.mktemp("root")
    for folder in ("shapes", "ontology"):
        shutil.copytree(ROOT / folder, root / folder)
    for path in (*run.ARTIFACTS, "data/gpca/requirements.schema.json", "data/gpca/tests/test-cases.schema.json"):
        target = root / TOY / _renamed(path.removeprefix("data/gpca/")).replace("gpca.sysml", "lamp.sysml")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(_renamed((ROOT / path).read_text(encoding="utf-8")), encoding="utf-8")
    gold = (ROOT / "data" / "gpca" / "gold-links.csv").read_text(encoding="utf-8")
    (root / TOY / "gold-links.csv").write_text(_renamed(gold), encoding="utf-8")
    return root


@pytest.fixture(scope="module")
def repository(root) -> GraphRepository:
    return run.build_repository(root, TOY)


def test_the_copilot_builds_the_graph_of_a_new_case_study(root, repository, tmp_path):
    folder = tmp_path / "toy"
    shutil.copytree(root / TOY, folder)
    results = folder / "tests" / "results"
    next(results.glob("*.xml")).rename(results / "results-computed.xml")
    shutil.copytree(ROOT / "data" / "gpca" / "reference_model", folder / "reference_model")
    graph = case_study_repository(gpca=folder)
    assert set(run.identifiers(graph).values()) == set(run.identifiers(repository).values())


def test_the_prefix_is_read_from_the_graph(repository):
    assert "TOY" not in CASE_STUDY_PREFIXES
    pattern = repository_pattern(repository)
    assert cited_identifiers("TOY-R03, TOY-T03-RES, ISO-R01", pattern) == ("TOY-R03", "TOY-T03-RES")
    assert cited_identifiers("TOY-R03") == ()


def test_the_pattern_of_the_pump_is_unchanged():
    assert repository_pattern(run.build_repository()) == run.cited_identifiers.__defaults__[0]


@pytest.mark.req("FR-AGT-02", "FR-GRD-01")
def test_an_answer_on_a_new_case_study_passes_the_guardrail(repository):
    model = ScriptedModel([("trace", {"id": "TOY-R03"})], "TOY-R03 is verified by TOY-T03.")
    answer = asyncio.run(Agent(repository, model).answer("Which test case verifies TOY-R03?"))
    assert answer.cited == ("TOY-R03", "TOY-T03")
    assert check(answer) is None


@pytest.mark.req("FR-GRD-01")
@pytest.mark.parametrize("invented", ["TOY-R99", "GPCA-R91"])
def test_an_invented_identifier_and_one_copied_from_the_examples_are_rejected(repository, invented):
    model = ScriptedModel([("trace", {"id": "TOY-R03"})], f"TOY-R03 and {invented}.")
    guarded = asyncio.run(Guardrail(Agent(repository, model).answer).answer("Which test case verifies TOY-R03?"))
    assert guarded.replaced and guarded.rejections[0].identifiers == (invented,)


@pytest.mark.parametrize("configuration", run.CONFIGURATIONS)
def test_the_harness_scores_a_new_case_study(root, repository, configuration):
    question = {"text": "Which test case verifies TOY-R03?", "required": ["TOY-T03"]}
    record = asyncio.run(
        run.run_one(
            question,
            configuration,
            repository=repository,
            model=ScriptedModel([("trace", {"id": "TOY-R03"})] if configuration == "C" else [], "TOY-R03: TOY-T03."),
            graph=frozenset(run.identifiers(repository).values()),
            r2_message=run.r2_text(root, TOY)[0],
        )
    )
    assert (record["recall"], record["precision_raw"], record["hallucinated_raw"]) == (1.0, 1.0, 0)
    assert record["neutral_ids"] == ["TOY-R03"]


def test_the_analysis_accepts_the_result_of_a_required_test_case():
    questions = [{"id": "Q1", "required": ["TOY-T03"]}]
    runs = [
        {"question": "Q1", "configuration": name, "cited_ids_raw": ["TOY-T03", "TOY-T03-RES"], "neutral_ids": []}
        for name in run.CONFIGURATIONS
    ]
    assert analysis.witness_precision(runs, questions) == dict.fromkeys(run.CONFIGURATIONS, 1.0)


def test_the_drafts_name_the_system_and_the_files_of_the_new_case_study(root, repository):
    profile = copilot_profile(root / TOY)
    assert model_path(root / TOY).name == "lamp.sysml"
    model = ScriptedModel([("draft_test_case", {"requirement": "TOY-R12"})], "TOY-R12 gets a draft.")
    answer = asyncio.run(Agent(repository, model, profile=profile).answer("Draft a test case for TOY-R12"))
    assert [proposal.artifact for proposal in answer.proposals] == ["TOY-T13"]
    draft = answer.tool_calls[0].result["test_case"]
    assert "the lamp" in f"{draft['given']} {draft['when']} {draft['then']}".lower()
    assert "pump" not in str(draft)


def test_a_case_study_without_one_model_is_refused(tmp_path):
    with pytest.raises(ValueError, match="expected one .sysml file"):
        model_path(tmp_path)


def test_the_reference_links_of_the_new_case_study_are_checked(root, monkeypatch, capsys):
    monkeypatch.setattr(check_gold_links, "ROOT", root)
    assert check_gold_links.main(["--folder", TOY]) == 0, capsys.readouterr().out
    assert " 0 problems" in capsys.readouterr().out
