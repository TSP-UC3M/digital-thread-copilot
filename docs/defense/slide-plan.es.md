# Plan de la defensa

Plan de las diapositivas de la presentación final del jueves 2026-12-10: un mensaje por diapositiva, la fuente de cada cifra y un ponente propuesto por diapositiva. Las propias diapositivas, los clips de demostración y la hoja de preguntas se guardan en esta carpeta.

!!! warning "A decidir por el equipo"
    Los ponentes de abajo son una propuesta que sigue los roles de la página [Equipo](../team.md) (7, 7 y 6 diapositivas). Las diapositivas y la exposición están en inglés (decidido el 2026-12-05); los mensajes se traducen aquí para la lectura.

## Formato

Dado por el curso el 2026-12-05:

- PechaKucha: 20 diapositivas de 20 segundos cada una, que avanzan solas; 6 minutos 40 segundos en total.
- Necesidades de negocio y arquitectura: el problema, las necesidades del negocio, la arquitectura y la solución técnica, brevemente.
- Demostración: cómo funciona la solución y cómo cubre las necesidades.
- Las respuestas a las tres preguntas del curso (un párrafo de cinco líneas como máximo cada una) forman parte de la presentación: ver [Respuestas a las preguntas del curso](course-questions.md).

Veinte segundos contienen unas 50 palabras habladas: cada diapositiva lleva una frase de título y como máximo una cifra, una tabla o un clip.

## Diapositivas

| # | Tiempo | Mensaje (título de la diapositiva) | Contenido | Fuente de las cifras | Ponente (propuesta) |
| --- | --- | --- | --- | --- | --- |
| 1 | 0:00 | Cambiar un requisito de una bomba de infusión significa encontrar todo lo que toca | Una pregunta de impacto resuelta a mano sobre el caso de estudio | [Planteamiento del problema](../00-planteamiento.md) | Ferdinand Lacroix |
| 2 | 0:20 | Los ingenieros necesitan respuestas de traza, impacto y cobertura en las que puedan confiar | Necesidades del negocio: trazabilidad, análisis de impacto, huecos de cobertura, pruebas redactadas; contexto regulado (IEC 62304) | [Planteamiento del problema](../00-planteamiento.md) | Ferdinand Lacroix |
| 3 | 0:40 | Nuestra hipótesis: un copiloto limitado a herramientas sobre un grafo cita los artefactos correctos | Frase de la hipótesis y sus cuatro umbrales | [Planteamiento del problema](../00-planteamiento.md), [Protocolo de evaluación](../evaluation-protocol.md) | Ferdinand Lacroix |
| 4 | 1:00 | El hilo digital de la bomba GPCA: 50 artefactos | 12 requisitos, 14 elementos de modelo, 12 casos de prueba, 12 resultados de prueba calculados sobre el modelo de referencia ejecutable (todos superados) | [Artefactos del caso de estudio](../case-study.md) | Elio Bonnenfant |
| 5 | 1:20 | Una ontología enlaza requisitos, modelo SysML v2 y pruebas | Ontología OWL alineada con OSLC RM y QM; shapes SHACL validan el grafo | [Ontología](../04-ontology.md) | Elio Bonnenfant |
| 6 | 1:40 | Arquitectura: el modelo solo llega al grafo a través de herramientas | Vista de contenedores (C4 nivel 2), estilo hexagonal | [Arquitectura](../02-architecture.md) | Ferdinand Lacroix |
| 7 | 2:00 | Ocho herramientas deterministas y una salvaguarda en cada respuesta | 5 herramientas de lectura (búsqueda, traza, impacto, resultados de prueba, huecos de cobertura) y 3 herramientas de generación (borrador de caso de prueba, propuesta de arquitectura, informe de trazabilidad); los identificadores ausentes de los resultados de las herramientas se rechazan | [Arquitectura](../02-architecture.md), ADR-0016 | Séléné Colle Conte |
| 8 | 2:20 | La solución técnica se ejecuta con un solo comando | GitHub Copilot SDK, modelo local a través de Ollama, chat web Chainlit, Docker Compose; modo de reproducción sin clave | [Guía de operaciones](../operations.md), ADR-0010, ADR-0011 | Séléné Colle Conte |
| 9 | 2:40 | Demostración: los requisitos de un componente | Clip: GPCA-ME09 satisface GPCA-R03, GPCA-R06, GPCA-R07 (pasos 1 y 2) | [Guion de la demostración](demo-script.md) | Ferdinand Lacroix |
| 10 | 3:00 | Demostración: las pruebas afectadas por un cambio | Clip: un cambio de GPCA-ME04 afecta a GPCA-T05, GPCA-T06, GPCA-T07, con el subgrafo (pasos 2 y 6) | [Guion de la demostración](demo-script.md) | Ferdinand Lacroix |
| 11 | 3:20 | Demostración: un borrador de caso de prueba, escrito solo una vez confirmado | Clip: `/draft GPCA-R12`, borrador GPCA-T13, Confirm, GPCA-T13 en la traza (pasos 3 y 4) | [Guion de la demostración](demo-script.md) | Ferdinand Lacroix |
| 12 | 3:40 | Demostración: una propuesta de arquitectura a partir de requisitos | Clip: `/architecture` para GPCA-R01 a GPCA-R03, tres partes como fragmento SysML v2 que se analiza sin errores, con Confirm (paso 5) | [Guion de la demostración](demo-script.md) | Séléné Colle Conte |
| 13 | 4:00 | Evaluación: 20 preguntas congeladas, 3 configuraciones, 180 ejecuciones | C (copiloto), R1 (pregunta sola), R2 (hilo entero en el prompt); 3 repeticiones | [Resultados de la evaluación](../05-evaluation.md), Setup | Elio Bonnenfant |
| 14 | 4:20 | El copiloto no cita ningún artefacto que no exista | Exhaustividad, precisión, alucinación de C, R1 y R2 | [Resultados de la evaluación](../05-evaluation.md), Results per configuration | Elio Bonnenfant |
| 15 | 4:40 | Hipótesis rechazada: la precisión y la prueba frente a R2 no alcanzan sus umbrales | Tabla umbral, medida, veredicto; replicación mostrada aparte; principales amenazas a la validez | [Resultados de la evaluación](../05-evaluation.md), Primary criterion | Elio Bonnenfant |
| 16 | 5:00 | Scrum en GitHub, cada cambio revisado y verificado | Sprints, backlog, pull requests aprobadas con una nota, comprobaciones obligatorias, matriz de trazabilidad, registro de uso de la IA | [Backlog del producto](../process/backlog.md), [Trazabilidad](../traceability.md), [Uso de la IA](../ai-usage.md) | Séléné Colle Conte |
| 17 | 5:20 | Pregunta 1: el papel de los agentes en el ciclo de vida de la ingeniería | Respuesta 1 | [Respuestas a las preguntas del curso](course-questions.md) | Séléné Colle Conte |
| 18 | 5:40 | Pregunta 2: por qué Scrum cuando la programación está resuelta | Respuesta 2 | [Respuestas a las preguntas del curso](course-questions.md) | Séléné Colle Conte |
| 19 | 6:00 | Pregunta 3: tres elementos de un proceso de ingeniería con agentes, y cómo medirlos | Respuesta 3 | [Respuestas a las preguntas del curso](course-questions.md) | Elio Bonnenfant |
| 20 | 6:20 | Quién hizo qué, y qué haríamos después | Rol de cada miembro; principales límites; mejoras tras la defensa | [Equipo](../team.md), [Mejoras tras la defensa](../process/v2-after-defense.md) | Séléné Colle Conte, una frase cada uno |

## Reglas para las diapositivas

- Un mensaje por diapositiva, expresado en su título.
- Cada número de una diapositiva se copia de una página de este sitio y la nombra; ninguna cifra se escribe de memoria.
- Las diapositivas avanzan cada 20 segundos; la demostración se muestra con clips grabados de las preguntas sugeridas del chat, que forman también el vídeo de respaldo; juntos cubren los tres ejemplos del enunciado (requisitos de un componente, pruebas afectadas por un cambio, propuesta de arquitectura).
- Una demostración en vivo después de los 6 minutos 40 segundos solo se añade si el profesor concede tiempo adicional.
- Las diapositivas, los clips y la hoja de preguntas se guardan en esta carpeta: [Diapositivas con los clips](defense.pptx), [Vídeo de respaldo](backup-video.mp4), [Guion de la demostración](demo-script.md), [Preguntas esperadas](question-sheet.md).

## Estado después de la defensa { .v2 }

La tabla "Pendiente de producir" del 2026-12-05 se sustituye por el estado de cada elemento después de la defensa del 2026-12-10.
{ .v2 }

| Elemento | Paso del plan | Estado |
| --- | --- | --- |
| <span class="v2">Versión final de las diapositivas (`defense.pptx`)</span> | <span class="v2">K3</span> | <span class="v2">Hecho: el deck de la defensa sustituyó al archivo anterior el 2026-12-16 (#169), con los clips sin cambios; ver [Presentación de la versión 1](v1-presentation.md)</span> |
| <span class="v2">Ponentes, decididos por el equipo</span> | <span class="v2">K3</span> | <span class="v2">Hecho: el ponente de cada diapositiva está en el [texto de la presentación](talk-script.md)</span> |
| <span class="v2">Un ensayo cronometrado, grabado</span> | <span class="v2">K3</span> | <span class="v2">Sin rastro en el repositorio</span> |
