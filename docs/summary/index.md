---
status: summary
---

# Summary

What the project set out to do, what was done and what was measured, one page per version.

| | [Version 1](v1.md) | [Version 2](v2.md) | [Version 3](v3.md) |
| --- | --- | --- | --- |
| Aim | Show that a copilot restricted to tools over a graph answers better than the same model alone | Correct the questions where version 1 failed, and test a larger case study | Check the result on another domain, and find when a graph is worth it |
| State | Delivered (`v1.0.0`) and defended on 2026-12-10 | Released (`v2.0.0`) on 2026-12-20 | Runs in progress, no result yet |
| Case study | Infusion pump, 12 requirements | The same, then grown to 60 requirements | The grown pump, car lights (about 50 requirements), and a generated thread of 1,008 requirements |
| Questions | 20 frozen | The same 20, 10 held-out, 20 on the grown case study | 40 new ones per case study |
| Recall of the copilot | 0.900 | 1.000 frozen, 0.833 held-out, 0.907 grown | Not measured |
| Precision of the copilot | 0.768 | 0.976 frozen, 0.906 held-out, 0.927 grown | Not measured |
| Hypothesis | Rejected | Accepted on the frozen questions and on the grown case study, not on the held-out questions | Open |

## How to read the figures

The same questions are put to three configurations of the same language model:

| Configuration | What the model receives |
| --- | --- |
| C, the copilot | The question and the tools over the graph |
| R1 | The question alone |
| R2 | The question and the text of all the artifacts, without tools |

- **Recall**: share of the expected artifacts that the answer cites.
- **Precision**: share of the cited artifacts that are correct.
- **Hallucination**: share of the cited identifiers that do not exist.

The hypothesis is accepted when four thresholds are met together: recall of at least 0.90, precision of at least
0.90, hallucination of at most 5 %, and a recall significantly higher than that of R2 (p < 0.05). The details are
in the [evaluation protocol](../evaluation-protocol.md). Held-out questions are questions kept apart, never used to
tune the agent.

<span class="v3">Version 3 uses five thresholds, on two sizes of thread and two language models: see [its page](v3.md).</span>
