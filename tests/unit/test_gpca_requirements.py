"""Checks of the requirements of the GPCA case study against their schema (plan step D2, ADR-0005)."""

import copy
import json
import pathlib

import pytest
import yaml
from jsonschema import Draft7Validator

ROOT = pathlib.Path(__file__).resolve().parents[2]
SOURCE = ROOT / "data" / "gpca" / "requirements.yaml"
SCHEMA = ROOT / "data" / "gpca" / "requirements.schema.json"


@pytest.fixture(scope="module")
def requirements():
    return yaml.safe_load(SOURCE.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def validator():
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft7Validator.check_schema(schema)
    return Draft7Validator(schema)


def test_requirements_validate_against_the_schema(requirements, validator):
    errors = [f"{list(error.path)}: {error.message}" for error in validator.iter_errors(requirements)]
    assert errors == []


def test_identifiers_are_the_twelve_fixed_ones(requirements):
    # Decision D2-SIZE: 12 requirements; other steps already use the identifiers GPCA-R01 to GPCA-R12.
    assert [r["id"] for r in requirements["requirements"]] == [f"GPCA-R{n:02d}" for n in range(1, 13)]


def test_requirements_left_without_test_on_purpose(requirements):
    # Step H4 drafts a test case for a requirement that no test case verifies.
    assert [r["id"] for r in requirements["requirements"] if not r["tested"]] == ["GPCA-R10", "GPCA-R12"]


def test_schema_refuses_a_number_where_a_text_is_expected(requirements, validator):
    # YAML 1.1 turns some unquoted values into numbers or booleans (ADR-0005).
    broken = copy.deepcopy(requirements)
    broken["requirements"][0]["source"]["section"] = 4.1
    assert not validator.is_valid(broken)


def test_schema_refuses_a_requirement_without_source(requirements, validator):
    broken = copy.deepcopy(requirements)
    del broken["requirements"][0]["source"]
    assert not validator.is_valid(broken)
