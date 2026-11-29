"""Checks of the project requirements baseline and of its generated page (plan step C1)."""

import importlib.util
import json
import pathlib
import sys

import pytest
import yaml
from jsonschema import Draft7Validator

ROOT = pathlib.Path(__file__).resolve().parents[2]
SOURCE = ROOT / "requirements" / "requirements.yaml"
SCHEMA = ROOT / "requirements" / "requirements.schema.json"
OBJECTIVES = ("OE1", "OE2", "OE3", "OE4", "OE5")

spec = importlib.util.spec_from_file_location("requirements_page", ROOT / "scripts" / "requirements_page.py")
requirements_page = importlib.util.module_from_spec(spec)
sys.modules["requirements_page"] = requirements_page
spec.loader.exec_module(requirements_page)


@pytest.fixture(scope="module")
def baseline():
    return yaml.safe_load(SOURCE.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def validator():
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    Draft7Validator.check_schema(schema)
    return Draft7Validator(schema)


def test_baseline_is_valid_against_its_schema(baseline, validator):
    errors = [f"{list(error.path)}: {error.message}" for error in validator.iter_errors(baseline)]
    assert errors == []


def test_identifiers_are_unique(baseline):
    ids = [r["id"] for r in baseline["requirements"]] + [v["id"] for v in baseline["validation_activities"]]
    assert len(ids) == len(set(ids))


def test_every_requirement_in_force_traces_to_an_objective(baseline):
    untraced = [r["id"] for r in baseline["requirements"] if r["status"] != "removed" and not r["traces_to"]]
    assert untraced == []


def test_every_objective_has_a_requirement_or_a_validation_activity(baseline):
    # OE1 is a study objective: no system requirement traces it, VAL-04 verifies it (decision C1-2).
    active = [r for r in baseline["requirements"] if r["status"] != "removed"]
    covered = {oe for item in active + baseline["validation_activities"] for oe in item["traces_to"]}
    assert set(OBJECTIVES) <= covered
    assert {oe for r in active for oe in r["traces_to"]} >= {"OE2", "OE3", "OE4", "OE5"}


def test_schema_refuses_an_entry_without_trace(baseline, validator):
    broken = json.loads(json.dumps(baseline))
    broken["requirements"][0]["traces_to"] = []
    assert not validator.is_valid(broken)


def test_schema_refuses_a_changed_entry_without_reason(baseline, validator):
    broken = json.loads(json.dumps(baseline))
    changed = next(r for r in broken["requirements"] if r["status"] == "changed")
    changed["change"] = ""
    assert not validator.is_valid(broken)


def test_schema_refuses_a_passed_status_without_evidence(baseline, validator):
    broken = json.loads(json.dumps(baseline))
    broken["validation_activities"][0]["status"] = "passed"
    broken["validation_activities"][0].pop("evidence", None)
    assert not validator.is_valid(broken)


def test_generated_page_is_up_to_date(baseline):
    page = (ROOT / "docs" / "03-requirements.md").read_text(encoding="utf-8")
    assert page == requirements_page.build(baseline), "run python scripts/requirements_page.py"


def test_page_lists_every_requirement_once_and_removed_ones_apart(baseline):
    page = requirements_page.build(baseline)
    for r in baseline["requirements"]:
        assert page.count(f"| {r['id']} |") == 1
    assert "## Removed requirements" in page
    assert "| OE1 | - | VAL-04 |" in page
