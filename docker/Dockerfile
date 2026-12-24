# syntax=docker/dockerfile:1
# Imagen del curso: API del modelo (FastAPI) y, con otro comando, el dashboard (Streamlit).
#
#   docker build -f docker/Dockerfile -t scy1101-app .
#   docker run --rm -p 127.0.0.1:8000:8000 scy1101-app
#
# Dos etapas: "construccion" tiene uv y resuelve dependencias; "ejecucion" solo copia el
# entorno ya armado. La imagen final no trae uv, ni cachés, ni herramientas de compilación.

# ---------- Etapa 1: construcción ----------
# uv fijado a una versión exacta: las etiquetas sin versión pueden traer un uv antiguo
# que no entiende el uv.lock del curso.
FROM ghcr.io/astral-sh/uv:0.13.12-python3.13-trixie-slim AS construccion

# Bytecode precompilado (arranque más rápido), copia en vez de enlaces (la caché es otro
# sistema de archivos) y el Python de la imagen, no uno descargado.
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=0

WORKDIR /app

# Primero solo los archivos de dependencias: esta capa se reutiliza mientras uv.lock no
# cambie, aunque cambie el código. Es lo que hace rápidos los builds siguientes.
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev --no-install-project

# Después el código. --locked instala exactamente lo que dice uv.lock y falla si el lock
# no coincide con pyproject.toml: la imagen no puede tener versiones distintas a las de CI.
COPY README.md LICENSE LICENSE-CODE ./
COPY src ./src
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev

# ---------- Etapa 2: ejecución ----------
# Misma Debian (trixie) y mismo /usr/local/bin/python que la etapa anterior: el .venv
# copiado apunta a ese intérprete.
FROM python:3.13-slim-trixie AS ejecucion

# Usuario sin privilegios: si alguien compromete la app, no es root dentro del contenedor.
RUN useradd --create-home --uid 1000 app

WORKDIR /app
COPY --from=construccion --chown=app:app /app /app
COPY --chown=app:app apps ./apps
COPY --chown=app:app datos ./datos
RUN mkdir -p /app/salidas && chown app:app /app/salidas

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    SCY1101_SIN_RED=1 \
    SCY1101_MODELO=/app/salidas/modelo_pinguinos.joblib

USER app
EXPOSE 8000

# La imagen no trae curl: el healthcheck usa Python, que sí está.
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=4)"]

CMD ["uvicorn", "--app-dir", "apps", "api_modelo:app", "--host", "0.0.0.0", "--port", "8000"]
