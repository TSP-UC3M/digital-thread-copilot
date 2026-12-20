---
status: v2
---

# Spike: forzar una llamada a herramienta con `tool_choice`

Paso A0 del plan de la versión 2 (escenario A, calidad del agente en las preguntas agregadas), 2026-12-16. Pregunta: ¿puede el
copiloto forzar al modelo a llamar a una herramienta, con `tool_choice` en `required` (o un equivalente), a través del
GitHub Copilot SDK 1.0.34 fijado en `requirements-dev.txt`, con qwen3:8b en Ollama y con GitHub Copilot
`auto`? Si puede, el paso A3 lo conecta en `src/digital_thread_copilot/llm/live.py`.

## Respuesta

No, no a través del SDK. El SDK no tiene ningún ajuste para ello, su runtime no envía el campo y Ollama no
lo lee. El paso A3 no conecta `tool_choice` en `llm/live.py`; el escenario A se apoya en las descripciones de las herramientas
(A1), la herramienta de matriz de cobertura (A2) y ejemplos resueltos en el mensaje de sistema (A3).

## Evidencias

| Pregunta | Hallazgo | Cómo se comprobó |
| --- | --- | --- |
| ¿Expone el SDK `tool_choice`? | No. `CopilotClient.create_session` recibe 101 argumentos con nombre, ninguno es `tool_choice`, y no hay `**kwargs`; `send` y `send_and_wait` tampoco reciben ninguno. El código fuente del paquete no contiene ninguna aparición de `tool_choice` ni `toolChoice`. El ajuste más cercano es `allow_multiple_tool_calls`, que el SDK describe como "a provider hint, not an execution guarantee". | `inspect.signature` sobre el paquete instalado (`github-copilot-sdk` 1.0.34), y una búsqueda en su código fuente |
| ¿Envía el runtime del SDK `tool_choice` al proveedor? | No. A través de un proxy de grabación, una sesión por API, construida como en `llm/live.py` (solo nuestra herramienta, mensaje de sistema sustituido): la petición a `/v1/chat/completions` llevaba los campos `messages`, `model`, `tools`; la petición a `/v1/responses` llevaba `input`, `instructions`, `model`, `parallel_tool_calls`, `prompt_cache_key`, `reasoning`, `store`, `tools`. Ningún `tool_choice` en ninguna de las dos. | Script del spike, runtime Copilot CLI 1.0.112 (la versión que descarga el SDK 1.0.34), delante de un stub local de la API compatible con OpenAI en Linux, 2026-12-16 |
| ¿Lee Ollama `tool_choice`? | No, en ninguna de las dos API. Su documentación indica `tool_choice` como no soportado en `/v1/chat/completions`. En el código fuente de Ollama 0.40.18 (la versión de la evaluación), las estructuras de petición de `/v1/chat/completions` y `/v1/responses` no tienen campo `tool_choice`, así que el campo se descarta al decodificar el JSON, y cada respuesta de `/v1/responses` indica `"tool_choice": "auto"` se pida lo que se pida. | [Compatibilidad OpenAI de Ollama, v0.40.18](https://github.com/ollama/ollama/blob/v0.40.18/docs/api/openai-compatibility.mdx), [`openai/openai.go`](https://github.com/ollama/ollama/blob/v0.40.18/openai/openai.go) y [`openai/responses.go`](https://github.com/ollama/ollama/blob/v0.40.18/openai/responses.go) en la etiqueta v0.40.18 |
| ¿Qué hace qwen3:8b con `tool_choice: "required"` enviado directamente a Ollama? | No llama a la herramienta. Con un prompt que no necesita ninguna herramienta ("Reply with the single word: hello."), con una herramienta ofrecida, la herramienta se llamó en 0 de 3 ejecuciones para cada valor de `tool_choice` (ausente, `required`, `none`), en las dos API: el mismo comportamiento se pida lo que se pida, como se espera cuando el campo se descarta. Cada ejecución respondió "hello". | Script del spike, parte "Ollama llamado directamente", Ollama 0.40.21 con qwen3:8b en el ordenador que sirve la evaluación (Windows 11), 2026-12-16; la misma ejecución confirmó a través del proxy de grabación que el runtime del SDK no envía `tool_choice` en ninguna de las dos API |
| GitHub Copilot `auto` | Mismo SDK, así que no hay forma de pedirlo desde el copiloto. Si el runtime envía `tool_choice` a GitHub en sus propias peticiones no está medido: el runtime es un binario cerrado y su tráfico hacia GitHub está cifrado. | |

## Consecuencia para el paso A3

- `llm/live.py` se queda como está: no hay ningún argumento que pasar. Rodear el SDK (llamar a Ollama directamente)
  tampoco ayudaría, ya que Ollama descarta el campo, y saldría de la arquitectura del ADR-0002.
- Una primera llamada forzada no corregiría de todos modos los fallos de la v1.0.0: el agente hizo una llamada a herramienta en cada una de las
  60 ejecuciones de la configuración C ([mejoras tras la defensa](v2-after-defense.md)), y en Q16 y Q20 esa
  llamada se hizo pero no bastó ([resultados por pregunta](../evaluation/per-question.md)); `required` fuerza
  al menos una llamada, no varias.
- Las palancas conservadas para el escenario A son las del plan: descripciones que dicen cuándo llamar a una herramienta varias
  veces (A1), una herramienta que devuelve toda la matriz de cobertura en una sola llamada (A2) y ejemplos resueltos en el
  mensaje de sistema (A3).
