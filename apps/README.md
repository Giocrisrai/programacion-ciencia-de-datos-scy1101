# Apps del curso (EA3)

Tres aplicaciones de referencia sobre los mismos datos del curso. Las usan los notebooks
13 (dashboards) y 15 (API y contenedores) y las prueba `tests/test_apps.py`.

| Archivo | Qué es | Cómo se ejecuta (desde la raíz del repo) |
|---|---|---|
| `dashboard_streamlit.py` | Dashboard ventas × clima con filtros, KPIs y vista por audiencia | `uv run streamlit run apps/dashboard_streamlit.py` |
| `dashboard_dash.py` | El mismo hallazgo en Dash 4 (layout + callback) | `uv run python apps/dashboard_dash.py` |
| `api_modelo.py` | API REST FastAPI: `/health` y `/predict` (especie de pingüino) | `uv run uvicorn --app-dir apps api_modelo:app --reload` |

Datos: retail sintético *Tiendas Andes* + clima 2025 de Open-Meteo (CC BY 4.0) leído de
los fixtures del repo, así que las apps funcionan sin internet. El modelo de la API se
entrena con Palmer Penguins (CC0) la primera vez y se guarda en `salidas/` (o en la ruta
de `SCY1101_MODELO`).

## En contenedores

```bash
docker compose -f docker/compose.yaml up --build -d
# API:        http://localhost:8000/docs
# Dashboard:  http://localhost:8501
docker compose -f docker/compose.yaml down
```

Una sola imagen (`docker/Dockerfile`, multi-etapa con uv, usuario no root, healthcheck)
sirve ambos servicios; `compose.yaml` cambia solo el comando del dashboard.

## Pruebas

```bash
uv run pytest tests/test_apps.py
```

Streamlit se prueba con `streamlit.testing.v1.AppTest` (sin navegador), Dash llamando la
función pura del callback y la API con `fastapi.testclient.TestClient`.
