"""Runner of the test cases of the car case study on the executable reference model (decision T7-A).

Each test case of `data/car/tests/test-cases.yaml` has one scenario here that follows its Given, When and Then on
the model of `car.py`. `execute` runs scenarios and returns a computed result per test case: passed, failed with
the check that failed, or not-run for a test case without a scenario (for example one drafted by the copilot).
`junit` writes the results as JUnit XML. A result is always computed, never written by hand.
"""

import importlib.util
import sys
import xml.etree.ElementTree as ElementTree
from collections.abc import Callable, Iterable, Mapping
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str):
    spec = importlib.util.spec_from_file_location(f"car_reference_model_{name}", HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


car = _load("car")
Car, load_parameters = car.Car, car.load_parameters
NO_KEY, KEY_INSERTED, IGNITION_ON = car.NO_KEY, car.KEY_INSERTED, car.IGNITION_ON
LEFT, RIGHT = ("engaged", "left"), ("engaged", "right")
TIP_LEFT, TIP_RIGHT = ("tip", "left"), ("tip", "right")
NIGHT = 100
NO_SCENARIO = "no executable scenario for this test case in the reference model"


class CheckFailed(AssertionError):
    """A check of the Then part of a test case does not hold on the model."""


def expect(condition: bool, message: str) -> None:
    if not condition:
        raise CheckFailed(message)


def expect_lamps(unit, moment: str, **levels) -> None:
    """Compare lamp levels in percent; `low_beam_left=50` is the lamp "low beam left", `low_beam=50` both sides."""
    lamps = unit.lamps
    for name, level in levels.items():
        label = name.replace("_", " ")
        for lamp in [label] if label in lamps else [f"{label} left", f"{label} right"]:
            expect(lamps[lamp] == level, f"{lamp} at {float(lamps[lamp]):g} % {moment}, not {level} %")


def expect_cycles(unit, sides: str, count: int, bright: int = 500) -> None:
    """From the start of a cycle, check `count` cycles of 1 second on the sides and dark lamps on the others."""
    for number in range(1, count + 1):
        moment = 0
        for offset, level in ((0, 100), (bright - 1, 100), (bright + 1, 0), (999, 0)):
            unit.wait(offset - moment)
            moment = offset
            levels = {f"indicator_{side}": level if sides in (side, "both") else 0 for side in car.SIDES}
            expect_lamps(unit, f"in cycle {number}", **levels)
        unit.wait(1)


def expect_dark(unit, seconds: int = 2) -> None:
    for _ in range(seconds * 4):
        expect_lamps(unit, "after the flashing", indicator=0)
        unit.wait(250)


def driving(p, **signals):
    """A car with its ignition on, in daylight unless the signals say otherwise."""
    unit = Car(p, **{name: value for name, value in signals.items() if name in ("market", "armored")})
    unit.set(**signals)
    unit.set(key=IGNITION_ON)
    return unit


def t01(p) -> None:
    unit = driving(p)
    unit.set(arm_vertical=LEFT)
    expect_cycles(unit, "left", 5)


def t02(p) -> None:
    unit = Car(p, key=KEY_INSERTED)
    unit.set(arm_vertical=LEFT)
    expect_dark(unit)


def tip(unit, position, milliseconds: int) -> None:
    unit.set(arm_vertical=position)
    unit.wait(milliseconds)
    unit.set(arm_vertical=None)


def to_next_cycle(unit) -> None:
    unit.wait(unit.cycle.start + 1000 - unit.now)


def t03(p) -> None:
    unit = driving(p)
    tip(unit, TIP_LEFT, 200)
    expect_lamps(unit, "after 0.2 seconds", indicator_left=100, indicator_right=0)
    to_next_cycle(unit)
    expect_cycles(unit, "left", 2)
    expect_dark(unit)


def tipped_left(p, wait: int, **signals):
    unit = driving(p, **signals)
    tip(unit, TIP_LEFT, 200)
    unit.wait(wait - 200)
    return unit


def t04(p) -> None:
    unit = tipped_left(p, 700)
    unit.set(arm_vertical=TIP_RIGHT)
    expect_lamps(unit, "when the right side is asked for", indicator=0)
    to_next_cycle(unit)
    expect_cycles(unit, "right", 1)


def t05(p) -> None:
    unit = tipped_left(p, 800)
    unit.set(hazard_switch=True)
    expect_lamps(unit, "before the end of the cycle", indicator=0)
    to_next_cycle(unit)
    expect_cycles(unit, "both", 4)


def t06(p) -> None:
    unit = driving(p)
    unit.set(arm_vertical=TIP_LEFT)
    expect_cycles(unit, "left", 4)
    unit.wait(200)
    unit.set(arm_vertical=None)
    expect_lamps(unit, "when the arm is back", indicator_left=100, indicator_right=0)
    to_next_cycle(unit)
    expect_dark(unit)


def t07(p) -> None:
    unit = driving(p)
    unit.set(arm_vertical=TIP_RIGHT)
    expect_cycles(unit, "right", 1)
    unit.wait(800)
    unit.set(arm_vertical=None)
    to_next_cycle(unit)
    expect_dark(unit)


def blinking_right_in_daytime_light(p, market: str):
    unit = driving(p, daytime_light=True, market=market)
    expect_lamps(unit, "before the blinking", low_beam=100)
    unit.set(arm_vertical=RIGHT)
    return unit


def t08(p) -> None:
    unit = blinking_right_in_daytime_light(p, car.USA)
    for moment, level in (("in the bright part", 100), ("in the dark part", 0)):
        expect_lamps(unit, moment, indicator_right=level, indicator_left=0, low_beam_right=50, low_beam_left=100)
        unit.wait(500)


def t09(p) -> None:
    unit = blinking_right_in_daytime_light(p, car.EU)
    for moment, level in (("in the bright part", 100), ("in the dark part", 0)):
        expect_lamps(unit, moment, indicator_right=level, low_beam=100)
        unit.wait(500)


def t10(p) -> None:
    unit = tipped_left(p, 2700)
    tip(unit, TIP_LEFT, 100)
    expect_lamps(unit, "in the dark part of the third cycle", indicator=0)
    to_next_cycle(unit)
    expect_cycles(unit, "left", 3)
    expect_dark(unit)


def t11(p) -> None:
    unit = Car(p, key=KEY_INSERTED)
    unit.set(hazard_switch=True)
    expect_cycles(unit, "both", 3)


def t12(p) -> None:
    unit = Car(p, key=NO_KEY)
    unit.set(hazard_switch=True)
    expect_cycles(unit, "both", 3, bright=333)


def t13(p) -> None:
    unit = driving(p)
    unit.set(arm_vertical=LEFT)
    unit.wait(200)
    unit.set(arm_vertical=RIGHT)
    expect_lamps(unit, "when the right side is asked for", indicator_left=100, indicator_right=0)
    unit.wait(299)
    expect_lamps(unit, "at the end of the bright part", indicator_left=100, indicator_right=0)
    unit.wait(499)
    expect_lamps(unit, "in the dark part", indicator=0)
    to_next_cycle(unit)
    expect_cycles(unit, "right", 2)


def t14(p) -> None:
    unit = driving(p)
    unit.set(hazard_switch=True, arm_vertical=LEFT)
    expect_cycles(unit, "both", 1)
    unit.set(hazard_switch=False)
    to_next_cycle(unit)
    expect_cycles(unit, "left", 2)


def t15(p) -> None:
    unit = driving(p)
    unit.set(hazard_switch=True)
    unit.wait(300)
    tip(unit, TIP_RIGHT, 100)
    unit.set(hazard_switch=False)
    expect_lamps(unit, "in the bright part", indicator=100)
    to_next_cycle(unit)
    expect_dark(unit)


def t16(p) -> None:
    unit = driving(p, light_switch=car.AUTO)
    expect_lamps(unit, "before", low_beam=0)
    unit.set(light_switch=car.ON)
    expect_lamps(unit, "with the switch in On", low_beam=100)


def t17(p) -> None:
    unit = driving(p, light_switch=car.ON)
    expect_lamps(unit, "with the ignition on", low_beam=100)
    unit.set(key=KEY_INSERTED)
    expect_lamps(unit, "with the ignition off", low_beam=0)


def t18(p) -> None:
    unit = Car(p, key=KEY_INSERTED, light_switch=car.AUTO)
    unit.set(light_switch=car.ON)
    expect_lamps(unit, "with the switch turned to On", low_beam=50)


def night_drive(p, **signals):
    return driving(p, brightness=NIGHT, light_switch=car.AUTO, ambient_light=True, **signals)


def t19(p) -> None:
    unit = night_drive(p)
    unit.set(key=KEY_INSERTED)
    unit.wait(1000)
    unit.set(light_switch=car.ON)
    expect_lamps(unit, "during the ambient light", low_beam=100)
    unit.wait(28999)
    expect_lamps(unit, "just before 30 seconds", low_beam=100)
    unit.wait(1)
    expect_lamps(unit, "after 30 seconds", low_beam=50)


def t20(p) -> None:
    unit = driving(p, daytime_light=True)
    unit.set(key=KEY_INSERTED)
    expect_lamps(unit, "with the key turned back", low_beam=100)
    unit.set(light_switch=car.AUTO)
    unit.set(light_switch=car.ON)
    expect_lamps(unit, "with the switch turned to On", low_beam=50)


def t21(p) -> None:
    unit = driving(p, daytime_light=True, light_switch=car.ON)
    unit.set(key=KEY_INSERTED)
    expect_lamps(unit, "with the key turned back", low_beam=100)
    unit.set(light_switch=car.AUTO)
    expect_lamps(unit, "with the switch turned to Auto", low_beam=0)


def t22(p) -> None:
    unit = Car(p, daytime_light=True)
    unit.set(key=KEY_INSERTED)
    expect_lamps(unit, "before the start of the engine", low_beam=0)
    for key, level in ((IGNITION_ON, 100), (KEY_INSERTED, 100), (NO_KEY, 0)):
        unit.set(key=key)
        unit.wait(60000)
        expect_lamps(unit, f"with the state {key}", low_beam=level)


def t23(p) -> None:
    unit = night_drive(p, daytime_light=True)
    unit.set(key=NO_KEY)
    unit.wait(20000)
    unit.set(brightness=500)
    unit.wait(9999)
    expect_lamps(unit, "just before 30 seconds", low_beam=100)
    unit.wait(1)
    expect_lamps(unit, "after 30 seconds", low_beam=0)


def t24(p) -> None:
    unit = driving(p, light_switch=car.AUTO)
    unit.set(brightness=200)
    expect_lamps(unit, "at 200 lx", low_beam=0)
    unit.set(brightness=199)
    expect_lamps(unit, "at 199 lx", low_beam=100)


def t25(p) -> None:
    unit = driving(p, light_switch=car.AUTO)
    unit.set(brightness=199)
    for brightness, level in ((251, 100), (199, 100), (251, 0)):
        unit.wait(1000)
        unit.set(brightness=brightness)
        expect_lamps(unit, f"after {unit.now} milliseconds", low_beam=level)


def t26(p) -> None:
    unit = night_drive(p)
    unit.set(key=KEY_INSERTED)
    unit.wait(15000)
    unit.set(doors_closed=False)
    unit.wait(25000)
    unit.set(key=NO_KEY)
    unit.wait(25000)
    unit.set(doors_closed=True)
    unit.wait(29000)
    expect_lamps(unit, "29 seconds after the door is closed", low_beam=100)
    unit.wait(1000)
    expect_lamps(unit, "30 seconds after the door is closed", low_beam=0)


def t27(p) -> None:
    unit = driving(p, light_switch=car.ON, ambient_light=True)
    expect_lamps(unit, "with the ignition on", low_beam=100)
    unit.set(key=NO_KEY)
    expect_lamps(unit, "with the ignition off", low_beam=0)


def t28(p) -> None:
    unit = driving(p, light_switch=car.AUTO)
    expect_lamps(unit, "before", tail=0)
    unit.set(light_switch=car.ON)
    expect_lamps(unit, "with the low beam headlights", low_beam=100, tail=100)


def t29(p) -> None:
    unit = driving(p)
    unit.set(arm_horizontal="pulled")
    expect(unit.high_beam is not None, "the high beam headlights are off")
    expect_lamps(unit, "with the flasher", low_beam=0, tail=100)
    unit.set(arm_horizontal="neutral")
    expect_lamps(unit, "after the flasher", tail=0)


def t30(p) -> None:
    unit = driving(p, light_switch=car.ON, market=car.CANADA)
    unit.set(arm_vertical=LEFT)
    for moment, level in (("in the bright part", 100), ("in the dark part", 0)):
        expect_lamps(unit, moment, indicator_left=level, tail_left=level, tail_right=100)
        unit.wait(500)


def slow_turn(p, side, speed: int = 9, **signals):
    unit = driving(p, light_switch=car.ON, speed=Fraction(speed), **signals)
    unit.set(arm_vertical=side)
    return unit


def t31(p) -> None:
    expect_lamps(slow_turn(p, RIGHT), "at 9 km/h", cornering_right=100, cornering_left=0)


def t32(p) -> None:
    expect_lamps(slow_turn(p, RIGHT, speed=10), "at 10 km/h", cornering=0)


def t33(p) -> None:
    unit = slow_turn(p, LEFT)
    unit.wait(200)
    unit.set(arm_vertical=None)
    to_next_cycle(unit)
    for milliseconds, level in ((5000, 100), (500, 50), (500, 0)):
        unit.wait(milliseconds)
        expect_lamps(unit, f"{unit.now} milliseconds after the start", cornering_left=level, cornering_right=0)


def t34(p) -> None:
    unit = slow_turn(p, LEFT, armored=True, darkness_switch=True)
    expect_lamps(unit, "in darkness mode", low_beam=100, cornering=0)


def t35(p) -> None:
    unit = driving(p)
    expect_lamps(unit, "before", cornering=0)
    unit.set(reverse_gear=True)
    expect_lamps(unit, "with the reverse gear", cornering=100)


def parked(p, side, **signals):
    unit = Car(p, light_switch=car.ON, **signals)
    unit.set(arm_vertical=side)
    return unit


def t36(p) -> None:
    unit = parked(p, LEFT)
    expect_lamps(unit, "when parked", low_beam_left=10, tail_left=10, low_beam_right=0, tail_right=0)


def t37(p) -> None:
    unit = driving(p, light_switch=car.ON, brightness=NIGHT, ambient_light=True)
    unit.set(key=NO_KEY)
    unit.set(arm_vertical=RIGHT)
    expect_lamps(unit, "during the ambient light", low_beam=100)
    unit.wait(30000)
    expect_lamps(unit, "after the ambient light", low_beam_right=10, tail_right=10, low_beam_left=0, tail_left=0)


def expect_high_beam(unit, moment: str, distance=None, strength=None) -> None:
    expect(unit.high_beam is not None, f"the high beam headlights are off {moment}")
    found = unit.high_beam
    expect(distance is None or found[0] == distance, f"distance {float(found[0]):g} m {moment}, not {distance} m")
    expect(strength is None or found[1] == strength, f"strength {float(found[1]):g} % {moment}, not {strength} %")


def t38(p) -> None:
    unit = driving(p, light_switch=car.ON)
    expect(unit.high_beam is None, "the high beam headlights are on before the pull")
    unit.set(arm_horizontal="pulled")
    unit.wait(1000)
    expect_high_beam(unit, "while the arm is pulled")
    unit.set(arm_horizontal="neutral")
    expect(unit.high_beam is None, "the high beam headlights stay on after the pull")


def t39(p) -> None:
    unit = driving(p)
    unit.set(arm_horizontal="pushed")
    expect(unit.high_beam is None, "the high beam headlights are on with the switch in Off")
    unit.set(light_switch=car.ON)
    expect_high_beam(unit, "with the switch in On", 220, 100)
    unit.set(arm_horizontal="neutral")
    expect(unit.high_beam is None, "the high beam headlights stay on with the arm in neutral position")


def adaptive(p, speed, **signals):
    """The adaptive high beam lights the road, 2 seconds after its activation."""
    unit = driving(p, light_switch=car.AUTO, brightness=NIGHT, speed=Fraction(speed), **signals)
    unit.set(arm_horizontal="pushed")
    unit.wait(2000)
    return unit


def t40(p) -> None:
    unit = adaptive(p, 20)
    unit.set(speed=Fraction(30))
    unit.wait(2000)
    expect(unit.high_beam_mode == "adaptive", "the adaptive high beam is not active")
    expect_high_beam(unit, "at 30 km/h", strength=0)


def t41(p) -> None:
    unit = adaptive(p, 30)
    unit.set(speed=Fraction(301, 10))
    unit.wait(2000)
    distance, strength = unit.high_beam
    expect(round(strength) == 30, f"strength {float(strength):g} % after 2 seconds, not 30 %")
    expect(distance >= 100, f"distance {float(distance):g} m after 2 seconds, less than 100 m")


def t42(p) -> None:
    unit = adaptive(p, Fraction(301, 10))
    unit.set(speed=Fraction(100))
    unit.wait(2000)
    distance, strength = unit.high_beam
    expect(round(strength) == 84, f"strength {float(strength):g} % after 2 seconds, not 84 %")
    expect(140 <= distance <= 160, f"distance {float(distance):g} m after 2 seconds, not between 140 m and 160 m")


def t43(p) -> None:
    unit = adaptive(p, 100)
    unit.set(oncoming_vehicle=True)
    unit.wait(500)
    expect_high_beam(unit, "0.5 seconds after the detection", 65, 30)


def t44(p) -> None:
    unit = adaptive(p, 100)
    before = unit.high_beam
    unit.set(oncoming_vehicle=True)
    unit.wait(1000)
    expect_high_beam(unit, "with the oncoming vehicle", 65, 30)
    unit.set(oncoming_vehicle=False)
    unit.wait(2000)
    expect(unit.high_beam == before, "the illumination is not restored after 2 seconds")


def t45(p) -> None:
    unit = driving(p, speed=Fraction(100))
    unit.pull_cruise_lever()
    unit.set(speed=Fraction(60), light_switch=car.AUTO, brightness=NIGHT, arm_horizontal="pushed")
    unit.wait(2000)
    expect(unit.target_speed == 100, f"target speed {unit.target_speed} km/h, not 100 km/h")
    at_60, at_100 = (adaptive(p, speed).high_beam[0] for speed in (60, 100))
    expect(at_60 != at_100, "the curve gives the same distance at 60 km/h and 100 km/h")
    expect_high_beam(unit, "at 60 km/h with a target speed of 100 km/h", at_100)


def t46(p) -> None:
    unit = adaptive(p, 100)
    unit.set(arm_horizontal="neutral")
    expect(unit.high_beam is None, "the high beam headlights are still on")
    expect_lamps(unit, "without the high beam", low_beam=100)


def t47(p) -> None:
    unit = Car(p)
    for tenths, level in ((30, 0), (32, 100), (10, 100), (8, 0)):
        unit.set(brake_pedal=Fraction(tenths, 10))
        expect_lamps(unit, f"at {tenths / 10} degrees", brake=level)


def t48(p) -> None:
    unit = Car(p)
    unit.set(brake_pedal=Fraction(41))
    levels = [unit.lamps["brake"]]
    for _ in range(999):
        unit.wait(1)
        levels.append(unit.lamps["brake"])
    flashes = 1 + sum(before == 0 and after == 100 for before, after in zip(levels, levels[1:], strict=False))
    expect(levels[0] == 100 and flashes == 6, f"{flashes} flashes in the first second, not 6")
    expect(abs(levels.count(100) - 500) <= 6, f"bright for {levels.count(100)} milliseconds of the first second")
    unit.set(brake_pedal=Fraction(20))
    found = set()
    for _ in range(20):
        found.add(unit.lamps["brake"])
        unit.wait(20)
    expect(found == {0, 100}, "the brake lamps do not flash at 20 degrees")
    unit.set(brake_pedal=Fraction(0))
    expect_lamps(unit, "with the pedal released", brake=0)


def t49(p) -> None:
    unit = driving(p)
    for engaged, level in ((False, 0), (True, 100), (False, 0)):
        unit.set(reverse_gear=engaged)
        expect_lamps(unit, f"with the reverse gear {'engaged' if engaged else 'disengaged'}", reverse=level)


def t50(p) -> None:
    unit = adaptive(p, 100, voltage=Fraction(85, 10))
    expect_high_beam(unit, "at 8.5 V")
    unit.set(voltage=Fraction(84, 10))
    expect(unit.high_beam is None, "the adaptive high beam is still on at 8.4 V")


def t51(p) -> None:
    unit = night_drive(p, voltage=Fraction(84, 10))
    expect_lamps(unit, "with the ignition on", low_beam=100)
    unit.set(key=KEY_INSERTED)
    expect_lamps(unit, "with the ignition off", low_beam=0)


def t52(p) -> None:
    unit = parked(p, LEFT, voltage=Fraction(85, 10))
    expect_lamps(unit, "at 8.5 V", low_beam_left=10, tail_left=10)
    unit.set(voltage=Fraction(84, 10))
    expect_lamps(unit, "at 8.4 V", low_beam=0, tail=0)


def t53(p) -> None:
    unit = driving(p, light_switch=car.ON, brake_pedal=Fraction(10), voltage=Fraction(145, 10))
    expect_lamps(unit, "at 14.5 V", low_beam=100, tail=100, brake=100)
    unit.set(voltage=Fraction(165, 10))
    expect_lamps(unit, "at 16.5 V", low_beam=60, tail=60, brake=60)


def t54(p) -> None:
    expect_high_beam(adaptive(p, 100, camera="Dirty"), "with a dirty camera", 220, 100)


def t55(p) -> None:
    unit = driving(p, speed=Fraction(40))
    unit.pull_cruise_lever()
    expect(unit.desired_speed == 40, f"desired speed {unit.desired_speed} km/h, not 40 km/h")


def t56(p) -> None:
    unit = driving(p, speed=Fraction(80))
    unit.pull_cruise_lever()
    unit.push_cruise_lever()
    unit.set(speed=Fraction(72))
    unit.pull_cruise_lever()
    expect(unit.desired_speed == 80, f"desired speed {unit.desired_speed} km/h, not 80 km/h")


def t57(p) -> None:
    unit = driving(p, speed=Fraction(40))
    unit.pull_cruise_lever()
    expect(unit.target_speed == 40, f"target speed {unit.target_speed} km/h, not 40 km/h")
    unit.push_cruise_lever()
    expect(unit.target_speed is None, f"target speed {unit.target_speed} km/h after the deactivation")


def cruising(p):
    unit = driving(p, speed=Fraction(80))
    unit.pull_cruise_lever()
    return unit


def t58(p) -> None:
    unit = cruising(p)
    unit.vehicle_ahead(100, 50)
    expect(unit.braking == 0, "the car brakes at 100 m")
    unit.vehicle_ahead(55, 50)
    expect(0 < unit.braking <= 3, f"deceleration {float(unit.braking):g} m/s2 at 55 m")
    expect(unit.target_speed == 50, f"target speed {unit.target_speed} km/h, not 50 km/h")


def t59(p) -> None:
    unit = cruising(p)
    unit.vehicle_ahead(30, 0)
    expect(unit.braking == 3, f"deceleration {float(unit.braking):g} m/s2, not 3 m/s2")


SCENARIOS: Mapping[str, Callable] = {f"CAR-T{number:02d}": globals()[f"t{number:02d}"] for number in range(1, 60)}


def execute(test_cases: Iterable[str], parameters=None) -> dict[str, tuple[str, str]]:
    """Run the scenario of each test case; return its status (passed, failed, not-run) and reason."""
    p = parameters or load_parameters()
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
    root = ElementTree.Element("testsuites", {"name": "Car lights case study", **counts})
    suite = ElementTree.SubElement(root, "testsuite", {"name": "car", **counts})
    properties = ElementTree.SubElement(suite, "properties")
    for name, value in (
        ("computed_by", "python scripts/gpca_run_tests.py --folder data/car"),
        ("system_under_test", "data/car/reference_model"),
        ("decision", "T7-A"),
    ):
        ElementTree.SubElement(properties, "property", {"name": name, "value": value})
    for case in test_cases:
        status, reason = results[case["id"]]
        element = ElementTree.SubElement(suite, "testcase", {"classname": "car", "name": case["id"], "time": "0"})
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
        "<!-- Car lights case study, computed results (decision T7-A): generated by\n"
        "     python scripts/gpca_run_tests.py (option folder: data/car) from data/car/tests/test-cases.yaml\n"
        "     on data/car/reference_model; do not edit by hand. -->\n"
    )
    return header + ElementTree.tostring(root, encoding="unicode") + "\n"
