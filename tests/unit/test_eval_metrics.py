"""Unit tests of the metrics of the evaluation (plan step I2, FR-EVAL-01; docs/evaluation-protocol.md section 4).

Each metric is checked on a hand-computed example, with the conventions of the protocol for an empty answer, an
identifier that does not exist in the graph, acceptable identifiers and the fixed reply.
"""

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("eval_metrics", ROOT / "eval" / "metrics.py")
metrics = importlib.util.module_from_spec(spec)
spec.loader.exec_module(metrics)

GRAPH = {"GPCA-R01", "GPCA-R02", "GPCA-ME02", "GPCA-T01", "GPCA-T02"}


@pytest.mark.req("FR-EVAL-01")
def test_recall_counts_the_required_identifiers_cited():
    # Q = {R01, R02, ME02}; C cites R01 and ME02: 2 of 3.
    assert metrics.recall(["GPCA-R01", "GPCA-ME02", "GPCA-T01"], ["GPCA-R01", "GPCA-R02", "GPCA-ME02"]) == 2 / 3


@pytest.mark.req("FR-EVAL-01")
def test_precision_counts_acceptable_identifiers_as_correct():
    # C = {R01, ME02, T01}; Q = {R01}; A = {ME02}: 2 of the 3 cited are required or acceptable.
    assert metrics.precision(["GPCA-R01", "GPCA-ME02", "GPCA-T01"], ["GPCA-R01"], ["GPCA-ME02"]) == 2 / 3


@pytest.mark.req("FR-EVAL-01")
def test_hallucination_rate_counts_identifiers_outside_the_graph():
    # C = {R01, R99, T77, T01}: R99 and T77 do not exist: 2 of 4.
    cited = ["GPCA-R01", "GPCA-R99", "GPCA-T77", "GPCA-T01"]
    assert metrics.hallucinated(cited, GRAPH) == 2
    assert metrics.hallucination_rate(cited, GRAPH) == 0.5


@pytest.mark.req("FR-EVAL-01")
def test_an_empty_answer_has_recall_and_precision_0_and_no_hallucination():
    # The fixed reply "no supporting artifact" cites nothing: C is empty.
    assert metrics.score([], ["GPCA-T01"], [], GRAPH) == metrics.Scores(0.0, 0.0, 0, 0)
    assert metrics.hallucination_rate([], GRAPH) == 0.0


def test_a_repeated_identifier_counts_once():
    assert metrics.score(["GPCA-T01", "GPCA-T01"], ["GPCA-T01"], [], GRAPH) == metrics.Scores(1.0, 1.0, 1, 0)


def test_a_question_without_required_identifier_is_refused():
    with pytest.raises(ValueError, match="at least one required"):
        metrics.recall(["GPCA-T01"], [])


@pytest.mark.req("FR-EVAL-01")
def test_an_identifier_of_the_question_is_neutral_unless_required():
    # Q01 "Which test cases check GPCA-R01?": Q = {T01}. The answer cites R01 (in the question) and T01.
    assert metrics.score(["GPCA-R01", "GPCA-T01"], ["GPCA-T01"], [], GRAPH, neutral=["GPCA-R01"]) == metrics.Scores(
        1.0, 1.0, 1, 0
    )
    # Without the rule, R01 is an error: precision 1 of 2.
    assert metrics.score(["GPCA-R01", "GPCA-T01"], ["GPCA-T01"], [], GRAPH).precision == 0.5
    # A neutral identifier that is required still counts.
    assert metrics.score(["GPCA-R01"], ["GPCA-R01"], [], GRAPH, neutral=["GPCA-R01"]) == metrics.Scores(1.0, 1.0, 1, 0)
    # An answer that only repeats the question cites nothing that counts.
    assert metrics.score(["GPCA-R01"], ["GPCA-T01"], [], GRAPH, neutral=["GPCA-R01"]) == metrics.Scores(0.0, 0.0, 0, 0)
