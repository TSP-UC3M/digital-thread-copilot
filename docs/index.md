# digital-thread-copilot

A copilot that answers an engineer's questions about a system from its requirements, its SysML v2 model and its tests, and cites the exact artifacts behind each answer.

![The web chat answers a question on the flow sensor of an infusion pump: trace, cited artifacts and picture of the links](images/web-chat-subgraph-trace.png)

*Question: which requirements is the component GPCA-ME09 responsible for? The chat lists the links it followed, the artifacts it cites, and draws them.*

The language model never reads the project files. It calls fixed tools on a knowledge graph of the artifacts, and an identifier that no tool returned is rejected.

<div class="home-buttons" markdown>

[See the results](summary/index.md){ .md-button .md-button--primary }
[Try it](user-guide.md){ .md-button }
[How it works](02-architecture.md){ .md-button }

</div>

## What was measured { data-search-exclude }

Version 2, with the model qwen3:8b on a local computer:

| Questions | Recall | Precision | Hypothesis |
| --- | --- | --- | --- |
| 20 frozen questions, infusion pump with 12 requirements | 1.000 | 0.976 | Accepted |
| 20 questions, the same pump grown to 60 requirements | 0.907 | 0.927 | Accepted |
| 10 held-out questions, not used to tune version 2 | 0.833 | 0.906 | **Not accepted** |

Recall is the share of the expected artifacts that the answer cites; precision is the share of the cited artifacts that are correct. The 20 frozen questions also served to correct the agent, so their figures may be optimistic. The held-out questions are few, and every question is about one infusion pump: [how to read the figures](summary/index.md#how-to-read-the-figures).

[Version 3](summary/v3.md) tests the copilot in another domain, on a much larger project and with two language models. Its runs are in progress and there is no result yet.

## The project

Ferdinand Lacroix, Elio Bonnenfant and Séléné Colle Conte built version 1 for the course Digitalización de Ingeniería de Sistemas Complejos, UC3M (2026-2027), and defended it on 2026-12-10. <span id="hypothesis"></span><span id="general-objective"></span><span id="team"></span>The hypothesis and the objectives are in the [problem statement](00-planteamiento.md).

## Colours of the site { data-search-exclude }

!!! v2-legend "Version 2"
    What version 2 added after the defense is in <span class="v2">teal</span>: a whole page and its entry in the menu, with the mark <span class="md-status md-status--v2" title="Added after the defense (version 2)"></span>, or a text on an older page. See [what it changes](process/v2-after-defense.md).

!!! v3-legend "Version 3 in progress"
    Version 3 does the same in <span class="v3">bordeaux</span>. Everything else is the content delivered for the defense, except this home page, the overview of the [Summary](summary/index.md) and the first page of each section of the menu, which cover the three versions.
