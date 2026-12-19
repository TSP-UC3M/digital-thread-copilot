"""Identifiers of the case studies in the agent and the guardrail (plan step X17).

The answers of the copilot cite identifiers of either case study, GPCA or the Simple Vehicle Model (SVM);
the guardrail checks them the same way. The prefixes are a setting of `copilot.agent`.
"""

import asyncio
import re
from pathlib import Path

import pytest
import rdflib

from digital_thread_copilot.copilot.agent import (
    CASE_STUDY_PREFIXES,
    IDENTIFIER,
    Agent,
    cited_identifiers,
    identifier_pattern,
)
from digital_thread_copilot.copilot.guardrail import check
from digital_thread_copilot.core.graph import GraphRepository
from digital_thread_copilot.ingest.model import ModelAdapter
from digital_thread_copilot.ingest.pipeline import Source, ingest
from digital_thread_copilot.ingest.requirements import RequirementsAdapter
from digital_thread_copilot.ingest.test_cases import JUnitResultsAdapter, TestCasesAdapter

ROOT = Path(__file__).resolve().parents[2]
SVM = ROOT / "data" / "svm"


class ScriptedModel:
    """Fake model: makes the given tool calls, then returns the given answer."""

    name = "scripted"

    def __init__(self, tool_calls: list[tuple[str, dict]], answer: str) -> None:
        self.tool_calls, self.text = tool_calls, answer

    async def run(self, question, system, tools, invoke):
        for name, arguments in self.tool_calls:
            invoke(name, arguments)
        return self.text


@pytest.fixture(scope="module")
def repository() -> GraphRepository:
    repository = GraphRepository()
    sources = [
        Source(RequirementsAdapter(SVM / "requirements.schema.json"), SVM / "requirements.yaml"),
        Source(ModelAdapter(), SVM / "model" / "svm.sysml"),
        Source(TestCasesAdapter(SVM / "tests" / "test-cases.schema.json"), SVM / "tests" / "test-cases.yaml"),
        Source(JUnitResultsAdapter(), SVM / "tests" / "results" / "results-not-run.xml"),
    ]
    shapes = rdflib.Graph().parse(ROOT / "shapes" / "digital-thread-shapes.ttl", format="turtle")
    ingest(sources, repository, shapes, rdflib.Graph().parse(ROOT / "ontology" / "digital-thread.ttl"))
    return repository


def test_the_prefixes_name_both_case_studies():
    assert CASE_STUDY_PREFIXES == ("GPCA", "SVM")


def test_the_identifiers_of_both_case_studies_are_cited_in_order():
    text = "SVM-ME02 satisfies SVM-R04 (SVM-T02, SVM-T02-RES); like GPCA-ME09 and GPCA-R03, SVM-ME02 again."
    assert cited_identifiers(text) == ("SVM-ME02", "SVM-R04", "SVM-T02", "SVM-T02-RES", "GPCA-ME09", "GPCA-R03")


@pytest.mark.parametrize("text", ["SVMX-R01", "XSVM-R01", "SVM-Q01", "svm-R01", "SVM-R", "ISO-R01"])
def test_other_words_are_not_identifiers(text):
    assert IDENTIFIER.findall(text) == []


def test_the_gpca_pattern_of_version_1_is_one_setting():
    gpca = identifier_pattern(("GPCA",))
    assert gpca.pattern == r"\b(?:GPCA)-(?:R|ME|T)\d+(?:-RES)?\b"
    assert gpca.findall("GPCA-R01 SVM-R01") == ["GPCA-R01"]


@pytest.mark.parametrize("prefixes", [(), ("svm",), ("SVM|X",), ("S-VM",)])
def test_a_prefix_must_be_an_upper_case_word(prefixes):
    with pytest.raises(ValueError, match="upper-case"):
        identifier_pattern(prefixes)


def test_the_pattern_finds_every_identifier_of_the_vehicle_files():
    text = "\n".join(path.read_text(encoding="utf-8") for path in (SVM / "gold-links.csv", SVM / "questions.yaml"))
    found = set(IDENTIFIER.findall(text))
    assert found == set(re.findall(r"\bSVM-(?:R|ME|T)\d+\b", text))


@pytest.mark.req("FR-AGT-02", "FR-GRD-01")
def test_an_answer_on_the_vehicle_passes_the_guardrail(repository):
    model = ScriptedModel([("trace", {"id": "SVM-ME02"})], "SVM-ME02 satisfies SVM-R04, SVM-R05 and SVM-R06.")
    answer = asyncio.run(Agent(repository, model).answer("Which requirements does SVM-ME02 satisfy?"))
    assert answer.cited == ("SVM-ME02", "SVM-R04", "SVM-R05", "SVM-R06")
    assert check(answer) is None


@pytest.mark.req("FR-GRD-01")
def test_an_identifier_of_the_vehicle_that_no_tool_returned_is_rejected(repository):
    model = ScriptedModel([("trace", {"id": "SVM-ME02"})], "SVM-ME02 satisfies SVM-R04 and SVM-R07.")
    answer = asyncio.run(Agent(repository, model).answer("Which requirements does SVM-ME02 satisfy?"))
    rejection = check(answer)
    assert rejection is not None and "SVM-R07" in rejection.reason
