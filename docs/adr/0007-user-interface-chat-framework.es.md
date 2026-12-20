---
status: accepted
date: 2026-11-21
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Interfaz de usuario: chat Chainlit como adaptador fino

## Contexto y problema

El objetivo OE4 pide una interfaz web; el enunciado presenta el copiloto como la interfaz del hilo digital (PROYECTO_FINAL.pdf, p. 7). La primera versión de este registro, el 2026-11-15, elegía «un framework de chat (Chainlit o Streamlit)» y dejaba el framework abierto. El 2026-11-19 el profesor pidió elecciones concretas y con nombre; el tribunal de 3 profesores clasifica los proyectos a partir de la presentación y su demostración.

## Factores de decisión

- Un chat que funcione en horas, no en días.
- Servido por el único comando de arranque.
- Debe ser posible una prueba guionizada en un navegador.
- El tribunal debe ver qué herramienta llamó el agente y qué identificadores devolvió (la promesa del proyecto es la trazabilidad).
- La pila del agente es asíncrona (el GitHub Copilot SDK se llama con `await`, ver el spike del 2026-11-16).

## Opciones consideradas

- Chainlit, como adaptador fino sobre el paquete del copiloto
- Streamlit, como adaptador fino sobre el paquete del copiloto
- Front end web a medida
- Solo línea de comandos

## Resultado de la decisión

Opción elegida: «Chainlit, como adaptador fino sobre el paquete del copiloto», porque el núcleo del producto es un agente conversacional: Chainlit muestra cada llamada a herramienta como un paso con sus entradas y salidas, transmite las respuestas en directo y ejecuta código asíncrono de forma nativa, mientras que Streamlit vuelve a ejecutar todo su script en cada mensaje y obligaría a mantener a mano la sesión del agente y el bucle de eventos. Regla de decisión registrada con la elección: Chainlit mientras el agente sea el núcleo y cualquier vista gráfica solo muestre resultados del agente; Streamlit solo si una política prohibiera las dependencias mantenidas por la comunidad o si la aplicación pasara a ser ante todo una herramienta de análisis de datos con un pequeño chat.

La interfaz es un adaptador de la arquitectura hexagonal (ADR-0017, añadido con la página de la arquitectura): el paquete `digital_thread_copilot.ui` solo contiene los handlers de Chainlit y llama al paquete del copiloto; ninguna lógica de herramientas, prompts o salvaguardas vive ahí, para que sustituir el framework cueste poco.

### Consecuencias

- Bueno, porque el esfuerzo se queda en las herramientas y la evaluación, y las llamadas a herramientas se ven en la demostración sin código adicional.
- Bueno, porque la versión está fijada y la capa es pequeña: el riesgo de mantenimiento de abajo está acotado.
- Malo, porque Chainlit lo mantiene la comunidad desde mayo de 2025 (el equipo original se retiró; los mantenedores trabajan bajo un acuerdo de mantenedor, sin garantía de Chainlit SAS).
- Malo, porque la vista del grafo y de la traza (paso H9, una extensión) es menos flexible que con un framework de aplicaciones de datos.

### Confirmación

Una prueba guionizada en un navegador hace una pregunta y lee una respuesta que contiene un identificador de artefacto (paso H8). Un contrato de import-linter en CI prohíbe cualquier import de `digital_thread_copilot.ui` desde los demás paquetes. Este registro se acepta cuando los responsables de la decisión aprueban la pull request que lo añade.

## Pros y contras de las opciones

### Chainlit, como adaptador fino sobre el paquete del copiloto

- Bueno, porque: hecho para interfaces de chat y de agentes; pasos de herramientas, transmisión en directo y código asíncrono nativos.
- Malo, porque: mantenido por la comunidad; ecosistema más pequeño.

### Streamlit, como adaptador fino sobre el paquete del copiloto

- Bueno, porque: mantenido activamente, gran comunidad, flexible para gráficos y tablas.
- Malo, porque: todo el script se vuelve a ejecutar en cada interacción; pasos del agente y llamadas asíncronas que escribir a mano.

### Front end web a medida

- Bueno, porque: control total, vista de la traza más rica.
- Malo, porque: de 2 a 3 veces el esfuerzo.

### Solo línea de comandos

- Bueno, porque: lo más barato.
- Malo, porque: débil para el voto del tribunal; contradice OE4.

## Más información

- Identificador de la decisión en el plan del proyecto: T8. Decidida por Ferdinand Lacroix el 2026-11-15 (un framework de chat) y después el 2026-11-21 (Chainlit, con la regla de decisión de arriba), a partir de las opciones anteriores, que se prepararon con un asistente de IA (ver [Uso de la IA](../ai-usage.md)).
- Versiones leídas el 2026-11-21 en PyPI: chainlit 2.12.0 (agosto de 2026, aviso de mantenimiento por la comunidad en la página), streamlit 1.67.0 (2026-11-05). La versión usada, chainlit 2.12.0, se fija en el paso H8 (pull request #138).
- Requisitos afectados: FR-UI-01, FR-UI-02.
