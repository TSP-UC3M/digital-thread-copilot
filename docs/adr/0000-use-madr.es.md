---
status: proposed
date: 2026-11-16
decision-makers: Ferdinand Lacroix, Elio Bonnenfant, Séléné Colle Conte
---

# Usar Markdown Architectural Decision Records

## Contexto y problema

El enunciado del proyecto pide una documentación versionada dentro del repositorio, trazable y con referencias cruzadas entre requisitos, registros de decisión, componentes y pruebas (PROYECTO_FINAL.pdf, p. 9 a 10). El equipo toma decisiones de alcance, de método y de arquitectura que deben seguir siendo legibles para los evaluadores y para cada miembro. ¿Qué formato usamos para registrarlas?

## Factores de decisión

- Los registros viven en el repositorio, junto al código, y se revisan en las pull requests.
- Un registro muestra las opciones consideradas, no solo la elegida.
- Los registros se pueden enlazar desde los requisitos, los componentes y las pruebas, y listar automáticamente.
- El formato cuesta poco de aprender y de escribir.

## Opciones consideradas

- MADR 4.0.0 (Markdown Architectural Decision Records)
- Registros de decisión cortos al estilo de M. Nygard (contexto, decisión, estado, consecuencias)
- Una única tabla de registro de decisiones en la documentación

## Resultado de la decisión

Opción elegida: «MADR 4.0.0», porque es Markdown sencillo que nuestro sitio de documentación ya construye, y porque sus secciones de factores de decisión y de opciones consideradas obligan a cada registro a exponer las alternativas y los motivos, algo que las otras dos opciones dejan al autor.

### Consecuencias

- Bueno, porque las decisiones, las opciones y los motivos se revisan como el código y forman parte del repositorio entregado.
- Malo, porque escribir las opciones lleva más tiempo que una línea de registro; las decisiones cortas pueden usar solo las secciones obligatorias.

### Confirmación

Este registro se acepta cuando los responsables de la decisión aprueban la pull request que lo añade. Después, los revisores comprueban en cada pull request que un cambio de alcance, de método o de arquitectura viene con un registro que sigue la plantilla.

## Pros y contras de las opciones

### MADR 4.0.0

- Bueno, porque la plantilla tiene secciones dedicadas a los factores de decisión, a las opciones consideradas y a sus pros y contras.
- Bueno, porque es Markdown sencillo con metadatos en el front matter, que el generador del sitio lee sin plugin.
- Malo, porque un registro completo es más largo de escribir.

### Registros cortos al estilo de M. Nygard

- Bueno, porque un registro es corto.
- Malo, porque las opciones descartadas no forman parte de la estructura.

### Tabla única de registro de decisiones

- Bueno, porque todas las decisiones se ven en una sola página.
- Malo, porque una fila no puede contener el contexto y la comparación de las opciones, y las ediciones simultáneas de una misma tabla entran en conflicto en las pull requests.

## Más información

Plantilla: MADR 4.0.0, publicada el 2024-09-17. Fuente: https://adr.github.io/madr/, consultada el 2026-11-16.

Cómo la aplicamos:

- Secciones obligatorias: Context and Problem Statement, Considered Options, Decision Outcome. Las demás secciones de la plantilla son opcionales y conservan el orden de la plantilla.
- Metadatos usados: `status`, `date`, `decision-makers`; `consulted` e `informed` cuando corresponde. Los campos `parent`, `nav_order` y `title` de la plantilla configuran otro tema de sitio y no se usan.
- El estado es uno de proposed, accepted, rejected, deprecated, superseded by ADR-NNNN.
- Los archivos se llaman `NNNN-title-with-dashes.md`, numerados de forma consecutiva desde 0000.
- Desviación respecto a la plantilla: los registros se guardan en `docs/adr/`, no en `docs/decisions/`, para coincidir con el nombre usado en el enunciado del curso y en nuestro plan.
- Un registro cita los identificadores de requisitos a los que afecta una vez que los requisitos están en el repositorio.

La primera decisión registrada con este formato es el [encuadre del proyecto](0001-project-framing.md).
