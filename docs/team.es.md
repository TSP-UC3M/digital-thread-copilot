# Equipo

Proyecto 10 de la asignatura Digitalización de la Ingeniería de Sistemas Complejos (UC3M, 2026-2027): copiloto de ingeniería basado en el hilo digital.

## Miembros y roles

| Miembro | GitHub | Rol |
| --- | --- | --- |
| Ferdinand Lacroix | `Froostiez` | Jefe de equipo; copiloto (agente, herramientas, interfaz); estado del arte |
| Séléné Colle Conte | `Selen-e` | Proceso y CI/CD; salvaguardas del copiloto |
| Elio Bonnenfant | `ebonnenfant` | Datos, ontología e ingesta; evaluación y análisis estadístico |

El jefe se nombró el 2026-11-15. El copiloto y la evaluación se reparten entre los tres miembros a nivel de pasos; la persona asignada a cada issue es su responsable.

## Responsabilidad por bloque del plan

Cada bloque tiene un responsable, que responde de sus entregables, y un revisor, que aprueba sus pull requests con una nota (ver [CONTRIBUTING](https://github.com/TSP-UC3M/digital-thread-copilot/blob/main/CONTRIBUTING.md), regla 10). Una pull request nunca se fusiona sin la aprobación de un compañero que no sea su autor. Las carpetas son las de `.github/CODEOWNERS`, que sigue esta tabla: GitHub pide una revisión a sus responsables. <span class="v3">Desde el 2026-12-16 el proyecto tiene una sola persona que lo mantiene: una revisión es bienvenida pero ya no es obligatoria, y las comprobaciones deben pasar.</span>

| Bloque | Contenido | Responsable | Revisor | Carpetas (code owners) |
| --- | --- | --- | --- | --- |
| A | Planteamiento del problema y estado del arte | Ferdinand Lacroix | Elio Bonnenfant | `docs/00-planteamiento*`, `docs/01-state-of-the-art/`, `docs/reading-notes/`, `references/` |
| B | Proceso Scrum en GitHub | Séléné Colle Conte | Ferdinand Lacroix | `docs/process/`, `.github/` |
| C | Requisitos, decisiones, arquitectura | Ferdinand Lacroix | Elio Bonnenfant | `docs/adr/`, `docs/02-architecture.md`; `requirements/` (C1) |
| D | Datos del caso de estudio | Elio Bonnenfant | Ferdinand Lacroix | `data/`, `src/digital_thread_copilot/export/` |
| E | Ontología y formas | Elio Bonnenfant | Ferdinand Lacroix | `ontology/`, `shapes/` |
| F | Esqueleto, CI/CD, calidad | Séléné Colle Conte | Ferdinand Lacroix | `scripts/`, `tests/`, `.github/workflows/`, `Dockerfile`, `compose.yaml` |
| G | Ingesta | Elio Bonnenfant | Ferdinand Lacroix | `src/digital_thread_copilot/ingest/` |
| H | Herramientas y copiloto | Ferdinand Lacroix | Elio Bonnenfant | `src/` |
| I | Evaluación de la hipótesis | Elio Bonnenfant | Ferdinand Lacroix | `eval/`, `docs/05-evaluation.md`, `docs/evaluation-protocol.md` |
| J | Documentación y verificación y validación finales | Séléné Colle Conte | Ferdinand Lacroix | `docs/` (compartida por los tres miembros) |
| K | Entrega y defensa | Séléné Colle Conte | Ferdinand Lacroix | `docs/defense/` |

Excepciones dentro de un bloque, por paso: los requisitos del proyecto (C1) son responsabilidad de Elio Bonnenfant; la ingesta de los requisitos (G1) y de los casos de prueba y resultados (G3), de Séléné Colle Conte desde la replanificación del sprint 3 (2026-11-29); las salvaguardas (H3), de Séléné Colle Conte; la generación de borradores de casos de prueba (H4), de Elio Bonnenfant; el arnés de métricas (I2), de Séléné Colle Conte; la competición final (K4), de Elio Bonnenfant; la defensa (K3), de los tres miembros. La persona asignada a cada issue es la responsable de su paso.

### Cómo se prepara el trabajo

Desde el 2026-11-29, los pasos del plan se preparan en paralelo, cada uno en una sesión de trabajo de un asistente de IA generativa (Claude, Anthropic) dedicada a un grupo de pasos: datos del caso de estudio, ontología y formas, requisitos y trazabilidad, ingesta y herramientas, preguntas de referencia, copiloto, entrega, evaluación, documentación y defensa. Cada sesión trabaja en su propia copia del repositorio (un git worktree) y solo escribe los ficheros de sus pasos, para que dos sesiones nunca cambien el mismo fichero. Todas las sesiones siguen un único conjunto de reglas escritas: el orden entre pasos, las comprobaciones que lanzar antes de un push, el formato de los commits y de las pull requests, y la regla de que cada uso de la IA se declara en la página [Uso de la IA](ai-usage.md). Una sesión de coordinación lleva las decisiones, el plan y el estado, y responde a las preguntas que afectan a más de un grupo. Desde el 2026-12-03, Elio Bonnenfant también prepara sus pasos en su propia sesión de asistente en su ordenador, con las mismas reglas.

Los miembros conservan cada decisión y cada comprobación: eligen entre las opciones que propone una sesión, leen lo que preparó, lanzan las comprobaciones locales, hacen el commit y el push de cada pull request desde su propia cuenta, y aprueban las pull requests de los demás con una nota que indica lo que comprobaron, como en cualquier otra pull request. Una sesión nunca aprueba nada. Las decisiones tomadas así se registran con el nombre del miembro que las tomó.

## Objetos de planificación

Las etiquetas, los milestones y el backlog se definen en ficheros (`.github/labels.json`, `.github/backlog.json`) y los aplican `scripts/github_setup.py` y el workflow `labels`. Existe una issue por paso del plan, con su sprint, su prioridad, su milestone y su responsable.

| Sprint | Fechas | Objetivo |
| --- | --- | --- |
| 1 | 2026-11-16 a 2026-11-22 | Planteamiento del problema cerrado, proceso en marcha, decisiones tomadas, esqueleto con CI |
| 2 | 2026-11-23 a 2026-11-29 | Hilo digital del caso de estudio en el grafo, herramientas deterministas |
| 3 | 2026-11-30 a 2026-12-06 | Copiloto, ejecuciones de la evaluación, empaquetado; congelación de funcionalidades el 2026-12-06 |
| 4 | 2026-12-07 a 2026-12-10 | Verificación y validación finales, documentación, entrega, defensa |
