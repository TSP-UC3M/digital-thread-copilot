---
status: accepted
date: 2026-11-15
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Almacén del grafo: rdflib en memoria

## Contexto y problema

El hilo digital (requisitos, elementos de modelo, casos de prueba, resultados y sus enlaces) se guarda como un grafo RDF consultado con SPARQL y comprobado con SHACL (planteamiento del problema, tabla de normas). El caso de estudio tiene unos 12 requisitos, 12 casos de prueba y un modelo pequeño.

## Factores de decisión

- Normas citadas en el enunciado: RDF, OWL, SPARQL, SHACL (PROYECTO_FINAL.pdf, p. 8).
- Ningún servicio que desplegar para el evaluador (un comando en una máquina limpia, p. 9).
- El mismo lenguaje que el resto del sistema (Python).

## Opciones consideradas

- rdflib, en memoria, cargado desde archivos
- Oxigraph, embebido
- Servidor Apache Jena Fuseki
- Grafo de propiedades Neo4j

## Resultado de la decisión

Opción elegida: «rdflib, en memoria, cargado desde archivos», porque no necesita ningún servicio y cubre SPARQL y, con pySHACL, SHACL; el tamaño del caso de estudio hace irrelevante su velocidad.

### Consecuencias

- Bueno, porque el grafo se reconstruye a partir de los archivos versionados en cada arranque, así que el repositorio sigue siendo la fuente de verdad.
- Malo, porque no se pueden medir afirmaciones de escalabilidad con este almacén; esto va a las amenazas a la validez de la evaluación.

### Confirmación

Las pruebas de ingesta del bloque G cargan el grafo con rdflib y comprueban el número de nodos y de aristas; los shapes del paso E2 se comprueban en la CI. Este registro se acepta cuando los responsables de la decisión aprueban la pull request que lo añade.

## Pros y contras de las opciones

### rdflib, en memoria, cargado desde archivos

- Bueno, porque: sin servicio; SPARQL nativo; SHACL a través de pySHACL.
- Malo, porque: lento en grafos grandes, y el caso de estudio no lo es.

### Oxigraph, embebido

- Bueno, porque: más rápido.
- Malo, porque: una dependencia más sin ganancia visible a este tamaño.

### Servidor Apache Jena Fuseki

- Bueno, porque: punto de acceso SPARQL estándar.
- Malo, porque: un contenedor más que construir, arrancar y comprobar.

### Grafo de propiedades Neo4j

- Bueno, porque: buenas herramientas visuales.
- Malo, porque: no es RDF; contradice las normas del planteamiento del problema.

## Más información

- Identificador de la decisión en el plan del proyecto: T4. Decidida por Ferdinand Lacroix el 2026-11-15 a partir de las opciones anteriores, que se prepararon con un asistente de IA (ver [Uso de la IA](../ai-usage.md)).
- Requisitos afectados: FR-ING-01 a FR-ING-03. Los identificadores son los de los requisitos del proyecto v3 de la Practica 1; se actualizan en el paso C1.
