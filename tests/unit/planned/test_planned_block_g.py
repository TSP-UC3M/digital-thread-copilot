"""Placeholders of the must requirements of block G whose feature is not built yet (decision PAR-2).

Each test carries the identifier of its requirement and is skipped, so the verification matrix shows the
requirement as In progress and the gate of step F7 (`scripts/vcrm.py --fail-on coverage`) passes. The pull
request that builds the feature replaces the placeholder by real tests and deletes it here (group 06).
A placeholder never passes.
"""

import pytest


@pytest.mark.req("FR-ING-02")
def test_planned_sysml_model_ingestion():
    pytest.skip("planned: step G2")


@pytest.mark.req("FR-ING-03")
def test_planned_test_cases_ingestion():
    pytest.skip("planned: step G3")
