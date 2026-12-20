---
status: accepted
date: 2026-11-15
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Acceso al LLM: modelo real por configuración, modo replay para la CI y la demostración

## Contexto y problema

El evaluador debe construir y ejecutar el sistema sin ningún paso manual, y el equipo docente fija la configuración de IA para la competición final (PROYECTO_FINAL.pdf, p. 9). Las pruebas en CI no deben depender de una clave de pago ni de una respuesta no determinista.

## Factores de decisión

- Ninguna credencial necesaria para arrancar el sistema y ejecutar la CI.
- El proveedor, el endpoint, el modelo y la clave cambian solo con variables de entorno.
- Las medidas deben venir de respuestas reales del modelo.

## Opciones consideradas

- Solo modelo real
- Modelo real más un modo replay con respuestas grabadas
- Solo modelo abierto local

## Resultado de la decisión

Opción elegida: «Modelo real más un modo replay con respuestas grabadas», porque es la única opción que satisface a la vez el recorrido del evaluador y unas pruebas deterministas; el replay se usa solo para la CI y la demostración, y cada medida de la evaluación viene de ejecuciones reales.

### Consecuencias

- Bueno, porque cambiar de modelo solo requiere variables de entorno (mostrado con 2 modelos en el paso H7).
- Malo, porque las grabaciones quedan obsoletas cuando cambian los prompts o las herramientas y deben regenerarse.

### Confirmación

Sin ninguna credencial definida, el comando de arranque ejecuta el escenario de demostración en modo replay (paso H7). El protocolo de evaluación indica que las respuestas reproducidas nunca se miden. Este registro se acepta cuando los responsables de la decisión aprueban la pull request que lo añade.

## Pros y contras de las opciones

### Solo modelo real

- Bueno, porque: nada que construir.
- Malo, porque: contradice «sin intervención manual»; CI inestable.

### Modelo real más un modo replay con respuestas grabadas

- Bueno, porque: la CI y la demostración funcionan sin credenciales y siguen siendo deterministas.
- Malo, porque: unas 3 h (paso H7); grabaciones que refrescar.

### Solo modelo abierto local

- Bueno, porque: ninguna credencial en absoluto.
- Malo, porque: descarga pesada; llamada a herramientas más débil.

## Más información

- Identificador de la decisión en el plan del proyecto: T11. Decidida por Ferdinand Lacroix el 2026-11-15 a partir de las opciones anteriores, que se prepararon con un asistente de IA (ver [Uso de la IA](../ai-usage.md)).
- Requisitos afectados: NFR-OPS-02, FR-EVAL-01, NFR-OPS-03 (línea base del paso C1, `requirements/requirements.yaml`). NFR-OPS-02 se reformuló en la nueva línea base: la integración continua recalcula las métricas a partir de las ejecuciones almacenadas, mientras que cada medida presentada viene de ejecuciones reales.
- Confirmado tras el spike del 2026-11-16: el proveedor, el endpoint, el modelo y la clave se leen del entorno.
