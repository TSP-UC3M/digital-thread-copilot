---
status: accepted
date: 2026-12-20
decision-makers: Ferdinand Lacroix
---

<div class="v2" markdown>

# Traducciones: todas las páginas escritas a mano

## Contexto y problema

El [ADR-0009](0009-translations-scope.md) mantenía el francés y el español solo para la página de inicio y el
planteamiento del problema, para no triplicar el coste de cada cambio antes de la entrega. Después de la defensa
el proyecto ya no tiene plazo y las páginas cambian con menos frecuencia, así que los lectores de los sitios en
francés y en español pueden tener todo el sitio en su idioma. Algunas páginas no se pueden traducir a mano: las
genera un script y se comprueba que son iguales a su salida.

## Factores de decisión

- El inglés sigue siendo el idioma de referencia del repositorio.
- Una página generada debe seguir siendo igual a su generador (`--check` en la CI).
- Regla A4-T del proyecto: ningún contenido de un artículo de investigación se da a una IA.
- `docs/ai-usage.md` es un registro congelado del curso (ninguna fila nueva después de la defensa).

## Opciones consideradas

- Todas las páginas escritas a mano en francés y en español
- Todas las páginas, generadores incluidos
- Solo las páginas principales (inicio, secciones 00 a 05, guía de usuario, caso de estudio)

## Resultado de la decisión

Opción elegida: «Todas las páginas escritas a mano en francés y en español», decidida por Ferdinand Lacroix el
2026-12-20, porque da a los lectores toda la explicación del proyecto sin cambiar los generadores.

Páginas que se mantienen en inglés (los sitios en francés y en español muestran el texto en inglés,
`fallback_to_default`):

- las páginas generadas: `03-requirements.md`, `04-ontology.md`, `05-evaluation.md`, `case-study.md`,
  `traceability.md`, `verification-report.md`, `quality.md`, `process/backlog.md`, `adr/index.md`, las páginas de
  resultados generadas de `docs/evaluation/` y las páginas de referencia construidas a partir de los docstrings;
- el estado del arte (`01-state-of-the-art/`, `reading-notes/`), escrito a partir de los artículos (regla A4-T);
- `ai-usage.md`, registro congelado.

### Consecuencias

- Bueno, porque los sitios en francés y en español explican todo el proyecto.
- Bueno, porque los identificadores, los números, el código y los nombres de archivo no cambian en ningún idioma.
- Malo, porque un cambio de una página traducida cuesta tres cambios; `scripts/check_translations.py` avisa de
  una traducción más antigua que su fuente.
- Neutro: una traducción sigue el color de su fuente en inglés (una página de la versión 1 conserva los colores
  de la versión 1); solo el texto añadido para la versión 2 está en verde azulado.

### Confirmación

`python -m mkdocs build --strict` pasa con todas las páginas traducidas, y `python scripts/check_translations.py`
no avisa de ninguna traducción más antigua que su fuente.

## Pros y contras de las opciones

### Todas las páginas escritas a mano en francés y en español

- Bueno, porque: toda la explicación del proyecto en tres idiomas.
- Malo, porque: unas tres veces el coste de un cambio de estas páginas.

### Todas las páginas, generadores incluidos

- Bueno, porque: un sitio totalmente traducido.
- Malo, porque: cambian todos los generadores y sus pruebas, y las comprobaciones de las páginas generadas se
  ejecutan tres veces.

### Solo las páginas principales

- Bueno, porque: más pequeño.
- Malo, porque: el diseño, el proceso y la evaluación se quedan en inglés.

## Más información

- Sustituye al [ADR-0009](0009-translations-scope.md).

</div>
