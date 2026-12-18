"""Runner of the test cases of the GPCA case study on the executable reference model (decision T7-A).

Each test case of `data/gpca-xl/tests/test-cases.yaml` (batch 1 of plan step B3 and batch 2 of
plan step B4a included) has one scenario
here that follows its Given, When and Then on the model of `pump.py`. `execute` runs scenarios and returns a
computed result per test case: passed, failed with the check that failed, or not-run for a test case without a
scenario (for example one drafted by the copilot). `junit` writes the results as JUnit XML. A result is always
computed, never written by hand.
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
        p.drug,
        p.basal_rate if basal_rate is None else basal_rate,
        p.patient_bolus_rate,
        p.lockout_period,
        p.total_volume,
        p.total_duration,
        p.max_patient_boluses,
    )


def idle(p: Parameters, basal_rate=None) -> Pump:
    """A pump switched on, in IDLE mode, with a saved prescription."""
    unit = Pump(p)
    unit.power_on()
    unit.edit_prescription(prescription(p, basal_rate))
    return unit


def basal(p: Parameters, basal_rate=None) -> Pump:
    unit = idle(p, basal_rate)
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


def t13(p: Parameters) -> None:
    unit = basal(p)
    unit.reservoir_falls_to((p.low_reservoir_volume + p.empty_reservoir_volume) / 2)
    expect(pump.LOW_RESERVOIR in unit.alarms, "no high-priority low-reservoir notification")
    expect(unit.mode is Mode.BASAL, f"mode is {unit.mode.value}, not BASAL")


def t14(p: Parameters) -> None:
    unit = basal(p)
    unit.request_bolus()
    expect(unit.mode is Mode.PATIENT_BOLUS, f"mode is {unit.mode.value}, not PATIENT BOLUS")
    unit.reservoir_falls_to((p.low_reservoir_volume + p.empty_reservoir_volume) / 2)
    expect(unit.mode is Mode.BASAL, f"bolus not ended: mode {unit.mode.value}")
    unit.wait(p.lockout_period + 1)
    unit.request_bolus()
    expect(unit.mode is Mode.BASAL, f"request granted after a low reservoir: mode {unit.mode.value}")


def t15(p: Parameters) -> None:
    unit = basal(p)
    expect(unit.prescription.total_volume == p.volume_high, "the total volume is not the drug database maximum")
    unit.infuse((p.volume_high + 1) / p.basal_rate * 60)
    expect(unit.mode is Mode.PAUSED, f"mode is {unit.mode.value}, not PAUSED")
    expect(pump.OVER_INFUSION_VTBI in unit.alarms, "no high-priority over-infusion-VTBI alarm")


def t16(p: Parameters) -> None:
    unit = basal(p)
    unit.reverse_flow(p.reverse_delivery_continuous + pump.Fraction(1, 10))
    expect(unit.mode is Mode.PAUSED, f"mode is {unit.mode.value}, not PAUSED")
    expect(pump.REVERSE_DELIVERY in unit.alarms, "no high-priority reverse-delivery alarm")


def t17(p: Parameters) -> None:
    unit = basal(p)
    episode = p.reverse_delivery_continuous * pump.Fraction(9, 10)
    while unit.mode is Mode.BASAL and unit.reverse_total <= p.reverse_delivery_cumulative:
        unit.reverse_flow(episode)
        unit.forward_flow()
    expect(unit.reverse_total > p.reverse_delivery_cumulative, "the cumulative limit was not passed")
    expect(unit.mode is Mode.PAUSED, f"mode is {unit.mode.value}, not PAUSED")
    expect(pump.REVERSE_DELIVERY in unit.alarms, "no high-priority reverse-delivery alarm")


def t18(p: Parameters) -> None:
    unit = basal(p)
    minutes = p.total_volume / p.basal_rate * 60
    expect(minutes < p.total_duration, "the total duration comes first with these values")
    unit.infuse(minutes)
    expect(unit.mode is Mode.IDLE, f"mode is {unit.mode.value}, not IDLE")
    expect(pump.INFUSION_COMPLETE in unit.alarms, "no low-priority infusion-complete notification")


def t19(p: Parameters) -> None:
    rate = p.basal_rate / 2
    expect(rate * p.total_duration / 60 < p.total_volume, "the total volume comes first with these values")
    unit = basal(p, basal_rate=rate)
    unit.infuse(p.total_duration)
    expect(unit.mode is Mode.IDLE, f"mode is {unit.mode.value}, not IDLE")
    expect(pump.INFUSION_COMPLETE in unit.alarms, "no low-priority infusion-complete notification")


def t20(p: Parameters) -> None:
    unit = basal(p)
    unit.inhibit()
    expect(unit.mode is Mode.PAUSED, f"mode is {unit.mode.value}, not PAUSED")
    expect(
        pump.INFUSION_MANUALLY_INHIBITED in unit.alarms, "no medium-priority infusion-manually-inhibited notification"
    )


def t21(p: Parameters) -> None:
    unit = basal(p)
    unit.inhibit()
    unit.inhibit()
    expect(unit.mode is Mode.IDLE, f"mode is {unit.mode.value}, not IDLE")
    expect(pump.INFUSION_STOPPED_MANUALLY in unit.alarms, "no medium-priority infusion-stopped-manually notification")


def t22(p: Parameters) -> None:
    unit = basal(p)
    unit.infuse(p.lockout_period)
    expect(unit.volume_infused > 0, "no drug infused before the stop")
    unit.power_off()
    unit.power_on()
    expect(unit.mode is Mode.IDLE, f"mode is {unit.mode.value}, not IDLE")
    expect(unit.volume_infused == 0 and unit.infusion_duration == 0, "volume infused or duration not reset")


def t23(p: Parameters) -> None:
    unit = basal(p)
    unit.mechanism_error = -(p.max_flow_tolerance + pump.Fraction(1, 100))
    unit.monitor()
    expect(pump.UNDER_INFUSION in unit.alarms, "no under-infusion notification before the stop")
    unit.power_off()
    expect(unit.mode is Mode.OFF, f"mode is {unit.mode.value}, not OFF")
    expect(unit.alarms == [], f"notifications still active: {[alarm.name for alarm in unit.alarms]}")
    expect(unit.monitor() == 0, f"output flow rate is {float(unit.output_rate())} ml/hr after the stop")


def t24(p: Parameters) -> None:
    unit = Pump(p)
    unit.power_on()
    unit.start_infusion(p.reservoir_volume)
    expect(unit.mode is Mode.IDLE, f"mode is {unit.mode.value}, not IDLE")
    expect(unit.monitor() == 0, f"output flow rate is {float(unit.output_rate())} ml/hr without a prescription")


def completed(p: Parameters) -> Pump:
    unit = basal(p)
    unit.infuse(p.total_volume / p.basal_rate * 60)
    return unit


def t25(p: Parameters) -> None:
    unit = completed(p)
    expect(unit.mode is Mode.IDLE and unit.alarms == [pump.INFUSION_COMPLETE], "the infusion did not end as planned")
    unit.initiate()
    expect(unit.mode is Mode.BASAL, f"mode is {unit.mode.value}, not BASAL")
    expect(unit.volume_infused == 0 and unit.infusion_duration == 0, "volume infused or duration not reset")


def stopped_manually(p: Parameters) -> Pump:
    unit = basal(p)
    unit.infuse(p.lockout_period)
    unit.inhibit()
    unit.inhibit()
    return unit


def t26(p: Parameters) -> None:
    unit = stopped_manually(p)
    expect(unit.mode is Mode.IDLE and unit.infusion_inhibited, "the infusion is not inhibited in IDLE mode")
    unit.initiate()
    expect(unit.mode is Mode.PAUSED, f"mode is {unit.mode.value}, not PAUSED")
    expect(pump.INFUSION_INHIBITED in unit.alarms, "no medium-priority infusion-inhibited notification")
    expect(unit.volume_infused == 0 and unit.infusion_duration == 0, "volume infused or duration not reset")


def t27(p: Parameters) -> None:
    unit = after_a_bolus(p, p.lockout_period - 1)
    unit.request_bolus()
    expect(unit.mode is Mode.BASAL, f"request granted during the lockout period: mode {unit.mode.value}")
    expect(pump.FREQUENT_BOLUS_REQUESTS in unit.alarms, "no low-priority frequent-bolus-requests notification")


def t28(p: Parameters) -> None:
    unit = basal(p)
    unit.request_bolus()
    unit.request_bolus()
    expect(unit.mode is Mode.PATIENT_BOLUS, f"mode is {unit.mode.value}, not PATIENT BOLUS")
    expect(pump.FREQUENT_BOLUS_REQUESTS in unit.alarms, "no low-priority frequent-bolus-requests notification")


def t29(p: Parameters) -> None:
    unit = basal(p)
    for _ in range(p.max_patient_boluses):
        unit.wait(p.lockout_period + 1)
        unit.request_bolus()
        expect(unit.mode is Mode.PATIENT_BOLUS, f"bolus {unit.bolus_count + 1} refused: mode {unit.mode.value}")
        unit.end_bolus()
    unit.wait(p.lockout_period + 1)
    unit.request_bolus()
    expect(unit.mode is Mode.BASAL, f"request beyond the maximum granted: mode {unit.mode.value}")
    expect(pump.BOLUS_EXCEEDED in unit.alarms, "no medium-priority bolus-exceeded notification")
    expect(unit.bolus_inhibited, "the patient bolus is not inhibited")


def t30(p: Parameters) -> None:
    unit = basal(p)
    expect(not unit.infusion_inhibited and not unit.bolus_inhibited and unit.bolus_count == 0, "not a fresh BASAL")
    unit.request_bolus()
    expect(unit.mode is Mode.PATIENT_BOLUS, f"mode is {unit.mode.value}, not PATIENT BOLUS")


def t31(p: Parameters) -> None:
    unit = basal(p)
    unit.raise_alarm(pump.INFUSION_INHIBITED)
    expect(unit.mode is Mode.PAUSED, f"mode is {unit.mode.value}, not PAUSED")


def manually_paused(p: Parameters) -> Pump:
    unit = basal(p)
    unit.inhibit()
    return unit


def t32(p: Parameters) -> None:
    unit = manually_paused(p)
    unit.wait(p.max_paused_duration + 1)
    expect(pump.PAUSED_TIME in unit.alarms, "no low-priority paused-time notification")
    expect(unit.mode is Mode.PAUSED, f"mode is {unit.mode.value}, not PAUSED")


def t33(p: Parameters) -> None:
    unit = manually_paused(p)
    unit.wait(p.max_paused_duration)
    expect(pump.PAUSED_TIME not in unit.alarms, "paused-time notification raised at exactly the maximum")


def t34(p: Parameters) -> None:
    unit = manually_paused(p)
    unit.initiate()
    expect(unit.mode is Mode.PAUSED, f"mode is {unit.mode.value}, not PAUSED")


def t35(p: Parameters) -> None:
    unit = manually_paused(p)
    unit.cancel(pump.INFUSION_MANUALLY_INHIBITED)
    expect(not unit.infusion_inhibited, "the infusion is still inhibited after the cancellation")
    unit.initiate()
    expect(unit.mode is Mode.BASAL, f"mode is {unit.mode.value}, not BASAL")


V1 = (t01, t02, t03, t04, t05, t06, t07, t08, t09, t10, t11, t12)
BATCH_1 = (t13, t14, t15, t16, t17, t18, t19, t20, t21)
BATCH_2 = (t22, t23, t24, t25, t26, t27, t28, t29, t30, t31, t32, t33, t34, t35)
SCENARIOS: Mapping[str, Callable[[Parameters], None]] = {
    f"GPCA-T{number:02d}": scenario for number, scenario in enumerate(V1 + BATCH_1 + BATCH_2, start=1)
}


def execute(test_cases: Iterable[str], parameters: Parameters | None = None) -> dict[str, tuple[str, str]]:
    """Run the scenario of each test case; return its status (passed, failed, not-run) and reason."""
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
        else:
            results[test_case] = ("passed", "")
    return results


def junit(test_cases: list[Mapping], results: Mapping[str, tuple[str, str]]) -> str:
    """JUnit XML of the computed results, in the order of `test_cases` (no date: the file is reproducible)."""
    statuses = [results[case["id"]][0] for case in test_cases]
    counts = {
        "tests": str(len(test_cases)),
        "failures": str(statuses.count("failed")),
        "errors": "0",
        "skipped": str(statuses.count("not-run")),
    }
    root = ElementTree.Element("testsuites", {"name": "GPCA case study", **counts})
    suite = ElementTree.SubElement(root, "testsuite", {"name": "gpca", **counts})
    properties = ElementTree.SubElement(suite, "properties")
    for name, value in (
        ("computed_by", "python scripts/gpca_run_tests.py"),
        ("system_under_test", "data/gpca-xl/reference_model"),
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
        elif status == "not-run":
            ElementTree.SubElement(element, "skipped", {"message": reason})
    ElementTree.indent(root)
    header = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        "<!-- GPCA case study, computed results (decision T7-A): generated by python scripts/gpca_run_tests.py\n"
        "     from data/gpca-xl/tests/test-cases.yaml on data/gpca-xl/reference_model; do not edit by hand. -->\n"
    )
    return header + ElementTree.tostring(root, encoding="unicode") + "\n"
