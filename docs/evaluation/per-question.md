# Results per question

Mean recall of each configuration on each of the 20 reference questions, from the measured runs in `eval/runs/measurement.json` (180 runs: 20 questions, 3 configurations, 3 repetitions). Each value is the mean of the 3 repetitions of a question; the values of C and R2 are the paired values of the [Wilcoxon test](../05-evaluation.md#paired-test-of-recall-c-against-r2) (protocol, section 6). This page adds no measurement and does not change the verdict on the [results page](../05-evaluation.md).

Configurations ([evaluation protocol](../evaluation-protocol.md), section 3): C, the copilot with its tools on the graph; R1, the question only; R2, the question and the text of all artifacts of the case study. The values were computed once from the file of the runs and written on this page by hand; the measured runs are frozen, so they do not change.

## Recall per question

| Question | Kind | Text | C | R1 | R2 | C - R2 |
| --- | --- | --- | --- | --- | --- | --- |
| Q01 | traceability | List every test case that checks requirement GPCA-R01. | 1.000 | 0.000 | 1.000 | 0.000 |
| Q02 | traceability | Which requirements does GPCA-ME02 satisfy? | 1.000 | 0.111 | 1.000 | 0.000 |
| Q03 | traceability | Which requirement does GPCA-T07 verify? | 1.000 | 0.000 | 1.000 | 0.000 |
| Q04 | traceability | Which model elements satisfy GPCA-R09? | 1.000 | 0.000 | 1.000 | 0.000 |
| Q05 | traceability | Which requirements does GPCA-ME06 satisfy? | 1.000 | 0.000 | 1.000 | 0.000 |
| Q06 | traceability | Which test cases check requirement GPCA-R07? | 1.000 | 0.000 | 1.000 | 0.000 |
| Q07 | traceability | Which model elements satisfy GPCA-R11? | 1.000 | 0.000 | 0.333 | +0.667 |
| Q08 | impact | Which model elements are affected, directly or indirectly, when GPCA-ME07 changes? | 1.000 | 0.000 | 0.333 | +0.667 |
| Q09 | impact | Which model elements must be reviewed, directly or indirectly, if GPCA-R09 changes? | 1.000 | 0.444 | 1.000 | 0.000 |
| Q10 | impact | Which test cases must be re-run, directly or indirectly, if GPCA-ME13 changes? | 1.000 | 0.667 | 0.667 | +0.333 |
| Q11 | impact | Which requirements depend, directly or indirectly, on GPCA-R08? | 1.000 | 0.000 | 0.333 | +0.667 |
| Q12 | impact | Which model elements are affected, directly or indirectly, if GPCA-ME12 changes? | 1.000 | 0.083 | 0.083 | +0.917 |
| Q13 | impact | Which test cases are impacted, directly or indirectly, if GPCA-ME02 changes? | 1.000 | 0.857 | 1.000 | 0.000 |
| Q14 | impact | Which requirements are impacted, directly or indirectly, if GPCA-ME02 changes? | 1.000 | 0.952 | 0.476 | +0.524 |
| Q15 | coverage | Which requirements have no test? | 1.000 | 0.000 | 1.000 | 0.000 |
| Q16 | coverage | Which requirements are verified by more than one test? | 0.000 | 0.000 | 1.000 | -1.000 |
| Q17 | coverage | Which requirements satisfied by GPCA-ME05 have no test? | 1.000 | 0.000 | 1.000 | 0.000 |
| Q18 | coverage | Which requirements satisfied by GPCA-ME03 are not verified by any test? | 1.000 | 0.000 | 1.000 | 0.000 |
| Q19 | coverage | Which untested requirements depend on at least one other requirement? | 1.000 | 0.000 | 1.000 | 0.000 |
| Q20 | coverage | Which requirements are verified by exactly one test? | 0.000 | 0.000 | 1.000 | -1.000 |
| Mean | | | 0.900 | 0.156 | 0.811 | +0.089 |

## Recall per kind of question

| Kind | Questions | C | R1 | R2 |
| --- | --- | --- | --- | --- |
| traceability | Q01 to Q07 | 1.000 | 0.016 | 0.905 |
| impact | Q08 to Q14 | 1.000 | 0.429 | 0.556 |
| coverage | Q15 to Q20 | 0.667 | 0.000 | 1.000 |

## Reading

- On 12 questions C and R2 both have a recall of 1. The paired test drops these zero differences and works on the 8 other questions.
- C is higher than R2 on 6 questions: Q07 (traceability) and Q08, Q10, Q11, Q12, Q14 (impact). C has a recall of 1 on every traceability and impact question; R2 misses identifiers on the impact questions (mean 0.556) and varies between repetitions on Q07 and Q11 (recall 1 in one run of three, 0 in the two others).
- C is lower than R2 on 2 questions, Q16 and Q20, which ask for a count of tests per requirement (more than one test, exactly one test): C has a recall of 0 in its 3 runs of each. In these 6 runs the agent made one call, to the tool `coverage_gaps`, which lists the requirements without a test; no tool returns the number of tests of each requirement. C answered "No supporting artifact found." in 4 runs and listed the requirements without a test in the 2 others (Q20).
- The agent made exactly one tool call in each of the 60 runs of C. Two leads on the page of [improvements after the defense](../process/v2-after-defense.md): a tool that counts the tests of each requirement, and an agent that may plan several tool calls.
- With 2 differences of -1 against 6 positive ones, the difference of the means is +0.089 and the test is not significant (p = 0.7109): the result is inconclusive, not evidence of no difference (protocol, section 6).
