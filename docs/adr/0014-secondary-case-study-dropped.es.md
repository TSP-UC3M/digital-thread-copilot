---
status: accepted
date: 2026-11-15
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Caso de estudio secundario descartado

## Contexto y problema

El planteamiento del problema mantenía el Simple Vehicle Model de la especificación SysML v2 como segundo caso de estudio opcional, para comprobar la portabilidad.

## Factores de decisión

- El alcance reducido no tiene horas de reserva.
- El caso de estudio principal no debe depender del secundario.

## Opciones consideradas

- Mantenerlo como opcional
- Descartarlo ahora

## Resultado de la decisión

Opción elegida: «Descartarlo ahora», porque las 4 h no están disponibles en el alcance reducido, y el modelo de la bomba lo escribe el equipo en cualquier caso: los artefactos GPCA publicados son modelos AADL, Simulink/Stateflow y UPPAAL, y no encontramos ningún modelo SysML v2 entre ellos.

### Consecuencias

- Bueno, porque el esfuerzo va a un único hilo digital completo.
- Malo, porque no se muestra la portabilidad a un segundo sistema; se indica como una amenaza a la validez.

### Confirmación

El planteamiento del problema deja de mencionar el caso de estudio secundario una vez finalizado (paso A6). Este registro se acepta cuando los responsables de la decisión aprueban la pull request que lo añade.

## Pros y contras de las opciones

### Mantenerlo como opcional

- Bueno, porque: muestra la portabilidad si queda tiempo.
- Malo, porque: es poco probable que haya 4 h disponibles.

### Descartarlo ahora

- Bueno, porque: elimina una distracción; una frase que cambiar en el planteamiento del problema.
- Malo, porque: sin comprobación de la portabilidad.

## Más información

- Identificador de la decisión en el plan del proyecto: T15. Decidida por Ferdinand Lacroix el 2026-11-15 a partir de las opciones anteriores, que se prepararon con un asistente de IA (ver [Uso de la IA](../ai-usage.md)).
- Requisitos afectados: ninguno (decisión de alcance, objetivo OE5). Los identificadores son los de los requisitos del proyecto v3 de la Practica 1; se actualizan en el paso C1.
- La ausencia de un modelo SysML v2 en los artefactos GPCA queda registrada, con las páginas visitadas, en el fichero de procedencia (paso D1).
