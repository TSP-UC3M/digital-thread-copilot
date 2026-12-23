# Image of the copilot (plan step F4, ADR-0011). Building it is the evaluator's path:
# install the pinned tools and the package, run lint and all tests, build the documentation.
# A failing check stops the build, so a running container has passed them all.
# Exact image (tag 3.12-slim read on 2026-12-23): the same build every time. To update it, read the new
# digest with `docker buildx imagetools inspect python:3.12-slim` and run the clean-room workflow.
FROM python:3.12-slim@sha256:d348349087e79cfc52b4a3eda389c62ff9cee8f71f01cafb9e0f4e3e7eb70c14

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Pinned dependencies first, so that a change of the code does not reinstall them.
COPY requirements-dev.txt requirements-docs.txt ./
RUN python -m pip install -r requirements-dev.txt -r requirements-docs.txt

COPY . .
RUN python scripts/dev.py install \
    && python scripts/dev.py check \
    && python -m mkdocs build --strict

RUN useradd --create-home --uid 10001 copilot \
    && chown -R copilot:copilot /app
USER copilot

EXPOSE 8000
# The web chat of the copilot (plan step H8, FR-UI-01), in replay mode unless DTC_* settings say otherwise.
CMD ["dtc", "serve", "--host", "0.0.0.0", "--port", "8000"]
