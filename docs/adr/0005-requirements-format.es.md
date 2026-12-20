---
status: accepted
date: 2026-11-21
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Formato de los requisitos: YAML validado con JSON Schema, con exportación a ReqIF 1.2

## Contexto y problema

Los requisitos del caso de estudio y del proyecto deben ser legibles por una máquina, revisarse en pull requests y definirse en términos de estándares (PROYECTO_FINAL.pdf, p. 8, cita ReqIF). El enunciado dejaba el formato abierto («ReqIF/JSON»); la primera versión de este registro, el 2026-11-15, todavía decía «YAML o JSON». El 2026-11-19 el profesor pidió un formato con nombre para cada artefacto.

## Factores de decisión

- Diffs legibles en las pull requests, y sitio para un comentario que dé la razón de un requisito o de su cambio.
- Interoperabilidad mediante un formato de intercambio estándar.
- Validación por esquema en CI.
- Los borradores de los requisitos del proyecto (C1), de los requisitos del caso de estudio (D2) y de los casos de prueba (D4), así como el script de la matriz de verificación, ya leen YAML.

## Opciones consideradas

- ReqIF como fuente
- YAML como fuente, validado con JSON Schema, con una exportación a ReqIF 1.2
- JSON como fuente, validado con JSON Schema, con una exportación a ReqIF 1.2
- Solo JSON

## Resultado de la decisión

Opción elegida: «YAML como fuente, validado con JSON Schema, con una exportación a ReqIF 1.2», porque la fuente sigue siendo revisable línea a línea con comentarios, los borradores no necesitan ninguna conversión y la exportación mantiene el vínculo con el estándar. La misma regla se aplica a los casos de prueba del caso de estudio (D4).

Ficheros: `requirements/requirements.yaml` (requisitos del proyecto, paso C1) y `data/gpca/requirements.yaml` (caso de estudio, paso D2), cada uno con un JSON Schema (draft-07) al lado; la exportación a ReqIF 1.2 la escribe un adaptador de salida (ADR-0017, añadido con la página de la arquitectura).

### Consecuencias

- Bueno, porque cada requisito es un registro revisable validado con un esquema.
- Bueno, porque el YAML se lee solo con `yaml.safe_load` (ninguna construcción de objetos a partir del fichero).
- Malo, porque PyYAML sigue YAML 1.1, que convierte algunas palabras y números sin comillas en booleanos o flotantes (`NO`, `1.10`): cada valor de texto va entre comillas, y el esquema rechaza un booleano o un número donde se espera una cadena.
- Malo, porque la exportación debe probarse; si lleva más de 1 h, la alternativa es solo la fuente YAML, con la limitación indicada.

### Confirmación

Los ficheros de requisitos se validan con su esquema en CI (pasos C1 y D2); una prueba comprueba el ReqIF exportado con el XSD de ReqIF 1.2. Este registro se acepta cuando los responsables de la decisión aprueban la pull request que lo añade.

## Pros y contras de las opciones

### ReqIF como fuente

- Bueno, porque: estándar puro.
- Malo, porque: XML verboso, difícil de revisar.

### YAML como fuente, validado con JSON Schema, con una exportación a ReqIF 1.2

- Bueno, porque: fácil de editar y revisar, admite comentarios; sigue siendo interoperable; los borradores ya están escritos en él.
- Malo, porque: un conversor que escribir y probar; el tipado implícito de YAML 1.1 que vigilar.

### JSON como fuente, validado con JSON Schema, con una exportación a ReqIF 1.2

- Bueno, porque: sin tipado implícito; la palabra que usó el profesor en clase.
- Malo, porque: sin comentarios; todos los borradores (C1, D2, D4) y el script de la matriz de verificación que convertir.

### Solo JSON

- Bueno, porque: lo más simple.
- Malo, porque: debilita «definido en términos de estándares».

## Más información

- Identificador de la decisión en el plan del proyecto: T6. Decidida por Ferdinand Lacroix el 2026-11-15 («YAML o JSON») y después el 2026-11-21 (YAML), a partir de las opciones anteriores, que se prepararon con un asistente de IA (ver [Uso de la IA](../ai-usage.md)).
- Requisitos afectados: FR-ING-01, FR-ING-03.
- ReqIF 1.2: Object Management Group, Requirements Interchange Format, formal/16-07-01.
