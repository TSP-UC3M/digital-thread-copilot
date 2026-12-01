"""Checks of the reference questions of the evaluation (plan step I1, docs/evaluation-protocol.md)."""

import collections
import copy
import importlib.util
import json
import pathlib

import pytest
import yaml
from jsonschema import Draft7Validator

ROOT = pathlib.Path(__file__).resolve().parents[2]
SOURCE = ROOT / "eval" / "questions.yaml"
SCHEMA = ROOT / "eval" / "questions.schema.json"
spec = importlib.util.spec_from_file_location("check_gold_links", ROOT / "scripts" / "check_gold_links.py")
check_gold_links = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_gold_links)


@pytest.fixture(scope="module")
def document():
    return yaml.safe_load(SOURCE.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def questions(document):
    return document["questions"]


@pytest.fixture(scope="module")
def validator():
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft7Validator.check_schema(schema)
    return Draft7Validator(schema)


def test_questions_validate_against_the_schema(document, validator):
    errors = [f"{list(error.path)}: {error.message}" for error in validator.iter_errors(document)]
    assert errors == []


def test_twenty_questions_in_order(questions):
    assert [q["id"] for q in questions] == [f"Q{n:02d}" for n in range(1, 21)]


def test_count_per_kind(questions):
    # Decision I1-N20: 20 questions, 7 traceability, 7 impact, 6 coverage (protocol: at least 6 per kind).
    counts = collections.Counter(q["kind"] for q in questions)
    assert counts == {"traceability": 7, "impact": 7, "coverage": 6}


def test_every_expected_identifier_exists_in_the_case_study(questions):
    # Identifiers of D2 (requirements), D3 (model) and D4 (test cases).
    ids, _ = check_gold_links.expected_links()
    unknown = [(q["id"], i) for q in questions for i in q["required"] + q["acceptable"] if i not in ids]
    assert unknown == []


def test_required_and_acceptable_do_not_overlap(questions):
    assert [q["id"] for q in questions if set(q["required"]) & set(q["acceptable"])] == []


def test_every_question_has_a_reviewer_who_is_not_an_author(questions):
    authors = {q["id"]: {q["author"], q.get("reworded_by")} for q in questions}
    assert [q["id"] for q in questions if q["reviewer"] in authors[q["id"]]] == []


def test_requirements_without_test_appear_in_coverage_questions(questions):
    # Step H4 drafts a test case for a requirement that no test case verifies: GPCA-R10 and GPCA-R12.
    covered = {i for q in questions if q["kind"] == "coverage" for i in q["required"]}
    assert {"GPCA-R10", "GPCA-R12"} <= covered


def test_schema_refuses_a_question_without_required_identifier(document, validator):
    broken = copy.deepcopy(document)
    broken["questions"][0]["required"] = []
    assert not validator.is_valid(broken)


def test_schema_refuses_an_unknown_kind(document, validator):
    broken = copy.deepcopy(document)
    broken["questions"][0]["kind"] = "explanation"
    assert not validator.is_valid(broken)
