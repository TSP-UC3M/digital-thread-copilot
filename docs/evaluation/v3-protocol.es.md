---
status: v3
---

# Protocolo de evaluación de la versión 3

Pregunta: ¿para qué tamaño de modelo y de hilo digital vale la pena un copiloto sobre un grafo, y con qué coste?
Todo lo que esta página no cambia es el [protocolo de la versión 1](../evaluation-protocol.md): métricas,
configuraciones, orden aleatorio, una sesión nueva por ejecución. El veredicto sigue el
[ADR-0020](../adr/0020-verdict-two-models-two-sizes.md). No existía ninguna ejecución medida de la versión 3 cuando se
congeló esta página.

## 1. Hipótesis

Se contrastan con los resultados, sean cuales sean.

- **Tamaño del hilo**: en un hilo pequeño, C no es peor que R2; en uno grande, cuyo texto es más largo de lo que el
  modelo acepta, C es mejor que R2.
- **Tamaño del modelo**: la diferencia entre C y R2 es mayor con el modelo local pequeño que con Copilot auto.
- **Coste**: C lee menos tokens de entrada por pregunta que R2, y la diferencia crece con el hilo.

## 2. Hilos digitales y preguntas

| Papel | Caso de estudio | Requisitos | Preguntas |
| --- | --- | --- | --- |
| Pequeño | `data/gpca-xl`, bomba de infusión | 60 | `eval/questions-v3-gpca.yaml`, G01 a G40 |
| Pequeño | `data/car`, luces exteriores de un coche (ABZ 2020) | 52 | `eval/questions-v3-car.yaml`, V01 a V40 |
| Mediano | `data/plant-240`, generado | 240 | `eval/questions-v3-plant-240.yaml`, M01 a M40 |
| Grande | `data/plant-1008`, generado | 1008 | `eval/questions-v3-plant.yaml`, L01 a L40 |

- Las preguntas las escribió un asistente de IA solo a partir de los enlaces de referencia, sin leer el agente, sus
  herramientas ni una ejecución. El autor sabía que el agente se había corregido a partir de la pregunta H09.
- Las respuestas de referencia se derivan con un script y una prueba unitaria las vuelve a calcular.
- Ferdinand Lacroix las revisó antes de la congelación: cada pregunta de los dos casos de estudio pequeños; para los
  hilos generados, los 40 patrones y seis ejemplos detallados. También revisó los 52 textos de requisitos del coche y 39
  de sus 287 enlaces de referencia: los más dudosos y los más usados por las respuestas. Los demás no se revisaron.
- La pregunta n de M y la de L tienen el mismo patrón. Ocho patrones (08, 09, 10, 26, 33, 34, 38, 39) filtran todo el
  hilo, así que su respuesta puede crecer con él: la comparación entre 240 y 1008 requisitos se da con y sin ellos.
- Las preguntas sobre la bomba tienen otros patrones, y ningún requisito de la planta depende de otro: 60 y 1008
  requisitos se comparan como dos conjuntos de preguntas, no pregunta por pregunta.
- Q01 a Q20, H01 a H10, X01 a X20 y las diez preguntas de `eval/questions-dev-plant.yaml` son preguntas de desarrollo en
  la versión 3: nunca en un resultado.

## 3. Modelos y configuraciones

| Elemento | `qwen3:8b` | Copilot auto |
| --- | --- | --- |
| Acceso | Local, Ollama, contexto de 24 576 tokens | GitHub Copilot, plan gratuito, modelo `auto` |
| Registrado en cada ejecución | Huella, parámetros, contexto, tokens | Modelos que respondieron, tokens |
| Repeticiones de C, R1, R2 en los hilos pequeños | 3, 3, 3 | 5, 3, 5 |
| Repeticiones de C, R1, R2 en el hilo grande | 3, 3, 3 | 2, 2, 2 |
| Repeticiones de C, R1, R2 en el hilo mediano | 1, 1, 1 | 2, 2, 2 |
| Texto dado a R2 | Cortado al contexto, como en la versión 2 | Entero en los hilos pequeños y el mediano; en el grande, cortado a unos 1 040 000 caracteres de 1 151 163 (90 %, `--r2-context 349000`) |

Copilot rechaza un mensaje de sistema de más de 1 048 576 caracteres, y el hilo grande entero es más largo. El corte
conserva el texto más grande aceptado en las ejecuciones de control del 2026-12-22 (287 225 tokens de entrada). Con
Copilot, el hilo grande tiene menos repeticiones porque una ejecución de R2 cuesta unos 2 de los 200 créditos mensuales
del plan gratuito. El hilo mediano, fuera del veredicto, tiene menos para ahorrar tiempo de cálculo. La unidad de
análisis es la pregunta, y el número de preguntas es el mismo en todas partes.

C es el copiloto, R1 el modelo solo, R2 el modelo con todo el texto del hilo que cabe. La parte del texto conservada se
registra en cada ejecución.

El agente de la versión 3 difiere del de la versión 2 en dos controles sobre sus llamadas a herramientas, y en nada de su
prompt ni de sus herramientas:

- se rechaza una llamada que nombra un identificador que no está ni en la pregunta ni en un resultado ya leído;
- un resultado de más de 24 000 caracteres se sustituye por sus recuentos y la forma de acotar la llamada.

## 4. Ejecuciones de desarrollo y congelación

1. Las ejecuciones de desarrollo del 2026-12-22, solo con preguntas de desarrollo, probaron el agente, el arnés y el
   tamaño de texto que Copilot acepta. Tienen el propósito `check` y nunca entran en un resultado.
2. El número de repeticiones se fija antes de la primera ejecución medida y no cambia después.
3. La congelación es el commit que añade esta página, con el agente, `eval/analysis_v3.py` y el SHA-256 de los cuatro
   archivos de preguntas, escrito en `eval/run.py` (`V3_SHA256`). La marca el tag `eval-v3`. Después, un cambio en
   cualquiera de ellos es una desviación, escrita en la página de resultados.

Una ejecución que falla por una razón ajena al modelo (servidor, red, cuota) se repite; se da su número. Una respuesta
errónea, vacía o rechazada es un resultado y se conserva.

## 5. Veredicto

Los cinco umbrales son los del ADR-0020, calculados por `eval/analysis_v3.py`. La unidad es la pregunta: primero se
promedian sus repeticiones.

| # | Umbral | Leído en |
| --- | --- | --- |
| 1 | Exhaustividad media de C de al menos 0,90 | Bomba y coche, cada uno |
| 2 | Precisión media de C, respuesta en bruto, de al menos 0,90 | Bomba y coche, cada uno |
| 3 | Identificadores alucinados de C, respuesta en bruto, como máximo 5 % | Bomba y coche, cada uno |
| 4 | Exhaustividad de C mayor que la de R2, Wilcoxon, p < 0,05 tras Holm sobre los dos modelos | Hilo grande |
| 5 | Límite inferior del intervalo del 95 % de la exhaustividad C menos R2 por encima de -0,10, y menos tokens de entrada | Bomba y coche juntos |

Un modelo se acepta cuando se cumplen los cinco, se rechaza cuando falla el 1 o el 4, y si no queda parcialmente
respaldado. Se dan sin decidir: el hilo mediano, los tokens y segundos por pregunta, los resultados por tipo de pregunta,
los tamaños del efecto, y la diferencia entre la bomba y el coche. Esa diferencia se lee con un margen de 0,10 de
exhaustividad; «generalización mostrada» exige que todo el intervalo del 95 % esté por encima de -0,10.

## 6. Amenazas a la validez

| Tipo | Amenaza | Tratamiento |
| --- | --- | --- |
| Interna | Los umbrales 4 y 5 se eligieron después de los resultados de las versiones 1 y 2 | Preguntas nuevas; congelados antes de cualquier ejecución medida |
| Interna | El mensaje de sistema y las descripciones de herramientas usan identificadores de ejemplo de la bomba (`GPCA-...`) | Se indica; se da la generalización al coche |
| Interna | Preguntas y datos escritos por un asistente de IA | Respuestas de referencia por script; revisión de Ferdinand Lacroix (sección 2) |
| Constructo | En el hilo grande, R2 solo ve una parte del texto, así que sus omisiones pueden venir del corte | Se registra la parte conservada; la exhaustividad también se da en las preguntas cuyos identificadores requeridos están todos en el texto conservado |
| Constructo | El hilo grande es generado y más regular que uno real | Nunca se usa para los umbrales 1 a 3 y 5; se recuerda con el veredicto |
| Constructo | Los datos del coche parafrasean una especificación pública; donde su secuencia de luces 7 la contradice, el modelo de referencia sigue la especificación, y dos curvas se leen a ojo | Se indica en `data/car/PROVENANCE.md`; afecta solo a los resultados de prueba, no a los enlaces |
| Estadística | Con 40 preguntas por caso, la comparación entre la bomba y el coche puede no detectar una diferencia real | Fuera del veredicto. Con la dispersión de la versión 2 (desviación típica de 0,20 por pregunta), la potencia es de alrededor del 61 % para un margen de 0,10: «no mostrada» no significa «peor» |
| Externa | Un modelo local, un servicio alojado, dos casos de estudio pequeños | El veredicto nombra los modelos y los casos de estudio |
| Externa | Copilot auto cambia con el tiempo y no se puede repetir de forma idéntica | Fechas y modelos servidos registrados |
