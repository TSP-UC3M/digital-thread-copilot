"""Unit tests of the executable reference model of the car lights and of its runner (decision T7-A).

They check the limits that the test cases of `data/car` do not cover, among them the requirements left without a
test case on purpose, and that a broken model makes the right test case fail.
"""

import importlib.util
import sys
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
CAR = ROOT / "data" / "car"


def load_runner():
    spec = importlib.util.spec_from_file_location("car_reference_model_runner", CAR / "reference_model" / "runner.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


runner = load_runner()
car = runner.car


@pytest.fixture
def p():
    return runner.load_parameters()


def test_every_parameter_has_a_source():
    data = yaml.safe_load((CAR / "reference_model" / "parameters.yaml").read_text(encoding="utf-8"))
    assert all(entry["source"] for section in ("constants", "curves") for entry in data[section].values())


def test_every_test_case_has_a_scenario_and_an_unknown_one_is_not_run():
    cases = yaml.safe_load((CAR / "tests" / "test-cases.yaml").read_text(encoding="utf-8"))["test_cases"]
    assert set(runner.SCENARIOS) == {case["id"] for case in cases}
    assert runner.execute(["CAR-T99"]) == {"CAR-T99": ("not-run", runner.NO_SCENARIO)}


@pytest.mark.parametrize(
    ("constant", "value", "test_case"),
    [
        ("tip_blinking_cycles", 4, "CAR-T03"),
        ("half_power", 60, "CAR-T18"),
        ("ambient_light_duration", 20000, "CAR-T26"),
        ("cornering_speed", 11, "CAR-T32"),
        ("subvoltage", 8, "CAR-T52"),
        ("maximum_braking", 4, "CAR-T59"),
    ],
)
def test_a_wrong_constant_makes_the_test_case_fail(p, constant, value, test_case):
    setattr(p, constant, Fraction(value))
    assert runner.execute([test_case], p)[test_case][0] == "failed"


def test_the_hazard_ratio_changes_at_the_next_cycle_after_the_key_is_removed(p):  # CAR-R09
    unit = car.Car(p, key=car.KEY_INSERTED)
    unit.set(hazard_switch=True)
    unit.wait(100)
    unit.set(key=car.NO_KEY)
    unit.wait(300)
    assert unit.lamps["indicator left"] == 100
    unit.wait(1000)
    assert unit.lamps["indicator left"] == 0


def test_no_ambient_light_in_darkness_mode_of_an_armored_car_only(p):  # CAR-R20
    for armored, level in ((True, 0), (False, 100)):
        unit = runner.night_drive(p, armored=armored, darkness_switch=True)
        unit.set(key=car.NO_KEY)
        assert unit.lamps["low beam left"] == level


@pytest.mark.parametrize(("angle", "left", "right"), [(-11, 100, 0), (11, 0, 100), (10, 0, 0)])
def test_the_steering_wheel_lights_the_cornering_light_of_its_side(p, angle, left, right):  # CAR-R25
    unit = runner.driving(p, light_switch=car.ON, speed=Fraction(9))
    unit.set(steering=Fraction(angle))
    assert (unit.lamps["cornering left"], unit.lamps["cornering right"]) == (left, right)


def test_the_illumination_distance_stays_between_100_and_300_metres(p):  # CAR-R35
    distances = [car.on_curve(p.distance_curve, Fraction(speed)) for speed in range(31, 251)]
    assert min(distances) >= 100 and max(distances) == 300 and distances == sorted(distances)


def test_the_flasher_works_below_8_5_volts(p):  # CAR-R42
    unit = runner.driving(p, light_switch=car.AUTO, voltage=Fraction(8))
    unit.set(arm_horizontal="pulled")
    assert unit.high_beam == (220, 100)


def test_no_cornering_light_below_8_5_volts(p):  # CAR-R44
    assert runner.slow_turn(p, runner.LEFT, voltage=Fraction(8)).lamps["cornering left"] == 0


def test_the_distance_is_fixed_and_the_strength_limited_above_14_5_volts(p):  # CAR-R47
    unit = runner.adaptive(p, 130, voltage=Fraction(15))
    assert unit.high_beam == (220, 90)


def test_the_brake_lamps_are_lit_when_the_speed_control_brakes(p):  # CAR-R52
    unit = runner.cruising(p)
    assert unit.lamps["brake"] == 0
    unit.vehicle_ahead(55, 50)
    assert unit.lamps["brake"] == 100
    unit.road_clear()
    assert unit.lamps["brake"] == 0
