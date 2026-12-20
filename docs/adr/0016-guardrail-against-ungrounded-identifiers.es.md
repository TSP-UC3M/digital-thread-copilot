---
status: accepted
date: 2026-12-03
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Salvaguarda contra respuestas que citan identificadores sin evidencia de una herramienta

## Contexto y problema

En el spike, una herramienta disponible no siempre se llamaba (1 caso de cada 3 con el razonamiento activado), y la respuesta inventaba entonces identificadores de artefactos. El objetivo OE4 exige que cada respuesta cite identificadores existentes.

## Factores de decisión

- Un identificador inventado nunca debe llegar al usuario.
- La regla no debe depender de un proveedor de modelos.
- La métrica de alucinación debe seguir midiendo el enfoque: se calcula antes y después de la salvaguarda.

## Opciones consideradas

- (a) Rechazar una respuesta que contiene identificadores cuando no se llamó a ninguna herramienta en el turno
- (b) Rechazar una respuesta salvo que cada identificador que cita aparezca en los resultados de herramientas del mismo turno
- (c) Forzar una llamada a herramienta mediante la API del modelo
- (d) Si se rechaza, reintentar una vez con una instrucción explícita y después devolver la respuesta fija «ningún artefacto que lo respalde»

## Resultado de la decisión

Opción elegida: (b) combinada con (d) (decisión H3-G, Ferdinand Lacroix, 2026-12-02). Una respuesta solo se acepta si cada identificador que cita aparece en los resultados de las herramientas llamadas en el mismo turno; si no, se pregunta al agente una vez más, con una instrucción que nombra los identificadores rechazados, y si esa respuesta también se rechaza se devuelve la respuesta fija «No supporting artifact found.». Una respuesta también debe citar al menos un identificador o ser la respuesta fija (FR-AGT-02), así que una pregunta fuera de alcance termina con la respuesta fija (FR-GRD-03). (a) sola no se mantiene porque deja pasar un identificador inventado junto a una llamada real a una herramienta; (c) se excluye porque el endpoint local no tiene `tool_choice`.

Las comprobaciones son una cadena de validadores (Chain of Responsibility, [ADR-0017](0017-architectural-style-and-design-patterns.md)) en `copilot.guardrail`: una respuesta cita un identificador, y después cada identificador citado está en los resultados de herramientas correctos de su turno. Un identificador devuelto por una herramienta existe en el grafo, así que la cadena también hace cumplir FR-GRD-01. La confirmación de escritura no está en esta cadena: es el patrón Command de `copilot.commands`.

### Consecuencias

- Bueno, porque un identificador que ninguna herramienta devolvió en el turno nunca llega al usuario, sea cual sea el proveedor del modelo.
- Bueno, porque se guarda la respuesta en bruto de cada turno, así que la evaluación lee la precisión y la tasa de alucinación antes de la salvaguarda y las presenta después de ella.
- Malo, porque una respuesta rechazada cuesta una llamada más al modelo; una pregunta sin ningún artefacto que la respalde siempre cuesta dos.
- Malo, porque un identificador que el usuario escribió en la pregunta y el modelo repite se rechaza cuando ninguna herramienta lo devolvió en el turno.
- La salvaguarda solo se aplica al copiloto: las configuraciones de referencia de la evaluación no tienen herramientas, así que sus respuestas se miden en bruto.

### Confirmación

Bajo el disparador H (decisión H3-T), se escriben 3 de las 5 pruebas del paso H3: se bloquea una respuesta que cita un identificador inexistente (FR-GRD-01), sin confirmación el repositorio no cambia (FR-GRD-02), y una pregunta fuera de alcance recibe la respuesta fija (FR-GRD-03). FR-GRD-04 y NFR-SEC-02 quedan como marcadores (En curso en la matriz de verificación). La prueba funcional de humo comprueba que las 5 respuestas grabadas del paso H2 pasan la salvaguarda en el primer turno.

## Pros y contras de las opciones

### (a) Rechazar una respuesta que contiene identificadores cuando no se llamó a ninguna herramienta en el turno

- Bueno, porque: simple.
- Malo, porque: deja pasar un identificador inventado junto a una llamada real a una herramienta.

### (b) Rechazar una respuesta salvo que cada identificador que cita aparezca en los resultados de herramientas del mismo turno

- Bueno, porque: cubre (a) y las invenciones parciales.
- Malo, porque: necesita una extracción fiable de los identificadores de la respuesta.

### (c) Forzar una llamada a herramienta mediante la API del modelo

- Bueno, porque: sin comprobación posterior.
- Malo, porque: no es portable: el endpoint local usado en el spike no admite `tool_choice`.

### (d) Si se rechaza, reintentar una vez con una instrucción explícita y después devolver la respuesta fija «ningún artefacto que lo respalde»

- Bueno, porque: recupera algunas respuestas.
- Malo, porque: una llamada más al modelo en el peor caso.

## Más información

- Identificador de la decisión en el plan del proyecto: H3-G. Presentada al equipo el 2026-11-16; decidida el 2026-12-02; estado pasado a aceptado en la pull request del paso H3.
- Requisitos afectados: FR-GRD-01 a FR-GRD-04, NFR-SEC-02. Los identificadores son los de los requisitos del proyecto v3 de la Practica 1; se actualizan en el paso C1.
