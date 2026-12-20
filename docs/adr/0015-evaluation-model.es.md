---
status: accepted
date: 2026-12-03
decision-makers: Ferdinand Lacroix
consulted: Séléné Colle Conte, Elio Bonnenfant
---

# Modelo usado para las ejecuciones de la evaluación

## Contexto y problema

La evaluación necesita 180 ejecuciones reales (20 preguntas, 3 configuraciones, 3 repeticiones) con un solo modelo, versión y conjunto de parámetros. El spike midió unos 3800 tokens de entrada y 80 de salida por ejecución del copiloto; el coste en tokens de 180 ejecuciones está muy por debajo de 2 EUR para modelos pequeños de pago, pero las claves de pago piden un crédito mínimo de unos 5 USD (indicado por Ferdinand, no comprobado).

## Factores de decisión

- El mismo modelo para las tres configuraciones.
- Un lector debe poder repetir la medida.
- La llamada a herramientas debe ser lo bastante fiable para medir el enfoque y no la debilidad del modelo.

## Opciones consideradas

- Clave de pago para todas las ejecuciones
- Modelo local para la evaluación principal (`qwen3:8b`, razonamiento desactivado, digest fijado), clave de pago solo para una replicación
- Copilot Free
- Clave de pago para la evaluación principal y las sesiones de los participantes, modelo local para el desarrollo, la CI y una replicación sin clave

## Resultado de la decisión

Opción elegida: «Modelo local para la evaluación principal (`qwen3:8b`, razonamiento desactivado, digest fijado)», decidida por Ferdinand Lacroix el 2026-12-03 (decisión B-EV-D), porque no cuesta nada, cualquier lector puede repetir las 180 ejecuciones sin clave ni cuenta, y es el modelo ya usado para las grabaciones del copiloto (paso H2 del plan), así que un solo modelo funciona desde el desarrollo hasta la medida. Las 180 ejecuciones usan `qwen3-8b-ctx24k`, creado a partir de `eval/Modelfile`: `qwen3:8b` (digest `500a1f067a9f`) con una longitud de contexto de 24576 tokens (digest de la variante `ce6b07d5de53`; los pesos son los mismos). Lo sirve Ollama en el ordenador de Ferdinand Lacroix, mediante el GitHub Copilot SDK con el endpoint de Ollama como proveedor, con esfuerzo de razonamiento `none` mediante la API `responses` del SDK (`DTC_WIRE_API=responses`): las ejecuciones de comprobación del arnés mostraron que mediante la API `completions` el SDK no transmite el ajuste del razonamiento a Ollama, así que Qwen3 razona en cada llamada, mientras que Ollama llamado directamente lo respeta (Ferdinand Lacroix, 2026-12-03). La longitud de contexto se fija en el modelo porque Ollama, mediante su endpoint compatible con OpenAI, corta cada prompt a su longitud de contexto (4096 tokens por defecto) sin ningún error, y una petición no puede cambiarla: los artefactos que recibe la configuración R2 son unos 9000 tokens, y la configuración C añade resultados de herramientas en cada llamada. 24576 en vez de 16384 deja sitio para un razonamiento que no estuviera desactivado (Ferdinand Lacroix, 2026-12-03). C, R1 y R2 usan el mismo modelo, por tanto la misma longitud de contexto. La cuarta opción no se elige: su crédito mínimo supera el umbral de 2 EUR del presupuesto de la evaluación.

Una replicación es opcional: después de las ejecuciones principales, con la cuenta de GitHub Copilot de un miembro y un modelo incluido en el plan (sin peticiones premium), solo si antes se comprueba la cuota. Se presenta aparte, con el nombre del modelo, la fecha y «versión no fijada», y nunca decide la hipótesis.

### Consecuencias

- Bueno, porque la medida es gratuita y repetible: el digest fija los pesos, la longitud de contexto está en el repositorio (`eval/Modelfile`, un `ollama create`), y los demás ajustes son variables de entorno del copiloto.
- Bueno, porque un prompt truncado no puede pasar desapercibido: el arnés rechaza un modelo cuya longitud de contexto no sea 24576, y se detiene cuando el servidor lo carga con otra.
- Bueno, porque la evaluación mide los mismos pesos que las grabaciones, la integración continua y la demostración.
- Malo, porque las ejecuciones medidas difieren de las grabaciones del paso H2 del plan en tres puntos: el nombre del modelo (`qwen3:8b`; se registran los dos nombres y los dos digests), la API del SDK (`completions` para las grabaciones) y el razonamiento (activo en las grabaciones, porque el ajuste `none` se perdía en esa API). La demostración reproduce las grabaciones y nunca se mide.
- Malo, porque un modelo local pequeño llama a las herramientas de forma menos fiable que uno grande alojado: un umbral no alcanzado puede decir más del modelo que del enfoque. El protocolo de evaluación cita «un solo modelo y un solo proveedor» como amenaza a la validez externa.
- Malo, porque las ejecuciones son lentas en una CPU: las 180 ejecuciones llevan una noche en un ordenador, así que solo empiezan cuando el arnés (paso I2 del plan) y la salvaguarda (paso H3 del plan) están fusionados.

### Confirmación

La sección 3 de `docs/evaluation-protocol.md` nombra el modelo, sus digests, la longitud de contexto, el proveedor y el ajuste del razonamiento antes de congelar el protocolo. Cada fichero de ejecución los registra (`eval/analysis.py` rechaza un fichero de ejecución real sin ellos), con la versión de Ollama y la longitud de contexto del modelo cargado; el arnés `eval/run.py` rechaza otra longitud de contexto. Durante las ejecuciones de comprobación del arnés, se busca `truncating input prompt` en el registro del servidor Ollama.

## Pros y contras de las opciones

### Clave de pago para todas las ejecuciones

- Bueno, porque: modelo más fuerte; ejecuciones rápidas.
- Malo, porque: crédito mínimo que comprar; un lector necesita una clave para repetir.

### Modelo local para la evaluación principal (`qwen3:8b`, razonamiento desactivado, digest fijado), clave de pago solo para una replicación

- Bueno, porque: sin clave; cualquiera puede repetirlo.
- Malo, porque: lento en CPU; llamada a herramientas más débil (1 llamada a herramienta de cada 3 omitida con el razonamiento activado).

### Copilot Free

- Bueno, porque: sin coste.
- Malo, porque: el modelo no lo elegimos nosotros: rechazada.

### Clave de pago para la evaluación principal y las sesiones de los participantes, modelo local para el desarrollo, la CI y una replicación sin clave

- Bueno, porque: mejores respuestas donde se miden; replicación sin clave.
- Malo, porque: crédito mínimo compartido por los tres miembros.

## Más información

- Identificador de la decisión en el plan del proyecto: B-EV. Presentada al equipo el 2026-11-16; decidida el 2026-12-03 (B-EV-D).
- Requisitos afectados: FR-EVAL-01. Los identificadores son los de los requisitos del proyecto v3 de la Practica 1; se actualizan en el paso C1.
- Análisis: notas de trabajo del 2026-11-16 sobre el presupuesto de la evaluación. El razonamiento está desactivado en la evaluación salvo que se decida otra cosa (decisión del 2026-11-16 tras el spike).
