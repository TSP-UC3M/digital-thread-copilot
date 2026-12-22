"""Executable reference model of the car lights, limited to the requirements of the case study (decision T7-A).

A small discrete model, outside the product code: it is the system under test of the test cases of
`data/car/tests/test-cases.yaml`, not a model of a real car. It covers the exterior lights (CAR-R01 to CAR-R48)
and the part of the speed control that the lights need (CAR-R49 to CAR-R52). `set` changes input signals at the
current time, `wait` lets time pass, and `lamps` and `high_beam` give the outputs at the current time. Times are
whole milliseconds and levels are exact fractions, so that a value at a limit is compared exactly.

Behaviour that the source leaves open, chosen here and never presented as a rule of the source:
- a flashing cycle in progress is completed also when the flashing ends (ELS-11 only speaks of a new cycle);
- the pushed pitman arm needs the ignition on to light the high beam, the pulled arm (flasher) does not;
- at 30 km/h or less, the adaptive high beam stays active with no light (as in S2, light sequence 9);
- a cornering light lit by the steering wheel (CAR-R25) goes off with the same delay as with direction blinking;
- the tail lamps have the level of the low beam headlights of their side;
- the speed control does not move the car: the scenario sets the speed.
The values are in `parameters.yaml`, each with its source.
"""

from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from types import SimpleNamespace

import yaml

PARAMETERS = Path(__file__).resolve().parent / "parameters.yaml"
SIDES = ("left", "right")
NO_KEY, KEY_INSERTED, IGNITION_ON = "no key", "key inserted", "ignition on"
OFF, AUTO, ON = "Off", "Auto", "On"
USA, CANADA, EU = "USA", "Canada", "EU"
READY = "Ready"


def load_parameters(path: Path = PARAMETERS) -> SimpleNamespace:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    values = {name: Fraction(entry["value"]) for name, entry in data["constants"].items()}
    curves = {
        f"{name}_curve": [(Fraction(x), Fraction(y)) for x, y in entry["points"]]
        for name, entry in data["curves"].items()
    }
    return SimpleNamespace(**values, **curves)


def on_curve(points, speed: Fraction) -> Fraction:
    for (x0, y0), (x1, y1) in zip(points, points[1:], strict=False):
        if speed <= x1:
            return y0 + (y1 - y0) * (max(speed, x0) - x0) / (x1 - x0)
    return points[-1][1]


@dataclass
class Signals:
    """Input signals: the driver, the sensors and the configuration of the car."""

    key: str = NO_KEY
    light_switch: str = OFF
    arm_vertical: tuple[str, str] | None = None  # ("tip" or "engaged", "left" or "right")
    arm_horizontal: str = "neutral"  # "neutral", "pushed" (away from the driver) or "pulled"
    hazard_switch: bool = False
    darkness_switch: bool = False
    daytime_light: bool = False
    ambient_light: bool = False
    doors_closed: bool = True
    brightness: int = 500
    speed: Fraction = Fraction(0)
    steering: Fraction = Fraction(0)  # degrees, negative to the left
    reverse_gear: bool = False
    brake_pedal: Fraction = Fraction(0)
    voltage: Fraction = Fraction(27, 2)
    oncoming_vehicle: bool = False
    camera: str = READY
    market: str = EU
    armored: bool = False
    adaptive_cruise_control: bool = True


@dataclass(frozen=True)
class Cycle:
    start: int
    sides: tuple[str, ...]
    bright: Fraction  # length of the bright part
    direction: bool  # direction blinking or tip-blinking, not hazard warning


class Car:
    def __init__(self, parameters: SimpleNamespace, **signals) -> None:
        self.parameters = parameters
        self.signals = Signals(**signals)
        self.now = 0
        self.cycle: Cycle | None = None
        self.tip: tuple[str, int] | None = None  # side and cycles still to start
        self.tip_pressed: int | None = None
        self.half_power = False
        self.daytime_on = False
        self.automatic_since: int | None = None
        self.ambient_until: int | None = None
        self.cornering: dict[str, int | None] = dict.fromkeys(SIDES)  # last time the cause was present
        self.cornering_cause: set[str] = set()  # sides whose cause is present now
        self.ramp = None  # start time, duration, (distance, strength) at the start and at the end
        self.brake_lit = False
        self.brake_flashing_since: int | None = None
        self.cruise_active = False
        self.desired_speed: Fraction | None = None
        self.ahead: tuple[Fraction, Fraction] | None = None  # distance and speed of the vehicle ahead
        self.following = False

    # Inputs

    def set(self, **changes) -> None:
        """Change input signals at the current time; the events are handled in the order of the arguments."""
        for name, value in changes.items():
            before = getattr(self.signals, name)
            if value == before:
                continue
            lit = self.low_beam("left") > 0
            setattr(self.signals, name, value)
            handler = getattr(self, f"_on_{name}", None)
            if handler:
                handler(before, lit)
            self._settle()

    def wait(self, milliseconds: int) -> None:
        """Let time pass, handling each timed event at its own time."""
        end = self.now + milliseconds
        while (event := self._next_event()) is not None and event <= end:
            self.now = event
            self._settle()
        self.now = end
        self._settle()

    def _next_event(self) -> int | None:
        p = self.parameters
        times = [self.ambient_until]
        if self.cycle:
            times.append(self.cycle.start + int(p.flashing_cycle))
        if self.automatic_since is not None:
            times.append(self.automatic_since + int(p.automatic_light_minimum))
        later = [time for time in times if time is not None and time > self.now]
        return min(later, default=None)

    def _on_key(self, before: str, lit: bool) -> None:
        s, p = self.signals, self.parameters
        self.half_power = False
        if s.key == IGNITION_ON:
            self.ambient_until = None
            self.daytime_on = s.daytime_light
            return
        if before == IGNITION_ON:
            if lit and s.ambient_light and s.brightness < p.brightness_on:
                self.ambient_until = self.now + int(p.ambient_light_duration)
        else:
            self._extend_ambient_light()
        if s.key == NO_KEY:
            self.daytime_on = False

    def _on_doors_closed(self, before: bool, lit: bool) -> None:
        self._extend_ambient_light()

    def _extend_ambient_light(self) -> None:
        if self.ambient_until is not None:
            self.ambient_until = self.now + int(self.parameters.ambient_light_duration)

    def _on_light_switch(self, before: str, lit: bool) -> None:
        s = self.signals
        self.half_power = s.light_switch == ON and s.key == KEY_INSERTED
        if s.light_switch == AUTO and s.key != IGNITION_ON:
            self.daytime_on = False

    def _on_arm_vertical(self, before, lit: bool) -> None:
        s, p = self.signals, self.parameters
        if before and before[0] == "tip" and self.tip and self.now - self.tip_pressed >= p.tip_blinking_hold:
            self.tip = None
        if s.arm_vertical and s.arm_vertical[0] == "engaged":
            self.tip = None
        elif s.arm_vertical and s.key == IGNITION_ON and not s.hazard_switch:
            self.tip = (s.arm_vertical[1], int(p.tip_blinking_cycles))
            self.tip_pressed = self.now

    def _on_hazard_switch(self, before: bool, lit: bool) -> None:
        self.tip = None

    def _on_brake_pedal(self, before: Fraction, lit: bool) -> None:
        pedal, p = self.signals.brake_pedal, self.parameters
        if pedal > p.brake_lamps_on:
            self.brake_lit = True
        elif pedal < p.brake_lamps_off:
            self.brake_lit = False
        if pedal > p.full_braking and self.brake_flashing_since is None:
            self.brake_flashing_since = self.now
        elif pedal == 0:
            self.brake_flashing_since = None

    # State that follows from the signals and the time

    def _settle(self) -> None:
        self._settle_flashing()
        self._settle_automatic_light()
        self._settle_ambient_light()
        self._settle_cornering_lights()
        self._settle_cruise_control()
        self._settle_high_beam()

    def _settle_flashing(self) -> None:
        if self.cycle and self.now < self.cycle.start + self.parameters.flashing_cycle:
            return
        self.cycle = self._new_cycle()

    def _new_cycle(self) -> Cycle | None:
        s, p = self.signals, self.parameters
        share = p.bright_part_no_key if s.key == NO_KEY else p.bright_part_key_in_lock
        bright = p.flashing_cycle * share
        if s.hazard_switch:
            return Cycle(self.now, SIDES, bright, False)
        if s.key != IGNITION_ON:
            self.tip = None
            return None
        if s.arm_vertical and s.arm_vertical[0] == "engaged":
            return Cycle(self.now, (s.arm_vertical[1],), bright, True)
        if self.tip:
            side, left = self.tip
            held = s.arm_vertical == ("tip", side)
            if left > 0 or held:
                self.tip = (side, max(left - 1, 0))
                return Cycle(self.now, (side,), bright, True)
            self.tip = None
        return None

    def _settle_automatic_light(self) -> None:
        s, p = self.signals, self.parameters
        if s.key != IGNITION_ON or s.light_switch != AUTO:
            self.automatic_since = None
        elif self.automatic_since is None:
            if s.brightness < p.brightness_on:
                self.automatic_since = self.now
        elif s.brightness > p.brightness_off and self.now - self.automatic_since >= p.automatic_light_minimum:
            self.automatic_since = None

    def _settle_ambient_light(self) -> None:
        if self.ambient_until is not None and (self.now >= self.ambient_until or self.subvoltage or self.darkness_mode):
            self.ambient_until = None

    def _settle_cornering_lights(self) -> None:
        s, p = self.signals, self.parameters
        blinking = self.cycle.sides[0] if self.cycle and self.cycle.direction else None
        turning = None
        if blinking is None and abs(s.steering) > p.cornering_steering_angle:
            turning = "left" if s.steering < 0 else "right"
        slow_with_light = self.low_beam("left") > 0 and s.speed < p.cornering_speed
        for side in SIDES:
            already_lit = self._cornering_level(side) > 0
            if side in self.cornering_cause:  # present until now
                self.cornering[side] = self.now
            self.cornering_cause.discard(side)
            if (side == blinking and (slow_with_light or already_lit)) or (side == turning and slow_with_light):
                self.cornering_cause.add(side)
                self.cornering[side] = self.now

    def _settle_cruise_control(self) -> None:
        if not (self.cruise_active and self.ahead):
            self.following = False
        elif self.ahead[0] < self.safety_distance:
            self.following = True

    def _settle_high_beam(self) -> None:
        if self.high_beam_mode != "adaptive":
            self.ramp = None
            return
        s, p = self.signals, self.parameters
        speed = self.speed_for_the_curves
        duration = p.high_beam_rise
        if s.oncoming_vehicle:
            goal, duration = (p.reduced_distance, p.reduced_strength), p.high_beam_drop
        elif speed > p.adaptive_speed:
            goal = (on_curve(p.distance_curve, speed), on_curve(p.strength_curve, speed))
        else:
            goal = (p.reduced_distance, Fraction(0))
        if self.ramp is None:
            self.ramp = (self.now, duration, (p.reduced_distance, Fraction(0)), goal)
        elif self.ramp[3] != goal:
            self.ramp = (self.now, duration, self._ramp_value(), goal)

    def _ramp_value(self) -> tuple[Fraction, Fraction]:
        start, duration, first, last = self.ramp
        part = min(Fraction(self.now - start) / duration, Fraction(1))
        return tuple(a + (b - a) * part for a, b in zip(first, last, strict=True))

    # Derived values

    @property
    def subvoltage(self) -> bool:
        return self.signals.voltage < self.parameters.subvoltage

    @property
    def overvoltage(self) -> bool:
        return self.signals.voltage > self.parameters.overvoltage

    @property
    def darkness_mode(self) -> bool:
        return self.signals.armored and self.signals.darkness_switch

    @property
    def ambient_light_active(self) -> bool:
        return self.ambient_until is not None

    def low_beam(self, side: str) -> Fraction:
        """Level asked for the low beam headlight of a side, before the overvoltage limit."""
        s, p = self.signals, self.parameters
        full = Fraction(100)
        if self.ambient_light_active or (s.key == IGNITION_ON and s.light_switch == ON):
            return full
        if self.half_power:
            return p.half_power
        if self.daytime_on:
            flashing = self.cycle is not None and side in self.cycle.sides
            return full - p.daytime_light_dimming if s.market in (USA, CANADA) and flashing else full
        if self.automatic_since is not None:
            return full
        if self.parking_light == side:
            return p.parking_light_level
        return Fraction(0)

    @property
    def parking_light(self) -> str | None:
        s = self.signals
        engaged = s.arm_vertical is not None and s.arm_vertical[0] == "engaged"
        if s.key == NO_KEY and s.light_switch == ON and engaged and not self.subvoltage:
            return s.arm_vertical[1]
        return None

    @property
    def high_beam_mode(self) -> str | None:
        """None, "manual" (fixed values) or "adaptive"."""
        s = self.signals
        if s.arm_horizontal == "pulled":
            return "manual"
        if s.arm_horizontal != "pushed" or s.key != IGNITION_ON or s.light_switch == OFF:
            return None
        if s.light_switch == ON or s.camera != READY:
            return "manual"
        return None if self.subvoltage else "adaptive"

    @property
    def high_beam(self) -> tuple[Fraction, Fraction] | None:
        """Illumination distance and luminous strength of the high beam headlights; None when they are off."""
        p = self.parameters
        if self.high_beam_mode is None:
            return None
        distance, strength = p.fixed_distance, Fraction(100)
        if self.high_beam_mode == "adaptive":
            distance, strength = self._ramp_value()
            if self.overvoltage:
                distance = p.fixed_distance
        return distance, self._limited(strength)

    def _limited(self, level: Fraction) -> Fraction:
        p = self.parameters
        if not self.overvoltage:
            return level
        return min(level, max(100 - (self.signals.voltage - p.overvoltage) * p.overvoltage_reduction, Fraction(0)))

    def _indicator_level(self, side: str) -> Fraction:
        lit = self.cycle and side in self.cycle.sides and self.now - self.cycle.start < self.cycle.bright
        return Fraction(100) if lit else Fraction(0)

    def _tail_level(self, side: str) -> Fraction:
        if self.signals.market in (USA, CANADA) and self.cycle and side in self.cycle.sides:
            return self._indicator_level(side)
        return max(self.low_beam(side), Fraction(100) if self.high_beam_mode else Fraction(0))

    def _cornering_level(self, side: str) -> Fraction:
        p = self.parameters
        if self.darkness_mode or self.subvoltage:
            return Fraction(0)
        if self.signals.reverse_gear:
            return Fraction(100)
        if self.cornering[side] is None:
            return Fraction(0)
        if side in self.cornering_cause:
            return Fraction(100)
        fading = self.now - self.cornering[side] - p.cornering_delay
        return max(min(100 - 100 * fading / p.cornering_fade, Fraction(100)), Fraction(0))

    def _brake_level(self) -> Fraction:
        if self.brake_flashing_since is not None:
            half_periods = (self.now - self.brake_flashing_since) * 2 * self.parameters.brake_flashes_per_second // 1000
            return Fraction(100) if half_periods % 2 == 0 else Fraction(0)
        return Fraction(100) if self.brake_lit or self.braking > 0 else Fraction(0)

    @property
    def lamps(self) -> dict[str, Fraction]:
        """Level of each lamp at the current time, in percent of its full brightness."""
        levels = {}
        for side in SIDES:
            levels[f"indicator {side}"] = self._indicator_level(side)
            levels[f"low beam {side}"] = self.low_beam(side)
            levels[f"tail {side}"] = self._tail_level(side)
            levels[f"cornering {side}"] = self._cornering_level(side)
        levels["brake"] = self._brake_level()
        levels["reverse"] = Fraction(100) if self.signals.reverse_gear else Fraction(0)
        return {name: self._limited(level) for name, level in levels.items()}

    # Speed control, limited to what the lights need

    def pull_cruise_lever(self) -> None:
        if self.desired_speed is None:
            self.desired_speed = self.signals.speed
        self.cruise_active = True
        self._settle()

    def push_cruise_lever(self) -> None:
        self.cruise_active = False
        self._settle()

    def vehicle_ahead(self, distance, speed) -> None:
        self.ahead = (Fraction(distance), Fraction(speed))
        self._settle()

    def road_clear(self) -> None:
        self.ahead = None
        self._settle()

    @property
    def safety_distance(self) -> Fraction:
        return self.parameters.safety_time * self.signals.speed * 5 / 18

    @property
    def target_speed(self) -> Fraction | None:
        if not self.cruise_active:
            return None
        return min(self.desired_speed, self.ahead[1]) if self.following else self.desired_speed

    @property
    def braking(self) -> Fraction:
        """Deceleration asked by the speed control, in m/s2: enough to reach the speed of the vehicle ahead
        before its safety distance, and never more than the maximum."""
        if not self.following or self.signals.speed <= self.ahead[1]:
            return Fraction(0)
        p = self.parameters
        closing = (self.signals.speed - self.ahead[1]) * 5 / 18
        room = self.ahead[0] - p.safety_time * self.ahead[1] * 5 / 18
        return min(p.maximum_braking, closing**2 / (2 * room)) if room > 0 else p.maximum_braking

    @property
    def speed_for_the_curves(self) -> Fraction:
        target = self.target_speed if self.signals.adaptive_cruise_control else None
        return self.signals.speed if target is None else target
