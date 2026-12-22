# digital-thread-copilot

Generative AI engineering copilot that queries and acts on a system's digital thread (requirements, SysML v2 model and tests) represented as a knowledge graph.

!!! v2-legend "Version 2"
    The project was delivered and defended as version 1.0.0. A version 2 was then built on top of it and released as 2.0.0. To keep the delivered content recognisable, everything added for version 2 is shown in <span class="v2">teal</span>:

    - a page added for version 2 has its title, its header bar and its entry in the menu in teal, with the mark <span class="md-status md-status--v2" title="Added after the defense (version 2)"></span> next to it;
    - a menu section in teal holds only version 2 pages;
    - on an older page, a paragraph, a heading or a cell in teal was added for version 2.

    Everything else is the content delivered for the defense. What version 2 changes is listed in [Improvements after the defense](process/v2-after-defense.md), and its measures are in [Results of version 2](evaluation/v2-results.md).

!!! v3-legend "Version 3 in progress"
    Version 3 follows the same convention in <span class="v3">bordeaux</span>: a new page is entirely in bordeaux, with its entry in the menu, and text added to an older page is in bordeaux. The three versions are summed up in the [Summary](summary/index.md), where each page has the colour of the version it describes.

## Hypothesis

If traceability, impact and coverage questions on a digital thread are answered by an LLM copilot restricted to deterministic tools over a knowledge graph of the artifacts, then its answers cite the correct artifacts with a recall and a precision of at least 0.90 and a hallucination rate of at most 5 %, and with a significantly higher recall than the same LLM given all the artifacts as text in its context, without graph or tools (paired test on the same questions, p < 0.05).

## General objective

Develop a generative AI engineering copilot that queries and acts on a digital thread represented as a knowledge graph, so that traceability and impact questions are answered quickly, exhaustively and grounded in the project's artifacts.

See the full [problem statement](00-planteamiento.md).

## Team

Ferdinand Lacroix, Elio Bonnenfant, Séléné Colle Conte. Course: Digitalización de Ingeniería de Sistemas Complejos, UC3M (2026-2027).
