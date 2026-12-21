# Guion de la demostración

Guion de la demostración de la defensa, tomado del escenario de extremo a extremo del paso J4 del plan (`tests/functional/test_copilot_scenario.py`), que ejecuta sus 7 pasos en integración continua. En el PechaKucha se muestra con cuatro clips grabados de 20 segundos como máximo (diapositivas 9 a 12 del [plan de la defensa](slide-plan.md)); el vídeo de respaldo de 3 minutos como máximo muestra cada pregunta sugerida por el chat.

Los clips cubren los tres ejemplos del enunciado del tema 10: los requisitos de un componente, las pruebas afectadas por un cambio y una propuesta de arquitectura a partir de requisitos.

## Antes de grabar

- Iniciar el chat web sobre el caso de estudio GPCA desde `main`, en modo de reproducción, sin credenciales: `docker compose up --build --wait`, y después abrir <http://localhost:8000/>. Solo se usan las preguntas sugeridas por el chat: sus respuestas están grabadas, así que cada toma da la misma respuesta.
- El chat trabaja sobre una copia del caso de estudio: una escritura confirmada nunca cambia `data/gpca`. Reiniciar el servicio antes de cada toma de una escritura (`docker compose down`, y después el comando de arriba) para que el primer borrador vuelva a ser `GPCA-T13`.
- Para mostrar que todo el escenario pasa, para los dos conjuntos de grabaciones (qwen3:8b y GitHub Copilot `auto`): `python -m pytest -m functional tests/functional/test_copilot_scenario.py -v`.

## Pasos del escenario

| Paso | Resultado esperado del tema 10 | Qué se escribe o ejecuta | Qué ve el tribunal |
| --- | --- | --- | --- |
| 1 | Conectado al repositorio | `docker compose up --build --wait`; el chat se abre sobre el caso de estudio GPCA | El grafo contiene los 12 requisitos, 14 definiciones de partes y 12 casos de prueba de los archivos; los 12 casos de prueba se ejecutan sobre el modelo de referencia ejecutable y todos pasan (decisión T7-A) |
| 2 | Consultas sobre requisitos, modelo y pruebas | Preguntas sugeridas "Component GPCA-ME09: which requirements is it responsible for?" y después "If component GPCA-ME04 changes, which test cases are affected?" | GPCA-R03, GPCA-R06, GPCA-R07; después GPCA-T05, GPCA-T06, GPCA-T07; cada identificador es un enlace, con el subgrafo de la respuesta |
| 3 | Generación de artefactos | Comando sugerido `/draft GPCA-R12` | Un borrador de caso de prueba GPCA-T13 (given, when, then) que pasa el esquema del archivo de casos de prueba, mostrado con **Confirm** y **Cancel** antes de cualquier escritura |
| 4 | Acción mediante una herramienta | **Confirm**, y después la pregunta sugerida "Is requirement GPCA-R12 verified by any test case?" | GPCA-T13 escrito en la copia de trabajo y registrado; la copia se vuelve a ingerir; el paso desplegado `test_results GPCA-R12` lista GPCA-T13 (decisión H8-W2) |
| 5 | Propuesta de arquitectura a partir de requisitos | Comando sugerido `/architecture Propose an architecture for GPCA-R01, GPCA-R02 and GPCA-R03.` | Tres partes GPCA-ME19 a GPCA-ME21 que satisfacen los tres requisitos, como fragmento SysML v2 que se analiza con 0 errores, mostrado con **Confirm** y **Cancel** (paso H5 del plan; respuesta grabada con GitHub Copilot `auto`, decisión H5-REC) |
| 6 | Respuesta anclada | Cualquiera de las preguntas de arriba | Cada identificador citado existe en el grafo y procede de un resultado de herramienta de la misma respuesta; una pregunta que ningún artefacto respalda recibe "No supporting artifact found." |
| 7 | Cadena de trazabilidad | Pregunta sugerida "Which test case verifies GPCA-R05, and what is its last recorded result?" | GPCA-R05, satisfecho por GPCA-ME04, verificado por GPCA-T06, último resultado GPCA-T06-RES superado (ejecutado sobre el modelo de referencia) |

## Clips de las diapositivas

| Diapositiva | Clip (20 s como máximo) | Pasos | Qué dice el ponente, en breve |
| --- | --- | --- | --- |
| 9 | La pregunta sobre GPCA-ME09: tres requisitos, cada uno un enlace | 1, 2 | Una pregunta da los requisitos de un componente, desde el grafo |
| 10 | La pregunta sobre un cambio de GPCA-ME04: tres casos de prueba y el subgrafo | 2, 6 | Antes de un cambio, el ingeniero ve qué pruebas toca |
| 11 | `/draft GPCA-R12`, el borrador GPCA-T13, **Confirm**, y después el subgrafo de la pregunta sugerida sobre GPCA-R12: GPCA-T13 lo verifica | 3, 4 | El copiloto redacta la prueba que falta; no se escribe nada hasta que el ingeniero confirma; después el grafo la conoce |
| 12 | `/architecture` con la petición sugerida: las tres partes y el fragmento SysML v2, con **Confirm** | 5 | A partir de requisitos, una propuesta de arquitectura comprobada por el analizador SysML v2 antes de mostrarse |

Los clips están en las diapositivas, [defense.pptx](defense.pptx). Se grabaron en modo de reproducción sobre `main` el 2026-12-06, recortados al chat, sin sonido. En modo de reproducción el texto de una respuesta grabada no cambia después de una escritura confirmada: los pasos de herramienta y el subgrafo se calculan sobre el grafo nuevo, así que el clip 11 termina en el subgrafo, no en el texto grabado.

El vídeo de respaldo, [backup-video.mp4](backup-video.mp4) (104 s), muestra las siete preguntas sugeridas en el orden del chat, en una sola toma, con las dos confirmaciones; un corte quita 24 s de resultados de herramientas desplegados de la propuesta de arquitectura.

## Pendiente de decidir

- Demostración en vivo después de los 6 minutos 40 segundos: solo si el profesor concede tiempo adicional; los clips siguen siendo el respaldo.
