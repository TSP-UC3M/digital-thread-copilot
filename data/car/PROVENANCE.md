# Provenance and licence of the car lights case study

Version 3, step V3-3: a second measured case study, from another domain than the GPCA infusion pump. Same layout
as `data/gpca-xl`: requirements (YAML and its JSON Schema), a SysML v2 model, test cases (YAML and its JSON
Schema), computed results (JUnit XML), an executable reference model and reference links (`gold-links.csv`).

- Sources read on 2026-12-22 by an AI assistant, which drafted every file of this folder.
- Human check: the 52 requirement texts were checked by Ferdinand Lacroix on 2026-12-22, without correction
  (`checked_by`). The reference links have the author `AI` and the reviewer `FL`. On
  2026-12-22 he answered a sheet that showed 39 of them: eight dependencies missing until then, now added, six
  debatable links, kept, and the 25 links on which the answers to the questions depend most. The other links were
  given to him as a full list, without a check one by one.

## Sources

| ID | Source | URL | Licence statement found | Handling | Used in |
| --- | --- | --- | --- | --- | --- |
| S1 | F. Houdek and A. Raschke, "Adaptive Exterior Light and Speed Control System", version 1.17 (2019-12-19), `casestudyABZ2020v1.17.pdf`; SHA-256 `0c06e176a3e6e7d7cb38eaf5c07cc7bcdb06fdac4ed9299850795136db6d43dd` | https://abz2020.uni-ulm.de/case-study | None on the page or in the document | Linked, not copied; every requirement is written in our own words | `requirements.yaml`, `model/car.sysml`, `tests/test-cases.yaml`, `reference_model/` |
| S2 | Validation sequences of the same case study, version 1.8 (2019-12-19), `ValidationSequences_v1.8.xlsx`; SHA-256 `9bba37fdfc55d22ab671ade29f62399185a369578d90a948fc89e2445c4dade0` | https://abz2020.uni-ulm.de/case-study | None on the page or in the file | Linked, not copied; the test cases that follow a sequence say so in `origin`, in our own words | `tests/test-cases.yaml`, `reference_model/runner.py` |

S1 says that its example is inspired by real systems and describes no past or current vehicle. Neither does this
folder.

## What is derived, and how

- `requirements.yaml`: 52 requirements. `CAR-R01` to `CAR-R48` are the 48 active light requirements of S1 in their
  order, `ELS-1` to `ELS-49` without `ELS-20`, which S1 deleted: from `CAR-R20` on, the number is one less than in
  S1. `CAR-R49` to `CAR-R52` are the four speed control requirements that the lights need: `SCS-2`, `SCS-12` and
  `SCS-20` give the target speed used by `ELS-37`, and `SCS-43` lights the brake lamps. The other speed control
  requirements are left out. `source` gives the number in S1 and the printed page.
- `model/car.sysml`: 32 parts and 5 ports, `CAR-ME01` to `CAR-ME37`, in the subset read by the parser of the project
  (ADR-0004). The parts stand for the functions, switches, sensors and settings of sections 3 to 5 of S1. S1
  allocates no requirement to a part: the satisfy links are our reading, and so are the dependencies, taken from
  the signals that each function reads and from the references between requirements. Three parts are introduced by
  us: `FlashGenerator`, `TailLampController` and `LampPowerStage`.
- `tests/test-cases.yaml`: 59 test cases, 27 that follow a part of S2 and 32 written by us (`origin: "own"`).
- `tests/results/results-computed.xml`: results of the test cases on `reference_model/`, computed by
  `python scripts/gpca_run_tests.py --folder data/car`, never written by hand.
- `gold-links.csv`: 287 links, those of the model and of the test cases.

## Requirements without a test case, on purpose

Nine requirements, about one in six as in `data/gpca-xl`, so that coverage questions keep a non-trivial answer:
`CAR-R09`, `CAR-R20`, `CAR-R25`, `CAR-R28`, `CAR-R35`, `CAR-R42`, `CAR-R44`, `CAR-R47` and `CAR-R52`.

## The reference model against the official sequences

On 2026-12-22 the nine light sequences of S2 were replayed on `reference_model/car.py`, outside the repository
since S2 is not copied: 1,443 output values were compared, 1,405 are equal and 38 differ. Seven sequences (1 to 6
and 8) have no difference.

- Sequence 7 (USA, daytime running light), 36 differences where the sheet does not follow the text of S1, which the
  model follows: the tail lamps stay dark with the low beam headlights on (against `ELS-22`), no cornering light
  comes on during the blinking at standstill (against `ELS-24`), and at 5.3 seconds the flashing stops in the
  middle of a cycle (against `ELS-11`).
- Sequence 9, 2 differences at 30 seconds: the sheet raises the speed little by little before that line, the replay
  sets it at once, so the high beam needs its 2 seconds first. `CAR-T42` waits for them and gets the values of S2.

The speed sequences were not replayed: they need a moving car, which the model does not simulate.

## Limits

- Figures 7 and 8 of S1 (high beam against speed) give curves without numbers: the points in `parameters.yaml` were
  read by eye.
- What S1 leaves open is listed at the top of `reference_model/car.py`.
- The identifiers stay in the namespace of the graph used for the GPCA case study; only the identifiers differ.

## Checks

```
python scripts/gpca_run_tests.py --folder data/car --check
python scripts/check_gold_links.py --folder data/car
python -m pytest tests/unit/test_car_case_study.py tests/unit/test_car_reference_model.py
```
