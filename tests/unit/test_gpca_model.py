"""Checks of the SysML v2 model of the GPCA case study (plan step D3, ADR-0004)."""

import pathlib
import re

import pytest
import sysmlpy
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
MODEL = ROOT / "data" / "gpca" / "model" / "gpca.sysml"
REQUIREMENTS = ROOT / "data" / "gpca" / "requirements.yaml"


@pytest.fixture(scope="module")
def text():
    return MODEL.read_text(encoding="utf-8")


def definitions(text: str, keyword: str) -> dict[str, str]:
    """Return {name: short name} of the definitions of one kind."""
    return {name: short for short, name in re.findall(rf"^\s*{keyword} def <'([^']+)'> (\w+)", text, re.M)}


def test_model_parses_without_error(text):
    assert sysmlpy.loads(text) is not None


def test_parser_refuses_a_broken_model(text):
    with pytest.raises(sysmlpy.SysMLSyntaxError):
        sysmlpy.loads(text.rstrip().removesuffix("}"))


def test_model_has_at_least_ten_part_or_port_definitions(text):
    assert len(definitions(text, "part")) + len(definitions(text, "port")) >= 10


def test_short_names_are_unique(text):
    names = re.findall(r"def <'([^']+)'>", text)
    assert len(names) == len(set(names))


def test_requirement_texts_repeat_the_checked_ones(text):
    docs = dict(re.findall(r"requirement def <'(GPCA-R\d{2})'> \w+ \{\s*doc /\* (.*?) \*/", text, re.S))
    source = yaml.safe_load(REQUIREMENTS.read_text(encoding="utf-8"))["requirements"]
    assert docs == {r["id"]: r["text"] for r in source}


def test_every_requirement_is_satisfied_by_a_part_of_the_pump(text):
    requirements = definitions(text, "requirement")
    parts = definitions(text, "part")
    typed = dict(re.findall(r"^\s*requirement (\w+) : (\w+);", text, re.M))
    usages = dict(re.findall(r"^\s*part (\w+) : (\w+);", text, re.M))
    links = re.findall(r"^\s*satisfy (\w+) by pump\.(\w+);", text, re.M)
    assert all(usages[part] in parts for _, part in links)
    assert len(links) == len(set(links)) == len(re.findall(r"^\s*satisfy ", text, re.M))
    assert {requirements[typed[r]] for r, _ in links} == set(requirements.values())


def test_dependencies_point_to_declared_elements(text):
    declared = set(definitions(text, "part")) | set(re.findall(r"^\s*requirement (\w+) : \w+;", text, re.M))
    links = re.findall(r"^\s*dependency from (\w+) to (\w+);", text, re.M)
    assert len(links) == len(set(links)) == len(re.findall(r"^\s*dependency ", text, re.M))
    assert {name for link in links for name in link} <= declared
