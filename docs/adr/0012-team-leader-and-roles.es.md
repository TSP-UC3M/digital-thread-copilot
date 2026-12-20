---
status: accepted
date: 2026-11-15
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Jefe de equipo y roles

## Contexto y problema

El enunciado califica el rol de cada miembro y una evaluación 360, y pide un jefe de equipo (PROYECTO_FINAL.pdf, p. 1).

## Factores de decisión

- Un responsable por paso, para las issues y las pruebas de contribución.
- Ningún punto único de fallo en el copiloto.

## Opciones consideradas

- Un jefe y tres roles: proceso y CI/CD, datos y ontología, copiloto y evaluación compartidos
- Sin roles fijos, asignación issue por issue

## Resultado de la decisión

Opción elegida: «Un jefe y tres roles: proceso y CI/CD, datos y ontología, copiloto y evaluación compartidos», porque da a cada paso un responsable y un revisor: jefe Ferdinand Lacroix; proceso y CI/CD Séléné Colle Conte; datos y ontología Elio Bonnenfant; copiloto y evaluación compartidos, con las salvaguardas para Séléné Colle Conte y el análisis estadístico para Elio Bonnenfant.

### Consecuencias

- Bueno, porque `docs/team.md`, `CODEOWNERS` y las personas asignadas a las issues siguen una sola tabla.
- Malo, porque el reparto por sprint es desigual y el equipo lo reequilibra (decisión abierta sobre la carga por miembro).

### Confirmación

Cada pull request del bloque H la revisa un miembro que no es su autor; la página de contribuciones del paso K5 se genera a partir de las issues y las pull requests. Este registro se acepta cuando los responsables de la decisión aprueban la pull request que lo añade.

## Pros y contras de las opciones

### Un jefe y tres roles: proceso y CI/CD, datos y ontología, copiloto y evaluación compartidos

- Bueno, porque: responsabilidades claras; se respetan los perfiles de los miembros.
- Malo, porque: el jefe lleva la coordinación además de sus pasos.

### Sin roles fijos, asignación issue por issue

- Bueno, porque: flexible.
- Malo, porque: pruebas débiles para el criterio individual.

## Más información

- Identificador de la decisión en el plan del proyecto: T13. Decidida por Ferdinand Lacroix el 2026-11-15 a partir de las opciones anteriores, que se prepararon con un asistente de IA (ver [Uso de la IA](../ai-usage.md)).
- Requisitos afectados: ninguno (decisión de proceso). Los identificadores son los de los requisitos del proyecto v3 de la Practica 1; se actualizan en el paso C1.
- Jefe nombrado el 2026-11-15; reparto por miembro propuesto el mismo día y confirmado en [Equipo](../team.md) el 2026-11-22: aprobación de la pull request por Séléné Colle Conte, acuerdo de Elio Bonnenfant comunicado por Ferdinand Lacroix (confirmación en GitHub pendiente).
