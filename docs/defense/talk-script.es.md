# Texto de la presentación de la defensa

Exposición de la defensa del 2026-12-10, un PechaKucha de 20 diapositivas de 20 segundos (6 min 40 s), unas 35 palabras por diapositiva; el mismo texto, en inglés, está en las notas del ponente de las diapositivas ([defense.pptx](defense.pptx)). La exposición se pronuncia en inglés; esta página es una traducción para la lectura. Ponentes según lo decidido por el equipo.

## 1. Cambia un requisito de una bomba de infusión. ¿Qué toca? (0:00, Ferdinand Lacroix)

Imaginen que cambia un requisito de una bomba de infusión. ¿Qué partes del modelo, qué pruebas, qué resultados toca? Hoy un ingeniero responde buscando en los documentos a mano, y un enlace olvidado significa un cambio sin probar en un dispositivo crítico para la seguridad.

## 2. Los ingenieros necesitan respuestas en las que puedan confiar (0:20, Ferdinand Lacroix)

Para evitarlo, los ingenieros necesitan cuatro respuestas: qué se traza con qué, qué impacta un cambio, qué no está cubierto por pruebas y un primer borrador de la prueba que falta. El software de dispositivos médicos está regulado, así que cada respuesta debe apuntar a artefactos reales.

## 3. Hipótesis: un copiloto limitado a herramientas sobre un grafo cita los artefactos correctos (0:40, Ferdinand Lacroix)

Nuestra hipótesis: un copiloto LLM que solo puede usar herramientas deterministas sobre un grafo de conocimiento cita los artefactos correctos, con una exhaustividad y una precisión de al menos 0,90, como máximo un 5 % de alucinación, y una exhaustividad mejor que la del mismo modelo leyendo el hilo entero.

## 4. El hilo digital de la bomba GPCA: 50 artefactos enlazados (1:00, Elio Bonnenfant)

Construimos el hilo digital de la bomba de infusión GPCA, un caso de estudio público: 12 requisitos, 14 elementos de modelo SysML v2, 12 casos de prueba y 12 resultados calculados sobre un modelo de referencia. Cincuenta artefactos enlazados.

## 5. Una ontología da sentido a cada enlace (1:20, Elio Bonnenfant)

Una ontología OWL, alineada con los vocabularios OSLC de gestión de requisitos y de calidad, da a cada artefacto un tipo y a cada enlace un sentido: satisface, verifica, informa sobre. Shapes SHACL comprueban todo el grafo en cada build.

## 6. El modelo solo llega al grafo a través de herramientas (1:40, Ferdinand Lacroix)

Entonces, ¿cómo funciona? El ingeniero habla con un chat web. Al arrancar, la aplicación construye el grafo RDF a partir de los archivos del repositorio. El modelo de lenguaje nunca lee el grafo: solo puede llamar a herramientas. El mismo código se ejecuta con un modelo en vivo o con una reproducción grabada.

## 7. Ocho herramientas deterministas, una salvaguarda (2:00, Séléné Colle Conte)

Ocho herramientas deterministas: cinco leen el grafo, como traza, impacto y huecos de cobertura; tres generan, como un borrador de caso de prueba o una arquitectura. Y una salvaguarda rechaza cualquier identificador que ninguna herramienta haya devuelto.

## 8. Todo el sistema arranca con un solo comando (2:20, Séléné Colle Conte)

Técnicamente: el GitHub Copilot SDK maneja el agente, un modelo qwen3 local se ejecuta a través de Ollama, Chainlit sirve el chat y Docker Compose arranca todo con un solo comando. Un modo de reproducción funciona sin ninguna clave.

## 9. Los requisitos de un componente (2:40, Ferdinand Lacroix)

Primer ejemplo del enunciado: ¿de qué requisitos se ocupa este componente? Para el sensor de flujo GPCA-ME09, el copiloto responde R03, R06 y R07, leídos del grafo por sus herramientas. Cada identificador es un enlace a su artefacto.

## 10. Las pruebas afectadas por un cambio (3:00, Ferdinand Lacroix)

Segundo ejemplo: ¿qué pruebas afecta un cambio? Si cambia el componente ME04, el copiloto responde T05, T06 y T07, y muestra el subgrafo que los enlaza con el componente a través de sus requisitos.

## 11. Una prueba redactada, escrita solo una vez confirmada (3:20, Ferdinand Lacroix)

¿Y qué no está cubierto? El requisito R12 no tenía prueba. El copiloto redacta el caso de prueba T13, comprobado con el esquema. No se escribe nada hasta que el ingeniero pulsa Confirm; entonces se escribe, se registra, y el grafo lo conoce: la traza de R12 lista ahora T13.

## 12. Una propuesta de arquitectura a partir de requisitos (3:40, Séléné Colle Conte)

Tercer ejemplo del enunciado: proponer una arquitectura a partir de estos requisitos. El copiloto los lee, propone tres partes que los satisfacen y comprueba el fragmento SysML v2 con el analizador antes de mostrarlo. De nuevo, no se escribe nada sin Confirm.

## 13. 20 preguntas congeladas, 3 configuraciones, 180 ejecuciones (4:00, Elio Bonnenfant)

Lo evaluamos con 20 preguntas congeladas antes de cualquier ejecución, en tres configuraciones: el copiloto, el modelo con la pregunta sola y el modelo con el hilo entero en su prompt. Tres repeticiones: 180 ejecuciones.

## 14. El copiloto no cita ningún artefacto que no exista (4:20, Elio Bonnenfant)

El copiloto no cita ningún identificador que no exista: 0 % frente a 81,2 % del modelo solo y 1 % con el hilo entero. Exhaustividad 0,900, precisión 0,768, y unos 30 segundos por pregunta de media, frente a 89 para R2.

## 15. Hipótesis rechazada: 2 de 4 umbrales cumplidos (4:40, Elio Bonnenfant)

Dos umbrales se cumplen y dos no: la precisión es 0,768, por debajo de 0,90, y la ganancia en exhaustividad frente a R2 no es significativa. Según la regla que fijamos antes de las ejecuciones, la hipótesis se rechaza, y lo informamos tal cual.

## 16. Scrum en GitHub: cada cambio revisado (5:00, Séléné Colle Conte)

El proceso: cuatro sprints de una semana en GitHub, 63 issues, cada cambio a través de una pull request aprobada por otro miembro con una nota, siete comprobaciones obligatorias, una matriz de trazabilidad y un registro de cada uso de la IA.

## 17. P1. Los agentes asisten cada fase; el ingeniero decide (5:20, Séléné Colle Conte)

Los agentes asistirán cada fase, no la sustituirán: recuperan, trazan y redactan; el ingeniero confirma cada escritura. Pero solo a través de herramientas: nuestro copiloto no inventa ningún identificador, frente a un 81,2 % sin herramientas.

## 18. P2. Scrum importa donde ahora está el cuello de botella (5:40, Séléné Colle Conte)

Cuando el código es barato, el cuello de botella pasa a ser decidir qué construir y comprobarlo. Scrum mantiene un backlog, revisiones frente a las necesidades y una segunda aprobación. La estimación se desplaza al esfuerzo de revisión y verificación. La IA aceleró nuestra preparación, nunca nuestras fusiones.

## 19. P3. Tres elementos, cada uno con su medida (6:00, Elio Bonnenfant)

Tres elementos, cada uno medido. Anclaje: precisión, exhaustividad y tasa de alucinación. Control humano: proporción de la producción de los agentes revisada y defectos después de la fusión. Evaluación reproducible: preguntas congeladas y configuraciones de referencia, juzgadas con umbrales y una prueba estadística.

## 20. Quién hizo qué, y lo que viene después (6:20, Séléné Colle Conte, una frase cada uno)

Ferdinand dirigió el equipo y el copiloto, Elio los datos y la evaluación, Séléné el proceso y las salvaguardas. Límite: un solo caso de estudio pequeño. Después: un hilo demasiado grande para el prompt, donde el grafo debería compensar. Gracias.
