// Simple Vehicle Model: structural subset in SysML v2 textual notation (plan step X17, second case study).
// Derived from "SysML v2 Spec Annex A SimpleVehicleModel.sysml" (2023-02 release) of the SysML v2 release
// repository (S1 of data/svm/PROVENANCE.md), licensed under the Eclipse Public License 2.0 (data/svm/
// LICENSE-EPL-2.0). Copyright of the source: the copyright holders listed in the README of that repository.
// This file is a modified work under the same licence (EPL-2.0). Changes: only the part and port
// definitions of configuration vehicle_b, the satisfy relationships of its two specifications and the
// derivation of the engine mass requirement are kept, renamed with short names for the knowledge graph;
// attributes, actions, states, interfaces and analyses are left out; the dependencies are our reading of
// the connections and mass attributes of vehicle_b; the requirement texts are our own wording
// (data/svm/requirements.yaml is the source, checked by a test).
package SVM {

    // Ports
    port def <'SVM-ME12'> DrivePwrPort {
        doc /* Torque from the engine to the clutch of the transmission. Source: PortDefinitions::DrivePwrPort. */
    }
    port def <'SVM-ME13'> FuelPort {
        doc /* Fuel from the fuel tank to the engine. Source: PortDefinitions::FuelPort. */
    }
    port def <'SVM-ME14'> ControlPort {
        doc /* Control commands from the vehicle controller to the engine. Source: PortDefinitions::ControlPort. */
    }
    port def <'SVM-ME15'> SpeedSensorPort {
        doc /* Measured speed, from the speed sensor to the cruise controller. Source: PortDefinitions::SpeedSensorPort. */
    }
    port def <'SVM-ME16'> IgnitionCmdPort {
        doc /* Ignition command of the driver, to the vehicle and its engine. Source: PortDefinitions::IgnitionCmdPort. */
    }

    // Parts
    part def <'SVM-ME02'> Engine {
        doc /* Generates the torque that moves the vehicle. Source: PartDefinitions::Engine. */
        port drivePwrPort : DrivePwrPort;
        port fuelInPort : FuelPort;
        port engineControlPort : ControlPort;
        port ignitionCmdPort : IgnitionCmdPort;
    }
    part def <'SVM-ME03'> Transmission {
        doc /* Amplifies the torque of the engine with its gear ratio. Source: PartDefinitions::Transmission. */
        port clutchPort : DrivePwrPort;
    }
    part def <'SVM-ME04'> Driveshaft {
        doc /* Transfers the torque from the transmission to the rear axle assembly. Source: PartDefinitions::Driveshaft. */
    }
    part def <'SVM-ME05'> AxleAssembly {
        doc /* Axle, differential and wheels; distributes the torque to the wheels. Source: PartDefinitions::AxleAssembly. */
    }
    part def <'SVM-ME06'> FuelTank {
        doc /* Stores the fuel and feeds the engine. Source: PartDefinitions::FuelTank. */
        port fuelOutPort : FuelPort;
    }
    part def <'SVM-ME07'> VehicleController {
        doc /* Software that switches the vehicle on and off and controls the engine. Source: PartDefinitions::VehicleController. */
        port controlPort : ControlPort;
    }
    part def <'SVM-ME08'> CruiseController {
        doc /* Software that holds the set speed, part of the vehicle controller. Source: PartDefinitions::CruiseController. */
        port speedSensorPort : SpeedSensorPort;
    }
    part def <'SVM-ME09'> SpeedSensor {
        doc /* Measures the speed of the vehicle. Source: PartDefinitions::SpeedSensor. */
        port speedSensorPort : SpeedSensorPort;
    }
    part def <'SVM-ME10'> StarterMotor {
        doc /* Turns the engine through its flywheel to start it. Source: PartDefinitions::StarterMotor. */
    }
    part def <'SVM-ME11'> Wheel {
        doc /* Transfers the torque of the axle to the road. Source: PartDefinitions::Wheel. */
    }
    part def <'SVM-ME01'> Vehicle {
        doc /* The vehicle as a whole, configuration vehicle_b. Source: PartDefinitions::Vehicle and VehicleConfiguration_b::PartsTree::vehicle_b. */
        port ignitionCmdPort : IgnitionCmdPort;
        part engine : Engine;
        part transmission : Transmission;
        part driveshaft : Driveshaft;
        part rearAxleAssembly : AxleAssembly;
        part fuelTank : FuelTank;
        part vehicleController : VehicleController;
        part cruiseController : CruiseController;
        part speedSensor : SpeedSensor;
        part starterMotor : StarterMotor;
        part wheel : Wheel;
    }

    // Dependencies between model elements (a change of the second may affect the first)
    dependency from Transmission to Engine;
    dependency from Driveshaft to Transmission;
    dependency from AxleAssembly to Driveshaft;
    dependency from Wheel to AxleAssembly;
    dependency from Engine to FuelTank;
    dependency from Engine to VehicleController;
    dependency from Engine to StarterMotor;
    dependency from VehicleController to CruiseController;
    dependency from CruiseController to SpeedSensor;
    dependency from Vehicle to Engine;
    dependency from Vehicle to Transmission;
    dependency from Vehicle to Driveshaft;
    dependency from Vehicle to FuelTank;

    // Requirements: the texts repeat data/svm/requirements.yaml, which is the source (checked by a test)
    requirement def <'SVM-R01'> VehicleMassLimit {
        doc /* The vehicle shall have a total mass, with a full fuel tank of 60 kg, of at most 2000 kg. */
        subject vehicle : Vehicle;
    }
    requirement def <'SVM-R02'> CityFuelEconomy {
        doc /* While it carries a cargo of at most 500 kg, the vehicle shall reach an average fuel economy of at least 10 km/L in the city driving scenario. */
        subject vehicle : Vehicle;
    }
    requirement def <'SVM-R03'> HighwayFuelEconomy {
        doc /* While it carries a cargo of at most 500 kg, the vehicle shall reach an average fuel economy of at least 12.75 km/L in the highway driving scenario. */
        subject vehicle : Vehicle;
    }
    requirement def <'SVM-R04'> EngineMassLimit {
        doc /* The engine shall have a total mass of at most 200 kg. */
        subject engine : Engine;
    }
    requirement def <'SVM-R05'> EngineTorqueCurve {
        doc /* The engine shall generate, at each engine speed, the torque given for that speed by the torque table of the engine specification. */
        subject engine : Engine;
    }
    requirement def <'SVM-R06'> EngineDrivePowerOutput {
        doc /* The engine shall provide a connection point that transfers its torque to the transmission. */
        subject engine : Engine;
    }
    requirement def <'SVM-R07'> VehicleReliability {
        doc /* The vehicle shall have a reliability at least equal to the required reliability. */
        subject vehicle : Vehicle;
    }

    // The system under study and the allocation of the requirements
    part vehicle : Vehicle;

    requirement r01 : VehicleMassLimit;
    satisfy r01 by vehicle;
    requirement r02 : CityFuelEconomy;
    satisfy r02 by vehicle;
    requirement r03 : HighwayFuelEconomy;
    satisfy r03 by vehicle;
    requirement r04 : EngineMassLimit;
    satisfy r04 by vehicle.engine;
    requirement r05 : EngineTorqueCurve;
    satisfy r05 by vehicle.engine;
    requirement r06 : EngineDrivePowerOutput;
    satisfy r06 by vehicle.engine;
    requirement r07 : VehicleReliability;

    // Dependencies between requirements (a change of the second may affect the first):
    // the engine mass requirement is derived from the vehicle mass requirement in the source
    dependency from r04 to r01;
}
