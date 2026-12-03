# Slides of section 6: evaluation result (draft)

!!! warning "Draft"
    Draft of the slides of section 6 of the [defense plan](slide-plan.md), presented by Elio Bonnenfant (2.5 minutes of 15, to be recomputed when the duration is known). Every cell marked "from the results page" is copied from [Evaluation results](../05-evaluation.md) once the runs of step I2 exist; no number is invented here. The final layout follows the format chosen by the team for all the slides.

One message per slide, stated in its title. Time per slide in brackets.

## Slide 6.1: The method was fixed before any run (35 s)

- 20 reference questions, frozen by the tag `eval-questions-v1`: 7 on traceability, 7 on impact, 6 on coverage; reference answers derived from the reference links by a script and checked by a member who is not the author.
- 3 configurations of the same model: C, the copilot with our tools only; R1, the question only; R2, the question with the text of all artifacts in the context.
- 3 repetitions per question and configuration: 180 live runs; replayed answers are never measured.
- Primary metric: recall of the cited identifiers. Thresholds: recall at least 0.90, precision at least 0.90, hallucination rate at most 5 %, recall of C significantly higher than R2.

Speaker note: "We wrote the protocol, the questions and the analysis script before the first run, so the result could not shape the method. R2 is the strong reference: the case study is small enough to fit in the context."

Source: [Evaluation protocol](../evaluation-protocol.md), sections 2 to 5.

## Slide 6.2: Verdict on the hypothesis (45 s)

| # | Threshold | Measured | Verdict |
| --- | --- | --- | --- |
| 1 | Mean recall of C at least 0.90 | from the results page | from the results page |
| 2 | Mean precision of C, raw answer, at least 0.90 | from the results page | from the results page |
| 3 | Pooled hallucination rate of C, raw answer, at most 5 % | from the results page | from the results page |
| 4 | Recall of C higher than R2, Wilcoxon p < 0.05 | from the results page | from the results page |

Title of the slide, to fill in: "The hypothesis is (accepted, rejected or partially supported)".

Speaker note: "One verdict per threshold, by the rule of section 5 of the protocol. Precision and hallucination are read on the raw answer of the agent, before the guardrail; otherwise we would be measuring the guardrail and not the approach. After the guardrail the values are (from the results page)."

Source: [Evaluation results](../05-evaluation.md), table "Primary criterion".

## Slide 6.3: Copilot against all artifacts in context, paired by question (40 s)

- Unit of analysis: the question; each value is the mean of its 3 repetitions.
- Wilcoxon signed-rank test, two-sided, exact: p from the results page; questions with no difference: from the results page.
- Effect size: rank-biserial correlation from the results page; median difference with its bootstrap 95 % interval from the results page.
- Sensitivity: sign-flip permutation test, p from the results page.

Speaker note: "Recall values are bounded and tied at 1, so we use a rank test, not a t-test. With 20 questions only large effects can be detected: the exact test needs at least 6 questions with a difference, all in the same direction. A non-significant result would be inconclusive, not a proof of no difference."

Source: [Evaluation results](../05-evaluation.md), table "Paired test of recall"; [Evaluation protocol](../evaluation-protocol.md), section 6 (power).

## Slide 6.4: What limits this result (30 s)

- Conclusion: 20 questions give low power, and answers vary from run to run (no temperature or seed in the SDK).
- Internal: the questions are written by the team that builds the copilot; frozen before any run and reviewed by a non-author.
- Construct: citing the right identifiers is not the same as a useful answer.
- External: one small case study and one model; no claim beyond this case. The manual baseline with engineers was not measured (no participant outside the group was confirmed on 2026-11-27).

Speaker note: "These are the threats we wrote in the protocol before the runs; the full list is on the results page."

Source: [Evaluation results](../05-evaluation.md), "Threats to validity" and "Secondary criterion".

## Expected questions of the panel on this part

| # | Question | Short answer |
| --- | --- | --- |
| 1 | Why a Wilcoxon test and not a t-test? | The values are bounded proportions with many ties at 1 and no reason to assume normality; the design is paired by question. A sign-flip permutation test is reported as sensitivity. |
| 2 | Why is the question the unit, not the run? | The 3 runs of a question are not independent; averaging them gives 20 paired values, one per question. |
| 3 | Are 20 questions enough? | Only for large effects: power 0.80 needs a standardized difference of about 0.68, computed before the runs. A non-significant result is reported as inconclusive. |
| 4 | Why compare with R2 and not only with the question alone? | The question alone is a lower bound that any grounded system beats; R2, with every artifact in the context, is the fair reference (decision T1-H3). |
| 5 | Why read precision and hallucination before the guardrail? | The guardrail removes identifiers that do not exist; a threshold read after it would measure the guardrail, not the approach (decision I-HG). Both values are shown. |
| 6 | Why is recall the only tested metric? | One primary metric avoids multiple testing deciding the criterion; the other comparisons are adjusted by Holm and called exploratory. |
| 7 | How is the hallucination rate computed? | Cited identifiers that do not exist in the graph, divided by all cited identifiers, pooled over the runs of C. |
| 8 | Why no result for the engineers' time? | No participant outside the group was confirmed by 2026-11-27, so the manual baseline was dropped and the secondary criterion is reported as not measured (decision T1-FI). |
| 9 | Could the team have tuned the copilot on the evaluation questions? | The 20 questions were frozen by a tag before any run, and the smoke questions used in development are different. |
| 10 | Can someone repeat the numbers? | Every run is stored under `eval/`; one command, `python eval/analysis.py`, regenerates the results page, and the statistics are unit tested. |
