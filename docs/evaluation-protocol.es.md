# Protocolo de evaluación

!!! warning "Borrador, que congelar antes de cualquier medida"
    Este protocolo es un borrador. Se congela con una etiqueta antes de la primera ejecución de la evaluación; tras la congelación, cualquier cambio es una desviación fechada registrada en esta página. Los puntos marcados «Por decidir» están abiertos. No se ha hecho ninguna medida.

## 1. Objeto

Decidir sobre la hipótesis del proyecto: las respuestas de un copiloto LLM limitado a herramientas deterministas sobre un grafo de conocimiento de los artefactos citan los artefactos correctos con una exhaustividad (recall) y una precisión de al menos 0,90 y una tasa de alucinación de como mucho el 5 %, y con una exhaustividad significativamente mayor que el mismo LLM al que se le dan todos los artefactos como texto en su contexto, sin grafo ni herramientas. Observación secundaria, indicativa: los ingenieros que usan el copiloto responden más rápido que con una búsqueda manual.

La hipótesis tiene dos criterios (registro de decisión ADR-0001):

- Criterio principal, automatizado. El copiloto alcanza umbrales absolutos y tiene una exhaustividad significativamente mayor que el mismo modelo con todos los artefactos en su contexto (configuración R2 de la sección 3).
- Criterio secundario, indicativo. El tiempo y la corrección frente a una búsqueda manual por participantes ajenos al grupo.

## 2. Material

| Elemento | Definición | Congelado por |
| --- | --- | --- |
| Caso de estudio | Hilo digital de la bomba de infusión GPCA: 12 requisitos, el modelo SysML v2, 12 casos de prueba, sus vínculos | Etiqueta sobre los datos, antes de escribir las preguntas |
| Vínculos de referencia | Cada vínculo satisfies, verifies y depends-on, revisado por un miembro que no es su autor | Misma etiqueta |
| Preguntas | 20 preguntas: al menos 6 de trazabilidad, 6 de impacto, 6 de cobertura | Etiqueta antes de cualquier ejecución del copiloto |
| Respuestas de referencia | Para cada pregunta, el conjunto de identificadores requeridos y el conjunto de identificadores aceptables | Misma etiqueta que las preguntas |

Reglas para las preguntas:

1. Cada pregunta se responde con un conjunto de identificadores de artefactos. Un identificador requerido debe citarse; un identificador aceptable puede citarse sin penalización (por ejemplo un elemento intermedio del modelo en el camino); cualquier otro identificador es un error.
2. Las respuestas de referencia se derivan de los vínculos de referencia con un script cuando es posible, y las comprueba un miembro que no escribió la pregunta.
3. Las preguntas se escriben antes de que su autor vea una respuesta del copiloto, y nunca se cambian tras la congelación. Una pregunta que resulta errónea tras la congelación se indica y se excluye de todas las configuraciones, con la razón.
4. Un script confirma que cada identificador de las respuestas de referencia existe en el grafo.

## 3. Configuraciones

Las tres usan el mismo modelo, versión, proveedor, ajuste del razonamiento y versión del SDK.

| Configuración | Entrada dada al modelo | Herramientas | Rol |
| --- | --- | --- | --- |
| C: copiloto | Pregunta | Solo nuestras herramientas | Sistema evaluado |
| R1: solo la pregunta | Pregunta | Ninguna | Cota inferior, presentada |
| R2: artefactos en el contexto | La pregunta y el texto de todos los artefactos del caso de estudio | Ninguna | Referencia del criterio principal |

- Modelo: `qwen3-8b-ctx24k`, creado a partir de `eval/Modelfile`: `qwen3:8b` (digest `500a1f067a9f`) con una longitud de contexto de 24576 tokens (digest `ce6b07d5de53`), servido por Ollama en el ordenador de Ferdinand Lacroix mediante su endpoint compatible con OpenAI (`http://localhost:11434/v1`) y la API `responses` del SDK (`DTC_WIRE_API=responses`), esfuerzo de razonamiento `none`, GitHub Copilot SDK 1.0.34 (registro de decisión ADR-0015, decisiones de Ferdinand Lacroix, 2026-12-03). La misma longitud de contexto vale para C, R1 y R2, así que ningún prompt se trunca. La API es `responses` porque, mediante la API `completions`, el SDK no transmite el ajuste del razonamiento a Ollama: Qwen3 razona entonces en cada llamada (ejecuciones de comprobación del arnés, 2026-12-03: de 900 a 1 900 caracteres de razonamiento por ejecución con `none`; Ollama llamado directamente respeta `none`; el interruptor `/no_think` de Qwen3, en la pregunta o en el mensaje de sistema, no lo desactiva). Mediante `responses`, las ejecuciones de comprobación no muestran razonamiento. Desviación respecto a las grabaciones del paso H2 del plan, que usaron la API `completions` con el razonamiento activo; la demostración las reproduce y nunca se mide. La versión de Ollama y la longitud de contexto del modelo cargado se registran en cada fichero de ejecución. Una replicación opcional con un modelo del plan GitHub Copilot de un miembro se presenta aparte y no decide la hipótesis. Con el plan Copilot Free o Student, el SDK solo ofrece el modelo `auto`, elegido por Copilot (2026-12-05): los modelos que sirvieron cada ejecución se registran entonces a partir del SDK (`served_models`), el fichero de ejecución es `eval/runs/replication-copilot-auto.json` con el propósito `replication`, y la cuota de la cuenta se comprueba tras las 20 primeras ejecuciones (`--limit 20`) antes de que el mismo comando continúe; si 20 ejecuciones usan más del 5 % de la cuota mensual, la replicación se detiene y se presenta como parcial (decisión I2-REP de Ferdinand Lacroix, 2026-12-05).
- Repeticiones: cada pregunta se ejecuta 3 veces en cada configuración, en sesiones separadas: 20 x 3 x 3 = 180 ejecuciones.
- El SDK no expone temperatura ni semilla. La variabilidad entre ejecuciones se mide por tanto con las repeticiones y se presenta; no se controla.
- Cada medida viene de una ejecución real. Las respuestas reproducidas se usan solo para pruebas y demostración y nunca se miden.
- Orden: las 180 ejecuciones se hacen en un orden sorteado con una semilla registrada, para que una deriva del proveedor no favorezca a una configuración.

## 4. Métricas

Para una ejecución, sea C el conjunto de identificadores citados en la respuesta, Q los identificadores requeridos, A los identificadores aceptables y G los identificadores que existen en el grafo.

| Métrica | Definición | Convención |
| --- | --- | --- |
| Exhaustividad (recall) | \|C ∩ Q\| / \|Q\| | Cada pregunta tiene al menos un identificador requerido |
| Precisión | \|C ∩ (Q ∪ A)\| / \|C\| | 0 cuando C está vacío y Q no |
| Tasa de alucinación | \|C \ G\| / \|C\|, proporción de identificadores citados que no existen | 0 cuando C está vacío; se presenta por ejecución y agregada sobre todos los identificadores citados |
| Tiempo | Segundos desde la pregunta hasta la respuesta completa dada al usuario | Para C, se incluye el reintento de la salvaguarda; se presenta, sin umbral en el criterio principal |

- Los identificadores se extraen de la respuesta con un patrón fijo definido con el esquema de identificadores del caso de estudio; la extracción se prueba unitariamente con ejemplos escritos a mano.
- La precisión y la tasa de alucinación se calculan dos veces para el copiloto: sobre la respuesta en bruto del agente, y sobre la respuesta devuelta al usuario tras la salvaguarda. Si no, la métrica mediría la salvaguarda y no el enfoque. Una respuesta sustituida por la respuesta fija «ningún artefacto que lo respalde» tiene un C vacío.
- Un identificador escrito en el texto de la pregunta es neutro: salvo que sea un identificador requerido, se retira de C antes de cada métrica, así que no cuenta ni como error ni como identificador correcto. Razón: una respuesta correcta repite el sujeto de la pregunta, que no es un identificador aceptable de la mayoría de las preguntas (decisión de Ferdinand Lacroix, 2026-12-03, antes de cualquier ejecución medida).
- Análisis de sensibilidad, previsto antes de cualquier ejecución medida: la precisión se recalcula contando un resultado de prueba `GPCA-Tnn-RES` como aceptable cuando su caso de prueba `GPCA-Tnn` es requerido o aceptable para la pregunta (un testigo de la respuesta). Se aplica a las tres configuraciones y se presenta junto al criterio principal; nunca lo sustituye, y los umbrales se leen con la regla anterior. Razón: las herramientas del copiloto devuelven el resultado de un caso de prueba junto con él, y la ejecución de comprobación de C sobre Q01 citó GPCA-T01-RES (decisión de Ferdinand Lacroix, 2026-12-04). Se calcula en el paso I4 del plan a partir de los identificadores citados almacenados para cada ejecución.
- Por pregunta y configuración, cada métrica es la media de las 3 repeticiones. Esto da 20 valores por configuración; la pregunta es la unidad de análisis.

## 5. Criterio principal

Métrica principal: la exhaustividad, la única métrica probada en la comparación (decisión de Ferdinand Lacroix, 2026-11-22). La comparación del criterio principal es C frente a R2 en exhaustividad.

El criterio principal se cumple cuando se cumplen todas las condiciones siguientes:

1. La exhaustividad media de C sobre las 20 preguntas es de al menos 0,90.
2. La precisión media de C, sobre la respuesta en bruto del agente, es de al menos 0,90.
3. La tasa de alucinación agregada de C, sobre la respuesta en bruto del agente, es como mucho del 5 %.
4. La exhaustividad de C es mayor que la de R2, y la diferencia es significativa al nivel 0,05 en la prueba pareada de la sección 6.

Veredicto: «accepted» cuando se cumplen de 1 a 4; «rejected» cuando falla 4 o cuando la exhaustividad está por debajo de su umbral; «partially supported» en los demás casos, con la lista de lo que se cumple y lo que no. El veredicto se da por umbral, con el valor medido.

Los umbrales 2 y 3 se leen sobre la respuesta en bruto del agente, antes de la salvaguarda; la precisión y la tasa de alucinación tras la salvaguarda se presentan a su lado (decisión de Ferdinand Lacroix, 2026-11-22). Razón: la salvaguarda retira los identificadores que no existen en el grafo, así que un umbral leído después de ella mediría la salvaguarda y no el enfoque.

## 6. Análisis estadístico

Análisis del miembro encargado de la estadística (Elio Bonnenfant), escrito como script antes de las ejecuciones y ejecutado sobre los ficheros de resultados congelados.

- Unidad: la pregunta. Valores pareados: la exhaustividad media de C y de R2 para cada una de las 20 preguntas.
- Prueba: prueba de rangos con signo de Wilcoxon sobre las 20 diferencias, bilateral, nivel 0,05, p-valor exacto. Razón: los valores son proporciones acotadas con muchos empates en 1 y sin motivo para suponer una distribución normal, y el diseño es pareado. Las preguntas con diferencia nula las descarta la prueba; se presenta su número. Análisis de sensibilidad: una prueba de permutación por cambio de signo sobre la diferencia media, con los mismos datos; se presentan los dos p-valores, y decide el resultado de Wilcoxon.
- Tamaño del efecto: correlación biserial por rangos para pares emparejados, y la mediana de las diferencias con un intervalo bootstrap al 95 % (10 000 remuestreos de las preguntas, semilla registrada).
- Varias métricas y comparaciones: solo la prueba de la métrica principal decide el criterio. Las demás comparaciones (precisión y tasa de alucinación de C frente a R2; las tres métricas de C frente a R1) son secundarias: se presentan con p-valores ajustados por el procedimiento de Holm y se describen como exploratorias.
- Variabilidad: para cada configuración, el rango de las 3 repeticiones por pregunta y el número de preguntas cuyas 3 respuestas difieren.

Potencia, calculada antes de cualquier medida. Con 20 preguntas pareadas y un nivel bilateral de 0,05, una potencia de 0,80 necesita una diferencia media estandarizada de unos 0,66 para una prueba t pareada (distribución t no central) y de unos 0,68 para la prueba de Wilcoxon (simulación con diferencias normales, 4 000 réplicas: potencia 0,78 en 0,66 y 0,83 en 0,70). Solo pueden detectarse efectos grandes. Además, la prueba exacta no puede llegar a 0,05 si menos de 6 preguntas tienen una diferencia no nula, todas en el mismo sentido. Si el copiloto y R2 responden perfectamente a la mayoría de las preguntas, la prueba no será significativa sea cual sea la calidad del copiloto: un resultado no significativo se presenta entonces como no concluyente, no como prueba de ausencia de diferencia.

## 7. Criterio secundario: referencia manual

Solo indicativo; el veredicto sobre la hipótesis no depende de él.

- 3 participantes ajenos al grupo, cada uno responde a 10 preguntas: 5 por búsqueda manual en los artefactos y 5 con el copiloto, en orden cruzado (las preguntas y el orden se equilibran entre participantes).
- Se mide: el tiempo por pregunta y la corrección respecto a las respuestas de referencia. Se presenta: por participante y por condición, sin prueba de significación.
- Umbral del planteamiento del problema, leído como indicativo: tiempo reducido al menos un 50 % con el copiloto.
- Que escribir antes de la primera sesión (paso I3 del plan): perfil pedido a los participantes, texto de presentación, consentimiento al uso anónimo de los tiempos, lo que se registra. Los datos en bruto se guardan sin nombres.
- Si el 2026-11-27 hay menos de 3 participantes confirmados, la referencia no se hace y el criterio secundario se presenta como no medido.

## 8. Amenazas a la validez

Clasificadas según Wohlin et al. (conclusión, interna, de constructo, externa).

| Tipo | Amenaza | Tratamiento |
| --- | --- | --- |
| Conclusión | 20 preguntas dan poca potencia; los efectos techo la reducen todavía más | Potencia indicada en la sección 6; tamaño del efecto e intervalo presentados; un resultado no significativo se llama no concluyente |
| Conclusión | Varias métricas y comparaciones | Una sola métrica principal; ajuste de Holm para las demás |
| Conclusión | Las respuestas varían entre ejecuciones y los ajustes de generación no pueden fijarse | 3 repeticiones por pregunta; variabilidad presentada |
| Interna | Las preguntas y las respuestas de referencia las escribe el equipo que construye el copiloto | Congeladas antes de cualquier ejecución; revisadas por alguien que no es su autor; derivadas de los vínculos de referencia por script cuando es posible |
| Interna | Las herramientas pueden ajustarse a las preguntas de la evaluación | Las preguntas de humo usadas en desarrollo son distintas de las 20 preguntas de la evaluación |
| Interna | Redacción de una pregunta (Q09) propuesta por un asistente de IA y aceptada por el autor; inglés de las demás corregido por el asistente: posible sesgo hacia patrones de frase de un LLM | Cada pregunta diseñada y validada por los miembros |
| Interna | Deriva del proveedor durante las ejecuciones | Orden aleatorio de las ejecuciones con semilla registrada; fechas registradas |
| Constructo | Citar los identificadores correctos no es lo mismo que una respuesta útil | Indicado como límite; la referencia manual da una segunda visión, indicativa |
| Constructo | La salvaguarda cambia la precisión y la tasa de alucinación | Umbrales leídos sobre la respuesta en bruto; valores tras la salvaguarda presentados |
| Constructo | El pequeño caso de estudio cabe entero en el contexto de R2, así que la diferencia con el copiloto puede ser pequeña | Indicado; el argumento del cambio de escala pertenece a la discusión, no al criterio |
| Externa | Un solo caso de estudio pequeño, escrito en parte por el equipo (modelo, modelo de referencia para las pruebas) | Indicado; ninguna afirmación más allá de este caso |
| Externa | Un solo modelo y un solo proveedor: un modelo local pequeño, cuya llamada a herramientas es más débil que la de los grandes modelos alojados | Un umbral no alcanzado se discute como un posible límite del modelo; una replicación con otro modelo se presenta aparte si el equipo la hace; si no, se indica como límite |
| Externa | 3 participantes en la referencia manual | Solo indicativo |

## 9. Datos y reproducibilidad

- Cada ejecución se guarda en `eval/` con: identificador de la pregunta, configuración, repetición, respuesta en bruto, respuesta tras la salvaguarda, llamadas a herramientas, tokens, duración, modelo y versión, versión del SDK, fecha y commit del código. Un comando las ejecuta y escribe el fichero de ejecución que lee el análisis: `python eval/run.py --out eval/runs/measurement.json` (paso I2 del plan); si se vuelve a lanzar, continúa.
- Cada turno del modelo espera como mucho 1200 s; este tiempo límite es fijo y se registra en el fichero de ejecución (las ejecuciones de comprobación del arnés tardaron hasta 535 s para R2 en el ordenador de las ejecuciones).
- Solo un fallo de la infraestructura (conexión, tiempo agotado, error del servidor Ollama o del SDK) se vuelve a ejecutar, una vez, y se lista como desviación; un segundo fallo detiene el comando, que luego se reanuda. Una respuesta errónea o vacía del modelo nunca se vuelve a ejecutar: es un fallo medido. El fichero se escribe solo tras cada ejecución completa, así que una reanudación salta las ejecuciones almacenadas por su identificador (pregunta, configuración, repetición) y vuelve a ejecutar una ejecución que se interrumpió (decisión de Ferdinand Lacroix, 2026-12-03).
- Un comando recalcula cada tabla de la página de resultados a partir de estos ficheros; una prueba unitaria comprueba cada métrica con un ejemplo calculado a mano.
- La congelación de este protocolo, de los datos y de las preguntas es una etiqueta; la página de resultados cita la etiqueta y lista cada desviación.
- Nota añadida el 2026-12-04, tras la congelación (etiqueta `eval-protocol-v1`), sin ningún cambio de método: Ollama guarda el prompt que acaba de procesar y reutiliza su comienzo común en la petición siguiente, así que una ejecución es más rápida cuando la anterior comparte ese comienzo (los artefactos de R2, unos 7 500 tokens: 462 s para la primera R2 de la noche, 89 s de media). El tiempo de una ejecución depende por tanto del orden de las ejecuciones; los tiempos se presentan, nunca se prueban.

## 10. Referencias metodológicas

Comprobadas según la regla R1 por Ferdinand Lacroix el 2026-11-22 en las páginas del editor o de JSTOR, salvo indicación contraria. Entradas en `docs/references.bib`.

| Uso | Referencia | Identificador |
| --- | --- | --- |
| Prueba pareada | F. Wilcoxon, "Individual comparisons by ranking methods," *Biometrics Bulletin*, vol. 1, no. 6, pp. 80-83, 1945 | doi:10.2307/3001968 |
| Comparaciones múltiples | S. Holm, "A simple sequentially rejective multiple test procedure," *Scandinavian Journal of Statistics*, vol. 6, no. 2, pp. 65-70, 1979 | JSTOR 4615733 |
| Tamaño del efecto | D. S. Kerby, "The simple difference formula: an approach to teaching nonparametric correlation," *Comprehensive Psychology*, vol. 3, article 1, 2014 | doi:10.2466/11.IT.3.1 |
| Diseño de experimentos y amenazas | C. Wohlin et al., *Experimentation in Software Engineering*, Springer, 2012 (1.ª edición; existe una 2.ª edición, 2024) | doi:10.1007/978-3-642-29044-2 |
| Método de estudio de caso | P. Runeson and M. Höst, "Guidelines for conducting and reporting case study research in software engineering," *Empirical Software Engineering*, vol. 14, no. 2, pp. 131-164, 2009 | doi:10.1007/s10664-008-9102-8 |
| Potencia | J. Cohen, *Statistical Power Analysis for the Behavioral Sciences*, 2nd ed., Lawrence Erlbaum Associates, 1988 | ISBN 0-8058-0283-5 |
