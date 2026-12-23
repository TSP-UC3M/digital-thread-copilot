---
status: summary
---

# Resumen

Lo que el proyecto quería hacer, lo que se hizo y lo que se midió, con una página por versión.

| | [Versión 1](v1.md) | [Versión 2](v2.md) | [Versión 3](v3.md) |
| --- | --- | --- | --- |
| Objetivo | Mostrar que un copiloto limitado a herramientas sobre un grafo responde mejor que el mismo modelo solo | Corregir las preguntas en las que fallaba la versión 1 y probar un caso de estudio más grande | Comprobar el resultado en otro dominio y encontrar cuándo merece la pena un grafo |
| Estado | Entregada (`v1.0.0`) y defendida el 2026-12-10 | Publicada (`v2.0.0`) el 2026-12-20 | Ejecuciones en curso, todavía sin resultados |
| Caso de estudio | Bomba de infusión, 12 requisitos | El mismo, luego ampliado a 60 requisitos | La bomba ampliada, luces de automóvil (unos 50 requisitos) y un hilo generado de 1008 requisitos |
| Preguntas | 20 congeladas | Las mismas 20, 10 held-out, 20 sobre el caso ampliado | 40 nuevas por caso de estudio |
| Exhaustividad del copiloto | 0,900 | 1,000 congeladas, 0,833 held-out, 0,907 caso ampliado | Sin medir |
| Precisión del copiloto | 0,768 | 0,976 congeladas, 0,906 held-out, 0,927 caso ampliado | Sin medir |
| Hipótesis | Rechazada | Aceptada en las preguntas congeladas y en el caso ampliado, no en las preguntas held-out | Abierta |

## Cómo leer las cifras

Las mismas preguntas se hacen a tres configuraciones del mismo modelo de lenguaje:

| Configuración | Lo que recibe el modelo |
| --- | --- |
| C, el copiloto | La pregunta y las herramientas sobre el grafo |
| R1 | Solo la pregunta |
| R2 | La pregunta y el texto de todos los artefactos, sin herramientas |

- **Exhaustividad (recall)**: parte de los artefactos esperados que la respuesta cita.
- **Precisión**: parte de los artefactos citados que son correctos.
- **Alucinación**: parte de los identificadores citados que no existen.

La hipótesis se acepta cuando se alcanzan a la vez cuatro umbrales: una exhaustividad de al menos 0,90, una precisión de
al menos 0,90, una alucinación de como máximo el 5 % y una exhaustividad significativamente mayor que la de R2
(p < 0,05). Los detalles están en el [protocolo de evaluación](../evaluation-protocol.md). Las preguntas held-out son
preguntas reservadas, nunca usadas para ajustar el agente.

<span class="v3">La versión 3 usa cinco umbrales, en dos tamaños de hilo y dos modelos de lenguaje: véase [su página](v3.md).</span>
