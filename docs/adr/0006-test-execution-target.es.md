---
status: accepted
date: 2026-11-15
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Ejecución de las pruebas: pequeño modelo de referencia ejecutable

## Contexto y problema

El copiloto debe actuar mediante herramientas, entre ellas la ejecución de pruebas (PROYECTO_FINAL.pdf, p. 7). Los artefactos GPCA publicados dan modelos y material de verificación, no un sistema ejecutable.

## Factores de decisión

- Una ejecución real apoya la demostración y el voto del tribunal.
- El código que no es el copiloto debe seguir siendo pequeño.

## Opciones consideradas

- Pequeño modelo de referencia ejecutable del comportamiento de la bomba
- Casos de prueba solo con resultados registrados

## Resultado de la decisión

Opción elegida: «Pequeño modelo de referencia ejecutable del comportamiento de la bomba», porque un éxito o fallo calculado convierte la herramienta de ejecución de pruebas en una acción y no en una consulta; el modelo se limita a los comportamientos de los 12 requisitos seleccionados.

### Consecuencias

- Bueno, porque un solo comando ejecuta todos los casos de prueba e imprime éxito o fallo para cada uno (paso D4).
- Malo, porque el modelo de referencia es nuestro, no el publicado; es una amenaza a la validez del caso de estudio.

### Confirmación

Paso D4: un comando ejecuta los 12 casos de prueba. Alternativa por el disparador del bloque D el 2026-11-27: solo resultados registrados. Este registro se acepta cuando los responsables de la decisión aprueban la pull request que lo añade.

### Actualización del 2026-11-29: alternativa aplicada

El disparador del bloque D era verdadero en su comprobación (decisión T1-FD del diario de trabajo): no se escribió
ningún modelo ejecutable. Por tanto, el paso D4 solo registra los resultados (opción «Casos de prueba solo con resultados
registrados»): `data/gpca/tests/test-cases.yaml` contiene los 12 casos de prueba, y
`data/gpca/tests/results/results-2026-11-29.xml` (JUnit XML) registra cada uno como omitido, con la
razón, el miembro que lo registró y la fecha. No se inventa ningún resultado, así que el caso de estudio no tiene ninguna prueba
superada o fallida; la herramienta de ejecución de pruebas del copiloto lee resultados registrados y no los calcula.
Un modelo de referencia ejecutable figura entre las mejoras después de la defensa.

### Actualización del 2026-12-06: modelo de referencia escrito (decisión T7-A)

Ferdinand Lacroix revocó la alternativa del bloque D (decisión T7-A, 2026-12-06); la actualización del 2026-11-29
queda sustituida. La opción elegida se aplica ahora:

- `data/gpca/reference_model/`: un pequeño modelo discreto de la bomba (`pump.py`), limitado a los modos y
  comportamientos de los requisitos del caso de estudio, sus parámetros (`parameters.yaml`) y un escenario
  por caso de prueba (`runner.py`). Los valores vienen del documento de requisitos GPCA (fuente S1) cuando S1 da
  uno: tolerancia del caudal máximo 20 % y caudal para mantener la vena abierta 0,1 ml/h. S1 deja abiertos el volumen del
  depósito vacío, los límites de burbujas de aire y los límites de la base de fármacos: son suposiciones del equipo,
  marcadas como tales en `parameters.yaml`. Los caudales son fracciones exactas, así que un valor en un límite se compara
  exactamente.
- `python scripts/gpca_run_tests.py` ejecuta los 12 casos de prueba y escribe
  `data/gpca/tests/results/results-computed.xml` (JUnit XML, sin fecha, así que una nueva ejecución en el mismo commit
  da el mismo fichero); `--check`, que lanzan las pruebas unitarias, falla si el fichero del commit difiere de una nueva
  ejecución. Un resultado se calcula, nunca se escribe a mano. En el commit de esta actualización, los 12 casos de prueba se superan.
- La herramienta de ejecución de pruebas (FR-TOOL-04) ejecuta los casos de prueba vinculados en cada llamada mediante el puerto
  `TestExecutor` del núcleo; la raíz de composición conecta el adaptador del modelo de referencia. Sin
  ejecutor (un grafo construido a mano), la herramienta devuelve el resultado registrado en el grafo y lo dice.
- `results-2026-11-29.xml` queda como registro de las ejecuciones medidas de la evaluación, que se hicieron con él
  (`eval/run.py`); el copiloto solo ingiere `results-computed.xml`.

La consecuencia «el modelo de referencia es nuestro» se mantiene: el modelo se supera porque se escribió a partir de los
mismos requisitos que los casos de prueba; un éxito muestra que los casos de prueba y el modelo coinciden, no que una bomba real
lo haga.

## Pros y contras de las opciones

### Pequeño modelo de referencia ejecutable del comportamiento de la bomba

- Bueno, porque: las pruebas se ejecutan de verdad; el éxito o fallo se calcula.
- Malo, porque: más código fuera del copiloto.

### Casos de prueba solo con resultados registrados

- Bueno, porque: unas 1,5 h menos.
- Malo, porque: la «ejecución de pruebas» se convierte en una consulta.

## Más información

- Identificador de la decisión en el plan del proyecto: T7. Decidida por Ferdinand Lacroix el 2026-11-15 a partir de las opciones anteriores, que se prepararon con un asistente de IA (ver [Uso de la IA](../ai-usage.md)).
- Requisitos afectados: FR-ING-03, herramienta de ejecución de pruebas entre FR-TOOL-01 y FR-TOOL-04. Los identificadores son los de los requisitos del proyecto v3 de la Practica 1; se actualizan en el paso C1.
