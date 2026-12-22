"""Checks of the development questions on the large thread (version 3): answers computed again from the links."""

import importlib.util
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("questions_xl", Path(__file__).with_name("test_eval_questions_xl.py"))
xl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(xl)

DOCUMENT = yaml.safe_load((ROOT / "eval" / "questions-dev-plant.yaml").read_text(encoding="utf-8"))
QUESTIONS = {question["id"]: question for question in DOCUMENT["questions"]}
GRAPH = xl.Graph(xl.read_links(ROOT / DOCUMENT["reference_links"]))


def subject(number: str) -> str:
    return f"PLANT-{number}"


def reference(graph, qid):
    """Required identifiers, then the witnesses, of each question."""
    if qid == "D01":
        return graph.verified_by[subject("R0417")], set()
    if qid == "D02":
        return graph.satisfies[subject("ME278")], set()
    if qid in ("D03", "D04"):
        requirements = graph.satisfies[subject("ME347" if qid == "D03" else "ME393")]
        return graph.tests_of(requirements), requirements
    if qid == "D05":
        return graph.upstream(subject("ME186")), set()
    if qid == "D06":
        affected = graph.requirements_affected_by_element(subject("ME117"))
        return graph.tests_of(affected), affected | graph.upstream(subject("ME117"))
    if qid == "D07":
        return graph.requirements_affected_by_element(subject("ME463")), graph.upstream(subject("ME463"))
    if qid == "D08":
        return graph.satisfies[subject("ME486")] & graph.untested(), set()
    if qid == "D09":
        required = graph.tested_more_than_once(graph.satisfies[subject("ME094")])
        return required, graph.tests_of(required)
    required = {r for r in graph.requirements if len(graph.verified_by[r]) >= 4}
    return required, graph.tests_of(required)


def test_ten_questions_that_say_they_are_not_measured():
    assert list(QUESTIONS) == [f"D{number:02d}" for number in range(1, 11)]
    assert DOCUMENT["rules"] == yaml.safe_load(xl.FROZEN.read_text(encoding="utf-8"))["rules"]


@pytest.mark.parametrize("qid", QUESTIONS)
def test_the_reference_answer_matches_the_links(qid):
    required, acceptable = reference(GRAPH, qid)
    assert required
    assert (set(QUESTIONS[qid]["required"]), set(QUESTIONS[qid]["acceptable"])) == (required, acceptable)


def test_no_measured_question_is_a_development_question():
    texts = {question["text"].lower() for question in QUESTIONS.values()}
    for path in (ROOT / "eval").glob("questions*.yaml"):
        if path.name != "questions-dev-plant.yaml":
            questions = yaml.safe_load(path.read_text(encoding="utf-8"))["questions"]
            assert [q["id"] for q in questions if q["text"].lower() in texts] == [], path.name
