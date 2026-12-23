# Detailed figures

How the copilot is compared with the same language model without the graph, and with which result.

| Page | Content |
| --- | --- |
| [Evaluation protocol](../evaluation-protocol.md) | Reference questions, configurations compared, metrics and test, fixed before any measurement |
| [Results](../05-evaluation.md) | Results of the measured runs |
| [Results per question](per-question.md) | Recall of each configuration on each reference question, and where the copilot and the model with all artifacts in its context differ |
| <span class="v2">[Results of version 2](v2-results.md)</span> | <span class="v2">Measured runs of version 2 (several tool calls, coverage matrix tool, worked examples) against `v1.0.0`, on the 20 frozen and 10 held-out questions</span> |
| <span class="v2">[Scale protocol](v2-scale-protocol.md)</span> | <span class="v2">Method of the runs on the grown case study, fixed before any measurement</span> |
| <span class="v2">[Results on the grown case study](v2-scale-results.md)</span> | <span class="v2">Measured runs on `data/gpca-xl` (60 requirements), whose text no longer fits in the context of the model of R2</span> |
| <span class="v3">[Protocol of version 3](v3-protocol.md)</span> | <span class="v3">Two models, two sizes of thread, 160 new questions, five thresholds, fixed before any measured run</span> |
