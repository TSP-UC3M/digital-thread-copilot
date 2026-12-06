"""Unit tests of the traceability report (plan step H5, FR-GEN-03).

Plan criterion: the report for 5 requirements lists the same links as the reference links of step D5
(`data/gpca/gold-links.csv`), for the relations of a traceability report: satisfies and verifies.
"""

import csv
from pathlib import Path

import pytest

from digital_thread_copilot.__main__ import case_study_repository
from digital_thread_copilot.core.tools import ToolError, call, generation_tools

ROOT = Path(__file__).resolve().parents[2]
GOLD = ROOT / "data" / "gpca" / "gold-links.csv"
FIVE = ["GPCA-R01", "GPCA-R03", "GPCA-R05", "GPCA-R06", "GPCA-R12"]
TOOLS = generation_tools({})


@pytest.fixture(scope="module")
def repository():
    return case_study_repository(ROOT)


def report(repository, requirements: list[str]) -> dict:
    return call(repository, "traceability_report", {"requirements": requirements}, TOOLS)


def gold_links(requirements: list[str]) -> set[tuple[str, str, str]]:
    with GOLD.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    return {
        (row["source_id"], row["relation"], row["target_id"])
        for row in rows
        if row["relation"] in ("satisfies", "verifies") and row["target_id"] in requirements
    }


@pytest.mark.req("FR-GEN-03")
def test_the_report_for_five_requirements_lists_the_links_of_the_reference(repository):
    result = report(repository, FIVE)

    links = {(link["source"], link["relation"], link["target"]) for link in result["links"]}
    assert links == gold_links(FIVE)
    assert len(result["links"]) == len(links), "no link is listed twice"
    assert [row["id"] for row in result["requirements"]] == FIVE


@pytest.mark.req("FR-GEN-03")
def test_each_requirement_has_its_model_elements_test_cases_and_results(repository):
    rows = {row["id"]: row for row in report(repository, ["GPCA-R05", "GPCA-R12"])["requirements"]}

    assert [element["id"] for element in rows["GPCA-R05"]["model_elements"]] == ["GPCA-ME04"]
    assert [(test["id"], test["result"]) for test in rows["GPCA-R05"]["test_cases"]] == [("GPCA-T06", "GPCA-T06-RES")]
    assert rows["GPCA-R12"]["test_cases"] == []  # GPCA-R12 has no test case


def test_the_report_is_a_markdown_table_with_one_line_per_requirement(repository):
    markdown = report(repository, FIVE)["markdown"].splitlines()

    assert markdown[0] == "| Requirement | Model elements | Test cases | Last recorded result |"
    assert len(markdown) == 2 + len(FIVE)
    assert markdown[2].startswith("| GPCA-R01 ") and "GPCA-ME02" in markdown[2]
    assert markdown[-1].startswith("| GPCA-R12 ") and markdown[-1].endswith("| none | none |")


def test_an_identifier_that_is_not_a_requirement_is_refused(repository):
    with pytest.raises(ToolError, match="GPCA-T01 is a test_case"):
        report(repository, ["GPCA-T01"])
    with pytest.raises(ToolError, match="no artifact with identifier"):
        report(repository, ["GPCA-R99"])
