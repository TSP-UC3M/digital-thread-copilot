---
status: accepted
date: 2026-11-15
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Análisis de SysML v2: analizador Python existente, versión fijada

## Contexto y problema

El modelo lógico de la bomba de infusión lo escribe el equipo en la notación textual SysML v2 (paso D3). La ingesta necesita sus parts, sus puertos, sus usos de requisitos y sus relaciones satisfy; los fragmentos generados deben comprobarse con un analizador.

## Factores de decisión

- El archivo del modelo es la fuente de verdad.
- El empaquetado debe seguir siendo ligero (un comando, máquina limpia).
- Un subconjunto del lenguaje basta para el caso de estudio.

## Opciones consideradas

- Pilot Implementation oficial (Java)
- Analizador Python existente para el subconjunto usado, versión fijada
- Exportación estructurada del modelo escrita a mano

## Resultado de la decisión

Opción elegida: «Analizador Python existente para el subconjunto usado, versión fijada», porque existen analizadores Python mantenidos y el caso de estudio usa un subconjunto pequeño; una prueba de 30 minutos al principio del paso D3 decide cuál (`sysmlpy`, luego `tree-sitter-sysml`): se supera si la herramienta lee nuestro modelo y devuelve las parts, los puertos, los requisitos y las relaciones satisfy.

### Consecuencias

- Bueno, porque la ingesta y la validación de los fragmentos generados usan el mismo analizador, en Python.
- Malo, porque solo se admite el subconjunto que usamos; la página de la arquitectura lo indica.

### Confirmación

El modelo del paso D3 se analiza con 0 errores en la CI. Si la prueba falla con ambos analizadores: plan alternativo con la tercera opción, con una prueba que compara el archivo del modelo y su exportación. Este registro se acepta cuando los responsables de la decisión aprueban la pull request que lo añade.

### Actualización del 2026-11-29: resultado de la prueba

La prueba la hizo Ferdinand Lacroix el 2026-11-29 (Windows, Python 3.12) sobre el borrador del modelo, con un
script escrito por un asistente de IA (decisión T5-TRIAL del registro de trabajo). sysmlpy 0.106.1 leyó el
modelo sin errores de sintaxis, y su texto regenerado contiene las mismas cantidades (14 definiciones de part, 4 de puerto y 12
de requisito, 23 satisfy, 16 dependencias): la prueba se supera, y sysmlpy queda fijado (#101).
tree-sitter-sysml 0.1.0 no se probó más: no tiene paquete para Windows y necesita las Microsoft C++
Build Tools. El modelo fusionado en el paso D3 (#111) contiene 24 relaciones satisfy y 17 dependencias,
tras la revisión de los enlaces de referencia.

Limitación encontrada (decisión D3-SAT): el analizador semántico de sysmlpy (`analyze()`) no resuelve una
relación satisfy cuyo destino es una cadena de features como `pump.modeController`, que es
SysML v2 válido. El modelo conserva su jerarquía; `tests/unit/test_gpca_model.py` usa el analizador solo para la
sintaxis (el modelo se analiza, un modelo roto se rechaza) y lee las relaciones satisfy y las
dependencias en el texto del modelo. Para la ingesta (paso G2), las definiciones de requisitos, los usos
y las relaciones satisfy se leen con `model.find_all(sysmlpy.Requirement)`.

## Pros y contras de las opciones

### Pilot Implementation oficial (Java)

- Bueno, porque: herramienta de referencia, lenguaje completo.
- Malo, porque: pesada de empaquetar y de automatizar; medio día en riesgo.

### Analizador Python existente para el subconjunto usado, versión fijada

- Bueno, porque: ligero; mismo lenguaje que el resto.
- Malo, porque: solo un subconjunto, a indicar como limitación.

### Exportación estructurada del modelo escrita a mano

- Bueno, porque: la más rápida.
- Malo, porque: el modelo deja de ser la única fuente; necesita una prueba de coherencia.

## Más información

- Identificador de la decisión en el plan del proyecto: T5. Decidida por Ferdinand Lacroix el 2026-11-15 a partir de las opciones anteriores, que se prepararon con un asistente de IA (ver [Uso de la IA](../ai-usage.md)).
- Requisitos afectados: FR-ING-02, FR-GEN-02, FR-GEN-04. Los identificadores son los de los requisitos del proyecto v3 de la Practica 1; se actualizan en el paso C1.
- La suposición de que estos analizadores leen nuestro subconjunto no se comprueba antes de la prueba del paso D3.
