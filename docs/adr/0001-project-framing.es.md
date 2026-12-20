---
status: proposed
date: 2026-11-16
decision-makers: Ferdinand Lacroix, Elio Bonnenfant, Séléné Colle Conte
---

# Encuadre del proyecto: alcance, criterios de la hipótesis, roles y planes alternativos

## Contexto y problema

El planteamiento del problema del 2026-10-22 ([Planteamiento del problema](../00-planteamiento.md)) promete un caso de estudio de unos 20 requisitos, 30 preguntas de referencia y un caso de estudio secundario. Una estimación del trabajo hecha el 2026-11-15 dio 148,5 h de trabajo obligatorio para una capacidad de 105 h (3 miembros, 10 h por semana, 3,5 semanas hasta la semana 14). El enunciado del curso exige un sistema verificado y validado para aprobar y pondera la verificación final con un 10 %, el voto del tribunal con un 30 %, el proceso, la calidad y el impacto con un 50 % y el rol de cada miembro con un 10 % (PROYECTO_FINAL.pdf, p. 1). La actividad 0 indica que ningún grupo empieza a desarrollar sin objetivos validados (Actividad0_Enunciado_Planteamiento.pdf, p. 2).

Las cifras de esfuerzo son estimaciones del equipo, no medidas. Se comparan con las horas dedicadas en cada revisión de sprint.

## Factores de decisión

- Entregar un sistema que funcione y esté verificado en la semana 14 antes que uno más amplio sin terminar.
- Mantener una hipótesis que se pueda aceptar o rechazar con los datos que realmente podemos recoger.
- Mantener cubierto cada criterio de evaluación.

## Opciones consideradas

| Opción | Trabajo obligatorio | Horas por miembro y semana | Efecto sobre la hipótesis |
| --- | --- | --- | --- |
| S1: alcance completo | 148,5 h | 14,1 | Sin cambios |
| S2: profundidad reducida | 125,5 h | 12,0 | Cambia la redacción; cifras de aceptación reducidas |
| S3: ajustado a 105 h | 105 h | 10,0 | Se elimina la comparación manual |

## Resultado de la decisión

Opción elegida: «S2: profundidad reducida», porque mantiene la hipótesis comprobable y la comparación manual con una carga a la que el equipo puede comprometerse, a 12 h por miembro y semana (126 h de capacidad). Con el tiempo de coordinación del líder y los pequeños pasos añadidos durante el encuadre, el trabajo obligatorio previsto es de 130,75 h: el plan supera la capacidad en 4,75 h, lo que el equipo acepta y controla con los planes alternativos fechados que se listan en Más información.

La decisión fija cuatro cosas, detalladas en Más información: el alcance, los criterios que deciden la hipótesis, los roles y los planes alternativos.

### Consecuencias

- Bueno, porque el trabajo obligatorio está cerca de la capacidad y cada criterio de evaluación conserva al menos un paso.
- Malo, porque menos preguntas y requisitos dan intervalos de confianza más anchos y una demostración más débil, y el plan no tiene margen.
- El planteamiento del problema, el README y la página de inicio todavía muestran las cifras y la hipótesis del 2026-10-22. Se actualizan cuando el profesor haya respondido.

### Confirmación

Este registro se acepta cuando Elio Bonnenfant y Séléné Colle Conte han aprobado la pull request que lo añade, que es la confirmación escrita del equipo, y cuando el profesor ha validado los objetivos (pedido por correo el 2026-11-15). Ningún desarrollo de la ingesta ni del copiloto empieza antes de esa validación. Después, el cumplimiento se comprueba en cada revisión de sprint con la tabla de planes alternativos.

## Pros y contras de las opciones

### S1: alcance completo

- Bueno, porque el planteamiento del problema del 2026-10-22 no cambia.
- Malo, porque necesita 14,1 h por miembro y semana, y el exceso recaería sobre la evaluación, el empaquetado y la defensa.

### S2: profundidad reducida

- Bueno, porque cada criterio de evaluación sigue cubierto y se mantiene la comparación manual.
- Malo, porque las cifras de aceptación del planteamiento del problema se reducen y el profesor debe validarlas de nuevo.

### S3: ajustado a 105 h

- Bueno, porque cabe en 10 h por miembro y semana.
- Malo, porque se elimina la comparación manual y la ejecución de pruebas se convierte en una consulta de resultados grabados.

## Más información

### Alcance

| Elemento | Planteamiento del problema del 2026-10-22 | Esta decisión |
| --- | --- | --- |
| Requisitos del caso de estudio (bomba de infusión GPCA) | Unos 20 | 12 |
| Casos de prueba | Un conjunto para los 20 requisitos | 12 |
| Modelo SysML v2 | Escrito por el equipo a partir de la arquitectura publicada | Sin cambios, limitado a los 12 requisitos |
| Preguntas de referencia | 30 | 20 |
| Estado del arte | Al menos 6 trabajos, 2 bases de datos | 8 trabajos, búsquedas en IEEE Xplore y Scopus; los trabajos encontrados por otros medios se cuentan aparte |
| Comparación manual | Al menos 3 participantes, 30 preguntas | 3 participantes ajenos al grupo, 10 preguntas cada uno |
| Caso de estudio secundario (Simple Vehicle Model) | Opcional | Descartado |
| Fragmentos SysML v2 e informes de trazabilidad generados, vista del subgrafo, reingesta en cada cambio | En el objetivo OE4 y en la propuesta | Extensiones, solo si hay tiempo |

### Criterios de la hipótesis

- **Criterio principal (automatizado).** En las preguntas de referencia, el copiloto alcanza una exhaustividad (recall) y una precisión de los artefactos citados de al menos 0,90 y una tasa de alucinación de como mucho el 5 %, y difiere significativamente (prueba pareada sobre las mismas preguntas, p < 0,05, tamaño del efecto indicado) de la configuración de referencia (ii) de abajo.
- **Configuraciones de referencia**, ambas medidas con el mismo modelo, versión y parámetros que el copiloto, y sin herramientas: (i) el modelo recibe solo la pregunta, indicada como cota inferior; (ii) el modelo recibe la pregunta y el texto de todos los artefactos en su contexto.
- **Criterio secundario (indicativo).** Tiempo de respuesta reducido al menos un 50 % frente a la búsqueda manual. Con 3 participantes es una observación, no un resultado estadístico.
- Los umbrales 0,90, 5 % y 50 % son elecciones del equipo; no se reivindica ninguna referencia para ellos.
- La prueba, la métrica sometida a prueba, la unidad de la tasa de alucinación, el cálculo de las medias y la agregación de las ejecuciones repetidas se fijan en el protocolo de evaluación, confirmado en el repositorio antes de cualquier medida. Todas las medidas vienen de ejecuciones reales.

Amenaza conocida a la validez: el caso de estudio es pequeño (12 requisitos, 12 pruebas). Todos los artefactos caben en el contexto de la referencia (ii), así que la diferencia con el copiloto puede ser pequeña. Si el enfoque importa más en hilos digitales más grandes es un tema para la discusión de los resultados, no parte del criterio.

### Roles

| Miembro | Rol |
| --- | --- |
| Ferdinand Lacroix | Líder del equipo; núcleo del copiloto |
| Séléné Colle Conte | Proceso y CI/CD; salvaguardas del copiloto |
| Elio Bonnenfant | Datos y ontología; análisis estadístico de la evaluación |

Cada pull request del copiloto la revisa un miembro que no es su autor. El responsable de cada paso se indica en su incidencia.

### Planes alternativos

Cada plan alternativo se comprueba en la revisión de sprint más cercana a su fecha. Si su condición se cumple, la reducción se aplica y se registra.

| Fecha | Condición | Reducción |
| --- | --- | --- |
| 2026-11-19 | Herramienta de planificación o backlog no implantados | Notas de sprint más cortas |
| 2026-11-22 | Estado del arte o planteamiento del problema no fusionados | Fichas de lectura con la longitud mínima |
| 2026-11-25 | Requisitos o arquitectura no fusionados | 2 vistas de arquitectura en lugar de 3 |
| 2026-11-27 | Casos de prueba no ejecutables con un solo comando | Resultados de prueba grabados en lugar de la ejecución |
| 2026-11-27 | Ontología no fusionada | 5 preguntas de competencia en lugar de 10 |
| 2026-11-27 | Menos de 3 participantes externos confirmados | Se descarta la comparación manual; el criterio secundario se indica como no medido |
| 2026-11-29 | Ingesta no fusionada | Ingesta SysML v2 limitada a las parts y a las relaciones satisfy |
| 2026-12-01 | Herramientas no fusionadas o sin respuesta de extremo a extremo | Pruebas de salvaguardas, reproducción y chat más ligeras |
| 2026-12-03 | Construcción en máquina limpia no en verde | Versión fusionada en el paso de construcción |
| 2026-12-06 | El escenario de validación no pasa, o no se alcanza la congelación de funcionalidades | Documentación más ligera y un solo ensayo |

El 2026-12-01 el equipo decide si las horas libres permiten extensiones, en este orden: un segundo ensayo, 30 preguntas de referencia (las preguntas añadidas, escritas por un miembro que no ha visto respuestas del copiloto y congeladas antes de cualquier ejecución), páginas de calidad y de trazabilidad más completas.

### Uso de la IA generativa

El uso de la IA generativa en este encuadre se declara en la sección «AI usage statement» del [planteamiento del problema](../00-planteamiento.md). El formato de este registro se define en el [ADR-0000](0000-use-madr.md).
