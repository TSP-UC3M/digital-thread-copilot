# Arquitectura

!!! v3-legend "Leer primero: lo que existe hoy"
    Esta página se escribió en noviembre de 2026, antes de la mayor parte del código, y su texto se conserva. Desde entonces:

    - todos los componentes de abajo se construyeron, **salvo `export`**: los requisitos no se exportan a ReqIF 1.2, y el archivo `requirements.reqif` no existe;
    - las tres extensiones anunciadas «solo si hay tiempo» se construyeron: reingesta en cada cambio, fragmentos SysML v2 e informes de trazabilidad, dibujo del subgrafo consultado;
    - la bomba tiene un modelo de referencia ejecutable, y la herramienta `test_results` ejecuta en él los casos de prueba;
    - el agente tiene ocho herramientas de lectura (`search`, `trace`, `impact`, `test_results`, `coverage_gaps`, `coverage_matrix`, `list_artifacts`, `query_graph`). Otras tres redactan un borrador o un informe, y `change_review` responde al comando `/review`;
    - el [ADR-0015](adr/0015-evaluation-model.md), marcado abajo como propuesto, está aceptado.

    El código tal como es ahora se describe en la [referencia](reference/index.md).

!!! note "Estado"
    Objetivos validados por el profesor en clase el 2026-11-19, con la petición de nombrar la arquitectura, los patrones de diseño, la ontología y el formato de cada artefacto: esta página responde a ella. Ningún componente descrito aquí está implementado todavía, salvo el esqueleto de paquetes. Los identificadores de requisitos son los del borrador de requisitos del proyecto (paso C1).

El sistema responde a las preguntas de trazabilidad, impacto y cobertura de un ingeniero dejando que un modelo de lenguaje llame a herramientas deterministas sobre un grafo de los artefactos del proyecto. El modelo nunca lee directamente los artefactos: elige herramientas, y cada identificador de una respuesta debe venir de un resultado de herramienta.

## Base de la descripción

La descripción sigue los términos de la ISO/IEC/IEEE 42010:2022 (partes interesadas, sus intereses, y una vista por grupo de intereses). Los diagramas siguen los niveles del modelo C4: contexto del sistema, contenedores, componentes, más una vista dinámica.

| Parte interesada | Interés | Vista |
| --- | --- | --- |
| Ingeniero | ¿Qué artefactos responden a mi pregunta, y puedo fiarme de ellos? | 1 Contexto, 4 Dinámica |
| Evaluador, profesorado | ¿Puedo construirlo, probarlo y ejecutarlo con un solo comando, con o sin clave de modelo? | 2 Contenedores |
| Equipo de desarrollo | ¿Dónde vive cada responsabilidad, y qué puede depender de qué? | 3 Componentes |
| Tribunal de la defensa | ¿Es visible y comprobable la afirmación de trazabilidad? | 4 Dinámica, matriz de verificación |

## Estilo y patrones de diseño

Arquitectura hexagonal (puertos y adaptadores): el grafo y las herramientas son el núcleo; los formatos, el proveedor del modelo y la interfaz son adaptadores en el borde. Decisión, opciones y referencias: [ADR-0017](adr/0017-architectural-style-and-design-patterns.md).

| Patrón | Dónde se aplica | Paquete |
| --- | --- | --- |
| Hexagonal (puertos y adaptadores) | Todo el sistema; el núcleo define los puertos | todos |
| Pipes and Filters | Ingesta: leer, convertir a RDF, validar con SHACL, cargar | `ingest` |
| Adapter | Un adaptador por formato de entrada, ReqIF 1.2 de salida | `ingest`, `export` |
| Repository | Las herramientas leen el grafo a través de un único objeto que ejecuta las consultas SPARQL | `core` |
| ReAct | Bucle del agente sobre el GitHub Copilot SDK: razonar, llamar a una herramienta, leer, responder | `copilot` |
| Chain of Responsibility | Validadores de una respuesta antes de mostrarla | `copilot` |
| Command | Acciones de escritura: confirmadas por el ingeniero, luego ejecutadas y registradas | `copilot` |
| Strategy | Proveedor del modelo por configuración: real o reproducción | `llm` |

Regla de dependencias, impuesta en la CI por un contrato de import-linter desde el primer código del bloque G: `core` no importa nada del proyecto; `ingest`, `export` y `copilot` importan `core`; `llm` y `ui` importan `copilot`.

## Vista 1: contexto del sistema (C4 nivel 1)

```mermaid
flowchart LR
    engineer([Ingeniero])
    evaluator([Evaluador])
    system[digital-thread-copilot<br/>responde preguntas sobre el hilo digital<br/>con los identificadores de los artefactos citados]
    repo[(Repositorio de ingeniería:<br/>requisitos, modelo SysML v2,<br/>casos de prueba, ontología)]
    llm[[Proveedor de LLM<br/>elegido por configuración]]
    engineer -- pregunta, confirmaciones --> system
    system -- respuesta con identificadores --> engineer
    system -- lee los artefactos, escribe los borradores confirmados --> repo
    system -- prompts y resultados de herramientas --> llm
    evaluator -- un comando: construir, probar, ejecutar --> system
```

El repositorio de ingeniería es la fuente de verdad. El proveedor de LLM está fuera del sistema y se elige con variables de entorno ([ADR-0010](adr/0010-llm-access-and-replay-mode.md)); sin credencial, el proveedor de reproducción sirve respuestas grabadas para las pruebas y la demostración.

## Vista 2: contenedores (C4 nivel 2)

```mermaid
flowchart TB
    engineer([Ingeniero, navegador web])
    subgraph compose [Servicio Docker Compose: copilot]
        app[Aplicación copiloto<br/>Python 3.12, servidor Chainlit<br/>paquetes ui, copilot, llm, core, ingest, export]
        rdf[(Grafo RDF<br/>rdflib, en memoria)]
    end
    files[(Archivos del repositorio<br/>YAML, SysML v2, Turtle)]
    llm[[Proveedor de LLM<br/>modelo real o archivos de reproducción]]
    ci[GitHub Actions<br/>lint, pruebas, matriz de verificación,<br/>documentación]
    engineer -- HTTP, chat web --> app
    app -- construye al arrancar --> rdf
    app <-- lee al arrancar, escribe los borradores confirmados --> files
    app -- HTTPS o reproducción --> llm
    ci -- ejecuta las pruebas y la reproducción --> app
```

| Contenedor | Tecnología | Registros de decisión |
| --- | --- | --- |
| Aplicación copiloto | Python 3.12, Chainlit (versión fijada), un solo proceso | [ADR-0007](adr/0007-user-interface-chat-framework.md), [ADR-0011](adr/0011-packaging-docker-compose.md) |
| Grafo RDF | rdflib, en memoria, reconstruido a partir de los archivos al arrancar | [ADR-0003](adr/0003-graph-store-rdflib.md) |
| Archivos del repositorio | YAML, notación textual SysML v2, Turtle | [ADR-0004](adr/0004-sysml-v2-parsing.md), [ADR-0005](adr/0005-requirements-format.md) |
| Proveedor de LLM | Modelo real a través del GitHub Copilot SDK, o respuestas grabadas | [ADR-0002](adr/0002-agent-stack-github-copilot-sdk.md), [ADR-0010](adr/0010-llm-access-and-replay-mode.md) |
| Integración continua | GitHub Actions | [ADR-0013](adr/0013-code-quality-tools.md) |

## Vista 3: componentes (C4 nivel 3)

```mermaid
flowchart LR
    subgraph adapters_in [Adaptadores conductores]
        ui[ui<br/>manejadores Chainlit]
    end
    subgraph app [Aplicación]
        agent[copilot.agent<br/>bucle ReAct, Copilot SDK]
        guard[copilot.guardrail<br/>cadena de validadores]
        commands[copilot.commands<br/>escrituras confirmadas y registradas]
    end
    subgraph core [Núcleo]
        tools[core.tools<br/>búsqueda, traza, impacto,<br/>huecos de cobertura, ejecución de pruebas,<br/>borrador de caso de prueba]
        repo_obj[core.graph<br/>repository, SPARQL]
    end
    subgraph adapters_out [Adaptadores conducidos]
        ingest[ingest<br/>leer, convertir, validar, cargar]
        export[export<br/>ReqIF 1.2]
        llm[llm<br/>proveedor real o de reproducción]
    end
    ui --> agent
    agent --> tools
    agent --> guard
    agent --> commands
    agent --> llm
    commands --> tools
    tools --> repo_obj
    ingest --> repo_obj
    export --> repo_obj
```

Desde la versión 2, el agente tiene seis herramientas por defecto: las cinco herramientas del paso H1 (búsqueda, traza, impacto, resultados de prueba, huecos de cobertura) y `coverage_matrix` (pasos A2 y A3 del plan). Las herramientas de generación (`draft_test_case`, `traceability_report`, `propose_architecture`) y la herramienta de revisión de cambios `change_review` (paso X4 del plan) solo las añade su propio perfil de agente.
{ .v2 }

| Componente | Responsabilidad | Patrón | Registros de decisión | Pasos del plan |
| --- | --- | --- | --- | --- |
| `ingest` | Lee cada formato de artefacto y carga los nodos y los enlaces en el grafo; falla ante una entrada mal formada o una violación SHACL | Pipes and Filters, Adapter | [ADR-0004](adr/0004-sysml-v2-parsing.md), [ADR-0005](adr/0005-requirements-format.md) | G1 a G3 |
| `core.graph` | Contiene el hilo digital; el único código que ejecuta SPARQL | Repository | [ADR-0003](adr/0003-graph-store-rdflib.md) | E1, E2 |
| `core.tools` | Funciones deterministas con un JSON Schema declarado; la única forma que tiene el agente de leer o de actuar | | [ADR-0002](adr/0002-agent-stack-github-copilot-sdk.md) | H1, H4 |
| `copilot.agent` | Envía la pregunta al modelo con los esquemas de las herramientas, ejecuta las llamadas a herramientas, devuelve un borrador de respuesta | ReAct | [ADR-0002](adr/0002-agent-stack-github-copilot-sdk.md) | H2, H6 |
| `copilot.guardrail` | Bloquea una respuesta cuyos identificadores no están en los resultados de herramientas del turno | Chain of Responsibility | [ADR-0016](adr/0016-guardrail-against-ungrounded-identifiers.md) | H3 |
| `copilot.commands` | Muestra cada escritura al ingeniero, la ejecuta tras la confirmación, la registra | Command | [ADR-0017](adr/0017-architectural-style-and-design-patterns.md) | H3, H4 |
| `llm` | Proveedor real o reproducción de respuestas grabadas, elegido con variables de entorno | Strategy | [ADR-0010](adr/0010-llm-access-and-replay-mode.md) | H7 |
| `ui` | Chat: pregunta de entrada, pasos del agente y respuesta fundamentada de salida; sin lógica | Adapter | [ADR-0007](adr/0007-user-interface-chat-framework.md) | H8 |
| `export` | Escribe los requisitos en ReqIF 1.2 | Adapter | [ADR-0005](adr/0005-requirements-format.md) | D2 |
| Banco de evaluación (`eval/`) | Ejecuta las preguntas de referencia en las tres configuraciones y calcula las métricas | | [ADR-0008](adr/0008-manual-baseline-design.md), [ADR-0015](adr/0015-evaluation-model.md) (propuesto) | I1, I2 |

## Vista 4: vista dinámica de una consulta

Pregunta tomada del enunciado del proyecto: «¿qué pruebas se ven afectadas por este cambio?»

```mermaid
sequenceDiagram
    actor E as Ingeniero
    participant UI as ui (Chainlit)
    participant A as copilot.agent
    participant L as proveedor llm
    participant T as core.tools
    participant G as core.graph
    participant R as copilot.guardrail
    E->>UI: ¿Qué pruebas se ven afectadas si cambia el requisito GPCA-R03?
    UI->>A: pregunta
    A->>L: pregunta y esquemas de las herramientas
    L-->>A: llamada impact(artifact = GPCA-R03)
    A->>T: impact(GPCA-R03)
    T->>G: recorrido SPARQL de los enlaces satisfies, verifies y dependsOn
    G-->>T: elementos de modelo y casos de prueba
    T-->>A: lista de identificadores con sus enlaces
    A-->>UI: paso "impact" con su entrada y su salida
    A->>L: resultado de herramienta
    L-->>A: borrador de respuesta que cita identificadores
    A->>R: borrador de respuesta y resultados de herramientas del turno
    alt cada identificador citado está en los resultados de herramientas
        R-->>UI: respuesta
    else un identificador no está respaldado
        R-->>UI: "ningún artefacto lo respalda" (tras un reintento)
    end
    UI-->>E: respuesta con identificadores
```

El identificador `GPCA-R03` es un ejemplo del borrador del paso D2.

## Formatos y archivos

| Artefacto | Formato | Archivo en el repositorio | Registros de decisión |
| --- | --- | --- | --- |
| Requisitos del proyecto | YAML, validado con JSON Schema (draft-07) | `requirements/requirements.yaml` | [ADR-0005](adr/0005-requirements-format.md) |
| Requisitos del caso de estudio | YAML, validado con JSON Schema (draft-07); exportación ReqIF 1.2 (OMG) | `data/gpca/requirements.yaml`, exportación `data/gpca/requirements.reqif` | [ADR-0005](adr/0005-requirements-format.md) |
| Modelo del sistema | Notación textual SysML v2 (OMG) | `data/gpca/model/gpca.sysml` | [ADR-0004](adr/0004-sysml-v2-parsing.md) |
| Casos de prueba del caso de estudio | YAML (given, when, then), validado con JSON Schema | `data/gpca/tests/test-cases.yaml` | [ADR-0005](adr/0005-requirements-format.md), [ADR-0006](adr/0006-test-execution-target.md) |
| Resultados de prueba | JUnit XML, grabados (decisión D4-RES) | `data/gpca/tests/results/` | [ADR-0006](adr/0006-test-execution-target.md) |
| Trazas de referencia | CSV | `data/gpca/gold-links.csv` | |
| Ontología | OWL 2, Turtle | `ontology/digital-thread.ttl` | [ADR-0003](adr/0003-graph-store-rdflib.md) |
| Reglas de integridad | SHACL (W3C), Turtle | `shapes/digital-thread-shapes.ttl` | [ADR-0003](adr/0003-graph-store-rdflib.md) |
| Consultas | SPARQL 1.1 | `ontology/competency-questions/cq01.rq` a `cq05.rq`<span class="v2">; `cq06.rq` a `cq10.rq` desde la versión 2</span> | [ADR-0003](adr/0003-graph-store-rdflib.md) |
| Interfaces de las herramientas | JSON Schema, uno por herramienta | `src/digital_thread_copilot/core/tools/` | [ADR-0002](adr/0002-agent-stack-github-copilot-sdk.md) |
| Matriz de verificación | Markdown y CSV, en los cuatro bloques de la matriz del curso | `reports/vcrm.md`, `reports/vcrm.csv` (generados en la CI) | |
| Registros de decisión | MADR 4.0.0 | `docs/adr/` | [ADR-0000](adr/0000-use-madr.md) |

## Grafo de conocimiento y ontología

| Pregunta | Respuesta |
| --- | --- |
| ¿Qué modela? | El hilo digital de un sistema: las clases Requirement, ModelElement (con PartDefinition y PortDefinition), TestCase y TestResult, todas subclases de Artifact y disjuntas dos a dos; las relaciones satisfies (elemento de modelo hacia requisito), verifies (caso de prueba hacia requisito), dependsOn (artefacto hacia artefacto, seguida con una ruta de propiedades para el impacto) y reportsOn (resultado de prueba hacia caso de prueba). El identificador, el título, el texto y la fuente vienen de los términos Dublin Core (`dcterms`). |
| ¿En qué lenguaje? | OWL 2, escrito en Turtle. Los términos están alineados con OSLC Requirements Management 2.1 y Quality Management 2.1 (por ejemplo, verifies es una subpropiedad de `oslc_qm:validatesRequirement`), y cada término lleva el nombre de la metaclase SysML v2 de la que viene. Reglas de integridad en SHACL: 5 node shapes. |
| ¿En qué archivo? | `ontology/digital-thread.ttl` (espacio de nombres `https://tsp-uc3m.github.io/digital-thread-copilot/ontology#`, prefijo `dtc`), `shapes/digital-thread-shapes.ttl` y sus datos negativos, `ontology/competency-questions/` (5 consultas SPARQL a las que la ontología debe responder, plan alternativo E<span class="v2">; 10 desde la versión 2, CQ06 a CQ10 añadidas</span>). La página `docs/04-ontology.md` se genera a partir del archivo de la ontología. |
| ¿Con qué herramientas? | rdflib (grafo y SPARQL 1.1), pySHACL (validación), en la cadena de ingesta y en la CI. |
| Métodos de verificación | VerificationMethod, una clase cerrada de cuatro individuos (Inspection, Analysis, Demonstration, Test, los métodos de la matriz de verificación y de la biblioteca SysML v2 `VerificationCases::VerificationMethodKind`), y la propiedad hasVerificationMethod de un requisito hacia como mucho un método, comprobada con SHACL. En el borrador del paso E1 desde el 2026-11-21. |

## Componentes y requisitos

Matriz provisional, a regenerar a partir de `requirements/requirements.yaml` una vez que el paso C1 esté en el repositorio (el paso F7 genera la página de trazabilidad completa).

| Requisito | ingest | core.graph | core.tools | copilot.agent | copilot.guardrail | copilot.commands | llm | ui | eval |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FR-ING-01 a FR-ING-03, ingesta de los 3 tipos de artefactos | x | x | | | | | | | |
| FR-KG-01, FR-KG-02, grafo y validación SHACL | x | x | | | | | | | |
| FR-TOOL-01 a FR-TOOL-05, herramientas deterministas | | x | x | | | | | | |
| FR-AGT-01, FR-AGT-02, respuestas con identificadores citados | | | x | x | | | x | | |
| FR-GEN-01 y FR-GEN-04, borrador de caso de prueba validado antes de proponerlo | | | x | x | | x | | | |
| FR-GRD-01 a FR-GRD-04 y NFR-SEC-02, respuestas fundamentadas, escrituras confirmadas y registradas | | | | x | x | x | | | |
| FR-UI-01, chat web | | | | | | | | x | |
| FR-EVAL-01 y NFR-OPS-02, métricas calculadas automáticamente | | x | | x | | | x | | x |
| NFR-OPS-03, demostración sin credencial | | | | | | | x | | |

Extensiones fuera del alcance comprometido, construidas solo si hay tiempo: reingesta en cada cambio (FR-ING-04), generación de fragmentos SysML v2 y de informes de trazabilidad (FR-GEN-02, FR-GEN-03), vista del subgrafo consultado y de la traza de extremo a extremo (FR-UI-02).

## Reglas de diseño

1. El repositorio es la única fuente de verdad: el grafo se reconstruye a partir de los archivos y nunca se edita a mano.
2. El modelo solo llega a los artefactos a través de herramientas; el agente está limitado a nuestras herramientas por una lista de permitidas.
3. Las herramientas de lectura y los comandos de escritura están separados; una escritura necesita la confirmación del ingeniero y deja una entrada en el registro.
4. Cada respuesta cita identificadores de artefactos que existen en el grafo, o dice que ningún artefacto la respalda.
5. El mismo agente se ejecuta con cero herramientas como configuración de referencia de la evaluación (ver el protocolo de evaluación).
6. El modelo, el proveedor, el punto de acceso y la clave son variables de entorno.
7. Las dependencias apuntan al núcleo: la regla de dependencias anterior se comprueba en la CI, y la interfaz no contiene lógica.

## Límites conocidos

- Solo se analiza el subconjunto de SysML v2 que usa el caso de estudio. La ingesta conserva las definiciones de parts, las relaciones satisfy y las dependencias (plan alternativo G, T1-FG), <span class="v2">y desde la versión 2 las definiciones de puertos, los puertos de cada definición de part y los usos de requisitos (paso X16 del plan); las herramientas siguen listando solo las definiciones de parts como elementos de modelo</span>, y el analizador sysmlpy 0.106.1 solo da los nombres cortos de las parts a través de su árbol gramatical.
- El grafo vive en memoria: no se afirma nada sobre modelos grandes.
- No hay modelo ejecutable de la bomba (plan alternativo del disparador D, decisión D4-RES): los resultados de los casos de prueba del caso de estudio se graban en JUnit XML como omitidos (skipped), se ingieren como no ejecutados con su motivo (decisión G3-SKIP), y la herramienta de ejecución de pruebas los devuelve tal como se grabaron.
- Las instrucciones propias del agente vienen con el SDK y no se pueden sustituir por completo; su efecto forma parte de lo que mide la evaluación.
- Chainlit lo mantiene la comunidad desde mayo de 2025; la versión está fijada y la capa de interfaz se mantiene fina para poder sustituirla ([ADR-0007](adr/0007-user-interface-chat-framework.md)).
