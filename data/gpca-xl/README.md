# Grown GPCA case study (`data/gpca-xl`)

Version 2, scenario B (I4-SCALE). This folder holds a larger copy of the GPCA case study, grown until the whole
digital thread no longer fits in the context of the model of configuration R2 (24,576 tokens), so that the
evaluation can be run again on a thread that R2 cannot hold.

`data/gpca/` is the case study of `v1.0.0` and is never changed for this work: tests, replay recordings, the
demo, the web chat and the frozen v1 evaluation read it, some by hash.

## Sources and provenance

The sources, their licences and the rules of use are those of
[`data/gpca/PROVENANCE.md`](../gpca/PROVENANCE.md); they are not repeated here. In short: every source is
linked, never copied; each requirement is written in our own words (EARS pattern) with the `REQ n` number,
section and page of S1 in its `source` field, and `checked_by` gives the member who checked it against S1.

## Content

Same layout and file formats as `data/gpca/` (ADR-0004, ADR-0005, ADR-0006), read by the same code:

| File | Content |
| --- | --- |
| `requirements.yaml`, `requirements.schema.json` | Requirements `GPCA-R01` and on |
| `model/gpca.sysml` | SysML v2 logical model: model elements `GPCA-ME01` and on, satisfy and dependency links |
| `tests/test-cases.yaml`, `tests/test-cases.schema.json` | Test cases `GPCA-T01` and on (2 or 3 digits) |
| `tests/results/results-computed.xml` | Results computed on the reference model, never written by hand |
| `reference_model/` | Executable reference model and runner (decision T7-A) |
| `gold-links.csv` | Reference links, checked against the model and the test cases |

The results file of the measured v1 runs (`data/gpca/tests/results/results-2026-11-29.xml`) is not copied: on
this folder the computed results are used for C and R2 alike.

## Rules of growth

1. The folder only grows: the 12 requirements, 18 model elements and 12 test cases of `v1.0.0` keep their
   identifiers, texts and links. New identifiers continue the v1 ones (`GPCA-R13`, `GPCA-ME19`, `GPCA-T13`).
2. Requirements are added in batches, in the order of S1, one pull request per batch.
3. Every new test case runs on the reference model, which is extended with each batch; a test case whose
   behaviour the model cannot express gets the result `not-run`, with the reason in the report of its batch.
4. About one requirement in six of each batch has no test case, so that coverage questions keep a non-trivial
   answer; these are listed in `untested_on_purpose`.
5. Growth stops at the first batch after which the measured R2 prompt is at least 1.5 times the context, or
   when S1 has no more requirement that can be encoded.

## Checks

```
python scripts/gpca_run_tests.py --folder data/gpca-xl --check
python scripts/check_gold_links.py --folder data/gpca-xl
python -m pytest tests/unit/test_gpca_xl_data.py
```

## Growth log

Requirement texts of batch 1 and later were drafted from S1 by an AI assistant (decision DP-B1, as in v1 under
rule A4-T-S) and are checked against S1 one by one by Ferdinand Lacroix; `checked_by` reads "to verify by FL"
until that check is done. The reference links of these batches have the author `AI` and the reviewer `FL`.

| Batch | Requirements | Model elements | Test cases | Untested on purpose | Gold links | R2 prompt size | Pull request |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0 (copy of `v1.0.0`) | 12 | 18 | 12 | 2 | 53 | not measured on this folder (`data/gpca`: 7,540 tokens, `docs/05-evaluation.md`) | plan step B2 |
| 1 (S1: REQ 18, 20, 22, 28, 29, 47, 60, 75) | 20 | 22 | 21 | 3 | 95 | not measured; estimate about 11,600 tokens, 47 % of the context (artifact text 40,969 characters, 1.53 times the v1 files, scaled from the measured 7,540 tokens of v1) | plan step B3 |
| 2 (S1: REQ 4, 5, 7, 12, 13, 15, 24, 26, 27, 32, 37, 44, 45, 46, 52) | 35 | 26 | 35 | 6 | 162 | not measured; estimate about 18,600 tokens, 76 % of the context (artifact text 65,874 characters, 2.46 times the v1 files, scaled from the measured 7,540 tokens of v1) | plan step B4a |
| 3 (S1: REQ 53, 54, 56, 57, 58, 61 and 62, 63 to 68 and 70, 73, 74, 76) | 50 | 29 | 48 | 9 | 231 | not measured; estimate about 25,600 tokens, 104 % of the context (artifact text 90,728 characters, 3.39 times the v1 files, scaled from the measured 7,540 tokens of v1) | plan step B4b |
| 4 (S1: REQ 69, 71, 77 to 82, 85, 86) | 60 | 31 | 57 | 11 | 282 | not measured; estimate about 30,000 tokens, 122 % of the context (artifact text 106,386 characters, 3.98 times the v1 files, scaled from the measured 7,540 tokens of v1) | plan step B4c |

Batch 4 is the last one: after it S1 has no requirement left that the case study can encode. REQ 83 and 84 (drop
and water tests of the pump housing) leave their values blank in S1 and cannot be tested on the reference model;
REQ 1 to 3, 8 to 11, 30, 31, 33 to 36, 38, 39, 48 to 50 and 59 were left out for the reasons given in the reports
of batches 2 and 3. The growth therefore stops at about 1.2 times the context of R2, below the 1.5 times of the
stop rule of plan B (section 2.5).
