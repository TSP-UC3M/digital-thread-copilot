# Respuestas a las preguntas del curso

El curso plantea tres preguntas, que hay que responder en la presentación del 2026-12-10 con un párrafo de cinco líneas como máximo cada una, justificando la postura tomada. Las respuestas de abajo se apoyan en lo que el proyecto midió e hizo.

!!! warning "Borradores, a decidir por el equipo"
    Estos párrafos son borradores. La postura expresada en cada respuesta la elige el equipo; cada miembro los lee, los corrige o los reescribe antes de que pasen a las diapositivas 17 a 19.

## 1. El papel de los agentes en el ciclo de vida de la ingeniería de software y de sistemas

Los agentes asistirán cada fase del ciclo de vida en lugar de sustituirla: recuperan, trazan, comprueban y redactan, mientras el ingeniero decide y confirma cada escritura. Solo son fiables cuando actúan mediante herramientas deterministas sobre los artefactos versionados: nuestro copiloto cita un 0,0 % de identificadores que no existen, frente a un 81,2 % del mismo modelo sin sus herramientas.

Evidencias: [Resultados de la evaluación](../05-evaluation.md), [ADR-0016](../adr/0016-guardrail-against-ungrounded-identifiers.md).

## 2. Por qué, y para qué, un método tipo Scrum una vez resuelta la programación

Porque el cuello de botella pasa de escribir código a decidir qué construir y comprobar que es correcto. Scrum mantiene un backlog priorizado, sprints cortos que terminan con una revisión frente a las necesidades, y una definición de hecho con pruebas y la aprobación de una segunda persona. La estimación se desplaza al esfuerzo de revisión y verificación: en nuestro proyecto, la IA aceleró la preparación, nunca las fusiones.

Evidencias: [Proceso](../process/index.md), [Backlog del producto](../process/backlog.md), [Uso de la IA](../ai-usage.md).

## 3. Los tres elementos más relevantes de un proceso de ingeniería basado en IA y agentes, y cómo medirlos

Anclaje: los agentes solo actúan mediante herramientas sobre la fuente única de verdad, medido por la precisión, la exhaustividad y la tasa de alucinación frente a respuestas de referencia congeladas. Control humano: escrituras confirmadas y cambios revisados, medido por la proporción de la producción de los agentes que se revisa y los defectos encontrados después de la fusión. Evaluación reproducible: preguntas congeladas, ejecuciones repetidas y configuraciones de referencia, juzgadas frente a umbrales con una prueba estadística.

Evidencias: [Protocolo de evaluación](../evaluation-protocol.md), [Resultados de la evaluación](../05-evaluation.md), [Trazabilidad](../traceability.md).
