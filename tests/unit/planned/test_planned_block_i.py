"""Placeholders of the must requirements of block I whose feature is not built yet (decision PAR-2).

Each test carries the identifier of its requirement and is skipped, so the verification matrix shows the
requirement as In progress and the gate of step F7 (`scripts/vcrm.py --fail-on coverage`) passes. The pull
request that builds the feature replaces the placeholder by real tests and deletes it here (group 10).
A placeholder never passes.
"""

import pytest


@pytest.mark.req("FR-EVAL-01")
def test_planned_metrics_for_three_configurations():
    pytest.skip("planned: step I2")
