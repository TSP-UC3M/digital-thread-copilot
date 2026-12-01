"""Placeholders of the must requirements of block H whose feature is not built yet (decision PAR-2).

Each test carries the identifier of its requirement and is skipped, so the verification matrix shows the
requirement as In progress and the gate of step F7 (`scripts/vcrm.py --fail-on coverage`) passes. The pull
request that builds the feature replaces the placeholder by real tests and deletes it here: group 06 for H1,
group 08 for H2 to H7, group 09 for H8.
A placeholder never passes.
"""

import pytest


@pytest.mark.req("FR-TOOL-01")
def test_planned_search_tool():
    pytest.skip("planned: step H1")


@pytest.mark.req("FR-TOOL-02")
def test_planned_trace_tool():
    pytest.skip("planned: step H1")


@pytest.mark.req("FR-TOOL-03")
def test_planned_impact_tool():
    pytest.skip("planned: step H1")


@pytest.mark.req("FR-TOOL-04")
def test_planned_test_results_tool():
    pytest.skip("planned: step H1")


@pytest.mark.req("FR-TOOL-05")
def test_planned_coverage_gaps_tool():
    pytest.skip("planned: step H1")


@pytest.mark.req("FR-AGT-02")
def test_planned_answers_cite_identifiers():
    pytest.skip("planned: step H2")


@pytest.mark.req("FR-GRD-01")
def test_planned_guardrail_blocks_unknown_identifier():
    pytest.skip("planned: step H3")


@pytest.mark.req("FR-GRD-02")
def test_planned_write_needs_confirmation():
    pytest.skip("planned: step H3")


@pytest.mark.req("FR-GRD-03")
def test_planned_no_supporting_artifact_reply():
    pytest.skip("planned: step H3")


@pytest.mark.req("FR-GRD-04")
def test_planned_write_is_logged():
    pytest.skip("planned: step H3")


@pytest.mark.req("NFR-SEC-02")
def test_planned_artifact_text_is_data():
    pytest.skip("planned: step H3")


@pytest.mark.req("FR-GEN-01")
def test_planned_draft_test_case_for_uncovered_requirement():
    pytest.skip("planned: step H4")


@pytest.mark.req("FR-GEN-04")
def test_planned_invalid_draft_is_not_proposed():
    pytest.skip("planned: step H4")


@pytest.mark.req("NFR-OPS-03")
def test_planned_demonstration_without_credential():
    pytest.skip("planned: step H7")


@pytest.mark.req("FR-UI-01")
def test_planned_web_chat_answers_with_identifier():
    pytest.skip("planned: step H8")
