"""Unit tests of scripts/traceability.py and of the generated page docs/traceability.md (plan step F7)."""

import importlib.util
import pathlib
import sys

import pytest
import yaml

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("traceability", ROOT / "scripts" / "traceability.py")
traceability = importlib.util.module_from_spec(spec)
sys.modules["traceability"] = traceability
spec.loader.exec_module(traceability)


@pytest.fixture(scope="module")
def baseline():
    return yaml.safe_load((ROOT / "requirements" / "requirements.yaml").read_text(encoding="utf-8"))


def row(page, rid):
    return next(line for line in page.splitlines() if line.startswith(f"| {rid} |"))


def test_committed_page_is_the_generated_page(baseline):
    # Not compared line by line: other groups change tests and records in parallel, and the docs workflow
    # regenerates the page with the results before every build (decision F7-PAGE, option A).
    page = (ROOT / "docs" / "traceability.md").read_text(encoding="utf-8")
    expected = traceability.build(baseline, None, traceability.NO_RUN_LABEL)
    assert page.splitlines()[:3] == expected.splitlines()[:3]
    assert "## Requirements" in page


def test_ranges_are_expanded_within_one_prefix_only():
    assert traceability.identifiers("FR-TOOL-01 to FR-TOOL-03, NFR-OPS-02 and FR-TOOL-02") == [
        "FR-TOOL-01",
        "FR-TOOL-02",
        "FR-TOOL-03",
        "NFR-OPS-02",
    ]
    assert traceability.identifiers("FR-ING-01 to FR-KG-02") == ["FR-ING-01", "FR-KG-02"]


def test_components_are_read_from_the_architecture_matrix(tmp_path):
    architecture = tmp_path / "architecture.md"
    architecture.write_text(
        "## Components and requirements\n\n"
        "| Requirement | ingest | ui |\n| --- | --- | --- |\n"
        "| FR-ING-01 to FR-ING-02, ingestion | x | |\n| FR-UI-01, chat | | x |\n\n## Next\n\n| FR-X-01 | x | x |\n",
        encoding="utf-8",
    )
    assert traceability.components(architecture) == {
        "FR-ING-01": ["ingest"],
        "FR-ING-02": ["ingest"],
        "FR-UI-01": ["ui"],
    }


def test_every_must_requirement_verified_by_test_has_a_marked_test(baseline):
    marked = traceability.marked_tests(ROOT / "tests")
    musts = [
        r["id"]
        for r in baseline["requirements"]
        if r["status"] != "removed" and r["priority"] == "M" and r["verification"]["method"] == "test"
    ]
    assert [rid for rid in musts if rid not in marked] == []


def test_placeholders_are_skipped_tests_named_after_their_step():
    marked = traceability.marked_tests(ROOT / "tests")
    assert marked["FR-ING-03"], "FR-ING-03 must keep at least one test carrying its identifier"
    for path in (ROOT / "tests" / "unit" / "planned").glob("test_planned_block_*.py"):
        text = path.read_text(encoding="utf-8")
        assert text.count('pytest.skip("planned: step ') == text.count("@pytest.mark.req(")


def test_last_result_comes_from_the_evidence_when_given(baseline):
    evidence = {
        "tests/unit/planned/test_planned_block_g.py::test_planned_sysml_model_ingestion": {
            "requirements": ["FR-ING-02"],
            "outcome": "skipped",
        },
        "tests/unit/test_x.py::test_a": {"requirements": ["FR-ING-01"], "outcome": "passed"},
    }
    page = traceability.build(baseline, evidence, "run of 2026-12-01 20:00 UTC, local run")
    assert "Last test results: run of 2026-12-01 20:00 UTC, local run." in page
    assert row(page, "FR-ING-01").endswith("| Passed |")
    assert row(page, "FR-ING-02").endswith("| In progress |")
    assert row(page, "FR-ING-03").endswith("| No evidence |")
    assert row(page, "NFR-OPS-02").endswith("| Passed |")  # inspection: status written in the baseline


def test_without_evidence_test_results_are_not_invented(baseline):
    page = traceability.build(baseline, None, traceability.NO_RUN_LABEL)
    assert row(page, "FR-ING-01").endswith(f"| {traceability.NOT_RUN} |")
    assert "| OE1 | - | VAL-04 |" in page
    assert "[ADR-0010](adr/0010-llm-access-and-replay-mode.md)" in row(page, "NFR-OPS-02")


def test_translations_of_a_record_are_not_cited():
    cited = traceability.adr_citations(ROOT / "docs" / "adr")
    files = {file for records in cited.values() for _, file in records}
    assert files and not [file for file in files if file.endswith((".fr.md", ".es.md"))]
