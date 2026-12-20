---
status: v2
---

# Resultados de la versión 2

Ejecuciones medidas de la versión 2 (escenario A, calidad del agente en preguntas agregadas), comparadas con la
versión entregada `v1.0.0`. Mismo [protocolo de evaluación](../evaluation-protocol.md), mismo modelo y ajustes, las mismas 20 preguntas
de referencia congeladas, más 10 preguntas held-out escritas y congeladas antes de cualquier ejecución de la versión 2. Cada número de
esta página viene de uno de los ficheros de ejecución de abajo; los valores se calcularon una vez con las funciones de
`eval/analysis.py` y se escribieron aquí a mano. Las ejecuciones están congeladas, así que los valores no cambian.

## Lo que cambió en el agente

| Cambio | Dónde |
| --- | --- |
| Cada descripción de herramienta dice cuándo llamar a la herramienta varias veces (la frase «primero la cobertura» de `test_results` sigue la primera) | `core/tools/*.py`, paso A1 del plan |
| Nueva herramienta `coverage_matrix`: los casos de prueba de cada requisito, contados, con sus resultados registrados | `core/tools/coverage_matrix.py`, paso A2 del plan |
| El mensaje de sistema conserva el texto de `v1.0.0`, y después una regla sobre varias llamadas y 3 ejemplos resueltos con identificadores ficticios; `coverage_matrix` es la sexta herramienta por defecto | `copilot/agent.py`, paso A3 del plan |
| `impact` acepta una entrada opcional `kinds` y devuelve solo las listas afectadas de esos tipos | `core/tools/impact.py`, paso X1 del plan |

Sin cambios: el modelo y sus ajustes, la salvaguarda, el grafo y el caso de estudio, las métricas y los
umbrales. No se usa `tool_choice` con `required`: el spike del paso A0 del plan encontró que el GitHub Copilot
SDK 1.0.34 no lo transmite.

## Configuración

| Elemento | `v1.0.0` | Versión 2 |
| --- | --- | --- |
| Fichero de ejecución, 20 preguntas congeladas | `eval/runs/measurement.json` | `eval/runs/v2-measurement.json` |
| Fichero de ejecución, 10 preguntas held-out | `eval/runs/v1.0.0-heldout-C.json` (solo C) | `eval/runs/v2-heldout.json` |
| Commit del código | `7639a12` | `4bf8858` |
| Modelo | qwen3-8b-ctx24k (qwen3:8b `500a1f067a9f`, contexto de 24,576 tokens), razonamiento `none` | igual |
| Proveedor | Ollama 0.40.18 | Ollama 0.40.21 |
| Ejecuciones de las preguntas congeladas | 2026-12-03 a 2026-12-04, 180 ejecuciones | 2026-12-17, 180 ejecuciones |
| Ejecuciones de las preguntas held-out | 2026-12-17, 30 ejecuciones | 2026-12-17, 90 ejecuciones |

R1 y R2 no dependen del agente; se midieron de nuevo para que cada fichero de ejecución contenga las tres
configuraciones y ambos lados usen el mismo servidor. No se excluyó ninguna ejecución y no se registró ninguna desviación en los ficheros
de ejecución.

## 20 preguntas de referencia congeladas

Media sobre las preguntas de la media de las 3 repeticiones; tasa de alucinación agregada sobre los identificadores citados
(protocolo, sección 4).

| Configuración | Exhaustividad `v1.0.0` | Exhaustividad v2 | Precisión, en bruto, `v1.0.0` | Precisión, en bruto, v2 | Alucinación, en bruto, `v1.0.0` | Alucinación, en bruto, v2 | Tiempo medio `v1.0.0` (s) | Tiempo medio v2 (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C | 0.900 | 0.896 | 0.768 | 0.898 | 0.0 % | 0.0 % | 30.1 | 51.5 |
| R1 | 0.156 | 0.164 | 0.079 | 0.089 | 81.2 % | 74.3 % | 16.8 | 26.3 |
| R2 | 0.811 | 0.787 | 0.582 | 0.588 | 1.0 % | 0.0 % | 88.7 | 93.4 |

Tras la salvaguarda, la precisión de C es 0.914 en la versión 2 (0.768 en `v1.0.0`).

Criterio principal del protocolo (sección 5), versión 2, configuración C:

| # | Umbral | `v1.0.0` | Versión 2 |
| --- | --- | --- | --- |
| 1 | Exhaustividad media de C de al menos 0.90 | 0.900, alcanzado | 0.896, no alcanzado |
| 2 | Precisión media de C, respuesta en bruto, de al menos 0.90 | 0.768, no alcanzado | 0.898, no alcanzado |
| 3 | Tasa de alucinación agregada de C, respuesta en bruto, como mucho 5 % | 0.0 %, alcanzado | 0.0 %, alcanzado |
| 4 | Exhaustividad de C mayor que R2, Wilcoxon p < 0.05 | +0.089, p = 0.7109, no alcanzado | +0.108, p = 0.4082, no alcanzado |

La decisión sobre la hipótesis sigue siendo **rechazada** en la versión 2: el umbral 3 se alcanza, los umbrales 1, 2 y 4 no.

Por tipo de pregunta, configuración C:

| Tipo | Preguntas | Exhaustividad `v1.0.0` | Exhaustividad v2 | Precisión, en bruto, `v1.0.0` | Precisión, en bruto, v2 |
| --- | --- | --- | --- | --- | --- |
| Trazabilidad | 7 | 1.000 | 1.000 | 1.000 | 1.000 |
| Impacto | 7 | 1.000 | 1.000 | 0.694 | 1.000 |
| Cobertura | 6 | 0.667 | 0.653 | 0.583 | 0.659 |

Preguntas cuya exhaustividad o precisión media de C cambió:

| Pregunta | Tipo | Exhaustividad `v1.0.0` | Exhaustividad v2 | Precisión `v1.0.0` | Precisión v2 |
| --- | --- | --- | --- | --- | --- |
| Q08 | impacto | 1.000 | 1.000 | 0.143 | 1.000 |
| Q09 | impacto | 1.000 | 1.000 | 0.800 | 1.000 |
| Q11 | impacto | 1.000 | 1.000 | 0.733 | 1.000 |
| Q12 | impacto | 1.000 | 1.000 | 0.182 | 1.000 |
| Q19 | cobertura | 1.000 | 0.667 | 0.500 | 0.288 |
| Q20 | cobertura | 0.000 | 0.250 | 0.000 | 0.667 |

Comparación pareada de C, versión 2 frente a `v1.0.0`, por pregunta (exploratoria, no es un criterio del protocolo):
la exhaustividad difiere en 2 de las 20 preguntas (rangos con signo de Wilcoxon, p exacto = 1.0000); la precisión en bruto difiere en 6
(diferencia media +0.130, p exacto = 0.0938).

## 10 preguntas held-out

Escritas y congeladas por SHA-256 (`049382ce...8a3c`) antes de cualquier ejecución de la versión 2, nunca usadas para ajustar el agente.
No existía ninguna ejecución de `v1.0.0` sobre ellas: su configuración C se ejecutó el 2026-12-17 con el código de la etiqueta y el
arnés de la versión 2, por eso el campo commit de ese fichero de ejecución dice `7f023a4 (uncommitted changes)`.

| Configuración | Exhaustividad | Precisión, en bruto | Alucinación, en bruto | Tiempo medio (s) |
| --- | --- | --- | --- | --- |
| C de `v1.0.0` | 0.533 | 0.613 | 0.0 % | 42.0 |
| C de la versión 2 | 0.633 | 0.682 | 0.0 % | 56.5 |
| R1 | 0.111 | 0.032 | 79.7 % | 15.0 |
| R2 | 0.576 | 0.749 | 2.3 % | 94.4 |

| Tipo | Preguntas | Exhaustividad de C, `v1.0.0` | Exhaustividad de C, v2 | Precisión de C, `v1.0.0` | Precisión de C, v2 |
| --- | --- | --- | --- | --- | --- |
| Trazabilidad | 4 | 0.583 | 0.583 | 0.583 | 0.583 |
| Impacto | 3 | 1.000 | 1.000 | 0.933 | 1.000 |
| Cobertura | 3 | 0.000 | 0.333 | 0.333 | 0.496 |

Toda la ganancia de exhaustividad viene de una pregunta, H10 (requisitos satisfechos por GPCA-ME09 y verificados por
exactamente una prueba): 0.000 en `v1.0.0`, 1.000 en la versión 2. Exhaustividad de C frente a R2 en la versión 2: +0.057,
p exacto de Wilcoxon = 0.5781, no significativo.

## Lo que muestran los ficheros de ejecución

- **Varias llamadas a herramientas.** En `v1.0.0` cada una de las 60 ejecuciones de C sobre las preguntas congeladas hizo exactamente una llamada
  a herramienta. En la versión 2, 13 de 60 hicieron más de una (hasta 12), y 14 de las 30 ejecuciones sobre las preguntas held-out.
  La nueva herramienta se llamó 48 veces en las preguntas congeladas, 17 de ellas rechazadas por la comprobación de entradas de la herramienta.
- **Preguntas de impacto.** Cada llamada a `impact` en la versión 2 pasó `kinds` (18 de 18 en las preguntas congeladas).
  Las respuestas ya no citan todas las listas del impacto, y la precisión de las preguntas de impacto pasó de 0.694
  a 1.000 con la misma exhaustividad.
- **Las preguntas de recuento siguen siendo el punto débil.** Q16 (requisitos verificados por más de una prueba) mantiene una
  exhaustividad de 0.000: en 2 de sus 3 ejecuciones la salida de `coverage_matrix` listaba GPCA-R04 y GPCA-R06 con dos casos
  de prueba cada uno, y la respuesta decía aun así que ningún requisito tiene más de uno. El modelo nunca llamó a la herramienta
  sin `ids` (todos los requisitos); pidió de 1 a 3 requisitos cada vez (5 una vez), a veces con `"all"`,
  una lista vacía o identificadores que no existen, que la herramienta rechaza. Q19 perdió exhaustividad en una de sus 3 ejecuciones, en la que la respuesta fue «No supporting
  artifact found».
- **Tiempo.** El tiempo medio de C pasó de 30.1 s a 51.5 s por pregunta en las preguntas congeladas (mediana de 26.3 s a
  33.3 s), por el mensaje de sistema más largo y las llamadas adicionales.

## No medido

- El agente con el razonamiento activado, y con GitHub Copilot `auto`: ninguna ejecución medida en la versión 2.
- El criterio secundario (referencia manual): no medido, como en `v1.0.0`.
- Si el cambio de Ollama de 0.40.18 a 0.40.21 mueve los resultados: no medido; R1 y R2, que no
  dependen del agente, se movieron como mucho 0.024 en exhaustividad.
