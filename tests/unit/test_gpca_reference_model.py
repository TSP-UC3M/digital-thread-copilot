"""Unit tests of the executable reference model of the GPCA pump and of its runner (decision T7-A).

The model is the system under test of the 12 test cases of the case study; these tests check that it behaves as
the requirements say on both sides of each limit, that a broken model makes the right test case fail, and that
the committed JUnit XML file is the output of a new run (a result is computed, never written by hand).
"""

import importlib.util
import sys
import xml.etree.ElementTree as ElementTree
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
GPCA = ROOT / "data" / "gpca"


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


runner = load("gpca_reference_model_runner", GPCA / "reference_model" / "runner.py")
script = load("gpca_run_tests_script", ROOT / "scripts" / "gpca_run_tests.py")
pump = runner.pump
TEST_CASES = yaml.safe_load((GPCA / "tests" / "test-cases.yaml").read_text(encoding="utf-8"))["test_cases"]


@pytest.fixture
def parameters():
    return runner.Parameters.load()


def test_parameters_have_a_source_and_s1_values_are_those_of_s1(parameters):
    data = yaml.safe_load((GPCA / "reference_model" / "parameters.yaml").read_text(encoding="utf-8"))
    entries = [entry for section in ("constants", "prescription") for entry in data[section].values()]
    assert all(entry["source"] for entry in entries)
    assert parameters.max_flow_tolerance == Fraction(1, 5)  # ToleranceMax of S1: 20 %
    assert parameters.keep_vein_open_rate == Fraction(1, 10)  # FlowRate kvo of S1, default


def test_every_test_case_of_the_case_study_has_a_scenario():
    assert set(runner.SCENARIOS) == {case["id"] for case in TEST_CASES}


def test_the_12_test_cases_pass_on_the_reference_model():
    results = runner.execute([case["id"] for case in TEST_CASES])
    assert results == {case["id"]: ("passed", "") for case in TEST_CASES}


def test_a_flow_exactly_at_the_tolerance_raises_no_alarm_and_just_above_it_pauses(parameters):
    unit = runner.basal(parameters)
    unit.mechanism_error = parameters.max_flow_tolerance
    unit.monitor()
    assert unit.alarms == [] and unit.mode is pump.Mode.BASAL
    unit.mechanism_error += Fraction(1, 1000)
    unit.monitor()
    assert unit.mode is pump.Mode.PAUSED and unit.alarms == [pump.OVER_INFUSION]


def test_paused_mode_keeps_the_vein_open(parameters):
    unit = runner.basal(parameters)
    unit.reservoir_falls_to(Fraction(0))
    assert unit.mode is pump.Mode.PAUSED and unit.output_rate() == parameters.keep_vein_open_rate


def test_the_lockout_period_is_strict_at_its_end(parameters):
    unit = runner.after_a_bolus(parameters, parameters.lockout_period)
    unit.request_bolus()
    assert unit.mode is pump.Mode.BASAL


def test_cumulative_air_pauses_the_infusion(parameters):
    unit = runner.basal(parameters)
    for _ in range(11):
        unit.air_bubble(parameters.single_air_bubble_volume)
    assert unit.mode is pump.Mode.PAUSED and pump.AIR_EMBOLISM in unit.alarms


def test_a_prescription_within_the_drug_limits_is_saved(parameters):
    unit = pump.Pump(parameters)
    unit.power_on()
    assert unit.edit_prescription(runner.prescription(parameters))
    assert not unit.editable


def test_a_broken_model_makes_its_test_case_fail(parameters, monkeypatch):
    monkeypatch.setattr(pump.Pump, "request_bolus", lambda self: setattr(self, "mode", pump.Mode.PATIENT_BOLUS))
    status, reason = runner.execute(["GPCA-T06"], parameters)["GPCA-T06"]
    assert status == "failed" and "lockout period" in reason


def test_junit_records_failed_and_not_run_results():
    cases = TEST_CASES[:2] + [{"id": "GPCA-T99", "title": "Drafted", "verifies": ["GPCA-R10"]}]
    results = {"GPCA-T01": ("passed", ""), "GPCA-T02": ("failed", "flow"), "GPCA-T99": ("not-run", "none")}
    suite = ElementTree.fromstring(runner.junit(cases, results).split("-->\n", 1)[1])
    assert (suite.get("tests"), suite.get("failures"), suite.get("skipped")) == ("3", "1", "1")
    cases_xml = {case.get("name"): case for case in suite.iter("testcase")}
    assert cases_xml["GPCA-T02"].find("failure").get("message") == "flow"
    assert cases_xml["GPCA-T99"].find("skipped").get("message") == "none"


def test_the_committed_results_are_those_of_a_new_run(capsys):
    assert script.main(["--check"]) == 0
    assert "12 test cases: 12 passed, 0 failed, 0 not run" in capsys.readouterr().out


def test_the_script_writes_the_results_file(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(script, "RESULTS", tmp_path / "results.xml")
    monkeypatch.setattr(script, "ROOT", tmp_path)
    assert script.main([]) == 0
    assert script.main(["--check"]) == 0
    (tmp_path / "results.xml").write_text("edited by hand", encoding="utf-8")
    assert script.main(["--check"]) == 1


def raising(error: Exception):
    def scenario(parameters) -> None:
        raise error

    return scenario


def test_an_exception_of_a_scenario_gives_an_error_and_the_run_goes_on(monkeypatch):
    scenarios = dict(runner.SCENARIOS)
    scenarios["GPCA-T02"] = raising(ZeroDivisionError("division by zero"))
    scenarios["GPCA-T03"] = raising(KeyError("basal_rate"))
    monkeypatch.setattr(runner, "SCENARIOS", scenarios)
    results = runner.execute(["GPCA-T01", "GPCA-T02", "GPCA-T03", "GPCA-T04", "GPCA-T99"])
    assert results == {
        "GPCA-T01": ("passed", ""),
        "GPCA-T02": ("error", "ZeroDivisionError: division by zero"),
        "GPCA-T03": ("error", "KeyError: 'basal_rate'"),
        "GPCA-T04": ("passed", ""),
        "GPCA-T99": ("not-run", runner.NO_SCENARIO),
    }


def test_an_exception_without_a_message_gives_its_type_alone(monkeypatch):
    monkeypatch.setitem(runner.SCENARIOS, "GPCA-T05", raising(RuntimeError()))
    assert runner.execute(["GPCA-T05"])["GPCA-T05"] == ("error", "RuntimeError")


def test_a_failed_check_stays_a_failure_and_not_an_error(monkeypatch):
    monkeypatch.setitem(runner.SCENARIOS, "GPCA-T01", raising(runner.CheckFailed("mode is IDLE, not OFF")))
    assert runner.execute(["GPCA-T01"])["GPCA-T01"] == ("failed", "mode is IDLE, not OFF")


def test_junit_records_an_error_with_the_type_and_message_of_the_exception(monkeypatch):
    monkeypatch.setitem(runner.SCENARIOS, "GPCA-T02", raising(ValueError("negative volume")))
    cases = TEST_CASES[:3]
    results = runner.execute([case["id"] for case in cases])
    suite = ElementTree.fromstring(runner.junit(cases, results).split("-->\n", 1)[1])
    counts = ("tests", "failures", "errors", "skipped")
    assert tuple(suite.get(name) for name in counts) == ("3", "0", "1", "0")
    assert tuple(suite.find("testsuite").get(name) for name in counts) == ("3", "0", "1", "0")
    cases_xml = {case.get("name"): case for case in suite.iter("testcase")}
    error = cases_xml["GPCA-T02"].find("error")
    assert (error.get("type"), error.get("message")) == ("ValueError", "ValueError: negative volume")
    assert cases_xml["GPCA-T02"].find("failure") is None
    assert all(len(cases_xml[name].findall("error")) == 0 for name in ("GPCA-T01", "GPCA-T03"))
