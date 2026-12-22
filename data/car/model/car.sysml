// Car lights: logical model in SysML v2 textual notation (version 3, step V3-3, ADR-0004).
// Written by the group from the architecture of sections 3 to 5 of the ABZ 2020 specification (source S1 of
// data/car/PROVENANCE.md), which is linked, not copied; each part names the element of S1 it stands for, or says
// that the group introduced it. Identifiers in angle brackets are the short names used by the knowledge graph and
// the reference links (data/car/gold-links.csv). Structure and allocation only: no behaviour is modelled.
package CAR {

    // Ports
    port def <'CAR-ME33'> LampCommandPort {
        doc /* Commanded brightness of a lamp, in percent, from a light controller to the lamp. */
    }
    port def <'CAR-ME34'> DriverCommandPort {
        doc /* Position of a lever or switch moved by the driver, to the controllers that read it. */
    }
    port def <'CAR-ME35'> SensorValuePort {
        doc /* Measured value or state of a sensor, to the controllers that read it. */
    }
    port def <'CAR-ME36'> FlashPhasePort {
        doc /* Bright or dark part of the current flashing cycle, from the flash generator to the controllers of flashing lamps. */
    }
    port def <'CAR-ME37'> TargetSpeedPort {
        doc /* Target speed of the adaptive cruise control, to the adaptive high beam. */
    }

    // Parts: controllers, then the elements moved by the driver, the sensors and the configuration
    part def <'CAR-ME02'> DirectionIndicatorController {
        doc /* Decides which side flashes, from the pitman arm: direction blinking and tip-blinking. Function direction blinking of the source. */
        port driverCommand : DriverCommandPort;
        port flashPhase : FlashPhasePort;
    }
    part def <'CAR-ME03'> HazardWarningController {
        doc /* Flashes both sides while the hazard warning light switch is on and chooses the bright to dark ratio from the key. Function hazard warning light of the source. */
        port driverCommand : DriverCommandPort;
        port flashPhase : FlashPhasePort;
    }
    part def <'CAR-ME04'> FlashGenerator {
        doc /* Times the flashing cycles and completes each one before the next. Introduced by us: the source gives the timing in requirements only. */
        port flashPhase : FlashPhasePort;
    }
    part def <'CAR-ME05'> LowBeamController {
        doc /* Lights the low beam headlights by hand, by brightness or as daytime running light. Function low beam headlights of the source. */
        port driverCommand : DriverCommandPort;
        port brightness : SensorValuePort;
        port lampCommand : LampCommandPort;
    }
    part def <'CAR-ME06'> AmbientLightController {
        doc /* Prolongs the low beam headlights for a time after the ignition is switched off. Sub-function ambient light of the source. */
        port brightness : SensorValuePort;
    }
    part def <'CAR-ME07'> ParkingLightController {
        doc /* Lights one side of a parked car with little power. Sub-function parking light of the source. */
        port lampCommand : LampCommandPort;
    }
    part def <'CAR-ME08'> CorneringLightController {
        doc /* Lights the inside of a turn at low speed. Function cornering light of the source. */
        port speed : SensorValuePort;
        port lampCommand : LampCommandPort;
    }
    part def <'CAR-ME09'> ManualHighBeamController {
        doc /* Lights the high beam headlights with fixed values, by the flasher or by the pushed pitman arm. Part of the high beam functions of the source. */
        port driverCommand : DriverCommandPort;
        port lampCommand : LampCommandPort;
    }
    part def <'CAR-ME10'> AdaptiveHighBeamController {
        doc /* Sets the distance and the strength of the high beam headlights from the speed and the oncoming traffic. Function adaptive high beam of the source. */
        port oncomingTraffic : SensorValuePort;
        port targetSpeed : TargetSpeedPort;
        port lampCommand : LampCommandPort;
    }
    part def <'CAR-ME11'> BrakeLightController {
        doc /* Lights or flashes the brake lamps from the brake request. Function emergency brake light of the source. */
        port brakePedal : SensorValuePort;
        port lampCommand : LampCommandPort;
    }
    part def <'CAR-ME12'> ReverseLightController {
        doc /* Lights the reverse lamps from the state of the gearbox. Function reverse light of the source. */
        port lampCommand : LampCommandPort;
    }
    part def <'CAR-ME13'> TailLampController {
        doc /* Chooses between the normal light of the tail lamps and their use as rear direction indicators. Introduced by us: the source shares these lamps between functions. */
        port flashPhase : FlashPhasePort;
        port lampCommand : LampCommandPort;
    }
    part def <'CAR-ME14'> VoltageMonitor {
        doc /* Compares the supply voltage with the subvoltage and overvoltage limits. Signal voltageBattery of the source. */
        port voltage : SensorValuePort;
    }
    part def <'CAR-ME15'> LampPowerStage {
        doc /* Drives every exterior lamp at the commanded brightness, limited when the voltage is too high. Introduced by us for the overvoltage rule of the source. */
        port lampCommand : LampCommandPort;
    }
    part def <'CAR-ME16'> AdaptiveCruiseControl {
        doc /* Holds the desired speed and the distance to the vehicle ahead, and gives the target speed. Placed in the driver assistance module (ADAS) of the source. */
        port driverCommand : DriverCommandPort;
        port targetSpeed : TargetSpeedPort;
    }
    part def <'CAR-ME17'> PitmanArm {
        doc /* Lever for direction blinking (up and down) and high beam (push and pull). Pitman arm of the source, read by its steering column switch module. */
        port driverCommand : DriverCommandPort;
    }
    part def <'CAR-ME18'> LightRotarySwitch {
        doc /* Switch with the positions Off, Auto and On. Exterior lamp switch of the source. */
        port driverCommand : DriverCommandPort;
    }
    part def <'CAR-ME19'> HazardWarningSwitch {
        doc /* Toggle switch of the hazard warning light. On the upper control panel of the source. */
        port driverCommand : DriverCommandPort;
    }
    part def <'CAR-ME20'> DarknessSwitch {
        doc /* Toggle switch of the darkness mode, in armored cars only. On the upper control panel of the source. */
        port driverCommand : DriverCommandPort;
    }
    part def <'CAR-ME21'> CruiseControlLever {
        doc /* Lever that activates, sets and deactivates the cruise control. Cruise control arm of the source. */
        port driverCommand : DriverCommandPort;
    }
    part def <'CAR-ME22'> IgnitionLock {
        doc /* Gives the state of the ignition key: not inserted, inserted or ignition on. Electronic ignition starter switch of the source. */
        port keyState : SensorValuePort;
    }
    part def <'CAR-ME23'> BrightnessSensor {
        doc /* Measures the brightness outside the car. Rain and light sensor of the source. */
        port brightness : SensorValuePort;
    }
    part def <'CAR-ME24'> Camera {
        doc /* Detects oncoming vehicles and gives its own state. Signals oncommingTraffic and cameraState of the source. */
        port oncomingTraffic : SensorValuePort;
    }
    part def <'CAR-ME25'> RadarSensor {
        doc /* Measures the distance to the vehicle ahead. Radar sensors of the source. */
        port distance : SensorValuePort;
    }
    part def <'CAR-ME26'> SpeedSensor {
        doc /* Measures the speed of the car. Wheel speed sensor of the source. */
        port speed : SensorValuePort;
    }
    part def <'CAR-ME27'> SteeringAngleSensor {
        doc /* Measures the angle of the steering wheel. Signal steeringAngle of the source. */
        port angle : SensorValuePort;
    }
    part def <'CAR-ME28'> BrakePedalSensor {
        doc /* Measures the deflection of the brake pedal. Brake pedal of the source. */
        port brakePedal : SensorValuePort;
    }
    part def <'CAR-ME29'> GearSensor {
        doc /* Tells whether the reverse gear is engaged. Signal reverseGear of the source. */
        port reverseGear : SensorValuePort;
    }
    part def <'CAR-ME30'> DoorSensor {
        doc /* Tells whether all doors are closed. Door control units of the source. */
        port doors : SensorValuePort;
    }
    part def <'CAR-ME31'> VehicleConfiguration {
        doc /* Holds the market and the armored option of the car. Parameters marketCode and armoredVehicle of the source. */
    }
    part def <'CAR-ME32'> InstrumentClusterSettings {
        doc /* Holds the choices of the driver for the daytime running light and the ambient light. Instrument cluster of the source. */
    }
    part def <'CAR-ME01'> Car {
        doc /* The car, limited to its exterior lights and the part of the speed control they need. */
        part directionIndicatorController : DirectionIndicatorController;
        part hazardWarningController : HazardWarningController;
        part flashGenerator : FlashGenerator;
        part lowBeamController : LowBeamController;
        part ambientLightController : AmbientLightController;
        part parkingLightController : ParkingLightController;
        part corneringLightController : CorneringLightController;
        part manualHighBeamController : ManualHighBeamController;
        part adaptiveHighBeamController : AdaptiveHighBeamController;
        part brakeLightController : BrakeLightController;
        part reverseLightController : ReverseLightController;
        part tailLampController : TailLampController;
        part voltageMonitor : VoltageMonitor;
        part lampPowerStage : LampPowerStage;
        part adaptiveCruiseControl : AdaptiveCruiseControl;
        part pitmanArm : PitmanArm;
        part lightRotarySwitch : LightRotarySwitch;
        part hazardWarningSwitch : HazardWarningSwitch;
        part darknessSwitch : DarknessSwitch;
        part cruiseControlLever : CruiseControlLever;
        part ignitionLock : IgnitionLock;
        part brightnessSensor : BrightnessSensor;
        part camera : Camera;
        part radarSensor : RadarSensor;
        part speedSensor : SpeedSensor;
        part steeringAngleSensor : SteeringAngleSensor;
        part brakePedalSensor : BrakePedalSensor;
        part gearSensor : GearSensor;
        part doorSensor : DoorSensor;
        part vehicleConfiguration : VehicleConfiguration;
        part instrumentClusterSettings : InstrumentClusterSettings;
    }

    // Dependencies between model elements (a change of the second may affect the first)
    dependency from DirectionIndicatorController to PitmanArm;
    dependency from DirectionIndicatorController to IgnitionLock;
    dependency from DirectionIndicatorController to FlashGenerator;
    dependency from DirectionIndicatorController to HazardWarningController;
    dependency from HazardWarningController to HazardWarningSwitch;
    dependency from HazardWarningController to IgnitionLock;
    dependency from HazardWarningController to FlashGenerator;
    dependency from LowBeamController to LightRotarySwitch;
    dependency from LowBeamController to IgnitionLock;
    dependency from LowBeamController to BrightnessSensor;
    dependency from LowBeamController to AmbientLightController;
    dependency from LowBeamController to InstrumentClusterSettings;
    dependency from LowBeamController to LampPowerStage;
    dependency from LowBeamController to DirectionIndicatorController;
    dependency from LowBeamController to VehicleConfiguration;
    dependency from AmbientLightController to IgnitionLock;
    dependency from AmbientLightController to BrightnessSensor;
    dependency from AmbientLightController to DoorSensor;
    dependency from AmbientLightController to DarknessSwitch;
    dependency from AmbientLightController to VoltageMonitor;
    dependency from AmbientLightController to InstrumentClusterSettings;
    dependency from ParkingLightController to LightRotarySwitch;
    dependency from ParkingLightController to PitmanArm;
    dependency from ParkingLightController to IgnitionLock;
    dependency from ParkingLightController to AmbientLightController;
    dependency from ParkingLightController to VoltageMonitor;
    dependency from ParkingLightController to LampPowerStage;
    dependency from CorneringLightController to LowBeamController;
    dependency from CorneringLightController to DirectionIndicatorController;
    dependency from CorneringLightController to SpeedSensor;
    dependency from CorneringLightController to SteeringAngleSensor;
    dependency from CorneringLightController to GearSensor;
    dependency from CorneringLightController to DarknessSwitch;
    dependency from CorneringLightController to VoltageMonitor;
    dependency from CorneringLightController to LampPowerStage;
    dependency from ManualHighBeamController to PitmanArm;
    dependency from ManualHighBeamController to LightRotarySwitch;
    dependency from ManualHighBeamController to Camera;
    dependency from ManualHighBeamController to LampPowerStage;
    dependency from AdaptiveHighBeamController to PitmanArm;
    dependency from AdaptiveHighBeamController to LightRotarySwitch;
    dependency from AdaptiveHighBeamController to Camera;
    dependency from AdaptiveHighBeamController to SpeedSensor;
    dependency from AdaptiveHighBeamController to AdaptiveCruiseControl;
    dependency from AdaptiveHighBeamController to VoltageMonitor;
    dependency from AdaptiveHighBeamController to LampPowerStage;
    dependency from BrakeLightController to BrakePedalSensor;
    dependency from BrakeLightController to AdaptiveCruiseControl;
    dependency from BrakeLightController to LampPowerStage;
    dependency from ReverseLightController to GearSensor;
    dependency from ReverseLightController to LampPowerStage;
    dependency from TailLampController to LowBeamController;
    dependency from TailLampController to ManualHighBeamController;
    dependency from TailLampController to AdaptiveHighBeamController;
    dependency from TailLampController to ParkingLightController;
    dependency from TailLampController to DirectionIndicatorController;
    dependency from TailLampController to HazardWarningController;
    dependency from TailLampController to VehicleConfiguration;
    dependency from TailLampController to LampPowerStage;
    dependency from LampPowerStage to VoltageMonitor;
    dependency from AdaptiveCruiseControl to CruiseControlLever;
    dependency from AdaptiveCruiseControl to RadarSensor;
    dependency from AdaptiveCruiseControl to SpeedSensor;
    dependency from DarknessSwitch to VehicleConfiguration;

    // Requirements: the texts repeat data/car/requirements.yaml, which is the source (checked by a test)
    requirement def <'CAR-R01'> DirectionBlinkingLeft {
        doc /* When the driver engages the pitman arm in the turn-left position while the ignition is on, the car shall flash all left direction indicators together, with equal bright and dark times, at 60 flashes per minute with a deviation of at most 6. */
        subject car : Car;
    }
    requirement def <'CAR-R02'> TipBlinkingLeft {
        doc /* When the driver holds the pitman arm in the tip-left position for less than 0.5 seconds, the car shall flash all left direction indicators for three flashing cycles. */
        subject car : Car;
    }
    requirement def <'CAR-R03'> NewRequestStopsTipBlinking {
        doc /* When the driver asks for the other direction or switches the hazard warning light on during the three cycles of a tip-blinking, the car shall stop the tip-blinking and start the flashing asked for. */
        subject car : Car;
    }
    requirement def <'CAR-R04'> HeldTipBlinkingLeft {
        doc /* While the driver holds the pitman arm in the tip-left position for longer than 0.5 seconds, the car shall go on flashing all left direction indicators until the arm leaves that position. */
        subject car : Car;
    }
    requirement def <'CAR-R05'> BlinkingRight {
        doc /* When the driver moves the pitman arm to the turn-right or tip-right position, the car shall flash the right direction indicators under the same rules as those of the left side. */
        subject car : Car;
    }
    requirement def <'CAR-R06'> DaytimeLightDimmedWhileBlinking {
        doc /* While a car sold in the USA or Canada flashes a direction with the daytime running light on, the car shall dim the daytime running light of the flashing side by 50 %. */
        subject car : Car;
    }
    requirement def <'CAR-R07'> RepeatedTipBlinkingRequest {
        doc /* When the driver asks for the same direction again during the three cycles of a tip-blinking, the car shall complete the current flashing cycle and then carry out the new request. */
        subject car : Car;
    }
    requirement def <'CAR-R08'> HazardWarningFlashing {
        doc /* While the hazard warning light switch is on, the car shall flash all direction indicators together, with a bright to dark ratio of 1:1 when the ignition key is in the lock and of 1:2 when it is not. */
        subject car : Car;
    }
    requirement def <'CAR-R09'> HazardRatioAdaptation {
        doc /* When the ignition key is inserted or removed while the hazard warning light flashes, the car shall apply the new bright to dark ratio after at most two complete flashing cycles. */
        subject car : Car;
    }
    requirement def <'CAR-R10'> FlashingCycleDuration {
        doc /* While any direction indicator flashes, the car shall make each flashing cycle last 1 second. */
        subject car : Car;
    }
    requirement def <'CAR-R11'> FlashingCycleCompleted {
        doc /* When another flashing is asked for during a flashing cycle, the car shall complete the bright and dark parts of that cycle before it starts a new one. */
        subject car : Car;
    }
    requirement def <'CAR-R12'> DirectionBlinkingAfterHazard {
        doc /* When the hazard warning light is switched off while the ignition is on and the pitman arm is engaged for a direction, the car shall start the direction blinking of that side. */
        subject car : Car;
    }
    requirement def <'CAR-R13'> HazardOverridesTipBlinking {
        doc /* While the hazard warning light is on, the car shall ignore any request for tip-blinking and stop a tip-blinking that was in progress. */
        subject car : Car;
    }
    requirement def <'CAR-R14'> LowBeamSwitchedOn {
        doc /* While the ignition is on and the light rotary switch is in position On, the car shall light the low beam headlights. */
        subject car : Car;
    }
    requirement def <'CAR-R15'> LowBeamHalfPowerWithoutIgnition {
        doc /* When the driver turns the light rotary switch to On while the key is inserted with the ignition off, the car shall light the low beam headlights at 50 %, unless the ambient light is active. */
        subject car : Car;
    }
    requirement def <'CAR-R16'> LowBeamOffInAutoWithoutIgnition {
        doc /* When the driver turns the light rotary switch to Auto while the ignition is off, the car shall switch the low beam headlights off or keep them off, even with the daytime running light, as soon as no ambient light is active. */
        subject car : Car;
    }
    requirement def <'CAR-R17'> DaytimeRunningLight {
        doc /* While the daytime running light is selected, the car shall keep the low beam headlights on from the start of the engine until the ignition key is removed, unless the ambient light takes over. */
        subject car : Car;
    }
    requirement def <'CAR-R18'> AutomaticLowBeam {
        doc /* While the ignition is on and the light rotary switch is in position Auto, the car shall light the low beam headlights below 200 lx, switch them off above 250 lx and keep them on for at least 3 seconds. */
        subject car : Car;
    }
    requirement def <'CAR-R19'> AmbientLight {
        doc /* When the ignition is switched off with the low beam headlights on, the ambient light selected and less than 200 lx outside, the car shall keep the low beam headlights at 100 % for 30 seconds, counted again each time a door is opened or closed or the key is inserted or removed. */
        subject car : Car;
    }
    requirement def <'CAR-R20'> NoAmbientLightInDarknessMode {
        doc /* While the darkness switch of an armored car is on, the car shall not light the low beam headlights as ambient light. */
        subject car : Car;
    }
    requirement def <'CAR-R21'> TailLampsWithHeadlights {
        doc /* While the low beam or the high beam headlights are on, the car shall light the tail lamps too. */
        subject car : Car;
    }
    requirement def <'CAR-R22'> TailLampsAsIndicators {
        doc /* While a car sold in the USA or Canada flashes its direction indicators, the car shall flash the tail lamps of the same side as rear direction indicators, in place of their normal light. */
        subject car : Car;
    }
    requirement def <'CAR-R23'> CorneringLight {
        doc /* When direction blinking is asked for while the low beam headlights are on and the car drives slower than 10 km/h, the car shall light the cornering light of that side and, 5 seconds after the end of the blinking, fade it out in 1 second. */
        subject car : Car;
    }
    requirement def <'CAR-R24'> NoCorneringLightInDarknessMode {
        doc /* While the darkness switch of an armored car is on, the car shall keep the cornering lights off. */
        subject car : Car;
    }
    requirement def <'CAR-R25'> CorneringLightFromSteering {
        doc /* While the steering wheel is turned by more than 10 degrees without direction blinking, with the low beam headlights on and a speed below 10 km/h, the car shall light the cornering light of the side of the turn. */
        subject car : Car;
    }
    requirement def <'CAR-R26'> CorneringLightsInReverse {
        doc /* While the reverse gear is engaged, the car shall light both cornering lights. */
        subject car : Car;
    }
    requirement def <'CAR-R27'> ParkingLight {
        doc /* While the key is not inserted, the light rotary switch is in position On and the pitman arm is engaged for a side, the car shall light the low beam headlight and the tail lamp of that side at 10 %, once no ambient light is active. */
        subject car : Car;
    }
    requirement def <'CAR-R28'> NormalLampBrightness {
        doc /* While no other requirement asks for a lower value, the car shall light the low beam lamps, brake lamps, direction indicators, tail lamps, cornering lights and reverse lamps at 100 %. */
        subject car : Car;
    }
    requirement def <'CAR-R29'> HeadlampFlasher {
        doc /* While the driver pulls the pitman arm, the car shall light the high beam headlights. */
        subject car : Car;
    }
    requirement def <'CAR-R30'> ManualHighBeam {
        doc /* When the driver pushes the pitman arm while the light rotary switch is in position On, the car shall light the high beam headlights with a fixed illumination distance of 220 m and a luminous strength of 100 %. */
        subject car : Car;
    }
    requirement def <'CAR-R31'> AdaptiveHighBeamActivation {
        doc /* When the driver pushes the pitman arm while the light rotary switch is in position Auto, the car shall activate the adaptive high beam. */
        subject car : Car;
    }
    requirement def <'CAR-R32'> AdaptiveHighBeamCurves {
        doc /* While the adaptive high beam is active, the speed is above 30 km/h and the camera sees no oncoming vehicle, the car shall set, within 2 seconds, the illumination distance and the luminous strength given for the speed by the characteristic curves. */
        subject car : Car;
    }
    requirement def <'CAR-R33'> HighBeamReducedForOncomingVehicle {
        doc /* When the camera detects an oncoming vehicle while the high beam headlights are on, the car shall reduce, within 0.5 seconds, the illumination distance to 65 m and the luminous strength to 30 %. */
        subject car : Car;
    }
    requirement def <'CAR-R34'> HighBeamRestored {
        doc /* When the camera no longer detects an oncoming vehicle, the car shall restore the high beam illumination after 2 seconds. */
        subject car : Car;
    }
    requirement def <'CAR-R35'> IlluminationDistanceRange {
        doc /* While the adaptive high beam lights the road, the car shall keep the illumination distance between 100 m and 300 m, as a function of the speed. */
        subject car : Car;
    }
    requirement def <'CAR-R36'> IlluminationFromTargetSpeed {
        doc /* While an adaptive cruise control sets a target speed, the car shall take that target speed, not the actual speed, to compute the illumination distance. */
        subject car : Car;
    }
    requirement def <'CAR-R37'> AdaptiveHighBeamDeactivation {
        doc /* When the driver moves the pitman arm back to its horizontal neutral position, the car shall switch the adaptive high beam off at once, without fading, and go back to the low beam headlights. */
        subject car : Car;
    }
    requirement def <'CAR-R38'> BrakeLamps {
        doc /* When the brake pedal is pressed by more than 3 degrees, the car shall light all brake lamps until the pedal is back below 1 degree. */
        subject car : Car;
    }
    requirement def <'CAR-R39'> EmergencyBrakeLight {
        doc /* When the brake pedal is pressed by more than 40 degrees, the car shall flash all brake lamps with equal bright and dark times, 6 times per second with a deviation of at most 1, until the pedal is fully released. */
        subject car : Car;
    }
    requirement def <'CAR-R40'> ReverseLight {
        doc /* While the reverse gear is engaged, the car shall light the reverse lamps. */
        subject car : Car;
    }
    requirement def <'CAR-R41'> NoAdaptiveHighBeamAtSubvoltage {
        doc /* While the supply voltage is below 8.5 V, the car shall not offer the adaptive high beam. */
        subject car : Car;
    }
    requirement def <'CAR-R42'> FlasherAtSubvoltage {
        doc /* When the driver pulls the pitman arm while the light rotary switch is in position Auto, the car shall light the high beam headlights even if the supply voltage is below 8.5 V. */
        subject car : Car;
    }
    requirement def <'CAR-R43'> NoAmbientLightAtSubvoltage {
        doc /* While the supply voltage is below 8.5 V, the car shall not offer the ambient light. */
        subject car : Car;
    }
    requirement def <'CAR-R44'> NoCorneringLightAtSubvoltage {
        doc /* While the supply voltage is below 8.5 V, the car shall keep the cornering lights off. */
        subject car : Car;
    }
    requirement def <'CAR-R45'> ParkingLightOffAtSubvoltage {
        doc /* When the supply voltage falls below 8.5 V, the car shall switch an active parking light off. */
        subject car : Car;
    }
    requirement def <'CAR-R46'> LightLimitedAtOvervoltage {
        doc /* While the supply voltage is above 14.5 V, the car shall limit every light that is on to 100 % minus 20 % for each volt above 14.5 V. */
        subject car : Car;
    }
    requirement def <'CAR-R47'> FixedDistanceAtOvervoltage {
        doc /* While the supply voltage is above 14.5 V, the car shall set the illumination distance of the high beam headlights to a fixed 220 m. */
        subject car : Car;
    }
    requirement def <'CAR-R48'> ManualHighBeamWithoutCamera {
        doc /* When the driver pushes the pitman arm with the light rotary switch in position Auto while the camera is not ready, the car shall light the high beam headlights as in manual use, at 220 m and 100 %. */
        subject car : Car;
    }
    requirement def <'CAR-R49'> CruiseControlDesiredSpeed {
        doc /* When the driver pulls the cruise control lever, the car shall take as desired speed the previous desired speed or, if there is none, the current speed. */
        subject car : Car;
    }
    requirement def <'CAR-R50'> CruiseControlDeactivation {
        doc /* When the driver pushes the cruise control lever away, the car shall deactivate the cruise control and hold no target speed. */
        subject car : Car;
    }
    requirement def <'CAR-R51'> SafetyDistanceBraking {
        doc /* When the distance to the vehicle ahead falls below the safety distance for the current speed, the car shall brake by itself with a deceleration of at most 3 m/s2. */
        subject car : Car;
    }
    requirement def <'CAR-R52'> BrakeLampsWhenSystemBrakes {
        doc /* When the speed control brakes the car, the car shall light the brake lamps as if the driver had pressed the brake pedal. */
        subject car : Car;
    }

    // The system under study and the allocation of the requirements
    part car : Car;

    requirement r01 : DirectionBlinkingLeft;
    satisfy r01 by car.directionIndicatorController;
    satisfy r01 by car.flashGenerator;
    satisfy r01 by car.pitmanArm;
    requirement r02 : TipBlinkingLeft;
    satisfy r02 by car.directionIndicatorController;
    satisfy r02 by car.pitmanArm;
    requirement r03 : NewRequestStopsTipBlinking;
    satisfy r03 by car.directionIndicatorController;
    satisfy r03 by car.hazardWarningController;
    requirement r04 : HeldTipBlinkingLeft;
    satisfy r04 by car.directionIndicatorController;
    satisfy r04 by car.pitmanArm;
    requirement r05 : BlinkingRight;
    satisfy r05 by car.directionIndicatorController;
    satisfy r05 by car.flashGenerator;
    requirement r06 : DaytimeLightDimmedWhileBlinking;
    satisfy r06 by car.lowBeamController;
    satisfy r06 by car.vehicleConfiguration;
    requirement r07 : RepeatedTipBlinkingRequest;
    satisfy r07 by car.directionIndicatorController;
    satisfy r07 by car.flashGenerator;
    requirement r08 : HazardWarningFlashing;
    satisfy r08 by car.hazardWarningController;
    satisfy r08 by car.flashGenerator;
    satisfy r08 by car.hazardWarningSwitch;
    satisfy r08 by car.ignitionLock;
    requirement r09 : HazardRatioAdaptation;
    satisfy r09 by car.hazardWarningController;
    satisfy r09 by car.ignitionLock;
    requirement r10 : FlashingCycleDuration;
    satisfy r10 by car.flashGenerator;
    requirement r11 : FlashingCycleCompleted;
    satisfy r11 by car.flashGenerator;
    requirement r12 : DirectionBlinkingAfterHazard;
    satisfy r12 by car.hazardWarningController;
    satisfy r12 by car.directionIndicatorController;
    requirement r13 : HazardOverridesTipBlinking;
    satisfy r13 by car.hazardWarningController;
    requirement r14 : LowBeamSwitchedOn;
    satisfy r14 by car.lowBeamController;
    satisfy r14 by car.lightRotarySwitch;
    requirement r15 : LowBeamHalfPowerWithoutIgnition;
    satisfy r15 by car.lowBeamController;
    satisfy r15 by car.lightRotarySwitch;
    satisfy r15 by car.ignitionLock;
    requirement r16 : LowBeamOffInAutoWithoutIgnition;
    satisfy r16 by car.lowBeamController;
    satisfy r16 by car.lightRotarySwitch;
    requirement r17 : DaytimeRunningLight;
    satisfy r17 by car.lowBeamController;
    satisfy r17 by car.instrumentClusterSettings;
    requirement r18 : AutomaticLowBeam;
    satisfy r18 by car.lowBeamController;
    satisfy r18 by car.brightnessSensor;
    requirement r19 : AmbientLight;
    satisfy r19 by car.ambientLightController;
    satisfy r19 by car.lowBeamController;
    satisfy r19 by car.doorSensor;
    requirement r20 : NoAmbientLightInDarknessMode;
    satisfy r20 by car.ambientLightController;
    satisfy r20 by car.darknessSwitch;
    requirement r21 : TailLampsWithHeadlights;
    satisfy r21 by car.tailLampController;
    requirement r22 : TailLampsAsIndicators;
    satisfy r22 by car.tailLampController;
    satisfy r22 by car.vehicleConfiguration;
    requirement r23 : CorneringLight;
    satisfy r23 by car.corneringLightController;
    satisfy r23 by car.speedSensor;
    requirement r24 : NoCorneringLightInDarknessMode;
    satisfy r24 by car.corneringLightController;
    satisfy r24 by car.darknessSwitch;
    requirement r25 : CorneringLightFromSteering;
    satisfy r25 by car.corneringLightController;
    satisfy r25 by car.steeringAngleSensor;
    requirement r26 : CorneringLightsInReverse;
    satisfy r26 by car.corneringLightController;
    satisfy r26 by car.gearSensor;
    requirement r27 : ParkingLight;
    satisfy r27 by car.parkingLightController;
    satisfy r27 by car.tailLampController;
    requirement r28 : NormalLampBrightness;
    satisfy r28 by car.lampPowerStage;
    requirement r29 : HeadlampFlasher;
    satisfy r29 by car.manualHighBeamController;
    satisfy r29 by car.pitmanArm;
    requirement r30 : ManualHighBeam;
    satisfy r30 by car.manualHighBeamController;
    satisfy r30 by car.lightRotarySwitch;
    requirement r31 : AdaptiveHighBeamActivation;
    satisfy r31 by car.adaptiveHighBeamController;
    satisfy r31 by car.pitmanArm;
    requirement r32 : AdaptiveHighBeamCurves;
    satisfy r32 by car.adaptiveHighBeamController;
    satisfy r32 by car.speedSensor;
    requirement r33 : HighBeamReducedForOncomingVehicle;
    satisfy r33 by car.adaptiveHighBeamController;
    satisfy r33 by car.camera;
    requirement r34 : HighBeamRestored;
    satisfy r34 by car.adaptiveHighBeamController;
    satisfy r34 by car.camera;
    requirement r35 : IlluminationDistanceRange;
    satisfy r35 by car.adaptiveHighBeamController;
    requirement r36 : IlluminationFromTargetSpeed;
    satisfy r36 by car.adaptiveHighBeamController;
    satisfy r36 by car.adaptiveCruiseControl;
    requirement r37 : AdaptiveHighBeamDeactivation;
    satisfy r37 by car.adaptiveHighBeamController;
    requirement r38 : BrakeLamps;
    satisfy r38 by car.brakeLightController;
    satisfy r38 by car.brakePedalSensor;
    requirement r39 : EmergencyBrakeLight;
    satisfy r39 by car.brakeLightController;
    satisfy r39 by car.brakePedalSensor;
    requirement r40 : ReverseLight;
    satisfy r40 by car.reverseLightController;
    satisfy r40 by car.gearSensor;
    requirement r41 : NoAdaptiveHighBeamAtSubvoltage;
    satisfy r41 by car.adaptiveHighBeamController;
    satisfy r41 by car.voltageMonitor;
    requirement r42 : FlasherAtSubvoltage;
    satisfy r42 by car.manualHighBeamController;
    requirement r43 : NoAmbientLightAtSubvoltage;
    satisfy r43 by car.ambientLightController;
    satisfy r43 by car.voltageMonitor;
    requirement r44 : NoCorneringLightAtSubvoltage;
    satisfy r44 by car.corneringLightController;
    satisfy r44 by car.voltageMonitor;
    requirement r45 : ParkingLightOffAtSubvoltage;
    satisfy r45 by car.parkingLightController;
    satisfy r45 by car.voltageMonitor;
    requirement r46 : LightLimitedAtOvervoltage;
    satisfy r46 by car.lampPowerStage;
    satisfy r46 by car.voltageMonitor;
    requirement r47 : FixedDistanceAtOvervoltage;
    satisfy r47 by car.adaptiveHighBeamController;
    satisfy r47 by car.voltageMonitor;
    requirement r48 : ManualHighBeamWithoutCamera;
    satisfy r48 by car.manualHighBeamController;
    satisfy r48 by car.camera;
    requirement r49 : CruiseControlDesiredSpeed;
    satisfy r49 by car.adaptiveCruiseControl;
    satisfy r49 by car.cruiseControlLever;
    requirement r50 : CruiseControlDeactivation;
    satisfy r50 by car.adaptiveCruiseControl;
    satisfy r50 by car.cruiseControlLever;
    requirement r51 : SafetyDistanceBraking;
    satisfy r51 by car.adaptiveCruiseControl;
    satisfy r51 by car.radarSensor;
    requirement r52 : BrakeLampsWhenSystemBrakes;
    satisfy r52 by car.brakeLightController;
    satisfy r52 by car.adaptiveCruiseControl;

    // Dependencies between requirements (a change of the second may affect the first)
    dependency from r01 to r10;
    dependency from r02 to r01;
    dependency from r03 to r02;
    dependency from r03 to r08;
    dependency from r04 to r02;
    dependency from r05 to r01;
    dependency from r05 to r02;
    dependency from r05 to r04;
    dependency from r06 to r01;
    dependency from r06 to r17;
    dependency from r07 to r02;
    dependency from r07 to r11;
    dependency from r08 to r10;
    dependency from r09 to r08;
    dependency from r12 to r01;
    dependency from r12 to r08;
    dependency from r13 to r02;
    dependency from r13 to r08;
    dependency from r15 to r19;
    dependency from r16 to r17;
    dependency from r16 to r19;
    dependency from r17 to r15;
    dependency from r17 to r19;
    dependency from r20 to r19;
    dependency from r21 to r14;
    dependency from r21 to r30;
    dependency from r22 to r01;
    dependency from r22 to r08;
    dependency from r22 to r21;
    dependency from r23 to r01;
    dependency from r23 to r14;
    dependency from r24 to r23;
    dependency from r25 to r23;
    dependency from r27 to r19;
    dependency from r32 to r31;
    dependency from r33 to r32;
    dependency from r34 to r33;
    dependency from r35 to r32;
    dependency from r36 to r35;
    dependency from r36 to r49;
    dependency from r37 to r31;
    dependency from r39 to r38;
    dependency from r41 to r31;
    dependency from r42 to r29;
    dependency from r42 to r30;
    dependency from r43 to r19;
    dependency from r44 to r23;
    dependency from r45 to r27;
    dependency from r46 to r28;
    dependency from r47 to r35;
    dependency from r48 to r30;
    dependency from r48 to r31;
    dependency from r50 to r49;
    dependency from r51 to r49;
    dependency from r52 to r38;
    dependency from r52 to r51;
}
