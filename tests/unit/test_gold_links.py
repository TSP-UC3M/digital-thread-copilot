"""Checks of the reference links of the case study and of their script (plan step D5)."""

import importlib.util
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("check_gold_links", ROOT / "scripts" / "check_gold_links.py")
check_gold_links = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_gold_links)

GOOD = {"source_id": "T1", "relation": "verifies", "target_id": "R1", "author": "FL", "reviewer": "EB"}
LINK = ("T1", "verifies", "R1")


def test_reference_links_have_no_problem(capsys):
    assert check_gold_links.main() == 0, capsys.readouterr().out


@pytest.mark.parametrize(
    ("rows", "ids", "links", "message"),
    [
        ([GOOD], {"T1"}, {LINK}, "unknown identifier R1"),
        ([GOOD | {"reviewer": "FL"}], {"T1", "R1"}, {LINK}, "no reviewer other than the author"),
        ([GOOD | {"reviewer": "pending"}], {"T1", "R1"}, {LINK}, "no reviewer other than the author"),
        ([GOOD, GOOD], {"T1", "R1"}, {LINK}, "duplicate row"),
        ([GOOD], {"T1", "R1"}, set(), "not in the model or the test cases"),
        ([], {"T1", "R1"}, {LINK}, "missing row"),
    ],
)
def test_each_defect_is_reported(rows, ids, links, message):
    found = check_gold_links.problems(rows, ids, links)
    assert len(found) == 1 and message in found[0]


def test_a_correct_row_is_accepted():
    assert check_gold_links.problems([GOOD], {"T1", "R1"}, {LINK}) == []
