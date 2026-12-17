"""Runner of the test cases of the GPCA case study on the executable reference model (decision T7-A).

Each test case of `data/gpca/tests/test-cases.yaml` has one scenario here that follows its Given, When and
Then on the model of `pump.py`. `execute` runs scenarios and returns a computed result per test case: passed,
failed with the check that failed, error with the type and message of any other exception raised by the
scenario (the run goes on with the next test case), or not-run for a test case without a scenario (for example
one drafted by the copilot). `junit` writes the results as JUnit XML. A result is always computed, never written
by hand.
"""

import importlib.util
import sys
import xml.etree.ElementTree as ElementTree
from collections.abc import Callable, Iterable, Mapping
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"gpca_reference_model_{name}", HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


pump = _load("pump")
Mode, Parameters, Prescription, Pump = pump.Mode, pump.Parameters, pump.Prescription, pump.Pump
NO_SCENARIO = "no executable scenario for this test case in the reference model"


class CheckFailed(AssertionError):
    """A check of the Then part of a test case does not hold on the model."""


def expect(condition: bool, message: str) -> None:
    if not condition:
        raise CheckFailed(message)


def prescription(p: Parameters, basal_rate=None) -> Prescription:
    return Prescription(
        p.drug, p.basal_rate if basal_rate is None else basal_rate, p.patient_bolus_rate, p.lockout_period
    )


def idle(p: Parameters) -> Pump:
    """A pump switched on, in IDLE mode, with a saved prescription."""
    unit = Pump(p)
    unit.power_on()
    unit.edit_prescription(prescription(p))
    return unit


def basal(p: Parameters) -> Pump:
    unit = idle(p)
    unit.start_infusion(p.reservoir_volume)
    return unit


def within_tolerance(unit: Pump, rate) -> bool:
    return abs(unit.monitor() - rate) <= rate * unit.parameters.max_flow_tolerance


def t01(p: Parameters) -> None:
    unit = Pump(p)
    unit.wait(1)
    expect(unit.mode is Mode.OFF, f"mode is {unit.mode.value}, not OFF")
    expect(unit.monitor() == 0, f"output flow rate is {float(unit.output_rate())} ml/hr in OFF mode")


def t02(p: Parameters) -> None:
    unit = idle(p)
    unit.wait(1)
    expect(unit.mode is Mode.IDLE, f"mode is {unit.mode.value}, not IDLE")
    expect(unit.monitor() == 0, f"output flow rate is {float(unit.output_rate())} ml/hr in IDLE mode")


def t03(p: Parameters) -> None:
    unit = basal(p)
    expect(unit.mode is Mode.BASAL, f"mode is {unit.mode.value}, not BASAL")
    expect(within_tolerance(unit, p.basal_rate), "basal output flow rate outside the maximum flow tolerance")


def t04(p: Parameters) -> None:
    unit = basal(p)
    unit.mechanism_error = p.max_flow_tolerance
    unit.monitor()
    expect(pump.OVER_INFUSION not in unit.alarms, "over-infusion alarm raised at exactly the tolerance")
    expect(unit.mode is Mode.BASAL, f"mode is {unit.mode.value}, not BASAL")


def t05(p: Parameters) -> None:
    unit = basal(p)
    unit.request_bolus()
    expect(unit.mode is Mode.PATIENT_BOLUS, f"mode is {unit.mode.value}, not PATIENT BOLUS")
    expect(within_tolerance(unit, p.patient_bolus_rate), "bolus output flow rate outside the maximum flow tolerance")


def after_a_bolus(p: Parameters, minutes) -> Pump:
    unit = basal(p)
    unit.request_bolus()
    unit.end_bolus()
    unit.wait(minutes)
    return unit


def t06(p: Parameters) -> None:
    unit = after_a_bolus(p, p.lockout_period - 1)
    unit.request_bolus()
    expect(unit.mode is Mode.BASAL, f"request granted during the lockout period: mode {unit.mode.value}")


def t07(p: Parameters) -> None:
    unit = after_a_bolus(p, p.lockout_period + 1)
    unit.request_bolus()
    expect(unit.mode is Mode.PATIENT_BOLUS, f"request refused after the lockout period: mode {unit.mode.value}")
    expect(within_tolerance(unit, p.patient_bolus_rate), "bolus output flow rate outside the maximum flow tolerance")


def t08(p: Parameters) -> None:
    unit = basal(p)
    unit.mechanism_error = p.max_flow_tolerance + pump.Fraction(1, 100)
    unit.monitor()
    expect(unit.mode is Mode.PAUSED, f"mode is {unit.mode.value}, not PAUSED")
    expect(pump.OVER_INFUSION in unit.alarms, "no high-priority over-infusion alarm")


def t09(p: Parameters) -> None:
    unit = basal(p)
    unit.mechanism_error = -(p.max_flow_tolerance + pump.Fraction(1, 100))
    unit.monitor()
    expect(pump.UNDER_INFUSION in unit.alarms, "no medium-priority under-infusion notification")
    expect(unit.mode is Mode.BASAL, f"mode is {unit.mode.value}, not BASAL")


def t10(p: Parameters) -> None:
    unit = basal(p)
    unit.reservoir_falls_to(p.empty_reservoir_volume - pump.Fraction(1, 10))
    expect(unit.mode is Mode.PAUSED, f"mode is {unit.mode.value}, not PAUSED")
    expect(pump.EMPTY_RESERVOIR in unit.alarms, "no high-priority empty-reservoir alarm")


def t11(p: Parameters) -> None:
    unit = basal(p)
    unit.air_bubble(p.single_air_bubble_volume + pump.Fraction(1, 100))
    expect(unit.mode is Mode.PAUSED, f"mode is {unit.mode.value}, not PAUSED")
    expect(pump.AIR_EMBOLISM in unit.alarms, "no high-priority air-embolism alarm")


def t12(p: Parameters) -> None:
    unit = Pump(p)
    unit.power_on()
    saved = unit.edit_prescription(prescription(p, basal_rate=p.basal_rate_high + 1))
    expect(not saved and unit.prescription is None, "prescription above the drug database limit was saved")
    expect(unit.editable, "the values cannot be edited again")
    expect(unit.mode is Mode.IDLE, f"mode is {unit.mode.value}, not IDLE")


SCENARIOS: Mapping[str, Callable[[Parameters], None]] = {
    f"GPCA-T{number:02d}": scenario
    for number, scenario in enumerate((t01, t02, t03, t04, t05, t06, t07, t08, t09, t10, t11, t12), start=1)
}


def execute(test_cases: Iterable[str], parameters: Parameters | None = None) -> dict[str, tuple[str, str]]:
    """Run the scenario of each test case; return its status (passed, failed, error, not-run) and reason.

    A check that does not hold gives `failed`; any other exception of a scenario gives `error` with the type and
    message of the exception, and the run goes on with the next test case.
    """
    p = parameters or Parameters.load()
    results = {}
    for test_case in test_cases:
        scenario = SCENARIOS.get(test_case)
        if scenario is None:
            results[test_case] = ("not-run", NO_SCENARIO)
            continue
        try:
            scenario(p)
        except CheckFailed as error:
            results[test_case] = ("failed", str(error))
        except Exception as error:  # any other exception: an error result, and the run goes on
            results[test_case] = ("error", f"{type(error).__name__}: {error}".removesuffix(": "))
        else:
            results[test_case] = ("passed", "")
    return results


def junit(test_cases: list[Mapping], results: Mapping[str, tuple[str, str]]) -> str:
    """JUnit XML of the computed results, in the order of `test_cases` (no date: the file is reproducible)."""
    statuses = [results[case["id"]][0] for case in test_cases]
    counts = {
        "tests": str(len(test_cases)),
        "failures": str(statuses.count("failed")),
        "errors": str(statuses.count("error")),
        "skipped": str(statuses.count("not-run")),
    }
    root = ElementTree.Element("testsuites", {"name": "GPCA case study", **counts})
    suite = ElementTree.SubElement(root, "testsuite", {"name": "gpca", **counts})
    properties = ElementTree.SubElement(suite, "properties")
    for name, value in (
        ("computed_by", "python scripts/gpca_run_tests.py"),
        ("system_under_test", "data/gpca/reference_model"),
        ("decision", "T7-A"),
    ):
        ElementTree.SubElement(properties, "property", {"name": name, "value": value})
    for case in test_cases:
        status, reason = results[case["id"]]
        element = ElementTree.SubElement(suite, "testcase", {"classname": "gpca", "name": case["id"], "time": "0"})
        case_properties = ElementTree.SubElement(element, "properties")
        ElementTree.SubElement(case_properties, "property", {"name": "title", "value": case["title"]})
        ElementTree.SubElement(case_properties, "property", {"name": "verifies", "value": " ".join(case["verifies"])})
        if status == "failed":
            ElementTree.SubElement(element, "failure", {"message": reason})
        elif status == "error":
            ElementTree.SubElement(element, "error", {"message": reason, "type": reason.split(": ", 1)[0]})
        elif status == "not-run":
            ElementTree.SubElement(element, "skipped", {"message": reason})
    ElementTree.indent(root)
    header = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        "<!-- GPCA case study, computed results (decision T7-A): generated by python scripts/gpca_run_tests.py\n"
        "     from data/gpca/tests/test-cases.yaml on data/gpca/reference_model; do not edit by hand. -->\n"
    )
    return header + ElementTree.tostring(root, encoding="unicode") + "\n"
