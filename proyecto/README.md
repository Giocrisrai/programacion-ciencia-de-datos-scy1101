# Proyecto semestral SCY1101 · plantilla del equipo

Un solo proyecto que crece todo el semestre: lo que construyen para la EP1 es la base de la
EP2, la EP3 lo amplía y la EFT lo presenta completo. Esta carpeta es el punto de partida:
**ya funciona** con un ejemplo (Palmer Penguins, CC0) para que el primer día puedan correr
tests, entrenar, levantar la API y el dashboard. Su trabajo es reemplazar el ejemplo por su
caso, manteniendo la estructura y la lista de verificación.

## Empezar (tres comandos)

```bash
# 1. Copien esta carpeta a un repositorio nuevo del equipo (GitHub, privado o público)
uv sync                       # 2. entorno exacto según uv.lock
uv run pytest                 # 3. todo verde antes de tocar nada
```

Después:

```bash
uv run python -m proyecto_ds.modelo                 # entrena y guarda modelos/modelo.joblib
uv run uvicorn proyecto_ds.api:app --reload         # API en http://127.0.0.1:8000/docs
uv run streamlit run src/proyecto_ds/dashboard.py   # dashboard
docker compose up --build                           # API + dashboard en contenedores
```

## Estructura

```
proyecto/
├── pyproject.toml, uv.lock, .python-version   entorno reproducible (IL1.4)
├── datos/crudos/          datos de entrada (pequeños) + MANIFEST con SHA-256 (IL1.5)
├── src/proyecto_ds/
│   ├── config.py          rutas, columnas, semilla; secretos solo por variables de entorno
│   ├── ingesta.py         CSV verificado, SQL (SQLAlchemy) y API REST con caché (IL3.1)
│   ├── validacion.py      contratos pandera de entrada y salida (IL1.5)
│   ├── limpieza.py        decisiones de limpieza como funciones puras (IL1.3)
│   ├── modelo.py          Pipeline sin fuga, búsqueda con CV, persistencia (IL2.1-2.3)
│   ├── api.py             FastAPI: /health y /predict validados con pydantic
│   └── dashboard.py       Streamlit para la audiencia del caso (IL3.2)
├── notebooks/             exploración; importan desde src/, no copian código
├── tests/                 pytest: ingesta, limpieza, modelo, API, dashboard
├── docs/                  decisiones, model card, uso de IA, informe
├── Dockerfile, compose.yaml, .dockerignore    despliegue (IL3.4)
└── .github/               CI (ruff + pytest) y plantilla de pull request (IL3.3)
```

## Hitos y lista de verificación

Cada casilla es evidencia concreta que se puede mostrar en la defensa. El código del
indicador (IL) dice qué se está demostrando. Esta lista es una guía de trabajo propia del
curso; la calificación oficial usa la rúbrica institucional.

### EP1 · semana 5 · datos listos para modelar (RA1)

- [ ] **IL1.4** `uv sync && uv run pytest` funciona en un computador que no es el de quien lo armó.
- [ ] **IL1.4** El README explica cómo reproducir; `.env.example` documenta las variables.
- [ ] **IL1.5** `datos/MANIFEST.json` con SHA-256 de cada archivo crudo y un test que lo verifica.
- [ ] **IL1.5** Esquema pandera de entrada y de salida; la limpieza valida ambos.
- [ ] **IL1.1** Consultas de negocio con `groupby`, `merge` (con `validate=`) y filtros, en funciones con test.
- [ ] **IL1.2** Al menos una transformación de forma (`melt`/`pivot_table`) y una de ventana (`rolling`/`transform`); dtypes revisados (`category`, Parquet si el volumen lo amerita).
- [ ] **IL1.3** `docs/decisiones.md`: cada decisión de limpieza con su porqué y cuántas filas afectó.

### EP2 · semana 11 · modelos honestos (RA2)

- [ ] **IL2.1** Al menos dos familias de modelos más un *baseline* (`Dummy*`) en el mismo Pipeline.
- [ ] **IL2.2** Validación cruzada con varias métricas elegidas por el problema (no solo *accuracy*); matriz de confusión o residuos.
- [ ] **IL2.2** Explican qué fuga de datos evitaron y cómo (preprocesamiento dentro del Pipeline; variables que no existen al momento de predecir).
- [ ] **IL2.3** Búsqueda de hiperparámetros (Grid/Randomized u Optuna) con el conjunto de prueba usado **una sola vez**, al final.
- [ ] **IL2.4** Exploración no supervisada (clusters o PCA) que aporte algo al caso, con su métrica y su límite.
- [ ] `docs/model_card.md` completo; `modelos/modelo.json` con las métricas.

### EP3 · semana 16 · producto integrado (RA3)

- [ ] **IL3.1** Tres fuentes: archivo (CSV/Excel), base SQL y API REST, unidas en un ETL idempotente con validación en los bordes.
- [ ] **IL3.2** Dashboard para una audiencia concreta: títulos que dicen el hallazgo, filtros útiles, paleta accesible.
- [ ] **IL3.3** Historial con ramas por tarea, pull requests revisados por otra persona y al menos un conflicto resuelto y explicado.
- [ ] **IL3.3** CI en verde (`.github/workflows/ci.yml`): ruff + pytest en cada pull request.
- [ ] **IL3.4** `docker compose up --build` levanta API y dashboard; usuario no root; *healthcheck*.

### EFT · semana 18 · defensa del producto completo

- [ ] La API `/predict` responde con el modelo final y rechaza entradas inválidas (422).
- [ ] Demo en vivo desde contenedores; plan B grabado.
- [ ] Informe ejecutivo (`docs/informe.md`): problema, datos, método, resultado en términos del negocio, límites.
- [ ] `docs/uso_ia.md` al día: qué se pidió a asistentes de IA, qué se verificó y qué se cambió.
- [ ] Cada integrante puede explicar y modificar en vivo cualquier parte del código.

## Reemplazar el ejemplo por su caso

1. Pongan sus archivos en `datos/crudos/` y regeneren el manifiesto.
2. Cambien `OBJETIVO`, `NUMERICAS` y `CATEGORICAS` en `config.py`.
3. Reescriban `validacion.py` y `limpieza.py` con las reglas de su dominio.
4. Ajusten `Medidas` en `api.py` y los gráficos de `dashboard.py`.
5. Actualicen los tests: **un test que no falla nunca no prueba nada**.
