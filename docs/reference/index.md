---
status: v2
---

# Reference

Reference of the Python code of the copilot, built from the docstrings of `src/digital_thread_copilot` at each build of the site (plugin [mkdocstrings](https://mkdocstrings.github.io/), handler for Python). It is read from the source files: the code is not imported. Names that start with an underscore are left out.

The pages follow the packages of the [architecture](../02-architecture.md):

| Page | Modules |
| --- | --- |
| [Package and command line](package.md) | `digital_thread_copilot`, `digital_thread_copilot.__main__` |
| [Core](core.md) | `core`, `core.graph`, `core.ports` |
| [Tools](tools.md) | `core.tools` and one module per tool |
| [Ingestion](ingest.md) | `ingest` and its adapters |
| [Agent](copilot.md) | `copilot` |
| [Model providers](llm.md) | `llm` |
| [Web chat](ui.md) | `ui` |

The pages are in English only: the French and Spanish sites show the English text.
