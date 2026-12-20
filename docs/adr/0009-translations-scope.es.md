---
status: superseded by ADR-0019
date: 2026-11-15
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Traducciones: solo la portada y el planteamiento del problema

## Contexto y problema

El sitio existe en inglés, francés y español para las primeras páginas. Cada cambio de una página traducida cuesta tres ediciones, y se esperan unas 11 páginas.

## Factores de decisión

- El inglés es el idioma de referencia del repositorio.
- Las traducciones terminadas no deben tirarse.

## Opciones consideradas

- Cada página en 3 idiomas
- Solo la portada y el planteamiento del problema, congelados en la etiqueta `v0.1-planteamiento`
- Eliminar las traducciones

## Resultado de la decisión

Opción elegida: «Solo la portada y el planteamiento del problema, congelados en la etiqueta `v0.1-planteamiento`», porque conserva las traducciones existentes sin triplicar el coste de las páginas que vendrán.

### Consecuencias

- Bueno, porque la comprobación de frescura de las traducciones sigue teniendo sentido en dos páginas.
- Malo, porque los lectores de los sitios en francés y en español vuelven al inglés para las demás páginas.

### Confirmación

`python scripts/check_translations.py --strict` termina con código 0; no existe ningún fichero traducido para las páginas posteriores. Este registro se acepta cuando los responsables de la decisión aprueban la pull request que lo añade.

## Pros y contras de las opciones

### Cada página en 3 idiomas

- Bueno, porque: sitio coherente.
- Malo, porque: tres veces el coste de cada cambio.

### Solo la portada y el planteamiento del problema, congelados en la etiqueta `v0.1-planteamiento`

- Bueno, porque: conserva lo que existe sin coste adicional.
- Malo, porque: las páginas posteriores solo están en inglés.

### Eliminar las traducciones

- Bueno, porque: lo más simple.
- Malo, porque: tira un trabajo terminado.

## Más información

- Identificador de la decisión en el plan del proyecto: T10. Decidida por Ferdinand Lacroix el 2026-11-15 a partir de las opciones anteriores, que se prepararon con un asistente de IA (ver [Uso de la IA](../ai-usage.md)).
- Requisitos afectados: ninguno (regla de documentación del equipo). Los identificadores son los de los requisitos del proyecto v3 de la Practica 1; se actualizan en el paso C1.
- <span class="v2">Sustituido por el [ADR-0019](0019-translations-every-hand-written-page.md) el 2026-12-20: cada página escrita a mano se traduce.</span>
