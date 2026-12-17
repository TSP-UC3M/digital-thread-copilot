"""Checks of the grown GPCA case study `data/gpca-xl` (version 2, plan step B2).

The folder starts as a copy of `data/gpca` and only grows: every artifact of `v1.0.0` stays as it is, new
identifiers continue the v1 ones, and the files validate against the schemas of the folder.
"""

import copy
import csv
import importlib.util
import json
import re
from pathlib import Path

import pytest
import sysmlpy
import yaml
from jsonschema import Draft7Validator

from digital_thread_copilot.__main__ import case_study_repository

ROOT = Path(__file__).resolve().parents[2]
GPCA = ROOT / "data" / "gpca"
XL = ROOT / "data" / "gpca-xl"


def load_script(name: str):
    spec = importlib.util.spec_from_file_location(f"{name}_for_gpca_xl", ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_yaml(path: Path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def validator(path: Path) -> Draft7Validator:
    schema = json.loads(path.read_text(encoding="utf-8"))
    Draft7Validator.check_schema(schema)
    return Draft7Validator(schema)


def read_links(folder: Path) -> list[dict[str, str]]:
    with (folder / "gold-links.csv").open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def number(identifier: str) -> int:
    return int(re.fullmatch(r"GPCA-(?:R|ME|T)(\d+)", identifier).group(1))


@pytest.fixture(scope="module")
def requirements():
    return read_yaml(XL / "requirements.yaml")


@pytest.fixture(scope="module")
def suite():
    return read_yaml(XL / "tests" / "test-cases.yaml")


@pytest.fixture(scope="module")
def model():
    return (XL / "model" / "gpca.sysml").read_text(encoding="utf-8")


def test_requirements_validate_against_the_schema_of_the_folder(requirements):
    errors = validator(XL / "requirements.schema.json").iter_errors(requirements)
    assert [f"{list(error.path)}: {error.message}" for error in errors] == []


def test_test_cases_validate_against_the_schema_of_the_folder(suite):
    errors = validator(XL / "tests" / "test-cases.schema.json").iter_errors(suite)
    assert [f"{list(error.path)}: {error.message}" for error in errors] == []


@pytest.mark.parametrize(("identifier", "valid"), [("GPCA-T13", True), ("GPCA-T100", True), ("GPCA-T1000", False)])
def test_test_case_identifiers_may_have_three_digits(suite, identifier, valid):
    grown = copy.deepcopy(suite)
    grown["test_cases"][0]["id"] = identifier
    assert validator(XL / "tests" / "test-cases.schema.json").is_valid(grown) is valid


def test_every_v1_requirement_and_test_case_is_kept_unchanged(requirements, suite):
    v1_requirements = read_yaml(GPCA / "requirements.yaml")["requirements"]
    v1_suite = read_yaml(GPCA / "tests" / "test-cases.yaml")
    assert requirements["requirements"][: len(v1_requirements)] == v1_requirements
    assert suite["test_cases"][: len(v1_suite["test_cases"])] == v1_suite["test_cases"]
    assert set(v1_suite["untested_on_purpose"]) <= set(suite["untested_on_purpose"])


def test_every_v1_reference_link_is_kept():
    keys = ("source_id", "relation", "target_id")
    grown = {tuple(row[k] for k in keys) for row in read_links(XL)}
    assert {tuple(row[k] for k in keys) for row in read_links(GPCA)} <= grown


@pytest.mark.parametrize("prefix", ["R", "T"])
def test_identifiers_continue_the_v1_ones_without_gap(requirements, suite, prefix):
    items = requirements["requirements"] if prefix == "R" else suite["test_cases"]
    assert [number(item["id"]) for item in items] == list(range(1, len(items) + 1))


def test_model_element_identifiers_continue_without_gap(model):
    numbers = sorted(number(i) for i in re.findall(r"def <'(GPCA-ME\d+)'>", model))
    assert numbers == list(range(1, len(numbers) + 1))


def test_untested_on_purpose_are_exactly_the_requirements_without_test_case(requirements, suite):
    verified = {r for case in suite["test_cases"] for r in case["verifies"]}
    untested = [r["id"] for r in requirements["requirements"] if r["id"] not in verified]
    assert untested == suite["untested_on_purpose"]
    assert untested == [r["id"] for r in requirements["requirements"] if not r["tested"]]


def test_model_parses_and_repeats_the_requirement_texts(model, requirements):
    assert sysmlpy.loads(model) is not None
    docs = dict(re.findall(r"requirement def <'(GPCA-R\d+)'> \w+ \{\s*doc /\* (.*?) \*/", model, re.S))
    assert docs == {r["id"]: r["text"] for r in requirements["requirements"]}


def test_reference_links_have_no_problem(capsys):
    assert load_script("check_gold_links").main(["--folder", "data/gpca-xl"]) == 0, capsys.readouterr().out


def test_computed_results_are_those_of_a_new_run(capsys):
    assert load_script("gpca_run_tests").main(["--folder", "data/gpca-xl", "--check"]) == 0, capsys.readouterr().out


def test_every_test_case_passes_or_is_not_run_on_the_reference_model(capsys):
    load_script("gpca_run_tests").main(["--folder", "data/gpca-xl", "--check"])
    statuses = re.findall(r"^GPCA-T\d+: (\S+)", capsys.readouterr().out, re.M)
    assert statuses and set(statuses) <= {"passed", "not-run"}


def test_the_graph_of_the_folder_contains_the_graph_of_v1():
    v1 = case_study_repository(gpca=GPCA).snapshot()
    grown = case_study_repository(gpca=XL).snapshot()
    assert set(v1) - set(grown) == set()


def test_the_folder_points_to_the_provenance_of_the_case_study():
    text = (XL / "README.md").read_text(encoding="utf-8")
    assert "](../gpca/PROVENANCE.md)" in text and (GPCA / "PROVENANCE.md").exists()
    assert not (XL / "PROVENANCE.md").exists()
