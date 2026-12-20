---
status: accepted
date: 2026-11-15
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Pila del agente: GitHub Copilot SDK dentro del sistema

## Contexto y problema

El enunciado hace obligatoria la IA generativa y cita OpenSpec y el GitHub Copilot SDK como herramientas de referencia, «no solo prompts» (PROYECTO_FINAL.pdf, p. 4). El copiloto necesita un bucle de agente que elija y llame a nuestras herramientas deterministas. El evaluador debe poder ejecutar el sistema sin nuestras credenciales (p. 9).

## Factores de decisión

- Usar una de las dos herramientas de referencia del enunciado, para que no haga falta ninguna aprobación.
- El agente debe estar limitado a nuestras propias herramientas.
- El modelo, su proveedor y su clave se fijan por configuración, no en el código.
- El coste de las ejecuciones de la evaluación se mantiene por debajo de 2 EUR.

## Opciones consideradas

- GitHub Copilot SDK dentro del sistema
- OpenSpec solo en el proceso de desarrollo
- Ambos

## Resultado de la decisión

Opción elegida: «GitHub Copilot SDK dentro del sistema», porque es una herramienta de referencia del enunciado y el spike de viabilidad del 2026-11-16 superó sus tres condiciones de fallo: se llama a una herramienta propia con bring-your-own-key y sin cuenta de GitHub, el agente se puede limitar a nuestras herramientas con una lista de permitidas (`available_tools`, herramientas propias como `custom:<name>`), y el mismo SDK se ejecuta sin herramientas como configuración de comparación.

### Consecuencias

- Bueno, porque la pila del agente no necesita aprobación y un solo SDK sirve para el copiloto y para las configuraciones de referencia.
- Malo, porque el SDK fija partes del prompt y expone pocos parámetros de generación, así que la variabilidad entre ejecuciones debe medirse con repeticiones; una herramienta disponible no siempre se llama, lo que debe detectar la salvaguarda del ADR-0016.

### Confirmación

Las pruebas funcionales del paso H2 llaman al agente a través del SDK con herramientas registradas como `custom:<name>`; una prueba comprueba que la configuración de comparación registra 0 herramientas (paso H6). Versión fijada: `github-copilot-sdk` 1.0.34. Este registro se acepta cuando los responsables de la decisión aprueban la pull request que lo añade.

## Pros y contras de las opciones

### GitHub Copilot SDK dentro del sistema

- Bueno, porque: coincide con el planteamiento del problema; herramienta de referencia del enunciado; bring-your-own-key funciona sin cuenta de GitHub (spike H0).
- Malo, porque: las instrucciones propias del agente describen un agente de programación y cuestan unos 1550 tokens por petición; no hay parámetro de temperatura ni de semilla.

### OpenSpec solo en el proceso de desarrollo

- Bueno, porque: reutiliza la experiencia de la Practica 1.
- Malo, porque: el propio copiloto necesitaría otro framework de agentes, que tendría que aprobar el profesor.

### Ambos

- Bueno, porque: cubre por completo «proceso y/o sistema».
- Malo, porque: unas 3 h más (paso C3), no disponibles en el alcance reducido.

## Más información

- Identificador de la decisión en el plan del proyecto: T2. Decidida por Ferdinand Lacroix el 2026-11-15 a partir de las opciones anteriores, que se prepararon con un asistente de IA (ver [Uso de la IA](../ai-usage.md)).
- Requisitos afectados: FR-TOOL-01 a FR-TOOL-04, FR-GRD-01. Los identificadores son los de los requisitos del proyecto v3 de la Practica 1; se actualizan en el paso C1.
- Plan alternativo comunicado al profesor el 2026-11-15: otro framework de agentes con OpenSpec en el proceso, sujeto a su aprobación (el paso C3 pasa entonces a ser obligatorio). Confirmado tras el spike el 2026-11-16.
