# digital-thread-copilot

Copiloto de ingeniería basado en IA generativa que consulta y actúa sobre el hilo digital de un sistema (requisitos, modelo SysML v2 y pruebas) representado como grafo de conocimiento.

!!! v2-legend "Versión 2"
    El proyecto se entregó y defendió como versión 1.0.0. Después se construyó una versión 2 a partir de ella, publicada como 2.0.0. Para que el contenido entregado siga siendo reconocible, todo lo añadido para la versión 2 se muestra en <span class="v2">verde azulado (teal)</span>:

    - una página añadida para la versión 2 tiene su título, su barra de cabecera y su entrada del menú en verde azulado, con la marca <span class="md-status md-status--v2" title="Añadido tras la defensa (versión 2)"></span> al lado;
    - una sección del menú en verde azulado contiene solo páginas de la versión 2;
    - en una página anterior, un párrafo, un título o una celda en verde azulado se añadió para la versión 2.

    Todo lo demás es el contenido entregado para la defensa. Lo que cambia la versión 2 se enumera en [Mejoras tras la defensa](process/v2-after-defense.md), y sus medidas están en [Resultados de la versión 2](evaluation/v2-results.md).

!!! v3-legend "Versión 3 en construcción"
    La versión 3 sigue la misma convención en <span class="v3">burdeos</span>: una página nueva está entera en burdeos, con su entrada del menú, y un texto añadido a una página anterior está en burdeos. Las tres versiones se resumen en el [Resumen](summary/index.md), donde cada página tiene el color de la versión que describe.

## Hipótesis

Si las preguntas de trazabilidad, impacto y cobertura sobre un hilo digital se responden con un copiloto LLM limitado a herramientas deterministas sobre un grafo de conocimiento de los artefactos, entonces sus respuestas citan los artefactos correctos con una exhaustividad (recall) y una precisión de al menos 0,90 y una tasa de alucinación de como máximo el 5 %, y con una exhaustividad significativamente mayor que la del mismo LLM con todos los artefactos como texto en su contexto, sin grafo ni herramientas (prueba pareada sobre las mismas preguntas, p < 0,05).

## Objetivo general

Desarrollar un copiloto de ingeniería basado en IA generativa que consulte y actúe sobre un hilo digital representado como grafo de conocimiento, para que las preguntas de trazabilidad e impacto se respondan de forma rápida, exhaustiva y fundamentada en los artefactos del proyecto.

Ver el [planteamiento](00-planteamiento.md) completo.

## Equipo

Ferdinand Lacroix, Elio Bonnenfant, Séléné Colle Conte. Asignatura: Digitalización de Ingeniería de Sistemas Complejos, UC3M (2026-2027).

!!! note "Idiomas"
    Todas las páginas escritas a mano están traducidas. Las páginas generadas, el estado del arte y el uso de la IA se muestran en inglés, que es la versión de referencia ([ADR-0019](adr/0019-translations-every-hand-written-page.md)).
