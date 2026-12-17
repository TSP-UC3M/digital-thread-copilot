// GPCA infusion pump: logical model in SysML v2 textual notation (plan step D3, ADR-0004).
// Written by the group. The AADL architecture of the source (S3 of data/gpca/PROVENANCE.md) is linked,
// not copied; each part names the closest AADL package by name only. Identifiers in angle brackets are the
// short names used by the knowledge graph and the reference links (data/gpca-xl/gold-links.csv).
// Structure and allocation only: no behaviour (states, actions) is modelled.
package GPCA {

    // Ports
    port def <'GPCA-ME15'> FlowCommandPort {
        doc /* Commanded flow rate, from the infusion controller to the pump mechanism. */
    }
    port def <'GPCA-ME16'> FlowMeasurementPort {
        doc /* Measured flow rate, from the flow sensor to the controllers. */
    }
    port def <'GPCA-ME17'> AlarmSignalPort {
        doc /* Active notification and its priority, from the alarm manager to the notifiers. */
    }
    port def <'GPCA-ME18'> BolusRequestPort {
        doc /* Bolus request of the patient, from the button to the bolus manager. */
    }

    // Parts
    part def <'GPCA-ME02'> ModeController {
        doc /* Holds the infusion mode: off, idle, therapy (basal, square bolus, patient bolus) or paused. Closest package of the AADL model (S3), by name: Top_Level_Mode. */
    }
    part def <'GPCA-ME03'> InfusionController {
        doc /* Computes the commanded flow rate for the current mode. Closest package of the AADL model (S3), by name: Infusion_Manager. */
        port flowCommand : FlowCommandPort;
        port flowMeasurement : FlowMeasurementPort;
    }
    part def <'GPCA-ME04'> BolusManager {
        doc /* Grants or ignores the bolus requests of the patient. No package of the same name in the AADL model (S3). */
        port bolusRequest : BolusRequestPort;
    }
    part def <'GPCA-ME05'> AlarmManager {
        doc /* Detects exceptional conditions and raises notifications with their priority. Closest package of the AADL model (S3), by name: Alarm. */
        port flowMeasurement : FlowMeasurementPort;
        port alarmSignal : AlarmSignalPort;
    }
    part def <'GPCA-ME06'> PrescriptionManager {
        doc /* Holds, validates and saves the prescription. Closest package of the AADL model (S3), by name: Config. */
    }
    part def <'GPCA-ME07'> DrugLibraryInterface {
        doc /* Gives the limits of the selected drug from the hospital drug database. No package of the same name in the AADL model (S3). */
    }
    part def <'GPCA-ME08'> PumpMechanism {
        doc /* Moves the drug from the reservoir to the delivery line. Closest package of the AADL model (S3), by name: GPCA_HW_Actuators. */
        port flowCommand : FlowCommandPort;
    }
    part def <'GPCA-ME09'> FlowSensor {
        doc /* Measures the output flow rate. Closest package of the AADL model (S3), by name: GPCA_HW_Sensors. */
        port flowMeasurement : FlowMeasurementPort;
    }
    part def <'GPCA-ME10'> AirInLineSensor {
        doc /* Detects air bubbles in the delivery line. Closest package of the AADL model (S3), by name: GPCA_HW_Sensors. */
    }
    part def <'GPCA-ME11'> ReservoirSensor {
        doc /* Measures the volume of drug left in the reservoir. Closest package of the AADL model (S3), by name: GPCA_HW_Sensors. */
    }
    part def <'GPCA-ME12'> ClinicianInterface {
        doc /* Data entry and visual notification for the clinician. No package of the same name in the AADL model (S3). */
        port alarmSignal : AlarmSignalPort;
    }
    part def <'GPCA-ME13'> PatientBolusButton {
        doc /* Lets the patient request a bolus. No package of the same name in the AADL model (S3). */
        port bolusRequest : BolusRequestPort;
    }
    part def <'GPCA-ME14'> AudioNotifier {
        doc /* Emits the audible sound of a notification. No package of the same name in the AADL model (S3). */
        port alarmSignal : AlarmSignalPort;
    }
    // Parts added in batch 1 of data/gpca-xl (plan step B3); not compared with the AADL model (S3)
    part def <'GPCA-ME19'> DeliveryMonitor {
        doc /* Adds up the volume infused and the infusion duration and compares them with the programmed totals and the drug database limits. */
    }
    part def <'GPCA-ME20'> ReverseFlowDetector {
        doc /* Detects drug flowing back from the delivery line and times each episode and their total. */
    }
    part def <'GPCA-ME21'> NotificationArbiter {
        doc /* Chooses, among the notifications raised at the same time, the one of highest priority whose actions are applied. */
    }
    part def <'GPCA-ME22'> AudioSilenceTimer {
        doc /* Times a temporary silence of the audio alarm and enables the audio alarm again at the end of it. */
    }
    part def <'GPCA-ME01'> InfusionPump {
        doc /* The pump as a whole. Closest package of the AADL model (S3), by name: GPCA_Device. */
        part modeController : ModeController;
        part infusionController : InfusionController;
        part bolusManager : BolusManager;
        part alarmManager : AlarmManager;
        part prescriptionManager : PrescriptionManager;
        part drugLibraryInterface : DrugLibraryInterface;
        part pumpMechanism : PumpMechanism;
        part flowSensor : FlowSensor;
        part airInLineSensor : AirInLineSensor;
        part reservoirSensor : ReservoirSensor;
        part clinicianInterface : ClinicianInterface;
        part patientBolusButton : PatientBolusButton;
        part audioNotifier : AudioNotifier;
        part deliveryMonitor : DeliveryMonitor;
        part reverseFlowDetector : ReverseFlowDetector;
        part notificationArbiter : NotificationArbiter;
        part audioSilenceTimer : AudioSilenceTimer;
    }

    // Dependencies between model elements (a change of the second may affect the first)
    dependency from InfusionController to ModeController;
    dependency from InfusionController to PumpMechanism;
    dependency from InfusionController to FlowSensor;
    dependency from InfusionController to AlarmManager;
    dependency from InfusionController to PrescriptionManager;
    dependency from BolusManager to PatientBolusButton;
    dependency from BolusManager to PrescriptionManager;
    dependency from AlarmManager to FlowSensor;
    dependency from AlarmManager to AirInLineSensor;
    dependency from AlarmManager to ReservoirSensor;
    dependency from AudioNotifier to AlarmManager;
    dependency from PrescriptionManager to DrugLibraryInterface;
    dependency from PrescriptionManager to ClinicianInterface;
    dependency from ModeController to ClinicianInterface;
    dependency from DeliveryMonitor to FlowSensor;
    dependency from DeliveryMonitor to PrescriptionManager;
    dependency from DeliveryMonitor to DrugLibraryInterface;
    dependency from ReverseFlowDetector to FlowSensor;
    dependency from AlarmManager to DeliveryMonitor;
    dependency from AlarmManager to ReverseFlowDetector;
    dependency from ModeController to DeliveryMonitor;
    dependency from NotificationArbiter to AlarmManager;
    dependency from AudioNotifier to NotificationArbiter;
    dependency from AudioNotifier to AudioSilenceTimer;
    dependency from AudioSilenceTimer to ClinicianInterface;

    // Requirements: the texts repeat data/gpca-xl/requirements.yaml, which is the source (checked by a test)
    requirement def <'GPCA-R01'> NoDeliveryWhenOff {
        doc /* While the pump is in OFF mode, the pump shall deliver no drug (output flow rate equal to zero). */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R02'> NoDeliveryWhenIdle {
        doc /* While the pump is in IDLE mode, the pump shall deliver no drug (output flow rate equal to zero). */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R03'> BasalFlowWithinTolerance {
        doc /* While the pump is in BASAL mode, the pump shall deliver the drug at the programmed basal flow rate, with a deviation of at most the maximum flow tolerance. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R04'> PatientBolusFlowWithinTolerance {
        doc /* While the pump is in PATIENT BOLUS mode, the pump shall deliver the drug at the programmed patient bolus flow rate, with a deviation of at most the maximum flow tolerance. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R05'> PatientBolusLockout {
        doc /* When the patient requests a bolus before the programmed lockout period has elapsed since the end of the most recent patient bolus, the pump shall ignore the request. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R06'> OverInfusionPausesDelivery {
        doc /* When the output flow rate exceeds the programmed flow rate of the current mode by more than the maximum flow tolerance, the pump shall pause the infusion and raise a high-priority over-infusion alarm. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R07'> UnderInfusionWarning {
        doc /* When the output flow rate is lower than the programmed flow rate of the current mode by more than the maximum flow tolerance, the pump shall raise a medium-priority under-infusion notification and continue the infusion. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R08'> EmptyReservoirPausesDelivery {
        doc /* When the volume of drug in the reservoir falls below the empty-reservoir threshold, the pump shall pause the infusion and raise a high-priority empty-reservoir alarm. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R09'> AirInLinePausesDelivery {
        doc /* When a single air bubble larger than the single-bubble limit, or air bubbles whose total volume exceeds the cumulative limit, pass through the delivery line, the pump shall pause the infusion and raise a high-priority air-embolism alarm. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R10'> KeepVeinOpenWhenPaused {
        doc /* While the pump is in PAUSED mode, the pump shall deliver the drug at the keep-vein-open flow rate, with a deviation of at most the maximum flow tolerance. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R11'> PrescriptionWithinDrugLimits {
        doc /* When the clinician initiates an infusion with edited prescription values and a value is outside the limits of the hospital drug database for the selected drug, the pump shall refuse to save the prescription and let the clinician edit the values again. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R12'> AudioAlarmOnNotification {
        doc /* When a notification that requires an audio alarm occurs, the pump shall emit an audible sound at the configured audio level, unless the audio alarm is disabled or silenced. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R13'> LowReservoirNotification {
        doc /* When the volume of drug in the reservoir falls below the low-reservoir threshold during therapy, the pump shall raise a high-priority low-reservoir notification, end any bolus in progress, refuse new bolus requests and continue the basal infusion. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R14'> OverInfusionVtbiPausesDelivery {
        doc /* When the volume of drug infused during therapy exceeds the maximum safe volume to be infused of the hospital drug database for the selected drug, the pump shall pause the infusion and raise a high-priority over-infusion-VTBI alarm. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R15'> ReverseDeliveryPausesDelivery {
        doc /* When the drug flows back from the delivery line for longer than the continuous reverse-delivery limit, or for a total time longer than the cumulative reverse-delivery limit, the pump shall pause the infusion and raise a high-priority reverse-delivery alarm. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R16'> InfusionCompleteReturnsToIdle {
        doc /* When the infusion duration reaches the programmed total duration, or the volume infused reaches the programmed total volume to be infused, during an active infusion, the pump shall return to IDLE mode and raise a low-priority infusion-complete notification. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R17'> ManualInhibitPausesActiveInfusion {
        doc /* When the clinician commands an infusion inhibit during an active infusion, the pump shall enter PAUSED mode and raise a medium-priority infusion-manually-inhibited notification. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R18'> ManualInhibitStopsPausedInfusion {
        doc /* When the clinician commands an infusion inhibit while the pump is in PAUSED mode, the pump shall return to IDLE mode and raise a medium-priority infusion-stopped-manually notification. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R19'> HighestPriorityNotificationApplies {
        doc /* When notifications of different priorities occur at the same time, the pump shall apply the actions of the notification of highest priority. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R20'> AudioReenabledAfterSilence {
        doc /* When the audio alarm has been silenced temporarily for the audio-enable duration, the pump shall enable the audio alarm again. */
        subject pump : InfusionPump;
    }

    // The system under study and the allocation of the requirements
    part pump : InfusionPump;

    requirement r01 : NoDeliveryWhenOff;
    satisfy r01 by pump.modeController;
    satisfy r01 by pump.infusionController;
    requirement r02 : NoDeliveryWhenIdle;
    satisfy r02 by pump.modeController;
    satisfy r02 by pump.infusionController;
    requirement r03 : BasalFlowWithinTolerance;
    satisfy r03 by pump.infusionController;
    satisfy r03 by pump.flowSensor;
    requirement r04 : PatientBolusFlowWithinTolerance;
    satisfy r04 by pump.infusionController;
    satisfy r04 by pump.bolusManager;
    requirement r05 : PatientBolusLockout;
    satisfy r05 by pump.bolusManager;
    requirement r06 : OverInfusionPausesDelivery;
    satisfy r06 by pump.infusionController;
    satisfy r06 by pump.alarmManager;
    satisfy r06 by pump.flowSensor;
    requirement r07 : UnderInfusionWarning;
    satisfy r07 by pump.alarmManager;
    satisfy r07 by pump.flowSensor;
    requirement r08 : EmptyReservoirPausesDelivery;
    satisfy r08 by pump.alarmManager;
    satisfy r08 by pump.reservoirSensor;
    requirement r09 : AirInLinePausesDelivery;
    satisfy r09 by pump.alarmManager;
    satisfy r09 by pump.airInLineSensor;
    requirement r10 : KeepVeinOpenWhenPaused;
    satisfy r10 by pump.modeController;
    satisfy r10 by pump.infusionController;
    requirement r11 : PrescriptionWithinDrugLimits;
    satisfy r11 by pump.prescriptionManager;
    satisfy r11 by pump.drugLibraryInterface;
    requirement r12 : AudioAlarmOnNotification;
    satisfy r12 by pump.alarmManager;
    satisfy r12 by pump.audioNotifier;
    requirement r13 : LowReservoirNotification;
    satisfy r13 by pump.alarmManager;
    satisfy r13 by pump.reservoirSensor;
    satisfy r13 by pump.bolusManager;
    requirement r14 : OverInfusionVtbiPausesDelivery;
    satisfy r14 by pump.alarmManager;
    satisfy r14 by pump.deliveryMonitor;
    satisfy r14 by pump.drugLibraryInterface;
    requirement r15 : ReverseDeliveryPausesDelivery;
    satisfy r15 by pump.alarmManager;
    satisfy r15 by pump.reverseFlowDetector;
    requirement r16 : InfusionCompleteReturnsToIdle;
    satisfy r16 by pump.modeController;
    satisfy r16 by pump.deliveryMonitor;
    requirement r17 : ManualInhibitPausesActiveInfusion;
    satisfy r17 by pump.modeController;
    satisfy r17 by pump.clinicianInterface;
    requirement r18 : ManualInhibitStopsPausedInfusion;
    satisfy r18 by pump.modeController;
    satisfy r18 by pump.clinicianInterface;
    requirement r19 : HighestPriorityNotificationApplies;
    satisfy r19 by pump.alarmManager;
    satisfy r19 by pump.notificationArbiter;
    requirement r20 : AudioReenabledAfterSilence;
    satisfy r20 by pump.audioNotifier;
    satisfy r20 by pump.audioSilenceTimer;

    // Dependencies between requirements (a change of the second may affect the first)
    dependency from r12 to r06;
    dependency from r12 to r08;
    dependency from r12 to r09;
    dependency from r19 to r14;
    dependency from r19 to r16;
    dependency from r20 to r12;
}
