# Guía del usuario

Cómo usa un ingeniero el chat web del copiloto (paso H8 del plan, requisito FR-UI-01): arrancarlo, hacer una pregunta sobre el hilo digital de la bomba de infusión GPCA, leer la respuesta y confirmar un caso de prueba redactado.

## Arrancar el chat web

Con Docker, desde la raíz del repositorio (ver la [guía de operación](operations.md)):

```bash
docker compose up --build --wait
```

Sin Docker, en el entorno de desarrollo del repositorio (`python scripts/dev.py install` hecho):

```bash
dtc serve
```

En Windows, si una política de control de aplicaciones bloquea un módulo compilado del chat (mensaje `DLL load failed while importing cygrpc`), arránquelo con Docker como arriba.

Después abra <http://localhost:8000/>. `dtc serve --port 8080` escucha en otro puerto. <span class="v3">El chat no tiene inicio de sesión: los dos comandos responden solo en el ordenador que los ejecuta. `--host 0.0.0.0` lo abriría a todos los dispositivos de la red: úselo solo en una red de confianza.</span>

Por defecto el copiloto funciona en modo replay: sirve las respuestas grabadas a partir de un modelo real, vuelve a ejecutar sus llamadas a herramientas sobre el grafo actual, y no necesita ni credenciales ni red. Un modelo real se elige con las variables de entorno `DTC_*` (tabla en `src/digital_thread_copilot/llm/__init__.py`, [ADR-0010](adr/0010-llm-access-and-replay-mode.md)).

## Hacer una pregunta

En un chat vacío se proponen las preguntas del escenario de demostración; haga clic en una o escriba una pregunta. Se esperan tres tipos de preguntas:

| Tipo | Ejemplo |
| --- | --- |
| Trazabilidad | Component GPCA-ME09: which requirements is it responsible for? |
| Impacto | If component GPCA-ME04 changes, which test cases are affected? |
| Cobertura | Is requirement GPCA-R12 verified by any test case? |

En modo replay solo las preguntas grabadas tienen respuesta; otra pregunta recibe un mensaje que lo dice y remite a las preguntas propuestas. Cuando el copiloto no puede responder por otro motivo (por ejemplo un modelo real que no responde), el chat lo dice en una línea; los detalles están en el registro del servidor.

## Pedir una arquitectura o un informe de trazabilidad

El ingeniero elige el modo de cada mensaje. Un mensaje que empieza por `/architecture` lo responden las herramientas de generación del copiloto (paso H5 del plan, decisión H5-T); `/draft` seguido de un requisito redacta un caso de prueba sin modelo (sección [Redactar un caso de prueba y confirmarlo](#redactar-un-caso-de-prueba-y-confirmarlo)); cualquier otro mensaje es una pregunta sobre el grafo, como arriba.

| Mensaje | Ejemplo | Lo que hace el copiloto |
| --- | --- | --- |
| `/architecture` y una petición de arquitectura | `/architecture Propose an architecture for GPCA-R01, GPCA-R02 and GPCA-R03.` (también propuesta en un chat vacío) | Lee los requisitos con sus herramientas, propone las parts que los satisfacen y comprueba el fragmento SysML v2 antes de mostrarlo: se analiza con 0 errores con el analizador del modelo, cada requisito existe y lo satisface al menos una part, ningún nombre está ya usado en el modelo. Las nuevas parts toman el siguiente identificador de elemento del modelo (`GPCA-ME19`, `GPCA-ME20`, ...). |
| `/architecture` y una petición de informe | `/architecture Write the traceability report of GPCA-R01, GPCA-R03 and GPCA-R05.` | Lista, para cada requisito, los elementos del modelo que lo satisfacen, los casos de prueba que lo verifican y su último resultado registrado, como una tabla Markdown. Nada que confirmar. |

Una propuesta de arquitectura se muestra como un fragmento SysML v2 con Confirm y Cancel, como un caso de prueba redactado: no se escribe nada hasta que el ingeniero la confirma. Una vez confirmada, se añade al final del paquete del modelo de la copia de trabajo (`model/gpca.sysml`, nunca `data/gpca`): una definición de part y una part por componente propuesto, y un `satisfy` por requisito y componente; la copia se vuelve a ingerir, así que las respuestas siguientes ven las nuevas parts y sus vínculos, y una segunda propuesta toma los identificadores siguientes.

En modo replay solo la petición grabada tiene respuesta: `/architecture Propose an architecture for GPCA-R01, GPCA-R02 and GPCA-R03.`, grabada con GitHub Copilot `auto` (el modelo que la sirvió se nombra en la grabación), no con el modelo de las demás preguntas grabadas. Otra petición necesita un modelo real.

Límite: con qwen3:8b servido por Ollama, la petición de arquitectura no tiene éxito (3 intentos el 2026-12-06): el modelo lee los requisitos, luego el turno termina sin propuesta y el copiloto da la respuesta fija. No se sabe si la llamada a `propose_architecture` no se decodificó o si el modelo se rindió, porque el copiloto sustituye una respuesta vacía por la respuesta fija. Use para esta petición un modelo de un plan de GitHub Copilot o de otro proveedor.

## Revisar un cambio { .v3 }

`/review` seguido de los artefactos que cambiaron, por ejemplo `/review GPCA-ME03 GPCA-R01`, enumera para cada uno los elementos del modelo, los requisitos y los casos de prueba a los que afecta, y después los casos de prueba que hay que repetir y los requisitos que quedan sin prueba. `/review` solo compara la copia de trabajo con el caso de estudio y revisa lo que difiere. El comando no escribe nada.
{ .v3 }

No hay ninguna revisión grabada, así que este comando necesita un modelo real: en modo replay, el chat dice que no tiene respuesta. `/review` solo enumera igualmente los cambios encontrados.
{ .v3 }

## Leer la respuesta

1. Los pasos del agente: un paso plegado por cada herramienta llamada sobre el grafo. Su título dice qué se pidió a la herramienta y qué encontró (por ejemplo `trace GPCA-ME09: 3 linked artifacts`); despliéguelo para leer sus argumentos y su resultado completo. Una llamada rechazada se muestra como un error.
2. La respuesta. Cada identificador que contiene es un enlace a su sección de la página [Artefactos del caso de estudio](case-study.md) de este sitio (requisitos `GPCA-R..`, elementos del modelo `GPCA-ME..`, casos de prueba `GPCA-T..`, resultados `GPCA-T..-RES`), que lista su texto y sus vínculos.
3. **Trace**: los vínculos que las herramientas devolvieron para esta respuesta, escritos como cadenas del elemento del modelo al requisito, al caso de prueba y al resultado, por ejemplo `GPCA-R05 -verified by-> GPCA-T06 -result-> GPCA-T06-RES (passed)`. Un vínculo solo se escribe cuando una herramienta lo devolvió; para una pregunta de impacto, la herramienta devuelve los artefactos afectados sin el camino, así que la cadena dice `-affects->`.
4. **Cited artifacts**: los identificadores en los que se basa la respuesta, también con enlace.
5. **Imagen del subgrafo** (paso H9 del plan): los mismos artefactos y vínculos, dibujados en una columna por tipo (elemento del modelo, requisito, caso de prueba, resultado de prueba, cada uno con su forma y su color). Los artefactos por los que se preguntó a las herramientas tienen un borde más grueso; un resultado de prueba muestra su estado, calculado cuando la herramienta ejecutó el caso de prueba; los vínculos de una pregunta de impacto son discontinuos, ya que la herramienta no da ningún camino.
6. Cuando la salvaguarda rechazó una respuesta del modelo (un identificador que ninguna herramienta devolvió, o ningún identificador), una última línea en cursiva dice si se preguntó al modelo una vez más o si la respuesta se sustituyó por la respuesta fija «No supporting artifact found.» ([ADR-0016](adr/0016-guardrail-against-ungrounded-identifiers.md)). La traza se escribe solo a partir de la respuesta aceptada, y no se escribe tras la respuesta fija.

Respuesta a S1 (trazabilidad, herramienta `trace`): la traza, los artefactos citados y la imagen del subgrafo.

![Chat web: traza e imagen del subgrafo para GPCA-ME09](images/web-chat-subgraph-trace.png)

Respuesta a S3 (resultado calculado por la herramienta `test_results`, que ejecuta el caso de prueba en el modelo de referencia de la bomba): requisito, caso de prueba y su resultado.

![Chat web: traza e imagen del subgrafo para GPCA-R05](images/web-chat-subgraph-results.png)

Respuesta a S2 (impacto, herramienta `impact`): los artefactos afectados, unidos al que cambia por vínculos discontinuos; los vínculos que saltan una columna pasan por encima de los artefactos.

![Chat web: imagen del subgrafo de una pregunta de impacto sobre GPCA-ME04](images/web-chat-subgraph-impact.png)

## Redactar un caso de prueba y confirmarlo

El chat nunca escribe en los ficheros del repositorio. Al arrancar, `dtc serve` copia el caso de estudio (`data/gpca`) en una copia de trabajo, `gpca` en la carpeta de la aplicación del chat (`DTC_UI_ROOT`, por defecto una carpeta del directorio temporal del sistema), y sirve el grafo de esa copia; una copia que dejó un arranque anterior se sustituye, así que cada arranque parte de los ficheros del repositorio.

1. Escriba `/draft` seguido de un requisito, por ejemplo `/draft GPCA-R12` (también propuesto en un chat vacío). El copiloto redacta un caso de prueba con la herramienta `draft_test_case` (paso H4 del plan), comprobado con el esquema del fichero de casos de prueba; no se necesita ningún modelo, así que funciona en modo replay. Un requisito que ya tiene un caso de prueba, o cuyo texto no permite dar los pasos, recibe una línea que dice por qué, y no se propone nada.
2. El chat muestra el borrador tal como se escribirá (identificador, título, el requisito que verifica, given, when, then), y después pregunta con dos botones, **Confirm** y **Cancel** (requisito FR-GRD-02).
3. **Cancel**, o sin respuesta en 10 minutos: no se escribe nada. **Confirm**: el borrador se añade al fichero de casos de prueba de la copia de trabajo, la escritura se registra, la copia se vuelve a ingerir y el agente se reconstruye sobre el nuevo grafo. El primer borrador es `GPCA-T13`, el siguiente `GPCA-T14`.
4. Las herramientas de las preguntas siguientes ven el nuevo caso de prueba: tras confirmar el borrador para GPCA-R12, pregunte «Is requirement GPCA-R12 verified by any test case?» y despliegue el paso `test_results GPCA-R12`: lista `GPCA-T13`.

Los mismos dos botones aparecen bajo una respuesta cuando el propio agente propone una escritura (por ejemplo una propuesta de arquitectura, paso H5 del plan): cada propuesta pasa por la misma confirmación.

Límite conocido en modo replay: el texto de la respuesta es el grabado y no cambia con el grafo. Los pasos de las herramientas y la traza leen el nuevo grafo, el texto de la respuesta no; la respuesta siguiente solo muestra el nuevo caso de prueba en su texto con un modelo real (por ejemplo `qwen3:8b` en Ollama, ver las variables `DTC_*`).

## Límites de esta versión

- Una pregunta cada vez: el chat no guarda el contexto de las preguntas anteriores.
- La copia de trabajo la comparten todos los chats abiertos en el mismo servidor, y se pierde cuando el servidor se reinicia (se vuelve a copiar desde `data/gpca`).
- No se pueden adjuntar ficheros a una pregunta: el copiloto responde solo a partir del grafo del caso de estudio.
- Los enlaces de los identificadores apuntan al sitio publicado: necesitan conexión de red, incluso cuando el chat funciona en modo replay.
