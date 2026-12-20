---
status: v2
---

# Referencia

Referencia del código Python del copiloto, construida a partir de los docstrings de `src/digital_thread_copilot` en cada construcción del sitio (plugin [mkdocstrings](https://mkdocstrings.github.io/), manejador para Python). Se lee de los archivos fuente: el código no se importa. Los nombres que empiezan por guion bajo se omiten.

Las páginas siguen los paquetes de la [arquitectura](../02-architecture.md):

| Página | Módulos |
| --- | --- |
| [Paquete y línea de comandos](package.md) | `digital_thread_copilot`, `digital_thread_copilot.__main__` |
| [Núcleo](core.md) | `core`, `core.graph`, `core.ports` |
| [Herramientas](tools.md) | `core.tools` y un módulo por herramienta |
| [Ingesta](ingest.md) | `ingest` y sus adaptadores |
| [Agente](copilot.md) | `copilot` |
| [Proveedores de modelos](llm.md) | `llm` |
| [Chat web](ui.md) | `ui` |

Las páginas de referencia están solo en inglés: se construyen a partir de los docstrings del código.
