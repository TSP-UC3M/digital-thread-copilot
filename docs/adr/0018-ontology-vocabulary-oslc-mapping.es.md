---
status: accepted
date: 2026-11-29
decision-makers: Ferdinand Lacroix
---

# Vocabulario de la ontología: términos locales relacionados con OSLC

## Contexto y problema

El grafo del hilo digital (ADR-0003) necesita un vocabulario para los requisitos, los elementos del modelo, los casos de prueba,
los resultados de las pruebas y los vínculos satisfies, verifies y depends-on entre ellos. El objetivo OE2 del
[planteamiento del problema](../00-planteamiento.md) pide una ontología en OWL 2 alineada con OSLC RM y QM 2.1.
OSLC Requirements Management 2.1
y Quality Management 2.1 (estándares OASIS) ya nombran la mayoría de estas nociones, pero con otras palabras
y otras direcciones: OSLC llama «validates» a lo que el curso y SysML v2 llaman «verifies», y su vínculo satisfy
va del requisito a lo que lo satisface. ¿Debe el grafo usar términos locales relacionados con OSLC, o
directamente los términos de OSLC?

## Factores de decisión

- La alineación con OSLC RM y QM 2.1, que pide el objetivo OE2.
- Los mismos nombres de relaciones que el curso, SysML v2 y los requisitos (satisfies, verifies, depends on).
- Un dominio y un rango que las formas SHACL del paso E2 puedan comprobar.
- El menor número posible de términos que explicar en la defensa.

## Opciones consideradas

- Términos locales (`dtc:`) relacionados con OSLC mediante vínculos de subclase, subpropiedad e inversa
- Términos de OSLC directamente, sin ninguna clase ni propiedad local

## Resultado de la decisión

Opción elegida: «Términos locales relacionados con OSLC», porque mantiene los tres nombres de relaciones del curso
y de SysML v2, da a cada propiedad un dominio y un rango, y sigue alineada con OSLC mediante la
correspondencia, que la página generada `docs/04-ontology.md` lista término a término.

### Consecuencias

- Bueno, porque la ingesta, las consultas y el copiloto usan una sola dirección por vínculo, la de SysML v2
  (el elemento satisface el requisito, el caso de prueba verifica el requisito).
- Bueno, porque los términos que OSLC o Dublin Core ya definen (identificador, título, descripción, fuente,
  estado de un resultado) se reutilizan tal cual, sin copia local.
- Malo, porque una herramienta que solo lee OSLC solo ve los términos de OSLC tras un razonamiento RDFS sobre la correspondencia;
  el proyecto no ejecuta ese razonamiento (las formas se validan sin inferencia, paso E2).
- Malo, porque `dtc:dependsOn` no tiene equivalente en OSLC: OSLC RM no tiene un vínculo de dependencia genérico.

### Confirmación

`tests/unit/test_ontology_load.py` comprueba que cada término local tiene una etiqueta y un comentario en inglés y
que las preguntas de competencia se responden en el grafo de ejemplo; `tests/unit/test_ontology_page.py` comprueba que
la tabla de correspondencias tiene al menos 5 filas y que la página está al día.

## Pros y contras de las opciones

### Términos locales relacionados con OSLC

- Bueno, porque: vocabulario del curso y de SysML v2; dominio y rango bajo nuestro control.
- Malo, porque: unos 10 términos más que explicar; la correspondencia debe mantenerse al día.

### Términos de OSLC directamente

- Bueno, porque: sin vocabulario local; solo términos estándar.
- Malo, porque: «validates» en vez de «verifies»; el vínculo satisfy va en el otro sentido, así que la ingesta y
  las consultas lo invierten; OSLC no da ningún dominio ni rango que comprobar con SHACL.

## Más información

- Paso E1 del plan (#38). Decidida por Ferdinand Lacroix el 2026-11-29 a partir de las dos opciones anteriores, preparadas con
  un asistente de IA (ver [Uso de la IA](../ai-usage.md)); las opciones vienen de los borradores del 2026-11-17.
- Vocabularios leídos el 2026-11-17: OSLC Requirements Management 2.1 (estándar OASIS, 2021-06-21) y
  OSLC Quality Management 2.1 (estándar OASIS, 2022-01-19).
