# Preguntas esperadas

Preguntas que el tribunal puede hacer después de la presentación. Para cada una: la respuesta que decir, escrita para pronunciarse en unos 20 segundos (40 a 50 palabras, en inglés para la defensa), y la página que contiene la evidencia si el tribunal pide más. Trece preguntas vienen del banco de preguntas mantenido durante el proyecto; las demás tratan del resultado de la evaluación y del trabajo añadido antes de la congelación de funcionalidades. Cada cifra se copia de la página nombrada bajo la respuesta.

!!! note "A revisar por el equipo"
    Cada miembro lee las respuestas de la parte que presenta, las corrige y las dice en voz alta una vez antes del ensayo.

## Problema y enfoque

### 1. ¿Por qué no pegar todos los artefactos en ChatGPT?

Es exactamente nuestra configuración de referencia R2: el mismo modelo con el hilo entero en su prompt. La medimos. R2 alcanza una exhaustividad de 0,811 y una precisión de 0,582; el copiloto 0,900 y 0,768. El copiloto está por encima en ambas, pero la diferencia de exhaustividad no es significativa.

Evidencia: [Resultados de la evaluación](../05-evaluation.md).

### 2. ¿Por qué este caso de estudio?

La bomba de infusión GPCA es pública y crítica para la seguridad. Viene con requisitos, una arquitectura y material de verificación, algo raro en datos abiertos. Pudimos citar cada fuente con su licencia, y una bomba de infusión es el tipo de dispositivo donde el análisis de impacto importa de verdad.

Evidencia: [Artefactos del caso de estudio](../case-study.md), `data/gpca/PROVENANCE.md`.

### 3. ¿Cómo seleccionaron el estado del arte?

Congelamos un protocolo de búsqueda antes de lanzar las consultas, buscamos en dos bases de datos y cribamos 53 registros por título y resumen. Un segundo miembro cribó de forma independiente un 20 % elegido al azar. Después evaluamos los textos completos. Cada desviación del protocolo se declara en la página.

Evidencia: [Estado del arte](../01-state-of-the-art/index.md).

### 4. ¿Qué estándares usan?

La notación textual SysML v2 para el modelo, ReqIF para los requisitos, OWL 2 y SHACL para la ontología y su validación, SPARQL para las consultas, OSLC RM y QM para el alineamiento, JUnit XML para los resultados de prueba, ISO 42010 para la descripción de la arquitectura y MADR para nuestros registros de decisión.

Evidencia: [Arquitectura](../02-architecture.md), [Ontología](../04-ontology.md).

### 5. ¿Por qué citar la IEC 62304? ¿Cumple su copiloto?

La IEC 62304 es la norma internacional del ciclo de vida del software de dispositivos médicos. Exige trazabilidad: cada requisito enlazado con su diseño, sus pruebas y sus resultados, con evidencias. La citamos para justificar la necesidad, no como una afirmación: nuestro copiloto es un prototipo, no certificado.

Evidencia: [Planteamiento del problema](../00-planteamiento.md).

## Arquitectura y tecnología

### 6. ¿Cómo evitan los artefactos alucinados?

Dos barreras. Primero, el modelo nunca ve el grafo directamente: solo puede llamar a herramientas deterministas. Segundo, una salvaguarda comprueba cada identificador de la respuesta; si un identificador no procede de un resultado de herramienta de esa respuesta, se rechaza. En la evaluación, el copiloto no citó ningún identificador que no exista.

Evidencia: [ADR-0016](../adr/0016-guardrail-against-ungrounded-identifiers.md), [Resultados de la evaluación](../05-evaluation.md).

### 7. El curso dice que RDF no es para desarrolladores. ¿Por qué RDF?

Aquí los desarrolladores nunca escriben RDF. Los adaptadores de ingesta lo producen a partir de los archivos habituales, y el copiloto solo llega a él a través de herramientas. Lo que nos da RDF: la validación SHACL, que hace el papel de los resource shapes de OSLC, las consultas SPARQL y el vocabulario OSLC para alinearse con otras herramientas.

Evidencia: [ADR-0003](../adr/0003-graph-store-rdflib.md), [ADR-0018](../adr/0018-ontology-vocabulary-oslc-mapping.md).

### 8. ¿Qué relación tiene su trabajo con la API de SysML v2?

Analizamos la notación textual SysML v2 directamente desde los archivos. La API de SysML v2 sería simplemente otro adaptador de entrada en nuestra arquitectura: el grafo y las herramientas no cambiarían. No la construimos porque los archivos bastaban para el caso de estudio.

Evidencia: [ADR-0004](../adr/0004-sysml-v2-parsing.md).

### 9. ¿Por qué no exponer las herramientas como un servidor MCP?

Es posible y barato. Las herramientas son un puerto de nuestra arquitectura hexagonal, así que un servidor MCP sería un adaptador más delante de las mismas herramientas. Lo dejamos fuera del alcance para terminar primero la evaluación; es un paso siguiente natural.

Evidencia: [ADR-0017](../adr/0017-architectural-style-and-design-patterns.md), [ADR-0002](../adr/0002-agent-stack-github-copilot-sdk.md).

### 10. ¿Cómo puede ejecutarlo un evaluador?

Con un solo comando: Docker Compose construye, prueba y arranca el chat web. No hace falta ninguna cuenta ni clave, porque un modo de reproducción responde a partir de llamadas al modelo grabadas. Con una clave, el mismo sistema funciona con un modelo en vivo.

Evidencia: [Guía de operaciones](../operations.md), [ADR-0010](../adr/0010-llm-access-and-replay-mode.md), [ADR-0011](../adr/0011-packaging-docker-compose.md).

### 11. ¿Y la propuesta de arquitectura a partir de requisitos que pide el enunciado?

Está construida. El comando `/architecture` lee los requisitos con las herramientas, propone partes que los satisfacen y escribe un fragmento SysML v2 que debe analizarse con cero errores antes de mostrarse; no se escribe nada hasta que el ingeniero confirma. Límites: solo estructural, partes y enlaces satisfy, y nuestro modelo local de 8B no pudo producirla.

Evidencia: [Guía de usuario](../user-guide.md); paso H5 del plan; decisiones H5-T, H5-REC y T1-FG; `src/digital_thread_copilot/core/tools/propose_architecture.py`.

### 12. ¿Por qué el núcleo importa sysmlpy?

La herramienta de propuesta comprueba su fragmento con el analizador SysML v2, así que el núcleo lo usa como biblioteca de análisis, como rdflib para el grafo. Nuestra regla de dependencias solo prohíbe al núcleo importar las otras partes del proyecto, e import-linter comprueba esa regla en integración continua.

Evidencia: [ADR-0017](../adr/0017-architectural-style-and-design-patterns.md); `pyproject.toml`, sección `tool.importlinter`.

### 13. ¿Por qué el modelo nunca lee el grafo y solo llama a herramientas? ¿Fue impuesto?

Es nuestra elección y nuestra hipótesis; el enunciado pide respuestas ancladas y acciones mediante herramientas. Mediante herramientas, el modelo no puede inventar un artefacto, las consultas son exactas y repetibles, y el hilo no necesita caber en el prompt. El precio: el modelo debe elegir la herramienta correcta, y esa herramienta debe existir.

Evidencia: [Planteamiento del problema](../00-planteamiento.md), [Arquitectura](../02-architecture.md), [ADR-0016](../adr/0016-guardrail-against-ungrounded-identifiers.md).

### 14. ¿A qué llaman un copiloto?

Un asistente que trabaja junto al ingeniero, como el copiloto de un avión: responde, propone y actúa a petición, pero el ingeniero decide. El nuestro responde desde el grafo mediante herramientas, cita los identificadores de sus fuentes y no escribe nada sin confirmación.

Evidencia: [Planteamiento del problema](../00-planteamiento.md).

## Evaluación

### 15. Su hipótesis se rechaza. ¿Es un fracaso?

No, es un resultado. La precisión es 0,768 frente a un umbral de 0,90, y la exhaustividad no es significativamente mayor que la de R2. Fijamos los umbrales y la regla de decisión antes de cualquier ejecución, así que informamos del rechazo tal cual, con cada umbral y las amenazas a la validez.

Evidencia: [Resultados de la evaluación](../05-evaluation.md).

### 16. Entonces, ¿qué aporta el copiloto?

Anclaje y rapidez. Ninguno de los identificadores que cita es inventado, frente a un 81,2 % inventado por el mismo modelo con la pregunta sola, y un 1,0 % con el hilo entero en el prompt. También responde en 26 segundos frente a 67 de R2, en mediana por pregunta.

Evidencia: [Resultados de la evaluación](../05-evaluation.md), Discussion.

### 17. ¿Por qué no es significativa la diferencia con R2?

Veinte preguntas dan poca potencia estadística, y en 12 de las 20 preguntas ambas configuraciones alcanzan exactamente la misma exhaustividad, así que la prueba las descarta. El resultado no es concluyente: no es una evidencia de que no haya diferencia.

Evidencia: [Resultados de la evaluación](../05-evaluation.md), Paired test.

### 18. ¿Seguiría funcionando R2 en un proyecto real?

En nuestro caso de estudio, el hilo entero usa el 30,7 % del contexto del modelo. Por proyección, no medida, dejaría de caber a unas 3,3 veces el caso de estudio, unos 39 requisitos. El copiloto envía como máximo 1.176 tokens por llamada, sea cual sea el tamaño del hilo.

Evidencia: [Resultados de la evaluación](../05-evaluation.md), Size of the prompts.

### 19. La replicación da mejores cifras. ¿Por qué no usarla?

Porque no es la configuración con la que nos comprometimos. El proveedor eligió el modelo en cada llamada, no estaba fijado y los ajustes eran distintos. Decidimos antes de las ejecuciones que una replicación se informa aparte y nunca decide la hipótesis, así que mantuvimos esa regla.

Evidencia: [Resultados de la evaluación](../05-evaluation.md), Replication; [ADR-0015](../adr/0015-evaluation-model.md).

### 20. Ustedes mismos escribieron las preguntas y las respuestas. ¿Es justo?

Es una amenaza a la validez, y la nombramos. Para limitarla, las preguntas se congelaron con una etiqueta antes de cualquier ejecución, las revisó un miembro que no las había escrito, y las respuestas de referencia se derivan con un script a partir de los enlaces de referencia, no se escriben a mano.

Evidencia: [Resultados de la evaluación](../05-evaluation.md), Threats to validity.

### 21. ¿Cuál es la diferencia entre verificación y validación en su proyecto?

Verificación: cada requisito tiene pruebas que se ejecutan en integración continua, y la matriz de trazabilidad muestra el resultado. Validación: probamos si el sistema cumple su propósito, con la hipótesis sobre las preguntas de referencia y el escenario de extremo a extremo que vieron en la demostración.

Evidencia: [Trazabilidad](../traceability.md), [Protocolo de evaluación](../evaluation-protocol.md), [Guion de la demostración](demo-script.md).

### 22. ¿Por qué falla el copiloto en Q16 y Q20?

Las dos preguntas piden contar las pruebas de cada requisito: más de una, exactamente una. Ninguna de nuestras herramientas cuenta. El copiloto llamó a la herramienta de huecos de cobertura, que lista los requisitos sin prueba, y después dijo que no tenía ningún artefacto de apoyo, o usó mal esos identificadores. R2, con el texto entero, podía contar.

Evidencia: `eval/runs/measurement.json` (respuestas y llamadas a herramientas de Q16 y Q20, configuración C); [Resultados de la evaluación](../05-evaluation.md).

### 23. ¿Por qué no llamó a trace sobre cada requisito?

En las 60 ejecuciones del copiloto, el modelo hizo exactamente una llamada a herramienta. Nuestra instrucción le pide llamar a una herramienta antes de responder, no planificar varias llamadas, y el modelo de 8.000 millones de parámetros funcionaba con el razonamiento desactivado. Una herramienta de conteo, y después un agente autorizado a planificar varias llamadas, son nuestras primeras mejoras.

Evidencia: `eval/runs/measurement.json`; mensaje de sistema en `src/digital_thread_copilot/copilot/agent.py`; [Mejoras tras la defensa](../process/v2-after-defense.md).

### 24. ¿Detiene la salvaguarda las respuestas erróneas?

No: detiene los identificadores inventados, no los reales mal usados. En Q20 el copiloto citó GPCA-R10 y GPCA-R12 como verificados por exactamente una prueba; ambos existen, pero ninguna prueba los verificaba en el caso de estudio. La salvaguarda los dejó pasar, lo que es una de las razones por las que la precisión es 0,768.

Evidencia: [ADR-0016](../adr/0016-guardrail-against-ungrounded-identifiers.md); `eval/runs/measurement.json`.

### 25. ¿Entonces R2 es tan bueno como el copiloto?

En este caso pequeño, casi: C es mejor en cada media, pero ninguna diferencia es significativa con 20 preguntas, y con otro modelo empatan. La diferencia es la escala: R2 envía el hilo entero, el 30 % del contexto; C menos del 5 %, que no debería crecer con el hilo.

Evidencia: [Resultados de la evaluación](../05-evaluation.md), secciones "Secondary comparisons", "Size of the prompts and scaling" y "Replication".

### 26. ¿Por qué se desactivó el razonamiento? ¿No habría ayudado?

Lo decidimos después del spike del 2026-11-16: con el razonamiento activado, el modelo se saltaba una llamada a herramienta de cada tres. Y las 180 ejecuciones ya llevaban aproximadamente una noche en un ordenador. Si el razonamiento le ayudaría a planificar varias llamadas no se midió: es una mejora legítima por probar.

Evidencia: [ADR-0015](../adr/0015-evaluation-model.md), decisión del 2026-11-16; [Protocolo de evaluación](../evaluation-protocol.md), sección 3.

## Proceso y equipo

### 27. ¿Cómo usaron la IA generativa?

En dos lugares. En el proceso, para borradores, revisiones, ayuda en el cribado y propuestas de código; cada uso se lista con la forma en que un miembro lo comprobó. En el sistema, como modelo del copiloto. Las decisiones y las aprobaciones quedaron en manos de los miembros.

Evidencia: [Uso de la IA](../ai-usage.md).

### 28. ¿Quién hizo qué?

Cada bloque del plan tiene un responsable y un revisor, y cada pull request muestra su autor y una aprobación de otro miembro con una nota. En resumen: el copiloto y el estado del arte para Ferdinand, los datos, la ontología y la evaluación para Elio, el proceso, la CI y las salvaguardas para Séléné.

Evidencia: [Equipo](../team.md), [Backlog del producto](../process/backlog.md).

### 29. ¿Cómo aplicaron Scrum?

Cuatro sprints de una semana. Cada paso del plan es una issue de GitHub con una etiqueta de sprint y un milestone; cada sprint tiene una revisión y una retrospectiva. Cada cambio pasa por una pull request revisada por otro miembro, y el backlog se exporta al repositorio.

Evidencia: [Proceso](../process/index.md), [Backlog del producto](../process/backlog.md).
