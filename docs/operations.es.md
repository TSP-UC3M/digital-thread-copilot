# Guía de operación

Cómo construir, probar, documentar, desplegar y arrancar el sistema en una máquina limpia con un solo comando (paso F4 del plan, [ADR-0011](adr/0011-packaging-docker-compose.md), requisito NFR-OPS-01), y cómo se publica una versión (paso F5 del plan).

!!! note "Modelo del copiloto"
    El servicio responde en modo replay por defecto: las respuestas grabadas del repositorio, sin credenciales y sin red. Un modelo real se elige con las variables de entorno `DTC_*` (tabla en `src/digital_thread_copilot/llm/__init__.py`).

## Requisitos previos

- Docker con Compose v2 (Docker Desktop en Windows y macOS, Docker Engine en Linux). Nada más: Python, las herramientas y las dependencias se instalan dentro de la imagen.
- El puerto 8000 libre en la máquina.
- No se necesita ninguna credencial.

## El comando único

Desde la raíz del repositorio (un clon, o el archivo de fuentes de una versión):

```bash
docker compose up --build --wait
```

Este comando, sin ningún otro paso:

| Acción | Dónde |
| --- | --- |
| Construir: instala las herramientas fijadas y el paquete | `Dockerfile`, `python scripts/dev.py install` |
| Probar: lint, contratos de import, pruebas unitarias y funcionales | `Dockerfile`, `python scripts/dev.py check` |
| Documentar: construye el sitio de documentación, avisos tratados como errores | `Dockerfile`, `python -m mkdocs build --strict` |
| Desplegar y arrancar: ejecuta el chat web del copiloto (`dtc serve`) en el puerto 8000 | `compose.yaml`, `Dockerfile` |
| Comprobar: termina cuando pasa la comprobación de salud del servicio | `compose.yaml`, `healthcheck` |

Una prueba que falla o un aviso de la documentación detiene la construcción: el comando falla entonces y no se arranca nada. La primera construcción descarga la imagen base y las dependencias (unos minutos); las siguientes reutilizan la caché.

Abra <http://localhost:8000/> en un navegador: el chat web del copiloto (ver la [guía del usuario](user-guide.md)). Detenga el servicio con:

```bash
docker compose down
```

### Un modelo real con Docker { .v3 }

`compose.yaml` pasa al contenedor los ajustes `DTC_*` de la terminal, o de un archivo `.env` situado a su lado. Para un modelo servido por Ollama en el mismo ordenador, escriba este `.env` (ignorado por Git) y vuelva a ejecutar el comando único:
{ .v3 }

```bash
DTC_LLM_MODE=live
DTC_MODEL=qwen3:8b
DTC_BASE_URL=http://host.docker.internal:11434/v1
```

Dentro del contenedor, `localhost` es el propio contenedor: `host.docker.internal` es el nombre de su ordenador. En Linux, Ollama también debe escuchar en la dirección de la red de Docker (`OLLAMA_HOST`). La sesión de GitHub Copilot del ordenador no está disponible en el contenedor: con Docker, un modelo real necesita `DTC_BASE_URL`.
{ .v3 }

## Integración continua: el job clean-room

El workflow `.github/workflows/clean-room.yml` ensaya el recorrido del evaluador en cada pull request, en cada cambio de `main` y en cada etiqueta de versión: crea un archivo del repositorio con `git archive` (solo ficheros del commit), lo extrae fuera del checkout, ejecuta el comando único y después llama a la comprobación de salud desde fuera del contenedor. El job no es un check obligatorio de las reglas de la rama (decisión del 2026-12-02, que revisar en el paso K1).

## Publicación

Una etiqueta de versión `v*` enviada a GitHub ejecuta el mismo job; cuando pasa, el job `release` publica una GitHub Release con:

- el archivo de fuentes de la etiqueta (añadido por GitHub);
- `digital-thread-copilot-image-<tag>.tar.gz`: la imagen construida y probada por el job;
- `digital-thread-copilot-docs-<tag>.zip`: el sitio de documentación, <span class="v3">construido con los resultados de las pruebas del commit etiquetado</span>.

Una etiqueta con guion, por ejemplo `v0.2.0-rc.1`, da una versión preliminar.

Para arrancar una versión: extraiga su archivo de fuentes y ejecute el comando único de arriba desde la carpeta extraída. Para arrancar la imagen publicada sin volver a construirla, desde la misma carpeta:

```bash
docker load -i digital-thread-copilot-image-<tag>.tar.gz
docker compose up --wait
```

## Resolución de problemas

- `port is already allocated`: otro programa usa el puerto 8000; deténgalo, o detenga una ejecución anterior con `docker compose down`.
- La construcción se detiene en una prueba: la salida de Docker muestra la comprobación que falla, como haría `python scripts/dev.py check` en local.
- En Windows, los contratos de import pueden fallar en local fuera de Docker (una política de control de aplicaciones puede bloquear el módulo compilado de import-linter); dentro de la imagen se ejecutan en Linux.
- En Windows, `dtc serve` y las pruebas funcionales del chat web pueden detenerse fuera de Docker con `DLL load failed while importing cygrpc` (una política de control de aplicaciones bloquea grpc, que trae Chainlit); ejecute el chat con el comando único de arriba, que los ejecuta en Linux (decisión WIN-AC).
