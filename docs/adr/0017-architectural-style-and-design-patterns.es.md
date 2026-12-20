---
status: accepted
date: 2026-11-21
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Arquitectura: estilo hexagonal con patrones de diseño con nombre

## Contexto y problema

Al validar los objetivos el 2026-11-19, el profesor pidió una arquitectura más concreta: en qué se basa y qué patrones de diseño sigue, por su nombre. El enunciado también pide una arquitectura explícita, definida en términos de estándares (PROYECTO_FINAL.pdf, p. 8). El sistema mezcla una parte determinista (artefactos, grafo, herramientas) y una parte generativa (agente, proveedor del modelo), y varias de sus elecciones pueden cambiar tarde: formatos de entrada, proveedor del modelo, interfaz de usuario.

## Factores de decisión

- El núcleo determinista no debe depender de un formato de fichero, de un proveedor de modelos ni de la interfaz, para que el [ADR-0005](0005-requirements-format.md), el [ADR-0007](0007-user-interface-chat-framework.md) y el [ADR-0010](0010-llm-access-and-replay-mode.md) puedan cambiar sin tocar las herramientas.
- Las herramientas y el grafo deben poder probarse sin ningún modelo.
- Cada patrón nombrado debe verse en un paquete y poder comprobarse; ningún patrón sin un componente que lo necesite (equipo de 3, hasta el 2026-12-10).

## Opciones consideradas

- Arquitectura en capas (interfaz, aplicación, dominio, infraestructura)
- Arquitectura hexagonal (puertos y adaptadores), con patrones de diseño con nombre a nivel de componentes
- Solo las convenciones de la pila del agente, sin estilo explícito

## Resultado de la decisión

Opción elegida: «Arquitectura hexagonal (puertos y adaptadores), con patrones de diseño con nombre a nivel de componentes», porque pone el grafo y las herramientas en el centro y cada formato, proveedor e interfaz en el borde, que es exactamente donde el proyecto espera cambios; una arquitectura en capas dejaría que el dominio dependiera de la infraestructura de debajo, y no tener un estilo explícito no daría al tribunal nada que comprobar.

Patrones y dónde se aplican:

| Patrón | Fuente | Dónde se aplica | Paquete |
| --- | --- | --- | --- |
| Arquitectura hexagonal (puertos y adaptadores) | Cockburn, 2005 | Todo el sistema: el núcleo define puertos (protocolos de Python); la ingesta, la exportación, el proveedor del modelo y la interfaz son adaptadores | todos |
| Pipes and Filters | Buschmann et al., 1996 | Ingesta: leer, convertir a RDF, validar con SHACL, cargar en el grafo; cada filtro es una función con una entrada y una salida | `ingest` |
| Adapter | Gamma et al., 1994 | Un adaptador de entrada por formato de artefacto (requisitos YAML, texto SysML v2, casos de prueba YAML, resultados JUnit XML) y un adaptador de salida (ReqIF 1.2) | `ingest`, `export` |
| Repository | Fowler, 2002; Evans, 2003 | Acceso al grafo: las herramientas piden artefactos y vínculos a través de un objeto que ejecuta las consultas SPARQL; ninguna herramienta manipula tripletas | `core` |
| ReAct (razonar y actuar) | Yao et al., 2023 | Bucle del agente: el modelo razona, llama a una herramienta, lee su resultado y después responde; lo ejecuta el GitHub Copilot SDK ([ADR-0002](0002-agent-stack-github-copilot-sdk.md)) | `copilot` |
| Chain of Responsibility | Gamma et al., 1994 | Salvaguarda sobre las respuestas: una cadena ordenada de validadores (identificadores citados presentes en los resultados de herramientas del turno, y después la alternativa del [ADR-0016](0016-guardrail-against-ungrounded-identifiers.md), aún propuesta) | `copilot` |
| Command | Gamma et al., 1994 | Acciones de escritura: cada una es un objeto que se muestra al ingeniero, se ejecuta solo tras confirmación y se registra (FR-GRD-02, FR-GRD-04) | `copilot` |
| Strategy | Gamma et al., 1994 | Proveedor del modelo elegido por configuración: modelo real o replay de respuestas grabadas ([ADR-0010](0010-llm-access-and-replay-mode.md)) | `llm` |

Organización de los paquetes en `src/digital_thread_copilot/` y regla de dependencias:

| Paquete | Rol | Puede importar |
| --- | --- | --- |
| `core` | Repository del grafo, herramientas, puertos | nada del proyecto (solo rdflib, pySHACL) |
| `ingest` | Pipeline de ingesta y adaptadores de entrada | `core` |
| `export` | Adaptador de salida ReqIF 1.2 | `core` |
| `copilot` | Bucle del agente, validadores de la salvaguarda, comandos de escritura | `core` |
| `llm` | Proveedores real y replay | `copilot` (su puerto) |
| `ui` | Solo handlers de Chainlit | `copilot` |

### Consecuencias

- Bueno, porque las herramientas y el grafo se prueban sin modelo, y el proveedor replay hace que el agente pueda probarse en CI.
- Bueno, porque un cambio de formato, proveedor o interfaz se queda dentro de un solo adaptador.
- Bueno, porque la arquitectura puede mostrarse al tribunal como una tabla corta en la que cada fila apunta a código.
- Malo, porque los puertos y adaptadores añaden algunas interfaces de las que un sistema pequeño podría prescindir.
- Malo, porque los patrones deben mantenerse en el código: un atajo (una herramienta que lee un fichero, la interfaz que llama al grafo) rompe la promesa.

### Confirmación

Desde el primer código del bloque G: existe la organización de paquetes de arriba, y un contrato de import-linter en CI hace cumplir la columna «Puede importar» (en particular: `core` no importa ninguno de `ingest`, `export`, `copilot`, `llm`, `ui`). La página de la arquitectura (`docs/02-architecture.md`) lista cada patrón con su paquete. Este registro se acepta cuando los responsables de la decisión aprueban la pull request que lo añade.

## Pros y contras de las opciones

### Arquitectura en capas (interfaz, aplicación, dominio, infraestructura)

- Bueno, porque: muy conocida; fácil de explicar.
- Malo, porque: el dominio depende de la capa de infraestructura de debajo; los formatos y el proveedor no quedan aislados por construcción.

### Arquitectura hexagonal (puertos y adaptadores), con patrones de diseño con nombre a nivel de componentes

- Bueno, porque: aísla el núcleo determinista; cada cambio que espera el proyecto es un adaptador.
- Malo, porque: más interfaces; la regla debe imponerse para seguir siendo cierta.

### Solo las convenciones de la pila del agente, sin estilo explícito

- Bueno, porque: el menor código.
- Malo, porque: nada que mostrar ni comprobar; no responde a la petición del profesor.

## Más información

- Decidida por Ferdinand Lacroix el 2026-11-21 a partir de las opciones anteriores, que se prepararon con un asistente de IA (ver [Uso de la IA](../ai-usage.md)); el conjunto de patrones corrige una primera propuesta que ponía la confirmación de escritura en la cadena de la salvaguarda (para ello se usa Command en su lugar).
- Descripción de la arquitectura: términos de la ISO/IEC/IEEE 42010:2022 (partes interesadas, preocupaciones, vistas); diagramas en los niveles del modelo C4 (contexto, contenedores, componentes) y una vista dinámica, en `docs/02-architecture.md`.
- Referencias, comprobadas según la regla R1 por Ferdinand Lacroix el 2026-11-22 en las páginas del editor, del autor o del estándar: A. Cockburn, "Hexagonal architecture", HaT Technical Report 2005.02, 2005; F. Buschmann et al., Pattern-Oriented Software Architecture, vol. 1, Wiley, 1996; E. Gamma, R. Helm, R. Johnson, J. Vlissides, Design Patterns, Addison-Wesley, 1994; M. Fowler, Patterns of Enterprise Application Architecture, Addison-Wesley, 2002; E. Evans, Domain-Driven Design, Addison-Wesley, 2003; S. Yao et al., "ReAct: Synergizing Reasoning and Acting in Language Models", ICLR 2023, arXiv:2210.03629; ISO/IEC/IEEE 42010:2022; S. Brown, The C4 model, https://c4model.com.
- Requisitos afectados: FR-ING-01 a FR-ING-03, FR-TOOL-01 a FR-TOOL-05, FR-AGT-01, FR-GRD-01 a FR-GRD-04, FR-UI-01, NFR-OPS-03.
