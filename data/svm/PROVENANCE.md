# Provenance and licence of the Simple Vehicle Model case study

Plan step X17 (version 2, round 2): a second case study, to check that the copilot is not tied to the GPCA
infusion pump. Same layout as `data/gpca`: requirements (YAML and its JSON Schema), a SysML v2 model, test
cases (YAML and its JSON Schema), recorded results (JUnit XML) and reference links (`gold-links.csv`).

- Source read on 2026-12-16, by an AI assistant, from the raw files of the repository on GitHub (the
  `LICENSE`, the `README.md` and the model file). Human check: pending (Ferdinand Lacroix, before the merge).

## Sources

| ID | Source | URL | Licence statement found | Handling | Used in |
| --- | --- | --- | --- | --- | --- |
| S1 | `SysML v2 Spec Annex A SimpleVehicleModel.sysml` ("2023-02 release" in the file), folder `sysml/src/examples/Vehicle Example/` of the SysML v2 release repository, branch `master` read on 2026-12-16; SHA-256 of the file read: `77d7ee54951e01c885d69d19d7359242baf22c69dcfe2d4088b0b59d56ea578d` | https://github.com/Systems-Modeling/SysML-v2-Release | `LICENSE`: Eclipse Public License 2.0. `README.md`, section "Licensing": the software and "all included KerML and SysML v2 models in this repository" are licensed under EPL 2.0 by the copyright holders it lists | Modified work: `model/svm.sysml` keeps a subset of the structure of configuration `vehicle_b` under EPL 2.0, with the notice in its header and the licence text in `LICENSE-EPL-2.0`. The source file itself is linked, not copied | `model/svm.sysml`, `requirements.yaml`, `tests/test-cases.yaml` |

## What is derived, and how

- `model/svm.sysml`: part and port definitions of the source (names kept, each `doc` in our words and
  naming its definition in the source), with short names `SVM-ME01` to `SVM-ME16` for the knowledge graph;
  the satisfy relationships of `vehicleSpecification` (by `vehicle_b`) and `engineSpecification` (by
  `vehicle_b.engine`); the derivation of the engine mass requirement from the vehicle mass requirement, as a
  dependency between requirements. The dependencies between model elements are our reading of the
  connections of `vehicle_b` (engine to transmission, transmission to driveshaft, driveshaft to rear axle,
  fuel tank to engine, controller to engine, speed sensor to cruise controller, starter motor to engine) and
  of its mass attributes (the vehicle mass depends on the masses of engine, transmission, driveshaft and fuel
  tank). Attributes, actions, states, interfaces, allocations, variants and analyses are left out: the
  parser of the project (sysmlpy, ADR-0004) reads the subset used by `data/gpca/model/gpca.sysml`.
- `requirements.yaml`: seven requirements in our own words, one per requirement usage of `vehicle_b`
  (`SVM-R01` to `SVM-R06`) and one for the definition `ReliabilityRequirement`, which has no usage
  (`SVM-R07`). The values (2000 kg, 60 kg of fuel, 500 kg of cargo, 10 and 12.75 km/L, 200 kg) are those of
  the source. The torque table named by the source is not given in it.
- `tests/test-cases.yaml`: five test cases written by us; `SVM-T01` follows the verification case
  `massTests` of the source. `SVM-R06` and `SVM-R07` have no test case on purpose (coverage gaps).
- `tests/results/results-not-run.xml`: every test case recorded as not run (no executable model); no result
  is invented.
- `gold-links.csv` and `questions.yaml`: written by an AI assistant from the files above; `reviewer` is
  "pending" until a member checks them.

## Limits

- The subset loses most of the source: behaviour, the parts trees of `vehicle_b` below the first level, the
  front axle, the body and the interior.
- The identifiers stay in the namespace of the graph used for the GPCA case study (`core.graph.GPCA`):
  only the `dcterms:identifier` values differ (`SVM-...`). The tools name artifacts by identifier only.
