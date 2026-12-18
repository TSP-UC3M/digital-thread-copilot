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
    // Parts added in batch 2 of data/gpca-xl (plan step B4a); not compared with the AADL model (S3)
    part def <'GPCA-ME23'> PowerManager {
        doc /* Handles the system start and stop commands: switches the pump on and off and sets the infusion variables back to their default values. */
    }
    part def <'GPCA-ME24'> SquareBolusScheduler {
        doc /* Starts and ends the square boluses at the programmed interval and duration during an active infusion. */
    }
    part def <'GPCA-ME25'> ModeTimer {
        doc /* Times how long the pump stays in IDLE or PAUSED mode and signals when the maximum duration of the mode is passed. */
    }
    part def <'GPCA-ME26'> InhibitManager {
        doc /* Holds the infusion, square bolus and patient bolus inhibits set by the active notifications. */
    }
    // Parts added in batch 3 of data/gpca-xl (plan step B4b); not compared with the AADL model (S3)
    part def <'GPCA-ME27'> ConfigurationTimer {
        doc /* Times how long the clinician configures the prescription and signals when the configuration warning duration or the maximum configuration duration is passed. */
    }
    part def <'GPCA-ME28'> NotificationList {
        doc /* Holds the active notifications in order of priority and time, gives the one in effect and removes them one at a time when the clinician cancels them. */
    }
    part def <'GPCA-ME29'> AudioSettings {
        doc /* Holds the setting of the audio alarm chosen by the clinician: enabled, disabled or silenced. */
    }
    // Parts added in batch 4 of data/gpca-xl (plan step B4c); not compared with the AADL model (S3)
    part def <'GPCA-ME30'> EventLog {
        doc /* Writes the operational log and the error log with the date and time of each entry and keeps them for their retention period, also while the pump is switched off. */
    }
    part def <'GPCA-ME31'> AccessControl {
        doc /* Checks that the person who configures the pump is an authorized clinician. */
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
        part powerManager : PowerManager;
        part squareBolusScheduler : SquareBolusScheduler;
        part modeTimer : ModeTimer;
        part inhibitManager : InhibitManager;
        part configurationTimer : ConfigurationTimer;
        part notificationList : NotificationList;
        part audioSettings : AudioSettings;
        part eventLog : EventLog;
        part accessControl : AccessControl;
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
    dependency from ModeController to PowerManager;
    dependency from PowerManager to ClinicianInterface;
    dependency from PowerManager to AlarmManager;
    dependency from SquareBolusScheduler to PrescriptionManager;
    dependency from InfusionController to SquareBolusScheduler;
    dependency from AlarmManager to ModeTimer;
    dependency from InhibitManager to AlarmManager;
    dependency from ModeController to InhibitManager;
    dependency from BolusManager to InhibitManager;
    dependency from ConfigurationTimer to PrescriptionManager;
    dependency from AlarmManager to ConfigurationTimer;
    dependency from NotificationList to AlarmManager;
    dependency from NotificationArbiter to NotificationList;
    dependency from NotificationList to ClinicianInterface;
    dependency from InhibitManager to NotificationList;
    dependency from AudioSettings to ClinicianInterface;
    dependency from AudioSettings to AudioSilenceTimer;
    dependency from AudioNotifier to AudioSettings;
    dependency from EventLog to ModeController;
    dependency from EventLog to AlarmManager;
    dependency from EventLog to DeliveryMonitor;
    dependency from EventLog to NotificationList;
    dependency from PrescriptionManager to AccessControl;
    dependency from AccessControl to ClinicianInterface;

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
    requirement def <'GPCA-R21'> SystemStartEntersIdle {
        doc /* When the clinician commands a system start while the pump is in OFF mode, the pump shall enter IDLE mode and set its infusion variables back to their default values. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R22'> SystemStopReturnsToOff {
        doc /* When the clinician commands a system stop while the pump is on, the pump shall stop the infusion, cancel every active notification and enter OFF mode. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R23'> InfusionNeedsSavedPrescription {
        doc /* While the pump is on, the pump shall start an infusion only if a prescription has been saved. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R24'> ConfirmedInitiateStartsBasal {
        doc /* When the clinician confirms the start of an infusion and the infusion is not inhibited, the pump shall set the infusion duration and the volume infused to zero and enter BASAL mode. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R25'> ConfirmedInitiateWhileInhibitedPauses {
        doc /* When the clinician confirms the start of an infusion while the infusion is inhibited, the pump shall set the infusion duration and the volume infused to zero, enter PAUSED mode and raise a medium-priority infusion-inhibited notification. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R26'> IdleTimeNotification {
        doc /* When the pump stays in IDLE mode for longer than the maximum idle duration, the pump shall raise a low-priority idle-time notification. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R27'> SquareBolusSchedule {
        doc /* While the infusion is active, the pump shall start a square bolus at each programmed square bolus interval and end it after the programmed square bolus duration, until the programmed total duration has elapsed. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R28'> FrequentBolusRequestsNotification {
        doc /* When the patient requests a bolus during the lockout period or while a patient bolus is in progress, the pump shall ignore the request and raise a low-priority frequent-bolus-requests notification. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R29'> BolusExceededNotification {
        doc /* When the patient requests a bolus after the programmed maximum number of patient boluses has been given, the pump shall ignore the request, inhibit further patient boluses and raise a medium-priority bolus-exceeded notification. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R30'> ValidBolusRequestStartsPatientBolus {
        doc /* When the patient requests a bolus in BASAL mode while neither the infusion nor the patient bolus is inhibited, the lockout period has elapsed and the maximum number of patient boluses has not been reached, the pump shall enter PATIENT BOLUS mode. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R31'> InhibitedInfusionPausesBasal {
        doc /* When the infusion becomes inhibited while the pump is in BASAL mode, the pump shall enter PAUSED mode. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R32'> PausedTimeNotification {
        doc /* When the pump stays in PAUSED mode for longer than the maximum paused duration, the pump shall raise a low-priority paused-time notification. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R33'> InitiateIgnoredWhileInhibited {
        doc /* When the clinician commands the start of the infusion in PAUSED mode while the infusion is inhibited, the pump shall stay in PAUSED mode. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R34'> InitiateResumesBasalFromPaused {
        doc /* When the clinician commands the start of the infusion in PAUSED mode and the infusion is not inhibited, the pump shall enter BASAL mode. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R35'> DrugDatabaseNotReachable {
        doc /* When the hospital drug database cannot be reached while the prescription values are validated, the pump shall refuse to save the values and raise a low-priority drug-database-not-reachable notification. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R36'> DrugSafeValueNotPresent {
        doc /* When a drug safe value needed to validate a prescription value is missing from the hospital drug database, the pump shall skip the check of that value, raise a low-priority drug-safe-value-not-present notification naming the missing value and go on checking the other values. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R37'> ValidPrescriptionSaved {
        doc /* When the validation of the prescription values raises no notification, the pump shall save the prescription, cancel the notifications of earlier validations and allow the infusion to start with the new values. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R38'> ConfigurationKeepsActivePrescription {
        doc /* While the clinician configures new prescription values, the pump shall stay in its current mode with the active prescription until the new values are saved and started. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R39'> ConfigTimeNotification {
        doc /* When the clinician configures the prescription for longer than the configuration warning duration, the pump shall raise a low-priority config-time notification. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R40'> UnsavedConfigurationCleared {
        doc /* When the clinician configures the prescription for longer than the maximum configuration duration, the pump shall clear the values not yet saved and raise an unsaved-configuration-cleared notification. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R41'> EqualPriorityMostRestrictiveApplies {
        doc /* When notifications of the same priority occur at the same time, the pump shall apply the actions of the most restrictive one. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R42'> HigherPriorityNotificationTakesOver {
        doc /* When a notification of higher priority, or of the same priority with more restrictive actions, occurs while another notification is in effect, the pump shall apply the actions of the new notification. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R43'> LowPriorityNotificationQueued {
        doc /* When a low-priority notification occurs while a high-priority notification is in effect, the pump shall add the new notification to the list of active notifications and keep applying the high-priority one. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R44'> CancelNotificationsFromTop {
        doc /* When the clinician cancels notifications, the pump shall cancel them one at a time, starting from the top of the list of active notifications. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R45'> CancelClearsInhibitsAndAudio {
        doc /* When the clinician cancels a notification, the pump shall clear the inhibits set by that notification and stop its audio alarm. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R46'> NextNotificationAfterCancel {
        doc /* When a notification is cancelled, the pump shall apply the actions of the next active notification, chosen by priority, then by the most recent. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R47'> NotificationListDisplayOrder {
        doc /* While notifications are active, the pump shall display all of them, ordered by priority and, within a priority, newest first. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R48'> AudioSettingCommands {
        doc /* When the clinician commands an audio disable, a temporary audio silence or an audio enable, the pump shall set the audio alarm to disabled, silenced or enabled as commanded. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R49'> NoSoundWhileDisabledOrSilenced {
        doc /* While the audio alarm is disabled or silenced, the pump shall emit no audible sound for any notification. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R50'> AudioRepeatedAfterSilence {
        doc /* When the audio alarm is enabled again at the end of a temporary silence, the pump shall sound again the audio alarm of every notification that needs one and is still active. */
        subject pump : InfusionPump;
    }

    requirement def <'GPCA-R51'> NotificationNameAndTimeDisplayed {
        doc /* While notifications are active, the pump shall display the name of each active notification together with the time at which it occurred. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R52'> ListRedisplayedAfterCancel {
        doc /* When the clinician cancels a notification, the pump shall remove it from the displayed list and display the remaining active notifications. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R53'> LogAllDataWhileOn {
        doc /* While the pump is switched on, the pump shall log all its operational data and error data. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R54'> OperationalLogEntry {
        doc /* While the pump is switched on, the pump shall write an operational log entry at every log interval and at every mode transition, with the date, the time, the patient identifier, the prescription, the current mode and the current flow rate. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R55'> InfusionTotalsLogged {
        doc /* When an infusion completes, the pump shall add to the operational log the total volume infused and the total time spent in an active infusion for that prescription. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R56'> NotificationErrorLogged {
        doc /* When a notification of the notification table occurs, the pump shall write an error log entry with the date, the time, the description of the notification, the current mode and the volume of drug left. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R57'> CancelledNotificationLogged {
        doc /* When the clinician cancels a notification, the pump shall write an operational log entry with the date, the time and the description of the cancelled notification. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R58'> OnlyAuthorizedClinicianConfigures {
        doc /* When anyone other than an authorized clinician tries to configure the pump, the pump shall refuse the configuration. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R59'> LogDataRetention {
        doc /* While the pump holds log data, the pump shall keep the error log data of the most recent 30 days and the operational log data of the most recent 15 days, also while it is switched off. */
        subject pump : InfusionPump;
    }
    requirement def <'GPCA-R60'> SavedPrescriptionRetention {
        doc /* When a prescription has been saved, the pump shall keep the last saved prescription for 15 days, also while it is switched off. */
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
    requirement r21 : SystemStartEntersIdle;
    satisfy r21 by pump.modeController;
    satisfy r21 by pump.powerManager;
    requirement r22 : SystemStopReturnsToOff;
    satisfy r22 by pump.modeController;
    satisfy r22 by pump.powerManager;
    satisfy r22 by pump.alarmManager;
    requirement r23 : InfusionNeedsSavedPrescription;
    satisfy r23 by pump.modeController;
    satisfy r23 by pump.prescriptionManager;
    requirement r24 : ConfirmedInitiateStartsBasal;
    satisfy r24 by pump.modeController;
    satisfy r24 by pump.inhibitManager;
    satisfy r24 by pump.deliveryMonitor;
    requirement r25 : ConfirmedInitiateWhileInhibitedPauses;
    satisfy r25 by pump.modeController;
    satisfy r25 by pump.inhibitManager;
    satisfy r25 by pump.deliveryMonitor;
    satisfy r25 by pump.alarmManager;
    requirement r26 : IdleTimeNotification;
    satisfy r26 by pump.modeTimer;
    satisfy r26 by pump.alarmManager;
    requirement r27 : SquareBolusSchedule;
    satisfy r27 by pump.squareBolusScheduler;
    satisfy r27 by pump.infusionController;
    requirement r28 : FrequentBolusRequestsNotification;
    satisfy r28 by pump.bolusManager;
    satisfy r28 by pump.alarmManager;
    requirement r29 : BolusExceededNotification;
    satisfy r29 by pump.bolusManager;
    satisfy r29 by pump.alarmManager;
    satisfy r29 by pump.inhibitManager;
    requirement r30 : ValidBolusRequestStartsPatientBolus;
    satisfy r30 by pump.bolusManager;
    satisfy r30 by pump.modeController;
    satisfy r30 by pump.patientBolusButton;
    requirement r31 : InhibitedInfusionPausesBasal;
    satisfy r31 by pump.modeController;
    satisfy r31 by pump.inhibitManager;
    requirement r32 : PausedTimeNotification;
    satisfy r32 by pump.modeTimer;
    satisfy r32 by pump.alarmManager;
    requirement r33 : InitiateIgnoredWhileInhibited;
    satisfy r33 by pump.modeController;
    satisfy r33 by pump.inhibitManager;
    requirement r34 : InitiateResumesBasalFromPaused;
    satisfy r34 by pump.modeController;
    satisfy r34 by pump.inhibitManager;
    satisfy r34 by pump.clinicianInterface;
    requirement r35 : DrugDatabaseNotReachable;
    satisfy r35 by pump.prescriptionManager;
    satisfy r35 by pump.drugLibraryInterface;
    satisfy r35 by pump.alarmManager;
    requirement r36 : DrugSafeValueNotPresent;
    satisfy r36 by pump.prescriptionManager;
    satisfy r36 by pump.drugLibraryInterface;
    satisfy r36 by pump.alarmManager;
    requirement r37 : ValidPrescriptionSaved;
    satisfy r37 by pump.prescriptionManager;
    satisfy r37 by pump.alarmManager;
    requirement r38 : ConfigurationKeepsActivePrescription;
    satisfy r38 by pump.prescriptionManager;
    satisfy r38 by pump.modeController;
    satisfy r38 by pump.infusionController;
    requirement r39 : ConfigTimeNotification;
    satisfy r39 by pump.configurationTimer;
    satisfy r39 by pump.alarmManager;
    requirement r40 : UnsavedConfigurationCleared;
    satisfy r40 by pump.configurationTimer;
    satisfy r40 by pump.prescriptionManager;
    satisfy r40 by pump.alarmManager;
    requirement r41 : EqualPriorityMostRestrictiveApplies;
    satisfy r41 by pump.notificationArbiter;
    satisfy r41 by pump.alarmManager;
    requirement r42 : HigherPriorityNotificationTakesOver;
    satisfy r42 by pump.notificationArbiter;
    satisfy r42 by pump.alarmManager;
    requirement r43 : LowPriorityNotificationQueued;
    satisfy r43 by pump.notificationArbiter;
    satisfy r43 by pump.notificationList;
    requirement r44 : CancelNotificationsFromTop;
    satisfy r44 by pump.notificationList;
    satisfy r44 by pump.clinicianInterface;
    requirement r45 : CancelClearsInhibitsAndAudio;
    satisfy r45 by pump.notificationList;
    satisfy r45 by pump.inhibitManager;
    satisfy r45 by pump.audioNotifier;
    requirement r46 : NextNotificationAfterCancel;
    satisfy r46 by pump.notificationList;
    satisfy r46 by pump.notificationArbiter;
    requirement r47 : NotificationListDisplayOrder;
    satisfy r47 by pump.notificationList;
    satisfy r47 by pump.clinicianInterface;
    requirement r48 : AudioSettingCommands;
    satisfy r48 by pump.audioSettings;
    satisfy r48 by pump.clinicianInterface;
    satisfy r48 by pump.audioSilenceTimer;
    requirement r49 : NoSoundWhileDisabledOrSilenced;
    satisfy r49 by pump.audioSettings;
    satisfy r49 by pump.audioNotifier;
    requirement r50 : AudioRepeatedAfterSilence;
    satisfy r50 by pump.audioSilenceTimer;
    satisfy r50 by pump.audioNotifier;
    satisfy r50 by pump.notificationList;
    requirement r51 : NotificationNameAndTimeDisplayed;
    satisfy r51 by pump.notificationList;
    satisfy r51 by pump.clinicianInterface;
    requirement r52 : ListRedisplayedAfterCancel;
    satisfy r52 by pump.notificationList;
    satisfy r52 by pump.clinicianInterface;
    requirement r53 : LogAllDataWhileOn;
    satisfy r53 by pump.eventLog;
    satisfy r53 by pump.powerManager;
    requirement r54 : OperationalLogEntry;
    satisfy r54 by pump.eventLog;
    satisfy r54 by pump.modeController;
    satisfy r54 by pump.prescriptionManager;
    satisfy r54 by pump.infusionController;
    requirement r55 : InfusionTotalsLogged;
    satisfy r55 by pump.eventLog;
    satisfy r55 by pump.deliveryMonitor;
    requirement r56 : NotificationErrorLogged;
    satisfy r56 by pump.eventLog;
    satisfy r56 by pump.alarmManager;
    satisfy r56 by pump.reservoirSensor;
    requirement r57 : CancelledNotificationLogged;
    satisfy r57 by pump.eventLog;
    satisfy r57 by pump.notificationList;
    satisfy r57 by pump.clinicianInterface;
    requirement r58 : OnlyAuthorizedClinicianConfigures;
    satisfy r58 by pump.accessControl;
    satisfy r58 by pump.clinicianInterface;
    satisfy r58 by pump.prescriptionManager;
    requirement r59 : LogDataRetention;
    satisfy r59 by pump.eventLog;
    satisfy r59 by pump.powerManager;
    requirement r60 : SavedPrescriptionRetention;
    satisfy r60 by pump.prescriptionManager;
    satisfy r60 by pump.powerManager;

    // Dependencies between requirements (a change of the second may affect the first)
    dependency from r12 to r06;
    dependency from r12 to r08;
    dependency from r12 to r09;
    dependency from r19 to r14;
    dependency from r19 to r16;
    dependency from r20 to r12;
    dependency from r25 to r24;
    dependency from r28 to r05;
    dependency from r30 to r05;
    dependency from r30 to r29;
    dependency from r31 to r17;
    dependency from r34 to r33;
    dependency from r37 to r36;
    dependency from r37 to r11;
    dependency from r41 to r19;
    dependency from r42 to r41;
    dependency from r43 to r42;
    dependency from r45 to r44;
    dependency from r46 to r44;
    dependency from r46 to r41;
    dependency from r49 to r48;
    dependency from r50 to r20;
    dependency from r50 to r12;
    dependency from r51 to r47;
    dependency from r52 to r44;
    dependency from r52 to r47;
    dependency from r54 to r53;
    dependency from r55 to r53;
    dependency from r55 to r16;
    dependency from r56 to r53;
    dependency from r57 to r53;
    dependency from r57 to r45;
    dependency from r59 to r53;
    dependency from r60 to r37;
}
