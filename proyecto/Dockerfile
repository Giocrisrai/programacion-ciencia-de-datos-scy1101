# syntax=docker/dockerfile:1
# Imagen en dos etapas: la primera instala dependencias con uv; la segunda solo copia el
# entorno listo y corre sin privilegios de administrador.

# Versiones fijas: la etiqueta sin versión de uv quedó congelada en una uv antigua que no
# entiende el uv.lock actual. Ambas etapas usan Debian trixie (mismo Python en /usr/local).
FROM ghcr.io/astral-sh/uv:0.13.12-python3.13-trixie-slim AS construccion
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=0
WORKDIR /app
# Primero solo los archivos de dependencias: esta capa se reutiliza mientras no cambien.
COPY pyproject.toml uv.lock .python-version README.md ./
RUN --mount=type=cache,target=/root/.cache/uv uv sync --locked --no-dev --no-install-project
COPY src ./src
COPY datos ./datos
RUN --mount=type=cache,target=/root/.cache/uv uv sync --locked --no-dev
# El modelo se entrena al construir la imagen: la imagen es autosuficiente y reproducible.
RUN .venv/bin/python -m proyecto_ds.modelo

FROM python:3.13-slim-trixie AS ejecucion
RUN useradd --create-home --uid 1000 app
WORKDIR /app
COPY --from=construccion --chown=app:app /app /app
ENV PATH="/app/.venv/bin:$PATH" PYTHONUNBUFFERED=1
USER app
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=4)"
CMD ["uvicorn", "proyecto_ds.api:app", "--host", "0.0.0.0", "--port", "8000"]
