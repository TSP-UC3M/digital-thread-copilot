"""Checks of the test cases of the GPCA case study (plan step D4, ADR-0005 and ADR-0006)."""

import copy
import json
import pathlib

import pytest
import yaml
from jsonschema import Draft7Validator

ROOT = pathlib.Path(__file__).resolve().parents[2]
SOURCE = ROOT / "data" / "gpca" / "tests" / "test-cases.yaml"
SCHEMA = ROOT / "data" / "gpca" / "tests" / "test-cases.schema.json"
REQUIREMENTS = ROOT / "data" / "gpca" / "requirements.yaml"


@pytest.fixture(scope="module")
def suite():
    return yaml.safe_load(SOURCE.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def requirements():
    return yaml.safe_load(REQUIREMENTS.read_text(encoding="utf-8"))["requirements"]


@pytest.fixture(scope="module")
def validator():
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft7Validator.check_schema(schema)
    return Draft7Validator(schema)


def test_test_cases_validate_against_the_schema(suite, validator):
    errors = [f"{list(error.path)}: {error.message}" for error in validator.iter_errors(suite)]
    assert errors == []


def test_identifiers_are_the_twelve_expected_ones(suite):
    assert [t["id"] for t in suite["test_cases"]] == [f"GPCA-T{n:02d}" for n in range(1, 13)]


def test_every_requirement_is_verified_except_those_left_on_purpose(suite, requirements):
    verified = {r for t in suite["test_cases"] for r in t["verifies"]}
    untested = {r["id"] for r in requirements if not r["tested"]}
    assert untested == set(suite["untested_on_purpose"])
    assert verified == {r["id"] for r in requirements} - untested


def test_schema_refuses_a_test_case_that_verifies_nothing(suite, validator):
    broken = copy.deepcopy(suite)
    broken["test_cases"][0]["verifies"] = []
    assert not validator.is_valid(broken)


def test_schema_refuses_a_missing_expected_outcome(suite, validator):
    broken = copy.deepcopy(suite)
    del broken["test_cases"][0]["then"]
    assert not validator.is_valid(broken)
