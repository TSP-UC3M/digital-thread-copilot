"""Executable reference model of the GPCA pump, limited to the requirements of the case study (decision T7-A).

A small discrete model, outside the product code: it is the system under test of the 12 test cases of
`data/gpca-xl/tests/test-cases.yaml`, not a model of a real pump. It covers the modes OFF, IDLE, BASAL, PATIENT
BOLUS and PAUSED, the flow monitoring of GPCA-R06 and GPCA-R07, the empty reservoir (GPCA-R08), air in the line
(GPCA-R09), the patient bolus lockout (GPCA-R05) and the check of a prescription against the drug database
(GPCA-R11). Batch 1 of `data/gpca-xl` (plan step B3) adds the low reservoir (GPCA-R13), the volume infused
against the drug database (GPCA-R14), reverse delivery (GPCA-R15), the end of the infusion (GPCA-R16), the
manual inhibit (GPCA-R17, GPCA-R18) and the choice of the notification of highest priority (GPCA-R19); the
audio alarm (GPCA-R12, GPCA-R20) is not modelled. Batch 2 (plan step B4a) adds the system start and stop
(GPCA-R21, GPCA-R22), the confirmed start of an infusion with or without an inhibited infusion (GPCA-R23 to
GPCA-R25, GPCA-R33, GPCA-R34), the frequent and exceeded bolus requests (GPCA-R28 to GPCA-R30), the pause of the
basal infusion when a notification inhibits it (GPCA-R31) and the time spent in PAUSED mode (GPCA-R32); the idle
time (GPCA-R26), the square bolus (GPCA-R27) and the drug database link (GPCA-R35) are not modelled. Rates and
volumes are exact fractions, so a value at the limit of a tolerance is compared exactly.
The values are in `parameters.yaml`, each with its source (S1 or an assumption of the team).
"""

from collections.abc import Callable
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
LOW_RESERVOIR = Alarm("low-reservoir", "high")
OVER_INFUSION_VTBI = Alarm("over-infusion-VTBI", "high")
REVERSE_DELIVERY = Alarm("reverse-delivery", "high")
INFUSION_COMPLETE = Alarm("infusion-complete", "low")
INFUSION_MANUALLY_INHIBITED = Alarm("infusion-manually-inhibited", "medium")
INFUSION_STOPPED_MANUALLY = Alarm("infusion-stopped-manually", "medium")
INFUSION_INHIBITED = Alarm("infusion-inhibited", "medium")
FREQUENT_BOLUS_REQUESTS = Alarm("frequent-bolus-requests", "low")
BOLUS_EXCEEDED = Alarm("bolus-exceeded", "medium")
PAUSED_TIME = Alarm("paused-time", "low")
INHIBITS_INFUSION = frozenset(
    {
        OVER_INFUSION,
        EMPTY_RESERVOIR,
        AIR_EMBOLISM,
        OVER_INFUSION_VTBI,
        REVERSE_DELIVERY,
        INFUSION_MANUALLY_INHIBITED,
        INFUSION_STOPPED_MANUALLY,
        INFUSION_INHIBITED,
    }
)
"""Notifications whose actions inhibit the infusion in the notification table of REQ 59 of S1."""
RANK = {"low": 1, "medium": 2, "high": 3}


@dataclass(frozen=True)
class Parameters:
    """Constants of the model, prescription values of the scenarios and the limits of one drug."""

    max_flow_tolerance: Fraction
    keep_vein_open_rate: Fraction
    empty_reservoir_volume: Fraction
    single_air_bubble_volume: Fraction
    cumulative_air_bubble_volume: Fraction
    low_reservoir_volume: Fraction
    reverse_delivery_continuous: Fraction
    reverse_delivery_cumulative: Fraction
    max_paused_duration: Fraction
    basal_rate: Fraction
    patient_bolus_rate: Fraction
    lockout_period: Fraction
    max_patient_boluses: int
    reservoir_volume: Fraction
    total_volume: Fraction
    total_duration: Fraction
    drug: str
    basal_rate_low: Fraction
    basal_rate_high: Fraction
    volume_high: Fraction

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
            low_reservoir_volume=value(constants, "low_reservoir_volume"),
            reverse_delivery_continuous=value(constants, "reverse_delivery_continuous_minutes"),
            reverse_delivery_cumulative=value(constants, "reverse_delivery_cumulative_minutes"),
            max_paused_duration=value(constants, "max_paused_duration_minutes"),
            basal_rate=value(prescription, "basal_rate"),
            patient_bolus_rate=value(prescription, "patient_bolus_rate"),
            lockout_period=value(prescription, "lockout_period"),
            max_patient_boluses=int(value(prescription, "max_patient_boluses")),
            reservoir_volume=value(prescription, "reservoir_volume"),
            total_volume=value(prescription, "total_volume"),
            total_duration=value(prescription, "total_duration"),
            drug=database["drug"],
            basal_rate_low=value(database, "basal_rate_low"),
            basal_rate_high=value(database, "basal_rate_high"),
            volume_high=value(database, "volume_high"),
        )


@dataclass(frozen=True)
class Prescription:
    drug: str
    basal_rate: Fraction
    patient_bolus_rate: Fraction
    lockout_period: Fraction
    total_volume: Fraction | None = None
    total_duration: Fraction | None = None
    max_patient_boluses: int | None = None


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
    bolus_inhibited: bool = False
    volume_infused: Fraction = Fraction(0)
    infusion_duration: Fraction = Fraction(0)
    reverse_episode: Fraction = Fraction(0)
    reverse_total: Fraction = Fraction(0)
    mode_since: Fraction = Fraction(0)
    """Time on the clock when the pump entered its current mode (GPCA-R32)."""
    bolus_count: int = 0

    def enter(self, mode: Mode) -> None:
        if mode is not self.mode:
            self.mode = mode
            self.mode_since = self.clock

    @property
    def infusion_inhibited(self) -> bool:
        """The infusion is inhibited while a notification whose actions inhibit it is active (REQ 59 of S1)."""
        return any(alarm in INHIBITS_INFUSION for alarm in self.alarms)

    def reset_variables(self) -> None:
        """Set the infusion variables back to their default values (GPCA-R21)."""
        self.volume_infused = self.infusion_duration = Fraction(0)
        self.reverse_episode = self.reverse_total = self.air_volume = Fraction(0)
        self.last_bolus_end, self.bolus_count, self.bolus_inhibited = None, 0, False

    # Modes and transitions
    def power_on(self) -> None:
        """System start (GPCA-R21)."""
        if self.mode is Mode.OFF:
            self.enter(Mode.IDLE)
            self.reset_variables()
            self.editable = True

    def power_off(self) -> None:
        """System stop: the infusion stops and every notification is cancelled (GPCA-R22)."""
        if self.mode is not Mode.OFF:
            self.enter(Mode.OFF)
            self.alarms.clear()

    def cancel(self, alarm: Alarm) -> None:
        """The clinician cancels an active notification (REQ 65 and REQ 66 of S1, not encoded as requirements)."""
        if alarm in self.alarms:
            self.alarms.remove(alarm)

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
        """Fill the reservoir and confirm the start of the infusion in IDLE mode."""
        if self.mode is Mode.IDLE and self.prescription is not None:
            self.reservoir = reservoir
        self.initiate()

    def initiate(self) -> None:
        """Confirmed start command of the clinician (GPCA-R23 to GPCA-R25 in IDLE, GPCA-R33 and GPCA-R34 in PAUSED)."""
        if self.mode is Mode.IDLE and self.prescription is not None:
            self.volume_infused = self.infusion_duration = Fraction(0)
            if self.infusion_inhibited:
                self.enter(Mode.PAUSED)
                self.raise_alarm(INFUSION_INHIBITED)
            else:
                self.enter(Mode.BASAL)
        elif self.mode is Mode.PAUSED and not self.infusion_inhibited:
            self.enter(Mode.BASAL)

    def request_bolus(self) -> None:
        """Grant or ignore a patient bolus request (GPCA-R05, GPCA-R13, GPCA-R28 to GPCA-R30)."""
        if self.mode is Mode.PATIENT_BOLUS:
            self.raise_alarm(FREQUENT_BOLUS_REQUESTS)
            return
        if self.mode is not Mode.BASAL or self.prescription is None:
            return
        if self.infusion_inhibited or self.bolus_inhibited:
            return
        if self.last_bolus_end is not None and self.clock - self.last_bolus_end <= self.prescription.lockout_period:
            self.raise_alarm(FREQUENT_BOLUS_REQUESTS)
            return
        maximum = self.prescription.max_patient_boluses
        if maximum is not None and self.bolus_count >= maximum:
            self.bolus_inhibited = True
            self.raise_alarm(BOLUS_EXCEEDED)
            return
        self.enter(Mode.PATIENT_BOLUS)
        self.bolus_count += 1

    def end_bolus(self) -> None:
        if self.mode is Mode.PATIENT_BOLUS:
            self.enter(Mode.BASAL)
            self.last_bolus_end = self.clock

    def wait(self, minutes: Fraction) -> None:
        """Let some minutes pass; a pump in PAUSED mode for longer than the maximum raises a notification (GPCA-R32)."""
        self.clock += minutes
        if self.mode is Mode.PAUSED and self.clock - self.mode_since > self.parameters.max_paused_duration:
            self.raise_alarm(PAUSED_TIME)

    def pause(self, alarm: Alarm) -> None:
        self.enter(Mode.PAUSED)
        self.raise_alarm(alarm)

    def raise_alarm(self, alarm: Alarm) -> None:
        """Make a notification active; one that inhibits the infusion pauses the basal infusion (GPCA-R31)."""
        if alarm not in self.alarms:
            self.alarms.append(alarm)
        if self.mode is Mode.BASAL and self.infusion_inhibited:
            self.enter(Mode.PAUSED)

    def apply_highest(self, raised: list[tuple[Alarm, Callable[[], None]]]) -> None:
        """Of the notifications raised at the same time, apply only the actions of the highest priority (GPCA-R19)."""
        if raised:
            alarm, actions = max(raised, key=lambda item: RANK[item[0].priority])
            actions()
            self.raise_alarm(alarm)

    def return_to_idle(self) -> None:
        self.enter(Mode.IDLE)

    def inhibit(self) -> None:
        """Infusion inhibit commanded by the clinician (GPCA-R17 in an active infusion, GPCA-R18 in PAUSED mode)."""
        if self.mode in THERAPY:
            self.pause(INFUSION_MANUALLY_INHIBITED)
        elif self.mode is Mode.PAUSED:
            self.return_to_idle()
            self.raise_alarm(INFUSION_STOPPED_MANUALLY)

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

    def infuse(self, minutes: Fraction) -> None:
        """Deliver for some minutes, then compare with the programmed totals and the drug database (GPCA-R14, R16)."""
        if self.mode not in THERAPY or self.prescription is None:
            return
        self.clock += minutes
        self.infusion_duration += minutes
        self.volume_infused += self.output_rate() * minutes / 60
        raised = []
        if self.volume_infused > self.parameters.volume_high:
            raised.append((OVER_INFUSION_VTBI, lambda: self.pause(OVER_INFUSION_VTBI)))
        total_volume, total_duration = self.prescription.total_volume, self.prescription.total_duration
        if (total_duration is not None and self.infusion_duration >= total_duration) or (
            total_volume is not None and self.volume_infused >= total_volume
        ):
            raised.append((INFUSION_COMPLETE, self.return_to_idle))
        self.apply_highest(raised)

    def reverse_flow(self, minutes: Fraction) -> None:
        """The drug flows back from the delivery line for some minutes, in one episode (GPCA-R15)."""
        self.reverse_episode += minutes
        self.reverse_total += minutes
        p = self.parameters
        if self.mode in THERAPY and (
            self.reverse_episode > p.reverse_delivery_continuous or self.reverse_total > p.reverse_delivery_cumulative
        ):
            self.pause(REVERSE_DELIVERY)

    def forward_flow(self) -> None:
        """The drug flows forward again: the current reverse-delivery episode ends (GPCA-R15)."""
        self.reverse_episode = Fraction(0)

    def reservoir_falls_to(self, volume: Fraction) -> None:
        """The volume left in the reservoir changes (GPCA-R08, GPCA-R13)."""
        self.reservoir = volume
        if self.mode in THERAPY and volume < self.parameters.empty_reservoir_volume:
            self.pause(EMPTY_RESERVOIR)
        elif self.mode in THERAPY and volume < self.parameters.low_reservoir_volume:
            self.end_bolus()
            self.bolus_inhibited = True
            self.raise_alarm(LOW_RESERVOIR)

    def air_bubble(self, volume: Fraction) -> None:
        """An air bubble passes through the delivery line (GPCA-R09)."""
        self.air_volume += volume
        if self.mode not in THERAPY:
            return
        p = self.parameters
        if volume > p.single_air_bubble_volume or self.air_volume > p.cumulative_air_bubble_volume:
            self.pause(AIR_EMBOLISM)
