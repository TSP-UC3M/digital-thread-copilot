---
status: v3
---

# Evaluation protocol of version 3

Question: for which size of model and of digital thread is a copilot over a graph worth it, and at what cost?
Everything that this page does not change is the [protocol of version 1](../evaluation-protocol.md): metrics,
configurations, random order, one new session per run. The verdict follows
[ADR-0020](../adr/0020-verdict-two-models-two-sizes.md). No measured run of version 3 existed when it was frozen.

## 1. Hypotheses

They are read on the results, whatever they show.

- **Size of the thread**: on a small thread, C is not worse than R2; on a large one, whose text is longer than
  what the model accepts, C is better than R2.
- **Size of the model**: the difference between C and R2 is larger with the small local model than with Copilot auto.
- **Cost**: C reads fewer input tokens per question than R2, and the difference grows with the thread.

## 2. Digital threads and questions

| Role | Case study | Requirements | Questions |
| --- | --- | --- | --- |
| Small | `data/gpca-xl`, infusion pump | 60 | `eval/questions-v3-gpca.yaml`, G01 to G40 |
| Small | `data/car`, exterior lights of a car (ABZ 2020) | 52 | `eval/questions-v3-car.yaml`, V01 to V40 |
| Middle | `data/plant-240`, generated | 240 | `eval/questions-v3-plant-240.yaml`, M01 to M40 |
| Large | `data/plant-1008`, generated | 1,008 | `eval/questions-v3-plant.yaml`, L01 to L40 |

- The questions were written by an AI assistant from the reference links only, without reading the agent, its tools or
  a run. The author knew that the agent had been corrected from question H09.
- The reference answers are derived by script, and computed again by a unit test.
- Ferdinand Lacroix reviewed them before the freeze: every question of the two small case studies; for the generated
  threads, the 40 patterns and six worked examples. He also reviewed the 52 requirement texts of the car, and
  39 of its 287 reference links: the most doubtful ones and those most used by the answers. The others were not reviewed.
- Question n of M and of L has the same pattern. Eight patterns (08, 09, 10, 26, 33, 34, 38, 39) filter the whole
  thread, so their answer can grow with it: the comparison between 240 and 1,008 requirements is reported with and
  without them.
- The questions on the pump have other patterns, and no requirement of the plant depends on another one: 60 and 1,008
  requirements are compared as two sets of questions, not question by question.
- Q01 to Q20, H01 to H10, X01 to X20 and the ten questions of `eval/questions-dev-plant.yaml` are development
  questions in version 3: never in a result.

## 3. Models and configurations

| Item | `qwen3:8b` | Copilot auto |
| --- | --- | --- |
| Access | Local, Ollama, context of 24,576 tokens | GitHub Copilot, free plan, model `auto` |
| Recorded for each run | Digest, parameters, context, tokens | Models that answered, tokens |
| Repetitions C, R1, R2 on the small threads | 3, 3, 3 | 5, 3, 5 |
| Repetitions C, R1, R2 on the large thread | 3, 3, 3 | 2, 2, 2 |
| Repetitions C, R1, R2 on the middle thread | 1, 1, 1 | 2, 2, 2 |
| Text given to R2 | Cut to the context, as in version 2 | Whole on the small and middle threads; on the large one, cut to about 1,040,000 characters of 1,151,163 (90 %, `--r2-context 349000`) |

Copilot refuses a system message longer than 1,048,576 characters, and the whole large thread is longer. The cut keeps
the largest text that was accepted in the check runs of 2026-12-22 (287,225 input tokens). With Copilot, the
large thread has fewer repetitions because one R2 run costs about 2 of the 200 monthly credits of the free plan. The
middle thread, outside the verdict, has fewer to save computing time. The unit of analysis is the question, and the
number of questions is the same everywhere.

C is the copilot, R1 the model alone, R2 the model with as much of the text of the thread as fits. The share of the
text kept is recorded for each run.

The agent of version 3 differs from version 2 by two checks on its tool calls, and by nothing in its prompt or tools:

- a call that names an identifier found neither in the question nor in a result already read is refused;
- a result longer than 24,000 characters is replaced by its counts and the way to narrow the call.

## 4. Development runs and freeze

1. The development runs of 2026-12-22, on development questions only, tested the agent, the harness and the size of text
   that Copilot accepts. They have the purpose `check` and never enter a result.
2. The number of repetitions is fixed before the first measured run and does not change after it.
3. The freeze is the commit that adds this page, with the agent, `eval/analysis_v3.py` and the SHA-256 of the four
   question files, written in `eval/run.py` (`V3_SHA256`). It is marked by the tag `eval-v3`. After it, a change of any
   of them is a deviation, written in the results page.

A run that fails for a reason outside the model (server, network, quota) is made again; the count is reported. A wrong,
empty or refused answer is a result and is kept.

## 5. Verdict

The five thresholds are those of ADR-0020, computed by `eval/analysis_v3.py`. The unit is the question: its
repetitions are averaged first.

| # | Threshold | Read on |
| --- | --- | --- |
| 1 | Mean recall of C at least 0.90 | Pump and car, each |
| 2 | Mean precision of C, raw answer, at least 0.90 | Pump and car, each |
| 3 | Hallucinated identifiers of C, raw answer, at most 5 % | Pump and car, each |
| 4 | Recall of C higher than R2, Wilcoxon, p < 0.05 after Holm over the two models | Large thread |
| 5 | Lower bound of the 95 % interval of recall C minus R2 above -0.10, and fewer input tokens | Pump and car together |

A model is accepted when all five hold, rejected when 1 or 4 fails, partially supported otherwise. Reported without
deciding: the middle thread, tokens and seconds per question, the results per kind of question, effect sizes, and the
difference between the pump and the car. That difference is read with a margin of 0.10 of recall; "generalisation
shown" needs the whole 95 % interval above -0.10.

## 6. Threats to validity

| Type | Threat | Handling |
| --- | --- | --- |
| Internal | Thresholds 4 and 5 were chosen after the results of versions 1 and 2 | New questions; frozen before any measured run |
| Internal | The system message and tool descriptions use example identifiers of the pump (`GPCA-...`) | Stated; the generalisation to the car is reported |
| Internal | Questions and data written by an AI assistant | Reference answers by script; review by Ferdinand Lacroix (section 2) |
| Construct | On the large thread R2 sees only a part of the text, so its misses can come from the cut | The share kept is recorded; recall is also reported on the questions whose required identifiers are all in the kept text |
| Construct | The large thread is generated and more regular than a real one | Never used for thresholds 1 to 3 and 5; stated with the verdict |
| Construct | The car data paraphrase a public specification; where its light sequence 7 contradicts it, the reference model follows the specification, and two curves are read by eye | Stated in `data/car/PROVENANCE.md`; this affects test results only, not the links |
| Statistical | With 40 questions per case, the comparison between pump and car can miss a real difference | Outside the verdict. With the spread of version 2 (standard deviation 0.20 per question), the power is about 61 % for a margin of 0.10: "not shown" does not mean "worse" |
| External | One local model, one hosted service, two small case studies | The verdict names the models and the case studies |
| External | Copilot auto changes with time and cannot be repeated exactly | Dates and served models recorded |
