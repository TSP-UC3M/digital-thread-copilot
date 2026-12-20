# Resultados por pregunta

Exhaustividad media de cada configuración en cada una de las 20 preguntas de referencia, a partir de las ejecuciones medidas de `eval/runs/measurement.json` (180 ejecuciones: 20 preguntas, 3 configuraciones, 3 repeticiones). Cada valor es la media de las 3 repeticiones de una pregunta; los valores de C y de R2 son los valores pareados de la [prueba de Wilcoxon](../05-evaluation.md#paired-test-of-recall-c-against-r2) (protocolo, sección 6). Esta página no añade ninguna medida y no cambia el veredicto de la [página de resultados](../05-evaluation.md).

Configuraciones ([protocolo de evaluación](../evaluation-protocol.md), sección 3): C, el copiloto con sus herramientas sobre el grafo; R1, solo la pregunta; R2, la pregunta y el texto de todos los artefactos del caso de estudio. Los valores se calcularon una vez a partir del fichero de las ejecuciones y se escribieron a mano en esta página; las ejecuciones medidas están congeladas, así que no cambian. El texto de las preguntas se queda en inglés, tal como se congeló.

## Exhaustividad por pregunta

| Pregunta | Tipo | Texto | C | R1 | R2 | C - R2 |
| --- | --- | --- | --- | --- | --- | --- |
| Q01 | trazabilidad | List every test case that checks requirement GPCA-R01. | 1.000 | 0.000 | 1.000 | 0.000 |
| Q02 | trazabilidad | Which requirements does GPCA-ME02 satisfy? | 1.000 | 0.111 | 1.000 | 0.000 |
| Q03 | trazabilidad | Which requirement does GPCA-T07 verify? | 1.000 | 0.000 | 1.000 | 0.000 |
| Q04 | trazabilidad | Which model elements satisfy GPCA-R09? | 1.000 | 0.000 | 1.000 | 0.000 |
| Q05 | trazabilidad | Which requirements does GPCA-ME06 satisfy? | 1.000 | 0.000 | 1.000 | 0.000 |
| Q06 | trazabilidad | Which test cases check requirement GPCA-R07? | 1.000 | 0.000 | 1.000 | 0.000 |
| Q07 | trazabilidad | Which model elements satisfy GPCA-R11? | 1.000 | 0.000 | 0.333 | +0.667 |
| Q08 | impacto | Which model elements are affected, directly or indirectly, when GPCA-ME07 changes? | 1.000 | 0.000 | 0.333 | +0.667 |
| Q09 | impacto | Which model elements must be reviewed, directly or indirectly, if GPCA-R09 changes? | 1.000 | 0.444 | 1.000 | 0.000 |
| Q10 | impacto | Which test cases must be re-run, directly or indirectly, if GPCA-ME13 changes? | 1.000 | 0.667 | 0.667 | +0.333 |
| Q11 | impacto | Which requirements depend, directly or indirectly, on GPCA-R08? | 1.000 | 0.000 | 0.333 | +0.667 |
| Q12 | impacto | Which model elements are affected, directly or indirectly, if GPCA-ME12 changes? | 1.000 | 0.083 | 0.083 | +0.917 |
| Q13 | impacto | Which test cases are impacted, directly or indirectly, if GPCA-ME02 changes? | 1.000 | 0.857 | 1.000 | 0.000 |
| Q14 | impacto | Which requirements are impacted, directly or indirectly, if GPCA-ME02 changes? | 1.000 | 0.952 | 0.476 | +0.524 |
| Q15 | cobertura | Which requirements have no test? | 1.000 | 0.000 | 1.000 | 0.000 |
| Q16 | cobertura | Which requirements are verified by more than one test? | 0.000 | 0.000 | 1.000 | -1.000 |
| Q17 | cobertura | Which requirements satisfied by GPCA-ME05 have no test? | 1.000 | 0.000 | 1.000 | 0.000 |
| Q18 | cobertura | Which requirements satisfied by GPCA-ME03 are not verified by any test? | 1.000 | 0.000 | 1.000 | 0.000 |
| Q19 | cobertura | Which untested requirements depend on at least one other requirement? | 1.000 | 0.000 | 1.000 | 0.000 |
| Q20 | cobertura | Which requirements are verified by exactly one test? | 0.000 | 0.000 | 1.000 | -1.000 |
| Media | | | 0.900 | 0.156 | 0.811 | +0.089 |

## Exhaustividad por tipo de pregunta

| Tipo | Preguntas | C | R1 | R2 |
| --- | --- | --- | --- | --- |
| trazabilidad | Q01 a Q07 | 1.000 | 0.016 | 0.905 |
| impacto | Q08 a Q14 | 1.000 | 0.429 | 0.556 |
| cobertura | Q15 a Q20 | 0.667 | 0.000 | 1.000 |

## Lectura

- En 12 preguntas, C y R2 tienen ambos una exhaustividad de 1. La prueba pareada descarta estas diferencias nulas y trabaja con las otras 8 preguntas.
- C supera a R2 en 6 preguntas: Q07 (trazabilidad) y Q08, Q10, Q11, Q12, Q14 (impacto). C tiene una exhaustividad de 1 en cada pregunta de trazabilidad y de impacto; R2 omite identificadores en las preguntas de impacto (media 0.556) y varía entre repeticiones en Q07 y Q11 (exhaustividad 1 en una ejecución de cada tres, 0 en las otras dos).
- C queda por debajo de R2 en 2 preguntas, Q16 y Q20, que piden un recuento de pruebas por requisito (más de una prueba, exactamente una prueba): C tiene una exhaustividad de 0 en sus 3 ejecuciones de cada una. En estas 6 ejecuciones el agente hizo una llamada, a la herramienta `coverage_gaps`, que lista los requisitos sin prueba; ninguna herramienta devuelve el número de pruebas de cada requisito. C respondió «No supporting artifact found.» en 4 ejecuciones y listó los requisitos sin prueba en las otras 2 (Q20).
- El agente hizo exactamente una llamada a herramienta en cada una de las 60 ejecuciones de C. Dos pistas en la página de [mejoras tras la defensa](../process/v2-after-defense.md): una herramienta que cuente las pruebas de cada requisito, y un agente que pueda planificar varias llamadas a herramientas.
- Con 2 diferencias de -1 frente a 6 positivas, la diferencia de las medias es +0.089 y la prueba no es significativa (p = 0.7109): el resultado es no concluyente, no una prueba de ausencia de diferencia (protocolo, sección 6).
