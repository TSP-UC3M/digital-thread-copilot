# digital-thread-copilot

Un copiloto que responde a las preguntas de un ingeniero sobre un sistema a partir de sus requisitos, su modelo SysML v2 y sus pruebas, y que cita los artefactos exactos en los que se basa cada respuesta.

![El chat web responde a una pregunta sobre el sensor de flujo de una bomba de infusión: traza, artefactos citados y dibujo de los enlaces](images/web-chat-subgraph-trace.png)

*Pregunta: ¿de qué requisitos es responsable el componente GPCA-ME09? El chat enumera los enlaces seguidos y los artefactos citados, y los dibuja.*

El modelo de lenguaje nunca lee los archivos del proyecto. Llama a herramientas fijas sobre un grafo de conocimiento de los artefactos, y un identificador que ninguna herramienta devolvió se rechaza.

<div class="home-buttons" markdown>

[Ver los resultados](summary/index.md){ .md-button .md-button--primary }
[Probarlo](user-guide.md){ .md-button }
[Cómo funciona](02-architecture.md){ .md-button }

</div>

## Lo que se midió { data-search-exclude }

Versión 2, con el modelo qwen3:8b en un ordenador local:

| Preguntas | Exhaustividad | Precisión | Hipótesis |
| --- | --- | --- | --- |
| 20 preguntas congeladas, bomba de infusión de 12 requisitos | 1,000 | 0,976 | Aceptada |
| 20 preguntas, la misma bomba ampliada a 60 requisitos | 0,907 | 0,927 | Aceptada |
| 10 preguntas held-out, no usadas para ajustar la versión 2 | 0,833 | 0,906 | **No aceptada** |

La exhaustividad (recall) es la parte de los artefactos esperados que la respuesta cita; la precisión es la parte de los artefactos citados que son correctos. Las 20 preguntas congeladas también sirvieron para corregir el agente, así que sus cifras pueden ser optimistas. Las preguntas held-out son pocas, y todo trata de una sola bomba de infusión: [cómo leer las cifras](summary/index.md#como-leer-las-cifras).

La [versión 3](summary/v3.md) prueba el copiloto en otro dominio, en un proyecto mucho mayor y con dos modelos de lenguaje. Sus ejecuciones están en curso y todavía no hay resultados.

## El proyecto

Ferdinand Lacroix, Elio Bonnenfant y Séléné Colle Conte construyeron la versión 1 para la asignatura Digitalización de Ingeniería de Sistemas Complejos, UC3M (2026-2027), y la defendieron el 2026-12-10. <span id="hipotesis"></span><span id="objetivo-general"></span><span id="equipo"></span>La hipótesis y los objetivos están en el [planteamiento](00-planteamiento.md).

## Colores del sitio { data-search-exclude }

!!! v2-legend "Versión 2"
    Lo que la versión 2 añadió tras la defensa está en <span class="v2">verde azulado (teal)</span>: una página entera y su entrada del menú, con la marca <span class="md-status md-status--v2" title="Añadido tras la defensa (versión 2)"></span>, o un texto en una página anterior. Ver [lo que cambia](process/v2-after-defense.md).

!!! v3-legend "Versión 3 en construcción"
    La versión 3 hace lo mismo en <span class="v3">burdeos</span>. Todo lo demás es el contenido entregado para la defensa, salvo esta página de inicio, la vista general del [Resumen](summary/index.md) y la primera página de cada sección del menú, que cubren las tres versiones.

!!! note "Idiomas"
    Todas las páginas escritas a mano están traducidas. Las páginas generadas, el estado del arte y el uso de la IA se muestran en inglés, que es la versión de referencia ([ADR-0019](adr/0019-translations-every-hand-written-page.md)).
