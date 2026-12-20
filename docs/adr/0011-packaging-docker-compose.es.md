---
status: accepted
date: 2026-11-15
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Empaquetado: Docker Compose, entorno virtual para el desarrollo

## Contexto y problema

El enunciado pide que una máquina nueva construya, pruebe, documente, despliegue y ejecute el sistema con un comando y sin ningún paso manual (PROYECTO_FINAL.pdf, p. 9).

## Factores de decisión

- El mismo resultado en la máquina del evaluador que en las nuestras.
- Los desarrolladores en Windows conservan un camino ligero.

## Opciones consideradas

- Docker Compose
- Solo entorno virtual y lanzador de tareas
- Dev container además

## Resultado de la decisión

Opción elegida: «Docker Compose», porque un contenedor es la única manera de garantizar el resultado en una máquina que no controlamos; el entorno virtual con `python scripts/dev.py` sigue siendo el camino de los desarrolladores.

### Consecuencias

- Bueno, porque un job de CI puede ensayar el recorrido del evaluador a partir de un archivo del repositorio (paso F4).
- Malo, porque el runtime de la Copilot CLI se descarga en el primer uso y debe obtenerse al construir la imagen (hallazgo del spike).

### Confirmación

El job clean-room del paso F4 está en verde; un miembro que no lo escribió repite el recorrido (paso J5). Docker Desktop funciona en la máquina de Ferdinand; la comprobación en las otras dos máquinas está pendiente. Este registro se acepta cuando los responsables de la decisión aprueban la pull request que lo añade.

## Pros y contras de las opciones

### Docker Compose

- Bueno, porque: garantía de máquina limpia; entrega sencilla.
- Malo, porque: el evaluador necesita Docker.

### Solo entorno virtual y lanzador de tareas

- Bueno, porque: más ligero.
- Malo, porque: «limpia» depende de la máquina del evaluador.

### Dev container además

- Bueno, porque: también automatiza la configuración de las herramientas.
- Malo, porque: una cosa más que mantener.

## Más información

- Identificador de la decisión en el plan del proyecto: T12. Decidida por Ferdinand Lacroix el 2026-11-15 a partir de las opciones anteriores, que se prepararon con un asistente de IA (ver [Uso de la IA](../ai-usage.md)).
- Requisitos afectados: requisito de PROYECTO_FINAL.pdf, p. 9; identificador de requisito del proyecto que añadir en el paso C1. Los identificadores son los de los requisitos del proyecto v3 de la Practica 1; se actualizan en el paso C1.
