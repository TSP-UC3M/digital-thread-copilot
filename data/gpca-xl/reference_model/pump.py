"""Executable reference model of the GPCA pump, limited to the requirements of the case study (decision T7-A).

A small discrete model, outside the product code: it is the system under test of the 12 test cases of
`data/gpca-xl/tests/test-cases.yaml`, not a model of a real pump. It covers the modes OFF, IDLE, BASAL, PATIENT
BOLUS and PAUSED, the flow monitoring of GPCA-R06 and GPCA-R07, the empty reservoir (GPCA-R08), air in the line
(GPCA-R09), the patient bolus lockout (GPCA-R05) and the check of a prescription against the drug database
(GPCA-R11). Rates and volumes are exact fractions, so a value at the limit of a tolerance is compared exactly.
The values are in `parameters.yaml`, each with its source (S1 or an assumption of the team).
"""

from dataclasses import dataclass, field
from enum import Enum
from fractions import Fraction
from pathlib import Path

import yaml

PARAMETERS = Path(__file__).resolve().parent / "parameters.yaml"


class Mode(Enum):
    OFF = "OFF"
    IDLE = "IDLE"
    BASAL = "BASAL"
    PATIENT_BOLUS = "PATIENT BOLUS"
    PAUSED = "PAUSED"


THERAPY = (Mode.BASAL, Mode.PATIENT_BOLUS)


@dataclass(frozen=True)
class Alarm:
    name: str
    priority: str


OVER_INFUSION = Alarm("over-infusion", "high")
UNDER_INFUSION = Alarm("under-infusion", "medium")
EMPTY_RESERVOIR = Alarm("empty-reservoir", "high")
AIR_EMBOLISM = Alarm("air-embolism", "high")


@dataclass(frozen=True)
class Parameters:
    """Constants of the model, prescription values of the scenarios and the limits of one drug."""

    max_flow_tolerance: Fraction
    keep_vein_open_rate: Fraction
    empty_reservoir_volume: Fraction
    single_air_bubble_volume: Fraction
    cumulative_air_bubble_volume: Fraction
    basal_rate: Fraction
    patient_bolus_rate: Fraction
    lockout_period: Fraction
    reservoir_volume: Fraction
    drug: str
    basal_rate_low: Fraction
    basal_rate_high: Fraction

    @classmethod
    def load(cls, path: Path = PARAMETERS) -> "Parameters":
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        constants, prescription, database = data["constants"], data["prescription"], data["drug_database"]

        def value(section: dict, key: str) -> Fraction:
            return Fraction(section[key]["value"])

        return cls(
            max_flow_tolerance=value(constants, "max_flow_tolerance_percent") / 100,
            keep_vein_open_rate=value(constants, "keep_vein_open_rate"),
            empty_reservoir_volume=value(constants, "empty_reservoir_volume"),
            single_air_bubble_volume=value(constants, "single_air_bubble_volume"),
            cumulative_air_bubble_volume=value(constants, "cumulative_air_bubble_volume"),
            basal_rate=value(prescription, "basal_rate"),
            patient_bolus_rate=value(prescription, "patient_bolus_rate"),
            lockout_period=value(prescription, "lockout_period"),
            reservoir_volume=value(prescription, "reservoir_volume"),
            drug=database["drug"],
            basal_rate_low=value(database, "basal_rate_low"),
            basal_rate_high=value(database, "basal_rate_high"),
        )


@dataclass(frozen=True)
class Prescription:
    drug: str
    basal_rate: Fraction
    patient_bolus_rate: Fraction
    lockout_period: Fraction


@dataclass
class Pump:
    """The pump as the test cases drive it; time is a clock in minutes, moved by `wait`."""

    parameters: Parameters
    mode: Mode = Mode.OFF
    prescription: Prescription | None = None
    editable: bool = False
    reservoir: Fraction = Fraction(0)
    clock: Fraction = Fraction(0)
    last_bolus_end: Fraction | None = None
    mechanism_error: Fraction = Fraction(0)
    """Deviation of the pumping mechanism, as a fraction of the commanded rate (fault injected by a test)."""
    alarms: list[Alarm] = field(default_factory=list)
    air_volume: Fraction = Fraction(0)

    # Modes and transitions
    def power_on(self) -> None:
        if self.mode is Mode.OFF:
            self.mode = Mode.IDLE
            self.editable = True

    def edit_prescription(self, prescription: Prescription) -> bool:
        """Save the prescription if it is within the drug database (GPCA-R11); return whether it was saved."""
        if self.mode is not Mode.IDLE:
            return False
        p = self.parameters
        within = prescription.drug == p.drug and p.basal_rate_low <= prescription.basal_rate <= p.basal_rate_high
        if within:
            self.prescription = prescription
            self.editable = False
        else:
            self.editable = True
        return within

    def start_infusion(self, reservoir: Fraction) -> None:
        if self.mode is Mode.IDLE and self.prescription is not None:
            self.reservoir = reservoir
            self.mode = Mode.BASAL

    def request_bolus(self) -> None:
        """Grant a patient bolus only after the lockout period since the end of the last one (GPCA-R05)."""
        if self.mode is not Mode.BASAL or self.prescription is None:
            return
        if self.last_bolus_end is not None and self.clock - self.last_bolus_end <= self.prescription.lockout_period:
            return
        self.mode = Mode.PATIENT_BOLUS

    def end_bolus(self) -> None:
        if self.mode is Mode.PATIENT_BOLUS:
            self.mode = Mode.BASAL
            self.last_bolus_end = self.clock

    def wait(self, minutes: Fraction) -> None:
        self.clock += minutes

    def pause(self, alarm: Alarm) -> None:
        self.mode = Mode.PAUSED
        self.raise_alarm(alarm)

    def raise_alarm(self, alarm: Alarm) -> None:
        if alarm not in self.alarms:
            self.alarms.append(alarm)

    # Flow
    def mode_rate(self) -> Fraction:
        """Programmed flow rate of the current mode (GPCA-R01 to GPCA-R04, GPCA-R10)."""
        if self.mode is Mode.BASAL and self.prescription is not None:
            return self.prescription.basal_rate
        if self.mode is Mode.PATIENT_BOLUS and self.prescription is not None:
            return self.prescription.patient_bolus_rate
        if self.mode is Mode.PAUSED:
            return self.parameters.keep_vein_open_rate
        return Fraction(0)

    def output_rate(self) -> Fraction:
        """Flow rate delivered by the mechanism: the mode rate with the injected deviation."""
        return self.mode_rate() * (1 + self.mechanism_error)

    def monitor(self) -> Fraction:
        """Measure the output flow rate and react to it (GPCA-R06, GPCA-R07); return the measure."""
        measured = self.output_rate()
        if self.mode in THERAPY:
            rate, tolerance = self.mode_rate(), self.mode_rate() * self.parameters.max_flow_tolerance
            if measured > rate + tolerance:
                self.pause(OVER_INFUSION)
            elif measured < rate - tolerance:
                self.raise_alarm(UNDER_INFUSION)
        return measured

    def reservoir_falls_to(self, volume: Fraction) -> None:
        """The volume left in the reservoir changes (GPCA-R08)."""
        self.reservoir = volume
        if self.mode in THERAPY and volume < self.parameters.empty_reservoir_volume:
            self.pause(EMPTY_RESERVOIR)

    def air_bubble(self, volume: Fraction) -> None:
        """An air bubble passes through the delivery line (GPCA-R09)."""
        self.air_volume += volume
        if self.mode not in THERAPY:
            return
        p = self.parameters
        if volume > p.single_air_bubble_volume or self.air_volume > p.cumulative_air_bubble_volume:
            self.pause(AIR_EMBOLISM)
