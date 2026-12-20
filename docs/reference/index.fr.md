---
status: v2
---

# Référence

Référence du code Python du copilote, construite à partir des docstrings de `src/digital_thread_copilot` à chaque construction du site (plugin [mkdocstrings](https://mkdocstrings.github.io/), gestionnaire pour Python). Elle est lue dans les fichiers source : le code n'est pas importé. Les noms qui commencent par un tiret bas sont omis.

Les pages suivent les paquets de l'[architecture](../02-architecture.md) :

| Page | Modules |
| --- | --- |
| [Paquet et ligne de commande](package.md) | `digital_thread_copilot`, `digital_thread_copilot.__main__` |
| [Cœur](core.md) | `core`, `core.graph`, `core.ports` |
| [Outils](tools.md) | `core.tools` et un module par outil |
| [Ingestion](ingest.md) | `ingest` et ses adaptateurs |
| [Agent](copilot.md) | `copilot` |
| [Fournisseurs de modèles](llm.md) | `llm` |
| [Chat web](ui.md) | `ui` |

Les pages de référence sont en anglais seulement : elles sont construites à partir des docstrings du code.
