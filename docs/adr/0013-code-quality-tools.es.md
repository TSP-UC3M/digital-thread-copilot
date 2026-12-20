---
status: accepted
date: 2026-11-15
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Métricas de calidad del código: herramientas locales con una página generada

## Contexto y problema

El enunciado pide métricas de calidad del código fuente y rechaza la documentación fuera del repositorio (PROYECTO_FINAL.pdf, p. 9).

## Factores de decisión

- Todo lo que necesita el evaluador está dentro del repositorio.
- La CI regenera las métricas.

## Opciones consideradas

- SonarCloud
- Herramientas locales (linter, cobertura, complejidad, duplicación) con una página generada

## Resultado de la decisión

Opción elegida: «Herramientas locales (linter, cobertura, complejidad, duplicación) con una página generada», porque así las métricas quedan versionadas y se entregan con el archivo.

### Consecuencias

- Bueno, porque la página de calidad se regenera en cada fusión a main (paso F3).
- Malo, porque no hay un historial alojado de las métricas.

### Confirmación

La página generada muestra la cobertura, los avisos del linter, la complejidad y la duplicación, y su fecha coincide con el último commit de main (paso F3). El linter y la cobertura ya están configurados en `pyproject.toml`. Este registro se acepta cuando los responsables de la decisión aprueban la pull request que lo añade.

## Pros y contras de las opciones

### SonarCloud

- Bueno, porque: panel reconocido, gratuito para repositorios públicos.
- Malo, porque: los resultados viven fuera del repositorio.

### Herramientas locales (linter, cobertura, complejidad, duplicación) con una página generada

- Bueno, porque: todo se queda en el repositorio.
- Malo, porque: menos pulido.

## Más información

- Identificador de la decisión en el plan del proyecto: T14. Decidida por Ferdinand Lacroix el 2026-11-15 a partir de las opciones anteriores, que se prepararon con un asistente de IA (ver [Uso de la IA](../ai-usage.md)).
- Requisitos afectados: requisito de PROYECTO_FINAL.pdf, p. 9; NFR-SEC-01 para el análisis opcional de secretos. Los identificadores son los de los requisitos del proyecto v3 de la Practica 1; se actualizan en el paso C1.
