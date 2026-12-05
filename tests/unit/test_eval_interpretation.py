"""Unit tests of the interpretation sections of the evaluation page (plan step I4).

Sensitivity analysis of precision (protocol, section 4, decision I2-SENS), size of the prompts with the
projection of scaling (decision I4-SCALE) and the generated discussion. The runs are the fictitious fixture
(tests/fixtures/eval/fictitious-runs.json) or small hand-written runs: invented values, never measurements.
"""

import copy
import importlib.util
import json
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("analysis", ROOT / "eval" / "analysis.py")
analysis = importlib.util.module_from_spec(spec)
spec.loader.exec_module(analysis)

FICTITIOUS = ROOT / "tests" / "fixtures" / "eval" / "fictitious-runs.json"
QUESTIONS = yaml.safe_load((ROOT / "eval" / "questions.yaml").read_text(encoding="utf-8"))["questions"]
SOURCE = "tests/fixtures/eval/fictitious-runs.json"


@pytest.fixture(scope="module")
def runs():
    return json.loads(FICTITIOUS.read_text(encoding="utf-8"))


def question(required, acceptable=()):
    return {"id": "Q01", "required": list(required), "acceptable": list(acceptable)}


def run(configuration, cited, neutral=(), calls=(), seconds=1.0):
    return {
        "configuration": configuration,
        "question": "Q01",
        "cited_ids_raw": list(cited),
        "neutral_ids": list(neutral),
        "usage": {"calls": [{"input_tokens": tokens} for tokens in calls]},
        "seconds": seconds,
    }


def test_precision_removes_neutral_identifiers_unless_required():
    # GPCA-ME02 is neutral and not required: removed. GPCA-R01 is required: kept even if neutral.
    value = analysis._precision(["GPCA-R01", "GPCA-ME02", "GPCA-T09"], ["GPCA-R01"], [], ["GPCA-ME02", "GPCA-R01"])
    assert value == pytest.approx(1 / 2)


def test_precision_of_an_answer_without_citation_is_zero():
    assert analysis._precision([], ["GPCA-R01"], [], []) == 0


def test_the_witness_rule_counts_the_result_of_a_required_or_acceptable_test_case():
    questions = [question(["GPCA-T01", "GPCA-R01"], ["GPCA-T02"])]
    cited = ["GPCA-T01", "GPCA-T01-RES", "GPCA-T02-RES", "GPCA-T03-RES", "GPCA-R01-RES"]
    witness = analysis.witness_precision([run(name, cited) for name in analysis.CONFIGURATIONS], questions)
    # Strict rule: 1 of 5. Witness rule: T01, T01-RES and T02-RES are acceptable; T03-RES is not (T03 is not
    # expected) and R01-RES is not (only a test case has a result).
    assert analysis._precision(cited, ["GPCA-T01", "GPCA-R01"], ["GPCA-T02"], []) == pytest.approx(1 / 5)
    assert witness == {name: pytest.approx(3 / 5) for name in analysis.CONFIGURATIONS}


def test_the_strict_rule_gives_again_the_stored_precision_of_every_measured_run():
    # The sensitivity analysis recomputes precision from the cited identifiers: without witnesses it must
    # give the value that eval/metrics.py stored for each run of the measurement.
    document = json.loads((ROOT / "eval" / "runs" / "measurement.json").read_text(encoding="utf-8"))
    by_id = {item["id"]: item for item in QUESTIONS}
    for item in document["runs"]:
        expected = by_id[item["question"]]
        value = analysis._precision(
            item["cited_ids_raw"], expected["required"], expected.get("acceptable", []), item.get("neutral_ids", [])
        )
        assert value == pytest.approx(item["precision_raw"]), (item["configuration"], item["question"])


def test_the_sensitivity_and_the_prompts_are_not_available_without_the_stored_fields(runs):
    page = analysis.render(runs, QUESTIONS, SOURCE)
    sensitivity = page.split("## Sensitivity analysis of precision")[1].split("\n## ")[0]
    scaling = page.split("## Size of the prompts and scaling")[1].split("\n## ")[0]
    assert "Not available: the run file does not store the cited identifiers." in sensitivity
    assert "Not available: the run file does not store the tokens of every model call." in scaling
    assert "## Discussion" in page


def test_the_sensitivity_never_changes_the_verdict(runs):
    document = copy.deepcopy(runs)
    for item in document["runs"]:
        item["cited_ids_raw"] = ["GPCA-T01-RES"]
        item["neutral_ids"] = []
    with_witness = analysis.render(document, QUESTIONS, SOURCE)
    without = analysis.render(runs, QUESTIONS, SOURCE)
    verdict = [line for line in without.splitlines() if line.startswith("**Decision on the hypothesis")]
    assert verdict == [line for line in with_witness.splitlines() if line.startswith("**Decision on the hypothesis")]


def test_prompt_sizes_take_the_largest_call_and_the_total_per_run():
    runs = [
        run("C", [], calls=[100, 300], seconds=2.0),
        run("C", [], calls=[200, 500], seconds=4.0),
        run("R2", [], calls=[1000], seconds=9.0),
    ]
    sizes = analysis.prompt_sizes(runs)
    assert sizes["C"] == analysis.Prompt(400, 500, 550, 3.0)
    assert sizes["R2"] == analysis.Prompt(1000, 1000, 1000, 9.0)
    assert "R1" not in sizes


def test_prompt_sizes_are_none_when_a_run_has_no_usage():
    assert analysis.prompt_sizes([run("C", [], calls=[100]), run("R2", [], calls=[])]) is None


def test_the_projection_divides_the_context_by_the_prompt_of_r2(runs):
    document = copy.deepcopy(runs)
    document["context_length"] = 10000
    for item in document["runs"]:
        tokens = 2000 if item["configuration"] == "R2" else 500
        item["usage"] = {"calls": [{"input_tokens": tokens}]}
    lines = analysis.scaling_section(document)
    text = "\n".join(lines)
    assert "2,000 tokens, 20.0 % of the context of the model (10,000 tokens)" in text
    assert "beyond about 5.0 times the case study" in text
    requirements = analysis.requirement_count()
    assert f"about {requirements * 5} requirements" in text
    assert "projection, not a result" in lines[0]


def test_no_projection_without_the_context_length(runs):
    document = copy.deepcopy(runs)
    document.pop("context_length", None)
    for item in document["runs"]:
        item["usage"] = {"calls": [{"input_tokens": 100}]}
    assert "Context length of the model not given: no projection." in analysis.scaling_section(document)


def test_the_discussion_names_every_threshold_not_met(runs):
    page = analysis.render(runs, QUESTIONS, SOURCE)
    failed = [
        line.split("|")[1].strip()
        for line in page.splitlines()
        if line.startswith(("| 1 |", "| 2 |", "| 3 |", "| 4 |")) and "| rejected" in line
    ]
    discussion = page.split("## Discussion")[1].split("\n## ")[0]
    for number in failed:
        assert f"threshold {number} (" in discussion
    if not failed:
        assert "Every threshold of the primary criterion is met." in discussion


def test_the_published_page_reports_the_sensitivity_and_the_projection():
    page = (ROOT / "docs" / "05-evaluation.md").read_text(encoding="utf-8")
    assert "| Configuration | Test results cited | Mean precision, strict rule |" in page
    assert "## Size of the prompts and scaling (projection, not a result)" in page
    assert "## Discussion" in page


def test_the_discussion_reports_counts_and_medians(runs):
    document = copy.deepcopy(runs)
    discussion = analysis.render(document, QUESTIONS, SOURCE).split("## Discussion")[1].split("\n## ")[0]
    r1 = [item for item in document["runs"] if item["configuration"] == "R1"]
    cited = sum(item["cited_raw"] for item in r1)
    wrong = sum(item["hallucinated_raw"] for item in r1)
    assert f"({wrong} of {cited} cited identifiers)" in discussion
    assert "(medians," in discussion


def test_the_setup_gives_the_context_length_of_the_model(runs):
    document = copy.deepcopy(runs)
    document["context_length"] = 24576
    assert "| Context length of the model (tokens) | 24,576 |" in analysis.render(document, QUESTIONS, SOURCE)


def test_the_projection_gives_the_range_of_the_two_corrections(runs):
    document = copy.deepcopy(runs)
    document["context_length"] = 10000
    sizes = {"C": 500, "R1": 200, "R2": 2000}
    for item in document["runs"]:
        output = 1000 if item["repetition"] == 1 else 400
        item["usage"] = {"calls": [{"input_tokens": sizes[item["configuration"]], "output_tokens": output}]}
    text = "\n".join(analysis.scaling_section(document))
    # Two of three repetitions answer with 400 tokens (median), one with 1000 (largest):
    # (10000 - 200 - 1000) / 1800 = 4.89 and (10000 - 200 - 400) / 1800 = 5.22.
    assert "(median 400, at most 1,000 output tokens), the factor is between 4.89 and 5.22." in text
    assert "upper bound" not in text
