---
status: v2
---

# Protocolo de evaluación del caso de estudio ampliado

Adenda de la versión 2 al [protocolo de evaluación](../evaluation-protocol.md), paso B5 del plan (escenario B,
cambio de escala). Pregunta: ¿mantiene el copiloto (configuración C) su exhaustividad y su precisión cuando el hilo digital
ya no cabe en el contexto del modelo de la configuración R2? Todo lo que esta página no cambia es el
protocolo de la versión 1.0.0: mismas métricas, umbrales, prueba pareada, repeticiones y modelo. No se ha hecho ninguna ejecución sobre
el caso de estudio ampliado; esta página se escribe y se congela antes de cualquier ejecución.

## 1. Lo que cambia

| Elemento | Versión 1.0.0 | Caso de estudio ampliado (esta página) |
| --- | --- | --- |
| Caso de estudio | `data/gpca`: 12 requisitos, 18 elementos del modelo, 12 casos de prueba | `data/gpca-xl`: 60 requisitos, 31 elementos del modelo, 57 casos de prueba; los 12, 18 y 12 primeros son los de `data/gpca`, sin cambios |
| Vínculos de referencia | `data/gpca/gold-links.csv` | `data/gpca-xl/gold-links.csv`, 282 vínculos (141 satisfies, 58 verifies, 83 depends-on) |
| Requisitos sin probar | 2 | 11 (`untested_on_purpose` de `data/gpca-xl/tests/test-cases.yaml`) |
| Resultados de las pruebas | `results-2026-11-29.xml` | `results-computed.xml`, calculado por el modelo de referencia de `data/gpca-xl/reference_model/` |
| Preguntas | `eval/questions.yaml`, Q01 a Q20 | `eval/questions-xl.yaml`, X01 a X20 (sección 3) |
| R2 | La pregunta y el texto de todos los artefactos | La pregunta y tanto texto de los artefactos como quepa (sección 4) |

`data/gpca` no se cambia, así que la evaluación congelada de la versión 1.0.0 sigue siendo reproducible.

## 2. Tamaño del hilo

| Elemento | Valor | Fuente |
| --- | --- | --- |
| Contexto del modelo de R2 | 24 576 tokens | [protocolo de evaluación](../evaluation-protocol.md), sección 3 |
| Caracteres de los 4 ficheros dados a R2, `data/gpca-xl` | 106 435 | contados en los ficheros de `data/gpca-xl` (requisitos, modelo, casos de prueba, resultados) |
| Tokens del prompt de R2 sobre `data/gpca-xl` | no medido | medido con el servidor Ollama por el medidor de tamaño del paso B1 del plan, antes de las ejecuciones |

El crecimiento se detuvo porque al documento de requisitos del caso de estudio no le quedaba ningún requisito codificable,
antes de las 1,5 veces el contexto previstas: la estimación del paso B4c del plan, a unos 3,5 caracteres por token, es
de unas 1,2 veces el contexto. Es una estimación; el tamaño medido se presenta con los resultados.

## 3. Preguntas

20 preguntas, como en la versión 1: 7 de trazabilidad, 7 de impacto, 6 de cobertura. 8 son agregadas (un recuento, una lista sobre un
conjunto o un filtro sobre todos los requisitos), y 12 necesitan artefactos tanto de la parte de la versión 1 como de la parte ampliada.
Las reglas de las preguntas son las de la sección 2 del protocolo, con tres diferencias:

- Las preguntas las escribió un asistente de IA (código de autor `AI`) solo a partir de los vínculos de referencia, después del
  último lote de datos y antes de cualquier ejecución sobre el caso de estudio ampliado, y al margen del trabajo sobre el agente de la
  versión 2 (pasos A1 a A3 del plan). Ferdinand Lacroix las revisa tras la congelación (revisor `pending FL`).
- Las respuestas de referencia se derivan por script de `data/gpca-xl/gold-links.csv` con las reglas de
  `eval/questions.yaml`; `tests/unit/test_eval_questions_xl.py` las vuelve a calcular y falla ante cualquier diferencia.
- La congelación es el SHA-256 de `eval/questions-xl.yaml`, registrado en la pull request del paso B5 del plan, y después la
  etiqueta `eval-questions-xl` en su commit de fusión. Un cambio tras la revisión da un nuevo SHA-256, registrado antes de
  cualquier ejecución.

Los identificadores X01 a X20 nunca coinciden con Q01 a Q20 (versión 1) ni con H01 a H10 (preguntas held-out de la
versión 2).

## 4. Configuración R2 más allá de su contexto

Decisión DP-B2 (a) de Ferdinand Lacroix, 2026-12-16: el propio arnés corta el texto de los artefactos a lo que
cabe en el contexto menos un espacio fijo para la respuesta, de la misma forma en cada ejecución, y registra en el fichero de ejecución
qué parte del texto se conservó. R2 es entonces «el mismo modelo al que se le da tanto del hilo como quepa», que sigue siendo una referencia
real para la prueba pareada de la sección 6 del protocolo. El espacio para la respuesta y el orden en que se cortan los
ficheros los fija el paso B1 del plan y se registran en el fichero de ejecución. C y R1 no cambian.

## 5. Ejecuciones y análisis

Igual que en la versión 1 (secciones 3 a 6 del protocolo): modelo `qwen3-8b-ctx24k`, 3 configuraciones, 20 preguntas,
3 repeticiones, 180 ejecuciones en orden aleatorio con semilla registrada; la exhaustividad como métrica principal; umbrales 0,90,
0,90 y 5 %; prueba de rangos con signo de Wilcoxon de C frente a R2 en exhaustividad. El fichero de ejecución es `eval/runs/v2-scale.json`
(paso B6 del plan); la página de resultados la escribe `eval/analysis.py` (paso B7 del plan). El veredicto de la versión 1.0.0
no cambia con estas ejecuciones.

## 6. Amenazas a la validez que añade el caso de estudio ampliado

| Tipo | Amenaza | Tratamiento |
| --- | --- | --- |
| Interna | Los nuevos requisitos, elementos del modelo, casos de prueba, vínculos de referencia y las preguntas los escribe todos un asistente de IA | Ferdinand Lacroix comprueba cada nuevo texto de requisito con el documento fuente (`checked_by`); él revisa las preguntas; las respuestas de referencia se derivan por script |
| Interna | Las preguntas podrían favorecer a las herramientas del copiloto | Escritas solo a partir de los vínculos de referencia, sin leer el trabajo sobre el agente (A1 a A3) |
| Constructo | Los vínculos de dependencia entre elementos del modelo no tienen ciclos, pero algunos elementos son nodos centrales: un cambio de GPCA-ME12 (interfaz del clínico) afecta a los 60 requisitos y un cambio de GPCA-ME05 (gestor de alarmas) o de un sensor afecta a 57, como en la v1, donde los mismos elementos afectan a 9 o 10 de los 12 requisitos | Indicado; las preguntas de impacto usan elementos para los que la respuesta discrimina |
| Constructo | R2 solo ve una parte del hilo, así que sus fallos pueden venir del corte y no del modelo | La parte del texto conservada se registra por ejecución (sección 4) |
| Externa | El hilo ampliado mide unas 1,2 veces el contexto de R2 (estimación), no más | Indicado; un hilo mayor necesitaría otro documento fuente |
