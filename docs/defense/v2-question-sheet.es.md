---
status: v2
---

# Preguntas esperadas de la versión 2

Preguntas probables sobre la versión 2, con la respuesta que decir en unos 20 segundos y la evidencia que la
respalda, al estilo de las [preguntas esperadas](question-sheet.md) de la defensa. Cada cifra se copia de un
archivo de ejecuciones de `eval/runs/` o de la página nombrada bajo la respuesta; la ronda 2 aún no tiene página de
resultados, así que sus cifras proceden de sus archivos de ejecuciones (`v2r2-measurement.json`,
`v2r2-heldout.json`, pull request #207) y de la [presentación de la versión 2](v2-presentation.md).

## La versión 2 en breve

### 1. ¿Qué es la versión 2, en una frase?

El mismo copiloto, mejorado después de la defensa en las preguntas donde fallaba la versión 1, y medido de nuevo
con el protocolo de la versión 1. En las 20 preguntas congeladas cumple ahora los 4 umbrales; en 10 preguntas
held-out nuevas, 2 de 4; en un caso de estudio cinco veces más grande, 4 de 4.

Evidencia: [Presentación de la versión 2](v2-presentation.md).

### 2. ¿Qué son la ronda 1 y la ronda 2?

Dos campañas de medida con el mismo protocolo. Ronda 1 (2026-12-17, 300 ejecuciones, #180): mejores descripciones
de herramientas, la herramienta `coverage_matrix`, ejemplos resueltos, un filtro en la herramienta `impact`. Ronda 2
(2026-12-18, 270 ejecuciones, #207): además, un agente único que elige sus herramientas y dos herramientas de
lectura. La ronda 1 subió la precisión; la ronda 2 cumplió los umbrales. El caso de estudio ampliado (escenario B) es una tercera medida, aparte (B6).

Evidencia: [Resultados de la versión 2](../evaluation/v2-results.md) (ronda 1); `eval/runs/v2r2-measurement.json` (ronda 2).

### 3. ¿Qué cambió en el agente?

Descripciones de herramientas que dicen cuándo llamar a una herramienta varias veces, una herramienta que cuenta
las pruebas de cada requisito, tres ejemplos resueltos en el mensaje de sistema, y después un agente único que
responde, redacta una prueba o propone una arquitectura por sí mismo. El modelo, la salvaguarda, las métricas y
los umbrales no cambiaron.

Evidencia: [Resultados de la versión 2](../evaluation/v2-results.md), sección "What changed in the agent".

## Resultados

### 4. ¿Entonces la hipótesis está verificada ahora?

En las preguntas congeladas, sí: exhaustividad 1,000, precisión 0,976, ningún identificador inventado, y mejor que
R2 con p = 0,0156. Pero conocíamos esas preguntas mientras mejorábamos el agente. En las preguntas held-out, nunca
vistas, sigue rechazada. En el caso de estudio ampliado se acepta. Así que: verificada, salvo en preguntas nunca
vistas.

Evidencia: `eval/runs/v2r2-measurement.json`, `eval/runs/v2r2-heldout.json`; [Resultados en el caso de estudio ampliado](../evaluation/v2-scale-results.md).

### 5. ¿Por qué la exhaustividad en las preguntas held-out está por debajo de 0,90?

Es 0,833. Siete de las diez preguntas son perfectas. H09 falla en sus 3 ejecuciones: el agente encuentra los
requisitos correctos con `trace` y después pregunta a `coverage_matrix` por R01 a R03, los identificadores de los
ejemplos resueltos, en lugar de los que acaba de encontrar. H09 sola cuesta 0,10 de exhaustividad. Las preguntas
encadenadas siguen siendo el punto débil.

Evidencia: `eval/runs/v2r2-heldout.json` (ejecuciones de H09, configuración C).

### 6. ¿Por qué la ganancia frente a R2 no es significativa en las preguntas held-out?

Diez preguntas dan muy poca potencia a una prueba pareada: la exhaustividad de C supera a la de R2 en 0,318, pero
p = 0,0742. No es concluyente, no es una evidencia de que no haya diferencia. Un conjunto held-out más grande,
congelado antes de cualquier ejecución, es el primer paso de la versión siguiente.

Evidencia: `eval/runs/v2r2-heldout.json`; [Protocolo de evaluación](../evaluation-protocol.md), sección 5.

### 7. ¿Qué muestra el caso de estudio ampliado?

El hilo crece a 60 requisitos, unas 1,2 veces el contexto del modelo, así que R2 solo recibe el 62,1 %. El
copiloto mantiene una exhaustividad de 0,907 y una precisión de 0,927; R2 cae a 0,476. La ganancia es +0,432,
p = 0,0005: más allá del tamaño del prompt, el grafo marca la diferencia.

Evidencia: [Resultados en el caso de estudio ampliado](../evaluation/v2-scale-results.md).

### 8. ¿Es justo cortar el hilo dado a R2?

Es la situación que queríamos probar: en un proyecto real el hilo no cabe en el prompt. El arnés corta el texto al
tamaño del contexto y registra la parte enviada. En el caso de estudio pequeño, donde el hilo entero cabe, R2
alcanza una exhaustividad de 0,837 frente a 1,000 del copiloto en la ronda 2.

Evidencia: [Resultados en el caso de estudio ampliado](../evaluation/v2-scale-results.md); `eval/runs/v2r2-measurement.json`.

### 9. ¿Sigue sin inventar nada el copiloto?

Sí: 0,0 % de identificadores inventados en cada ronda y en cada conjunto de preguntas. El mismo modelo sin sus
herramientas inventa entre el 74 y el 83 % de lo que cita en las preguntas congeladas. El precio es el tiempo: 47,7
segundos por pregunta frente a 30,1 en la versión 1, porque el agente hace ahora varias llamadas.

Evidencia: `eval/runs/measurement.json`, `v2-measurement.json`, `v2r2-measurement.json`.

### 10. ¿Es la ronda 2 mejor que la ronda 1?

En los umbrales, sí: la ronda 1 se rechaza y la ronda 2 se acepta en las preguntas congeladas. Pregunta por
pregunta, la diferencia no es significativa, p = 0,25 en los dos conjuntos. Esa prueba no estaba en el protocolo,
así que la presentamos como exploratoria.

Evidencia: pull request #207; [Presentación de la versión 2](v2-presentation.md).

## Método y validez

### 11. ¿Ajustaron el agente con las preguntas de prueba?

Con las congeladas, en parte: Q16 y Q20 nos llevaron a la herramienta de conteo, así que el resultado congelado
puede ser optimista. Por eso escribimos 10 preguntas held-out, congeladas por su SHA-256 antes de cualquier
ejecución de la versión 2 y nunca usadas para ajustar el agente. Son la prueba más justa, y las presentamos
primero.

Evidencia: `eval/questions-heldout.yaml`; [Resultados de la versión 2](../evaluation/v2-results.md), sección "10 held-out questions".

### 12. ¿Quién escribió las nuevas preguntas?

Un asistente de IA, solo a partir de los enlaces de referencia, antes de cualquier ejecución sobre ellas; las
respuestas de referencia se derivan con un script, no a mano. Ferdinand Lacroix revisó las preguntas held-out y
las del caso ampliado después de las ejecuciones; la revisión se registra aparte para que los archivos congelados
mantengan su hash. Las preguntas del vehículo aún no están revisadas.

Evidencia: `eval/question-reviews.yaml`; [Protocolo del caso de estudio ampliado](../evaluation/v2-scale-protocol.md).

### 13. ¿Qué quieren decir con "el agente de 9 herramientas"?

El agente medido tiene 9 herramientas, las herramientas de lectura de la evaluación. El agente del chat web tiene
11: añade la redacción de un caso de prueba y la propuesta de arquitectura, que las preguntas de evaluación no
necesitan. Así que el agente del chat no está medido, y lo decimos.

Evidencia: `src/digital_thread_copilot/core/tools/__init__.py`; pull request #207.

### 14. ¿Y el segundo caso de estudio?

El Simple Vehicle Model de SysML v2: 7 requisitos, 5 casos de prueba y 8 preguntas. El copiloto funciona con él sin
cambios de código, lo que muestra que no está ligado a la bomba. Está probado en integración continua, no medido.

Evidencia: `data/svm`; pull request #208.

## Tecnología

### 15. ¿Por qué no obligar al modelo a llamar a una herramienta?

Lo comprobamos en un spike: el GitHub Copilot SDK no tiene ajuste `tool_choice`, su motor no envía el campo y
Ollama lo ignora de todos modos. Así que guiamos al modelo de otra forma: descripciones de herramientas, una
herramienta de conteo y ejemplos resueltos en el mensaje de sistema.

Evidencia: [Spike: forzar una llamada a herramienta](../process/v2-tool-choice-spike.md).

### 16. ¿Por qué solo qwen3:8b en Ollama, y no un modelo de GitHub Copilot?

Todo pasa por el GitHub Copilot SDK, con Ollama como proveedor. Un modelo local es gratuito, está fijado por su
digest y cualquiera puede repetir las ejecuciones sin cuenta. Con un plan gratuito de Copilot, el SDK solo ofrece
`auto`, elegido por Copilot y no fijado. Un modelo de Copilot puede servir de replicación, informada aparte.

Evidencia: [ADR-0015](../adr/0015-evaluation-model.md).

### 17. ¿Qué harían después?

Un conjunto held-out más grande, congelado antes de cualquier ejecución, para una prueba con suficiente potencia;
la revisión de las preguntas del vehículo; una replicación con otro modelo; y el razonamiento activado, que nunca
medimos.

Evidencia: [Presentación de la versión 2](v2-presentation.md); [Resultados de la versión 2](../evaluation/v2-results.md), sección "Not measured".
