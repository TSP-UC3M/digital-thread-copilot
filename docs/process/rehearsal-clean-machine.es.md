# Ensayo en una máquina limpia (paso J5 del plan)

Registro de los ensayos del recorrido del evaluador descrito en la [guía de operaciones](../operations.md): extraer el archivo fuente de una release en una máquina donde el proyecto no está instalado, ejecutar el comando único y comprobar que cada acción tiene éxito sin ningún paso manual. Un fallo da lugar a una issue, cerrada antes del paso K2.

## Pasada 1: 2026-12-03, release v0.2.0-rc.1

| Elemento | Valor |
| --- | --- |
| Miembro | Elio Bonnenfant (no escribió F4) |
| Máquina | Ordenador de Elio Bonnenfant, Ubuntu 24.04.3 LTS, x86_64, 16 CPU lógicas, 14 GB de memoria |
| Docker | Docker Engine 29.1.3 y Docker Compose 2.40.3 (paquetes de Ubuntu `docker.io` y `docker-compose-v2`), instalados para esta pasada; ninguna imagen y ninguna caché de build antes de la pasada |
| Proyecto en la máquina | Existe un clon en otra carpeta, con su propio entorno Python; no se usa: el archivo se extrae en una carpeta nueva fuera del clon, y el build se ejecuta solo dentro del contenedor |
| Entrada | Archivo fuente de la pre-release `v0.2.0-rc.1` (`digital-thread-copilot-0.2.0-rc.1.tar.gz`, descargado de la GitHub Release) |
| Comando | `docker compose up --build --wait`, desde la carpeta extraída |
| Inicio y fin | 17:10:20 a 17:12:30 (CET, UTC+1), código de salida del comando 0 |
| Tiempo total | 2 min 10 s, desde el inicio del comando hasta el servicio sano, incluida la descarga de la imagen base `python:3.12-slim` |
| Pasos manuales | 0 después del comando |

### Acciones

| Acción | Resultado | Evidencia en la salida |
| --- | --- | --- |
| Build | Superada | Dependencias instaladas en la imagen, `OK: install` |
| Prueba | Superada | Lint y contratos de importación superados; 143 pruebas unitarias superadas y 16 omitidas (las provisionales de la decisión PAR-2); 4 pruebas funcionales superadas; `OK: check` |
| Documentación | Superada | `mkdocs build --strict` construyó el sitio sin ningún aviso |
| Despliegue | Superada | Imagen `digital-thread-copilot:local` construida; contenedor `copilot` creado |
| Ejecución | Superada | Servicio iniciado en el puerto 8000; `http://localhost:8000/` respondió HTTP 200 con el sitio de documentación |
| Comprobación | Superada | El control de salud de `compose.yaml` pasó (`Healthy`) antes de que el comando terminara; `docker compose down` detuvo y eliminó el servicio |

### Observaciones

- Requisito previo, no un paso del proyecto: Docker no estaba instalado en la máquina. Elio Bonnenfant lo instaló con `sudo apt install docker.io docker-compose-v2` y añadió su cuenta al grupo `docker`; el comando se ejecutó en un shell que tenía ese grupo (`sg docker`) en lugar de abrir una sesión nueva.
- Los comandos de la pasada los lanzó Claude Code en la sesión de Elio Bonnenfant, a petición suya (ver [Uso de la IA](../ai-usage.md)).
- Ningún fallo: ninguna issue abierta.
- `v0.2.0-rc.1` no contiene el copiloto (pasos H1 y siguientes). El servicio aún sirve solo la documentación, como indica la guía de operaciones. La pasada que cierra J5 debe usar la release candidate del paso K1, con el chat web de H8 y el modo de reproducción de H7.

## Pasada 2: 2026-12-06, release v0.9.0-rc.1

| Elemento | Valor |
| --- | --- |
| Miembro | Ferdinand Lacroix (no escribió F4) |
| Máquina | Ordenador de Séléné (host `meraxes-IdeaPad-3-15ALC6`), kernel Linux `7.0.0-43-generic` (build de Ubuntu 24.04), x86_64, 16 CPU lógicas, 13 GiB de memoria (4,2 GiB disponibles antes de la pasada), 4 GiB de swap |
| Docker | Docker Desktop: Docker 29.10.0 y Docker Compose v5.7.0. Antes de la pasada: imágenes `hello-world:latest` y `neshkeev/hadoop:latest`, contenedores `hadoop` y `epic_newton` (ambos detenidos); ninguna imagen y ningún contenedor `digital-thread-copilot`. Caché de build: no observada |
| Proyecto en la máquina | Ningún contenedor y ninguna imagen del proyecto antes de la pasada; otras copias del proyecto en la máquina: no observado. El archivo se extrae en una carpeta nueva (`~/j5-pass-2/src/`) y el build se ejecuta solo dentro del contenedor |
| Entrada | Archivo fuente de la pre-release `v0.9.0-rc.1`, descargado con `gh release download v0.9.0-rc.1 --repo TSP-UC3M/digital-thread-copilot --archive tar.gz` (nombre del archivo: no observado) |
| Comando | `docker compose up --build --wait`, desde la carpeta extraída |
| Inicio y fin | 17:24:23 a 17:28:43 (CET, UTC+1), código de salida del comando 0 |
| Tiempo total | 4 min 20 s, desde el inicio del comando hasta el servicio sano |
| Pasos manuales | 0 después del comando |

### Acciones

| Acción | Resultado | Evidencia en la salida (`j5-pass-2-output.txt`, números de línea) |
| --- | --- | --- |
| Build | Superada | Dependencias instaladas en la imagen (línea 636, `Successfully installed`), `OK: install` (línea 825) |
| Prueba | Superada | `All checks passed!` (línea 827); 445 pruebas superadas y 2 omitidas (`tests/unit/planned/test_planned_block_h.py`, motivo `planned: step H3`) (líneas 954 a 956); una segunda suite: 25 superadas (línea 972); `OK: check` (línea 973) |
| Documentación | Superada | `python -m mkdocs build --strict` (línea 643) construyó el sitio en `en`, `fr` y `es`; `Documentation built in 5.92 seconds` (línea 999) |
| Despliegue | Superada | Imagen `digital-thread-copilot:local` construida; red `digital-thread-copilot_default` y contenedor `digital-thread-copilot-copilot-1` creados |
| Ejecución | Superada | Contenedor iniciado; `http://localhost:8000/` respondió HTTP 200 y sirvió la página "Digital thread copilot" con el chat (captura de pantalla de las 17:38) |
| Comprobación | Superada | `Container digital-thread-copilot-copilot-1 Healthy` (línea 1030) antes de que el comando terminara; `docker compose down` detuvo y eliminó el contenedor y la red (código de salida 0); `docker ps -a --filter name=digital-thread-copilot` no listó después ningún contenedor |

### Comprobación del chat

| Pregunta hecha en el navegador | Resultado | Respuesta e identificadores citados |
| --- | --- | --- |
| "Which test cases verify GPCA-R05?" (pregunta del procedimiento, escrita a mano) | Fallida: sin respuesta | "There is no recorded answer for this question. In replay mode only the recorded questions have an answer: pick one of the suggested questions." Ningún identificador citado |
| "Which test case verifies GPCA-R05, and what is its last recorded result?" (pregunta sugerida, pulsada; observación adicional, no sustituye a la pregunta del procedimiento) | Respondida | Llamada a herramienta mostrada: `Used test_results GPCA-R05: 1 test case (1 not-run)`. Respuesta: GPCA-R05 está verificado por GPCA-T06; último resultado registrado GPCA-T06-RES, estado "not-run", motivo "Skipped in JUnit XML: not run: no executable model of the pump (fallback of trigger D, decision T1-FD)". Traza: GPCA-R05 -verified by-> GPCA-T06 -result-> GPCA-T06-RES (not-run), con un diagrama. Artefactos citados: `GPCA-R05`, `GPCA-T06`, `GPCA-T06-RES` (captura de pantalla de las 17:39) |

Preguntas sugeridas mostradas bajo la barra del chat (captura de pantalla de las 17:38):

- Component GPCA-ME09: which requirements is it responsible for?
- If component GPCA-ME04 changes, which test cases are affected?
- Which test case verifies GPCA-R05, and what is its last recorded result?
- What does a change of requirement GPCA-R03 affect? List the model... (final del texto: no observado)
- Is requirement GPCA-R12 verified by any test case?

### Observaciones

- Requisito previo, no un paso del proyecto: Docker Desktop estaba instalado pero no en marcha. Un primer intento se detuvo antes de cualquier build con `Cannot connect to the Docker daemon at unix:///home/meraxes/.docker/desktop/docker.sock`. Se inició Docker Desktop, `docker info` tuvo éxito y la pasada se volvió a ejecutar desde el principio en una carpeta nueva.
- Los comandos de la pasada los preparó Claude (chat) y los ejecutó a mano Ferdinand Lacroix en un terminal de la máquina; Claude no tenía acceso a la máquina y escribió este informe a partir de un resumen de la salida (`summary.txt`).
- La salida contiene avisos que no detuvieron la pasada: `Running pip as the 'root' user` (líneas 637, 805, 824) y un aviso del equipo de Material for MkDocs sobre MkDocs 2.0 (líneas 975 a 988).
- Las 6 acciones se superaron. La comprobación del chat del procedimiento no dio respuesta porque la pregunta del procedimiento era incorrecta, no el sistema: en modo de reproducción (sin credenciales, como lo ejecuta un evaluador) solo las preguntas grabadas tienen respuesta, y la pregunta escrita por el grupo 01 no era una de ellas; el chat lo dijo y ofreció las preguntas grabadas. La pregunta sugerida sobre GPCA-R05 se respondió con su llamada a herramienta, sus artefactos citados y su traza. Decisión del grupo 01 (2026-12-06): la comprobación del chat de las pasadas siguientes usa una pregunta sugerida. Ninguna issue abierta: ningún defecto del sistema.
- Una búsqueda de solo lectura de `GPCA-R05` en el archivo extraído (`grep -rIn`, solo las 40 primeras líneas) lo encontró en `eval/questions.yaml` (líneas 83 y 154) y `eval/runs/measurement.json`; el archivo que contiene las preguntas grabadas del modo de reproducción: no observado.

## Pasada final: 2026-12-06, release v1.0.0-rc.1

| Elemento | Valor |
| --- | --- |
| Miembro | Ferdinand Lacroix (no escribió F4) |
| Máquina | Ordenador de Séléné (host `meraxes-IdeaPad-3-15ALC6`), kernel Linux `7.0.0-43-generic` (build de Ubuntu 24.04), x86_64, 16 CPU lógicas, 13 GiB de memoria |
| Docker | Docker Desktop: Docker 29.10.0 y Docker Compose v5.7.0, iniciado antes de la pasada. Imágenes y caché de build antes de la pasada: no observadas |
| Proyecto en la máquina | El archivo se extrae en una carpeta nueva (`~/j5-final/src`); la etiqueta `com.docker.compose.project.working_dir` del contenedor muestra `/home/meraxes/j5-final/src`. El build se ejecuta solo dentro del contenedor |
| Entrada | Archivo fuente de la pre-release `v1.0.0-rc.1` (`digital-thread-copilot-1.0.0-rc.1.tar.gz`, 8 251 223 bytes), descargado con `gh release download v1.0.0-rc.1 --repo TSP-UC3M/digital-thread-copilot --archive tar.gz` |
| Comando | `docker compose up --build --wait`, desde la carpeta extraída |
| Inicio y fin | 22:38:49 a 22:43:40 (CET, UTC+1), código de salida del comando 0 (código de salida de `docker compose`, no de `tee`) |
| Tiempo total | 4 min 51 s, desde el inicio del comando hasta el servicio sano |
| Pasos manuales | 0 después del comando |

### Acciones

| Acción | Resultado | Evidencia en la salida (`output.txt`, números de línea) |
| --- | --- | --- |
| Build | Superada | `OK: install` (línea 818) |
| Prueba | Superada | `All checks passed!` (línea 820); 498 pruebas superadas y 2 omitidas (línea 958); una segunda suite: 27 superadas (línea 975); `OK: check` (línea 976) |
| Documentación | Superada | `Documentation built in 5.25 seconds` (línea 1002) |
| Despliegue | Superada | `Image digital-thread-copilot:local Built` (línea 1022); contenedor `digital-thread-copilot-copilot-1` creado |
| Ejecución | Superada | Contenedor iniciado; el chat servido en `http://localhost:8000/` |
| Comprobación | Superada | `Container digital-thread-copilot-copilot-1 Healthy` (línea 1032) antes de que el comando terminara; `docker compose down` eliminó el contenedor y la red (código de salida 0) |

### Comprobación del chat (modo de reproducción)

| Paso | Qué se envió | Resultado |
| --- | --- | --- |
| Pregunta sugerida | "If component GPCA-ME04 changes, which test cases are affected?" (pulsada) | Paso de herramienta `impact GPCA-ME04: 0 model elements, 2 requirements, 3 test cases affected`; casos de prueba GPCA-T05, GPCA-T06 y GPCA-T07, a través de GPCA-R04 y GPCA-R05; citados: GPCA-ME04, GPCA-T05, GPCA-T06, GPCA-T07, GPCA-R04, GPCA-R05 |
| `/draft GPCA-R12` | Escrito | Propuesta del caso de prueba GPCA-T13 "Emit an audible sound at the configured audio level", que verifica GPCA-R12, con sus pasos; "Nothing is written until you confirm" |
| Confirmar | Pulsado | GPCA-T13 escrito en la copia de trabajo y el grafo vuelto a ingerir; el chat indica que en modo de reproducción el texto de una respuesta grabada no cambia y que los pasos de herramienta muestran el grafo nuevo |
| `/architecture` | Escrito solo | Sin respuesta grabada; el chat lo dice y remite a las preguntas sugeridas |
| `/architecture Propose an architecture for GPCA-R01, GPCA-R02 and...` | Comando sugerido, pulsado (final de su texto: no observado) | Pasos de herramienta `trace` sobre GPCA-R01, GPCA-R02 y GPCA-R03, después `propose_architecture` (dos veces); propuesta de GPCA-ME19 PumpModeSelector (satisface R01, R02, R03), GPCA-ME20 DrugFlowRegulator (R01, R02, R03) y GPCA-ME21 OutputFlowMonitor (R03) en SysML v2 para `gpca.sysml`; citados: GPCA-ME19, GPCA-ME20, GPCA-ME21, GPCA-R01, GPCA-R02, GPCA-R03 |
| Confirmar | Pulsado | GPCA-ME19, GPCA-ME20 y GPCA-ME21 escritos en la copia de trabajo y el grafo vuelto a ingerir |

### Observaciones

- Las 6 acciones se superaron con 0 pasos manuales, y el chat respondió a la pregunta sugerida, al borrador y a la propuesta de arquitectura, cada uno confirmado y escrito en la copia de trabajo. Esta pasada cierra el paso J5.
- `/architecture` escrito sin petición no tiene respuesta grabada: en modo de reproducción solo responden las preguntas grabadas, y el chat lo dijo. El paso del procedimiento nombraba el comando sin su petición; el comando sugerido, que la lleva, funcionó. Ningún defecto del sistema: ninguna issue abierta.
- Un intento anterior la misma tarde no se cuenta: su contenedor se había iniciado desde el archivo de `v0.9.0-rc.1` (etiqueta `working_dir` en otra carpeta), porque la descarga de `v1.0.0-rc.1` no se había ejecutado. Se detuvo, y la pasada de arriba se volvió a ejecutar desde una carpeta nueva.
- Dos descargas fallaron con `HTTP 502: Server Error` de la API de GitHub durante la tarde; el mismo comando ejecutado de nuevo tuvo éxito.
- Los comandos de la pasada los preparó Claude en la sesión de coordinación y los ejecutó a mano Ferdinand Lacroix en un terminal de la máquina; Claude no tenía acceso a la máquina y escribió este informe a partir de las notas de la pasada (ver [Uso de la IA](../ai-usage.md)).
