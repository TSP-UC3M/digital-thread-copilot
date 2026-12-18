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
time (GPCA-R26), the square bolus (GPCA-R27) and the drug database link (GPCA-R35) are not modelled. Batch 3
(plan step B4b) adds a missing drug safe value and a successful validation (GPCA-R36, GPCA-R37), the configuration
time (GPCA-R39), the notification in effect, chosen by priority, restrictiveness and recency (GPCA-R41 to
GPCA-R43, GPCA-R46), the cancellation from the top of the list (GPCA-R44, GPCA-R45), the displayed list
(GPCA-R47) and the audio settings (GPCA-R48, GPCA-R49); configuring during an infusion (GPCA-R38), the maximum
configuration duration (GPCA-R40) and the sound repeated after a silence (GPCA-R50) are not modelled. Batch 4
(plan step B4c) adds the time of each displayed notification and the list after a cancel (GPCA-R51, GPCA-R52),
the operational and error logs (GPCA-R54 to GPCA-R57), the check of the clinician who configures (GPCA-R58) and
the logs kept while the pump is off (GPCA-R59); the date of an entry is the clock of the model, in minutes. The
log as a whole (GPCA-R53) and the retention of the saved prescription (GPCA-R60) are not modelled. Rates and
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
CONFIG_TIME = Alarm("config-time", "low")
DRUG_SAFE_VALUE_NOT_PRESENT = Alarm("drug-safe-value-not-present", "low")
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
INHIBITS_PATIENT_BOLUS = frozenset({LOW_RESERVOIR, BOLUS_EXCEEDED})
"""Notifications that set the patient bolus inhibit of the model (GPCA-R13, GPCA-R29); cleared on cancellation."""
RESTRICTIVENESS = {
    **dict.fromkeys((EMPTY_RESERVOIR, AIR_EMBOLISM, REVERSE_DELIVERY, OVER_INFUSION, OVER_INFUSION_VTBI), 4),
    LOW_RESERVOIR: 3,
    **dict.fromkeys((INFUSION_INHIBITED, INFUSION_MANUALLY_INHIBITED, INFUSION_STOPPED_MANUALLY), 2),
    BOLUS_EXCEEDED: 1,
}
"""Number of inhibit and stop actions of each notification in the table of REQ 59 of S1 (GPCA-R41); 0 if absent."""
AUDIBLE = frozenset(
    {
        EMPTY_RESERVOIR,
        AIR_EMBOLISM,
        REVERSE_DELIVERY,
        OVER_INFUSION,
        OVER_INFUSION_VTBI,
        BOLUS_EXCEEDED,
        INFUSION_INHIBITED,
        INFUSION_MANUALLY_INHIBITED,
        INFUSION_STOPPED_MANUALLY,
        INFUSION_COMPLETE,
        PAUSED_TIME,
        CONFIG_TIME,
    }
)
"""Notifications of the model that need an audio alarm in the table of REQ 59 of S1 (GPCA-R49)."""
RANK = {"low": 1, "medium": 2, "high": 3}
MINUTES_PER_DAY = 24 * 60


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
    config_warning_duration: Fraction
    log_interval: Fraction
    error_log_retention: Fraction
    operational_log_retention: Fraction
    """Retention periods of the logs, in minutes (GPCA-R59)."""
    basal_rate: Fraction
    patient_bolus_rate: Fraction
    lockout_period: Fraction
    max_patient_boluses: int
    reservoir_volume: Fraction
    total_volume: Fraction
    total_duration: Fraction
    patient_id: str
    drug: str
    basal_rate_low: Fraction | None
    basal_rate_high: Fraction | None
    """A limit set to None is a drug safe value missing from the drug database (GPCA-R36)."""
    volume_high: Fraction
    authorized_clinicians: tuple[str, ...]
    """Clinicians allowed to configure the pump (GPCA-R58)."""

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
            config_warning_duration=value(constants, "config_warning_duration_minutes"),
            log_interval=value(constants, "log_interval_minutes"),
            error_log_retention=value(constants, "error_log_retention_days") * MINUTES_PER_DAY,
            operational_log_retention=value(constants, "operational_log_retention_days") * MINUTES_PER_DAY,
            basal_rate=value(prescription, "basal_rate"),
            patient_bolus_rate=value(prescription, "patient_bolus_rate"),
            lockout_period=value(prescription, "lockout_period"),
            max_patient_boluses=int(value(prescription, "max_patient_boluses")),
            reservoir_volume=value(prescription, "reservoir_volume"),
            total_volume=value(prescription, "total_volume"),
            total_duration=value(prescription, "total_duration"),
            patient_id=prescription["patient_id"]["value"],
            drug=database["drug"],
            basal_rate_low=value(database, "basal_rate_low"),
            basal_rate_high=value(database, "basal_rate_high"),
            volume_high=value(database, "volume_high"),
            authorized_clinicians=tuple(data["clinicians"]["authorized"]),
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
    invalid_values: list[str] = field(default_factory=list)
    """Prescription values found outside the drug database limits by the last validation (GPCA-R36)."""
    configuring_since: Fraction | None = None
    """Time on the clock when the clinician began to configure the prescription (GPCA-R39)."""
    audio: str = "enabled"
    """Audio alarm setting of the clinician: enabled, disabled or silenced (GPCA-R48)."""
    sounding: list[Alarm] = field(default_factory=list)
    """Active notifications whose audio alarm sounds (GPCA-R45, GPCA-R49)."""
    raised_at: dict[Alarm, Fraction] = field(default_factory=dict)
    """Time on the clock when each active notification occurred (GPCA-R51)."""
    operational_log: list[dict] = field(default_factory=list)
    """Operational log entries (GPCA-R54, GPCA-R55, GPCA-R57); kept while the pump is off (GPCA-R59)."""
    error_log: list[dict] = field(default_factory=list)
    """Error log entries (GPCA-R56); kept while the pump is off (GPCA-R59)."""
    next_log: Fraction | None = None
    """Time on the clock of the next periodic operational log entry (GPCA-R54)."""

    def enter(self, mode: Mode) -> None:
        if mode is not self.mode:
            self.mode = mode
            self.mode_since = self.clock
            if mode is not Mode.OFF:
                self.log_operational(self.clock)

    # Logs
    def log_operational(self, time: Fraction) -> None:
        """Operational log entry of a log interval or a mode transition (GPCA-R54)."""
        self.operational_log.append(
            {
                "time": time,
                "patient": self.parameters.patient_id,
                "prescription": self.prescription,
                "mode": self.mode.value,
                "flow_rate": self.mode_rate(),
            }
        )

    def advance(self, minutes: Fraction) -> None:
        """Move the clock; while the pump is on, write an operational entry at every log interval (GPCA-R54)."""
        self.clock += minutes
        while self.mode is not Mode.OFF and self.next_log is not None and self.next_log <= self.clock:
            self.log_operational(self.next_log)
            self.next_log += self.parameters.log_interval

    def prune_logs(self) -> None:
        """Drop the entries older than their retention period (GPCA-R59); the newer ones are kept."""
        p = self.parameters
        self.error_log = [e for e in self.error_log if self.clock - e["time"] <= p.error_log_retention]
        self.operational_log = [
            e for e in self.operational_log if self.clock - e["time"] <= p.operational_log_retention
        ]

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
            self.prune_logs()
            self.next_log = self.clock + self.parameters.log_interval
            self.enter(Mode.IDLE)
            self.reset_variables()
            self.editable = True

    def power_off(self) -> None:
        """System stop: the infusion stops and every notification is cancelled (GPCA-R22)."""
        if self.mode is not Mode.OFF:
            self.enter(Mode.OFF)
            self.alarms.clear()
            self.sounding.clear()
            self.raised_at.clear()

    def cancel(self, alarm: Alarm, logged: bool = True) -> None:
        """Remove an active notification with its inhibits and its sound (GPCA-R45); used by GPCA-T35 directly.

        A cancel of the clinician is written to the operational log (GPCA-R57); `logged` is False when the pump
        itself clears a notification (a successful validation, GPCA-R37).
        """
        if alarm in self.alarms:
            self.alarms.remove(alarm)
            self.raised_at.pop(alarm, None)
            if logged:
                self.operational_log.append({"time": self.clock, "cancelled": alarm.name})
        if alarm in self.sounding:
            self.sounding.remove(alarm)
        if alarm in INHIBITS_PATIENT_BOLUS and not INHIBITS_PATIENT_BOLUS & set(self.alarms):
            self.bolus_inhibited = False

    def cancel_top(self) -> None:
        """The clinician cancels the notification at the top of the list, one at a time (GPCA-R44)."""
        if self.alarms:
            self.cancel(self.in_effect)

    @property
    def in_effect(self) -> Alarm | None:
        """Notification whose actions apply: highest priority, then most restrictive, then newest (GPCA-R41 to R46)."""
        if not self.alarms:
            return None
        ordered = sorted(
            enumerate(self.alarms), key=lambda item: (RANK[item[1].priority], RESTRICTIVENESS.get(item[1], 0), item[0])
        )
        return ordered[-1][1]

    def display(self) -> list[str]:
        """Names of the active notifications, by priority, then newest first (GPCA-R47)."""
        return [alarm.name for alarm in self.alarms_in_display_order()]

    def display_entries(self) -> list[tuple[str, Fraction]]:
        """Name and time of each active notification, in the order of the display (GPCA-R51)."""
        return [(alarm.name, self.raised_at[alarm]) for alarm in self.alarms_in_display_order()]

    def alarms_in_display_order(self) -> list[Alarm]:
        ordered = sorted(enumerate(self.alarms), key=lambda item: (-RANK[item[1].priority], -item[0]))
        return [alarm for _, alarm in ordered]

    def set_audio(self, setting: str) -> None:
        """The clinician disables, silences or enables the audio alarm (GPCA-R48)."""
        if setting not in ("enabled", "disabled", "silenced"):
            raise ValueError(setting)
        self.audio = setting

    def begin_configuration(self) -> None:
        """The clinician begins to edit the prescription values (GPCA-R39)."""
        if self.mode is not Mode.OFF and self.configuring_since is None:
            self.configuring_since = self.clock

    def edit_prescription(self, prescription: Prescription, clinician: str | None = None) -> bool:
        """Validate and save the prescription (GPCA-R11, GPCA-R36, GPCA-R37); return whether it was saved.

        Only an authorized clinician may configure (GPCA-R58); `clinician` None stands for the first authorized
        clinician, as in the scenarios written before batch 4.
        """
        p = self.parameters
        if self.mode is not Mode.IDLE:
            return False
        if (p.authorized_clinicians[0] if clinician is None else clinician) not in p.authorized_clinicians:
            return False
        self.invalid_values = []
        if prescription.drug != p.drug:
            self.invalid_values.append("drug")
        if p.basal_rate_low is None or p.basal_rate_high is None:
            self.raise_alarm(DRUG_SAFE_VALUE_NOT_PRESENT)
        if (p.basal_rate_low is not None and prescription.basal_rate < p.basal_rate_low) or (
            p.basal_rate_high is not None and prescription.basal_rate > p.basal_rate_high
        ):
            self.invalid_values.append("basal_rate")
        missing = p.basal_rate_low is None or p.basal_rate_high is None
        saved = not self.invalid_values and not missing
        if saved:
            self.prescription = prescription
            self.editable = False
            self.configuring_since = None
            self.cancel(DRUG_SAFE_VALUE_NOT_PRESENT, logged=False)
        else:
            self.editable = True
        return saved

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
        """Let some minutes pass; paused or configuring for longer than the maximum raises a notification."""
        self.advance(minutes)
        if self.mode is Mode.PAUSED and self.clock - self.mode_since > self.parameters.max_paused_duration:
            self.raise_alarm(PAUSED_TIME)
        since = self.configuring_since
        if since is not None and self.clock - since > self.parameters.config_warning_duration:
            self.raise_alarm(CONFIG_TIME)

    def pause(self, alarm: Alarm) -> None:
        self.enter(Mode.PAUSED)
        self.raise_alarm(alarm)

    def raise_alarm(self, alarm: Alarm) -> None:
        """Make a notification active; one that inhibits the infusion pauses the basal infusion (GPCA-R31)."""
        new = alarm not in self.alarms
        if new:
            self.alarms.append(alarm)
            self.raised_at[alarm] = self.clock
            if alarm in AUDIBLE and self.audio == "enabled":
                self.sounding.append(alarm)
        if self.mode is Mode.BASAL and self.infusion_inhibited:
            self.enter(Mode.PAUSED)
        if new:
            self.error_log.append(
                {"time": self.clock, "notification": alarm.name, "mode": self.mode.value, "volume_left": self.reservoir}
            )

    def apply_highest(self, raised: list[tuple[Alarm, Callable[[], None]]]) -> None:
        """Of notifications raised together, apply those of highest priority, then most restrictive (GPCA-R19, R41)."""
        if raised:
            alarm, actions = max(raised, key=lambda item: (RANK[item[0].priority], RESTRICTIVENESS.get(item[0], 0)))
            actions()
            self.raise_alarm(alarm)

    def return_to_idle(self) -> None:
        self.enter(Mode.IDLE)

    def complete_infusion(self) -> None:
        """End of the infusion (GPCA-R16): log the totals of the prescription (GPCA-R55), then IDLE mode."""
        self.operational_log.append(
            {
                "time": self.clock,
                "patient": self.parameters.patient_id,
                "total_volume": self.volume_infused,
                "total_duration": self.infusion_duration,
            }
        )
        self.return_to_idle()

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
        self.advance(minutes)
        self.infusion_duration += minutes
        self.volume_infused += self.output_rate() * minutes / 60
        raised = []
        if self.volume_infused > self.parameters.volume_high:
            raised.append((OVER_INFUSION_VTBI, lambda: self.pause(OVER_INFUSION_VTBI)))
        total_volume, total_duration = self.prescription.total_volume, self.prescription.total_duration
        if (total_duration is not None and self.infusion_duration >= total_duration) or (
            total_volume is not None and self.volume_infused >= total_volume
        ):
            raised.append((INFUSION_COMPLETE, self.complete_infusion))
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
