# Proceso

Cómo planifica, construye y revisa el equipo el proyecto. Los objetos de planificación viven en GitHub (issues, milestones, tablero del proyecto); las evidencias que deben quedarse con el código se guardan en este repositorio, en `docs/process/`.

## Scrum tal como se aplica aquí

| Elemento | En este proyecto |
| --- | --- |
| Equipo | Tres miembros; roles y responsables por bloque en la página [Equipo](../team.md) |
| Sprints | Cuatro, de una semana, el último acortado por la fecha de entrega |
| Backlog | Una issue de GitHub por paso del plan, con un milestone (objetivo OE1 a OE5, o proceso y entrega), una etiqueta de sprint, una persona asignada y una etiqueta de prioridad |
| Planificación del sprint | Al inicio de cada sprint: objetivo del sprint, issues comprometidas, horas previstas por miembro |
| Seguimiento | Asíncrono, en las issues y las pull requests; una reunión corta del equipo cuando hace falta una decisión |
| Revisión y retrospectiva del sprint | Al final de cada sprint: issues hechas, horas dedicadas frente a las previstas, comprobación de las reglas alternativas fechadas del alcance, al menos una acción de mejora con un responsable |
| Incremento | `main` tras cada pull request fusionada; el sitio de documentación se reconstruye y publica en cada fusión |

## Sprints

| Sprint | Fechas | Foco | Registro |
| --- | --- | --- | --- |
| 1 | 2026-11-16 a 2026-11-22 | Planteamiento del problema y estado del arte, puesta en marcha del proceso, esqueleto del código e integración continua, registros de decisión | [Sprint 1](sprint-1.md) |
| 2 | 2026-11-23 a 2026-11-29 | Datos del caso de estudio, ontología y formas, ingesta, herramientas deterministas, preguntas de referencia | [Sprint 2](sprint-2.md) |
| 3 | 2026-11-30 a 2026-12-06 | Copiloto, salvaguardas, chat web, empaquetado, ejecuciones de la evaluación; congelación de funcionalidades el 2026-12-06 | [Sprint 3](sprint-3.md) |
| 4 | 2026-12-07 a 2026-12-10 | Veredicto de la evaluación, informe de verificación, ensayo en una máquina limpia, entrega y defensa | <span class="v3">sin registro propio: ver el [informe de verificación](../verification-report.md) y la [presentación](../defense/v1-presentation.md)</span> |

Cada registro de sprint (`docs/process/sprint-<n>.md`) da el objetivo, las issues comprometidas y hechas, las horas previstas y dedicadas, y la retrospectiva.

## De una idea a `main`

Una tarea, una issue, una rama, una pull request.

1. Una issue describe la tarea y nombra el paso del plan.
2. El responsable trabaja en una rama creada a partir de un `main` actualizado.
3. Comprobaciones locales antes del push: construcción de la documentación en modo estricto, comprobación de las traducciones, lint y pruebas.
4. Se abre una pull request; su título sigue Conventional Commits y se convierte en el mensaje de commit en `main` (squash merge).
5. La integración continua ejecuta las mismas comprobaciones. Un compañero que no es el autor revisa y aprueba, con una nota que indica lo que se comprobó. <span class="v3">Desde el 2026-12-16 el proyecto tiene una sola persona que lo mantiene: una revisión es bienvenida pero ya no es obligatoria, y las comprobaciones deben pasar.</span>
6. Tras la fusión, el sitio se publica y la issue se cierra.

Las reglas y comandos detallados están en `CONTRIBUTING.md` en la raíz del repositorio.

## Definición de hecho

Un paso del plan está hecho cuando su criterio medible se cumple y se muestra (commit, fichero o enlace), su pull request la aprueba un compañero y se fusiona, la documentación que cambia se actualiza en la misma pull request, y cualquier uso de IA generativa se declara en la página [Uso de la IA](../ai-usage.md). <span class="v3">Desde el 2026-12-16 el proyecto tiene una sola persona que lo mantiene: una revisión es bienvenida pero ya no es obligatoria, y las comprobaciones deben pasar.</span>

## Decisiones y evidencias

| Qué | Dónde |
| --- | --- |
| Decisiones técnicas y de encuadre | [Decisiones](../adr/index.md) |
| Uso de la IA generativa | [Uso de la IA](../ai-usage.md) |
| Roles y responsabilidades | [Equipo](../team.md) |
| Contribuciones de cada miembro | [Contribuciones](contributions.md) |
| Exportación de issues, milestones y sprints | `docs/process/`, exportado por script antes de la entrega |
| Plan de la defensa | [Plan de la defensa](../defense/slide-plan.md) |
| Mejoras dejadas para una versión 2 | [Mejoras tras la defensa](v2-after-defense.md) |
