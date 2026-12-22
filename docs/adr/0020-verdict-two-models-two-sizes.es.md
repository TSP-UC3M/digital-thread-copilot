---
status: accepted
date: 2026-12-22
decision-makers: Ferdinand Lacroix
---

<div class="v3" markdown>

# Veredicto de la versión 3: dos modelos de lenguaje, dos tamaños de hilo

## Contexto y problema

El [ADR-0015](0015-evaluation-model.md) confía el veredicto a un solo modelo local, `qwen3:8b`; las ejecuciones con un
modelo de GitHub Copilot son una replicación que nunca decide. La versión 3 pregunta cuándo merece la pena un copiloto
sobre un grafo, y un modelo pequeño con un hilo pequeño no puede responder. En la replicación de la versión 1, con 12
requisitos, el copiloto (C) y el mismo modelo con todo el texto (R2) tenían ambos una exhaustividad de 0,983: un modelo
mayor lee un hilo pequeño sin pérdida, así que el criterio «C mejor que R2» no enseña nada ahí.

## Factores de decisión

- Modelos cercanos a los de hoy, y un resultado que un lector pueda repetir sin cuenta.
- La misma regla para cada modelo, escrita antes de las ejecuciones.
- Un hilo que ya no cabe en un prompt, como en un proyecto industrial.
- Ningún coste.

## Opciones consideradas

- Dos modelos, dos tamaños de hilo, cinco umbrales
- Dos modelos con los cuatro umbrales de la versión 1 en los hilos pequeños
- Un modelo para el veredicto y el otro como replicación, como en el ADR-0015

## Decisión

Opción elegida: «Dos modelos, dos tamaños de hilo, cinco umbrales», decidida por Ferdinand Lacroix el 2026-12-22, porque
prueba cada afirmación donde puede ser verdadera o falsa.

Cada modelo recibe su propio veredicto, con los mismos umbrales:

| # | Umbral | Leído en |
| --- | --- | --- |
| 1 | Exhaustividad media de C de al menos 0,90 | Cada caso de estudio pequeño: la bomba (60 requisitos) y el coche |
| 2 | Precisión media de C, respuesta en bruto, de al menos 0,90 | Cada caso de estudio pequeño |
| 3 | Identificadores alucinados por C, respuesta en bruto, como máximo el 5 % | Cada caso de estudio pequeño |
| 4 | Exhaustividad de C mayor que la de R2, Wilcoxon, p < 0,05 tras la corrección de Holm sobre los dos modelos | El hilo grande generado (1008 requisitos) |
| 5 | Exhaustividad de C no inferior a la de R2 en 0,10 o más (intervalo del 95 %), con menos tokens de entrada | Los dos casos de estudio pequeños juntos |

Un modelo se acepta cuando se cumplen sus cinco umbrales, y se rechaza cuando falla el umbral 1 o el 4; si no, la
hipótesis queda parcialmente apoyada para él. La conclusión es «aceptada para los dos modelos», «aceptada para un solo
modelo», que se nombra, o «rechazada».

Los modelos son `qwen3:8b`, configurado como en el ADR-0015, y GitHub Copilot con el modelo `auto`, única opción del plan
gratuito. GitHub elige el modelo en cada llamada: el veredicto trata pues de «Copilot auto» en las fechas de las
ejecuciones, y los modelos que respondieron se anotan en cada ejecución.

### Consecuencias

- Positivo: la conclusión puede decir para qué tamaño de modelo y de hilo es útil el grafo, y con qué coste en tokens.
- Positivo: cualquier lector puede repetir el veredicto con `qwen3:8b`.
- Negativo: el veredicto con Copilot no se puede repetir de forma idéntica, porque el proveedor cambia los modelos.
- Negativo: el hilo grande lo genera un script (`scripts/generate_plant.py`), así que es más regular que uno real.
- Negativo: los umbrales 4 y 5 se eligieron tras leer los resultados de las versiones 1 y 2. Las preguntas son nuevas y
  no existía ninguna ejecución medida de la versión 3 en el momento de la decisión.

### Confirmación

`eval/analysis_v3.py` calcula los cinco umbrales y la conclusión. El protocolo de la versión 3 los repite y se congela
con un tag antes de la primera ejecución medida.

## Ventajas e inconvenientes de las opciones

### Dos modelos, dos tamaños de hilo, cinco umbrales

- Positivo: cada afirmación se prueba donde puede fallar.
- Negativo: más ejecuciones, y un caso de estudio generado que explicar.

### Dos modelos con los cuatro umbrales de la versión 1 en los hilos pequeños

- Positivo: el mismo criterio que antes.
- Negativo: con un modelo mayor se espera un empate entre C y R2, sea cual sea la calidad del copiloto.

### Un modelo para el veredicto y el otro como replicación

- Positivo: nada cambia.
- Negativo: el resultado no dice nada de los modelos que se usan hoy.

## Más información

- Sustituye, solo para la versión 3, la regla del [ADR-0015](0015-evaluation-model.md) según la cual una replicación
  nunca decide. Los veredictos de las versiones 1 y 2 no cambian.

</div>
