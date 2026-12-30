# SCY1101 · Programación para la Ciencia de Datos

> **English summary.** Material for the Programming for Data Science course (SCY1101) at Duoc UC: 15 weekly notebooks with self-checking exercises, a tested Python package, sample Streamlit and Dash dashboards, and a FastAPI service packaged with Docker. Runs in Google Colab or locally with uv. The rest of this document is in Spanish.
>
> **[Watch the explainer video](https://giocrisrai.github.io/programacion-ciencia-de-datos-scy1101/)** (2 minutes, in English, no sound): bad data caught by a contract, and the course dashboard and API recorded while they run.

Material del curso **SCY1101 Programación para la Ciencia de Datos** (Duoc UC, Ingeniería
en Informática mención Ciencia de Datos, 5.º semestre), semestre **2027-1**.
Autor: Giocrisrai Godoy Bonillo.

Aquí encuentras:

- **15 notebooks de trabajo**, uno por semana, con ejercicios `TODO` y celdas de
  autochequeo que te dicen si lo resolviste bien.
- **`src/scy1101`**: un paquete de utilidades del curso (datos, limpieza, integridad,
  pipelines, cliente de API, SQL), con tests.
- **`apps/`**: dashboards de ejemplo (Streamlit y Dash) y una API con FastAPI.
- **`docker/`**: cómo empaquetar la API y el dashboard en contenedores.
- **`proyecto/`**: la plantilla del proyecto semestral de tu equipo.

Las soluciones de los ejercicios no se publican.

## Cómo abrir los notebooks

### En Google Colab (sin instalar nada)

Abre el notebook de la semana con el botón **Abrir en Colab** de la tabla de abajo. La
primera celda de código instala lo que Colab no trae y descarga este repositorio para tener
los datos y el paquete `scy1101`. Ejecútala siempre primero.

Colab no guarda tus cambios en este repositorio: usa *Archivo → Guardar una copia en Drive*.

### En tu computador (recomendado desde la semana 1)

Necesitas [uv](https://docs.astral.sh/uv/) y Git. uv instala la versión de Python correcta y
las mismas versiones de cada librería que usa el curso (las fija `uv.lock`).

```bash
git clone https://github.com/Giocrisrai/programacion-ciencia-de-datos-scy1101.git
cd programacion-ciencia-de-datos-scy1101
uv sync                # crea .venv con el entorno exacto del curso
uv run pytest          # comprueba que todo funciona (sin internet)
uv run jupyter lab     # abre la carpeta notebooks/
```

Para trabajar sin internet (por ejemplo, en un laboratorio sin red), define
`SCY1101_SIN_RED=1` antes de abrir Jupyter: la API de clima se lee de `datos/fixtures/`.

Para recibir los cambios que se publiquen durante el semestre: `git pull`. Si editaste un
notebook, haz antes una copia con otro nombre para no tener conflictos.

## Estructura del curso

| Experiencia | Semanas | Resultado de aprendizaje | Evaluación sumativa |
|---|---|---|---|
| **EA1** Manipulación de datos | 1-5 | **RA1**: gestiona datos con Python y los deja listos para modelar | EP1 (semana 5) |
| **EA2** Modelos supervisados y no supervisados | 6-11 | **RA2**: implementa y optimiza modelos de machine learning | EP2 (semana 11) |
| **EA3** Proyecto integrador | 12-16 | **RA3**: integra fuentes, comunica con dashboards, colabora con Git y despliega en contenedores | EP3 (semana 16) |
| **EFT** Evaluación final transversal | 17-18 | RA1-RA3 | Defensa (semana 18) |

Ponderación: EP1 30 % + EP2 30 % + EP3 40 % = 60 % de la nota final; EFT = 40 %.
Planificación semana a semana en [`docs/planificacion.md`](docs/planificacion.md).

## Mapa de notebooks

<!-- mapa:inicio -->

### Notebooks por semana

| # | EA | Semana | Notebook | Indicadores | Abrir |
|---|---|---|---|---|---|
| 01 | EA1 | 1 | Entornos reproducibles con uv y primeros pasos con Git | IL1.4 (+ git básico) | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Giocrisrai/programacion-ciencia-de-datos-scy1101/blob/main/notebooks/01_alumno_entornos_reproducibles.ipynb) [`01_alumno_entornos_reproducibles.ipynb`](notebooks/01_alumno_entornos_reproducibles.ipynb) |
| 02 | EA1 | 1-2 | De listas y diccionarios a NumPy: vectorización y broadcasting | IL1.1, IL1.2 | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Giocrisrai/programacion-ciencia-de-datos-scy1101/blob/main/notebooks/02_alumno_estructuras_numpy.ipynb) [`02_alumno_estructuras_numpy.ipynb`](notebooks/02_alumno_estructuras_numpy.ipynb) |
| 03 | EA1 | 2 | pandas 3: seleccionar, filtrar, agrupar y combinar | IL1.1 (+ Polars y DuckDB) | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Giocrisrai/programacion-ciencia-de-datos-scy1101/blob/main/notebooks/03_alumno_pandas_manipulacion.ipynb) [`03_alumno_pandas_manipulacion.ipynb`](notebooks/03_alumno_pandas_manipulacion.ipynb) |
| 04 | EA1 | 3 | Datos ordenados, reshape, ventanas y formatos a escala | IL1.2, IL1.1 | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Giocrisrai/programacion-ciencia-de-datos-scy1101/blob/main/notebooks/04_alumno_transformaciones_escala.ipynb) [`04_alumno_transformaciones_escala.ipynb`](notebooks/04_alumno_transformaciones_escala.ipynb) |
| 05 | EA1 | 4 | Flujo de limpieza: faltantes, duplicados, atípicos y texto | IL1.3 | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Giocrisrai/programacion-ciencia-de-datos-scy1101/blob/main/notebooks/05_alumno_limpieza.ipynb) [`05_alumno_limpieza.ipynb`](notebooks/05_alumno_limpieza.ipynb) |
| 06 | EA1 | 4-5 | Integridad y procedencia: SHA-256, manifiestos y esquemas pandera | IL1.5 | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Giocrisrai/programacion-ciencia-de-datos-scy1101/blob/main/notebooks/06_alumno_validacion_integridad.ipynb) [`06_alumno_validacion_integridad.ipynb`](notebooks/06_alumno_validacion_integridad.ipynb) |
| 07 | EA2 | 6 | Modelos supervisados con Pipeline y ColumnTransformer | IL2.1 | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Giocrisrai/programacion-ciencia-de-datos-scy1101/blob/main/notebooks/07_alumno_supervisado_pipelines.ipynb) [`07_alumno_supervisado_pipelines.ipynb`](notebooks/07_alumno_supervisado_pipelines.ipynb) |
| 08 | EA2 | 7 | Evaluar sin engañarse: validación cruzada, métricas y fuga de datos | IL2.2, IL2.1 | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Giocrisrai/programacion-ciencia-de-datos-scy1101/blob/main/notebooks/08_alumno_evaluacion_fuga.ipynb) [`08_alumno_evaluacion_fuga.ipynb`](notebooks/08_alumno_evaluacion_fuga.ipynb) |
| 09 | EA2 | 8 | Hiperparámetros: GridSearch, RandomizedSearch, validación anidada y Optuna | IL2.3 | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Giocrisrai/programacion-ciencia-de-datos-scy1101/blob/main/notebooks/09_alumno_hiperparametros.ipynb) [`09_alumno_hiperparametros.ipynb`](notebooks/09_alumno_hiperparametros.ipynb) |
| 10 | EA2 | 9 | Aprendizaje no supervisado: K-Means, DBSCAN, PCA y t-SNE | IL2.4 | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Giocrisrai/programacion-ciencia-de-datos-scy1101/blob/main/notebooks/10_alumno_no_supervisado.ipynb) [`10_alumno_no_supervisado.ipynb`](notebooks/10_alumno_no_supervisado.ipynb) |
| 11 | EA2 | 10 | Del modelo al informe: comparación final, persistencia y model card | IL2.1, IL2.2, IL2.3, IL2.4 | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Giocrisrai/programacion-ciencia-de-datos-scy1101/blob/main/notebooks/11_alumno_informe_modelado.ipynb) [`11_alumno_informe_modelado.ipynb`](notebooks/11_alumno_informe_modelado.ipynb) |
| 12 | EA3 | 12 | Integración multi-fuente: CSV, SQL con SQLAlchemy y API REST | IL3.1 | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Giocrisrai/programacion-ciencia-de-datos-scy1101/blob/main/notebooks/12_alumno_integracion_fuentes.ipynb) [`12_alumno_integracion_fuentes.ipynb`](notebooks/12_alumno_integracion_fuentes.ipynb) |
| 13 | EA3 | 13 | Dashboards para una audiencia: Plotly, Streamlit y Dash | IL3.2 (+ storytelling) | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Giocrisrai/programacion-ciencia-de-datos-scy1101/blob/main/notebooks/13_alumno_dashboards.ipynb) [`13_alumno_dashboards.ipynb`](notebooks/13_alumno_dashboards.ipynb) |
| 14 | EA3 | 14 | Git en equipo, tests, CI y uso responsable de asistentes de IA | IL3.3 (+ pytest, ruff, GitHub Actions, IA responsable) | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Giocrisrai/programacion-ciencia-de-datos-scy1101/blob/main/notebooks/14_alumno_git_colaborativo_calidad.ipynb) [`14_alumno_git_colaborativo_calidad.ipynb`](notebooks/14_alumno_git_colaborativo_calidad.ipynb) |
| 15 | EA3 | 15 | Del notebook al servicio: API con FastAPI y contenedores Docker | IL3.4 (+ API REST) | [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Giocrisrai/programacion-ciencia-de-datos-scy1101/blob/main/notebooks/15_alumno_api_contenedores.ipynb) [`15_alumno_api_contenedores.ipynb`](notebooks/15_alumno_api_contenedores.ipynb) |

### Cobertura de indicadores

| Indicador | Qué demuestra quien lo logra | Notebooks |
|---|---|---|
| IL1.1 | Selecciona, filtra, agrupa y combina tablas con pandas. | 02, 03, 04 |
| IL1.2 | Transforma datos a escala: broadcasting, pivot/reshape y formatos eficientes. | 02, 04 |
| IL1.3 | Construye un flujo de limpieza para faltantes, duplicados y valores atípicos. | 05 |
| IL1.4 | Deja un entorno de Python reproducible (entorno aislado y dependencias fijadas). | 01 |
| IL1.5 | Verifica integridad y procedencia: sumas de verificación, auditoría y esquemas. | 06 |
| IL2.1 | Entrena modelos de clasificación y regresión con scikit-learn. | 07, 08, 11 |
| IL2.2 | Evalúa modelos con validación cruzada, matriz de confusión y métricas adecuadas. | 08, 11 |
| IL2.3 | Ajusta hiperparámetros con búsquedas sistemáticas para mejorar la métrica. | 09, 11 |
| IL2.4 | Explora datos con clustering y reducción de dimensionalidad. | 10, 11 |
| IL3.1 | Integra y transforma datos de varias fuentes: CSV, API REST y bases SQL. | 12 |
| IL3.2 | Diseña dashboards interactivos pensados para su audiencia. | 13 |
| IL3.3 | Colabora con Git: ramas, pull requests, revisiones y conflictos de merge. | 14 |
| IL3.4 | Empaqueta y despliega aplicaciones de datos con Docker y docker compose. | 15 |

<!-- mapa:fin -->

## Proyecto semestral

Durante el semestre tu equipo construye un solo proyecto que crece de la EP1 a la EFT. La
carpeta [`proyecto/`](proyecto/README.md) es el punto de partida: ya funciona con un ejemplo
y trae la estructura, los tests, la CI, el Dockerfile y la lista de verificación por hito.

Para empezar, copia **solo la carpeta `proyecto/`** a un repositorio nuevo de tu equipo y
sigue su [README](proyecto/README.md). Es un proyecto independiente, con su propio
`pyproject.toml` y `uv.lock`.

## Datos

Solo datos abiertos y pequeños, con su licencia en [`datos/README.md`](datos/README.md):
Palmer Penguins (CC0), UCI Bank Marketing y Bike Sharing (CC BY 4.0), respuestas reales de
la API de Open-Meteo (CC BY 4.0) para trabajar sin red, y un retail sintético generado con
semilla. `datos/MANIFEST.json` guarda el SHA-256 de cada archivo.

## Uso de asistentes de IA

Se pueden usar, con condiciones: [`docs/uso_ia.md`](docs/uso_ia.md).

## Qué hay en el repositorio

```
├── notebooks/     15 notebooks de trabajo (NN_alumno_*.ipynb)
├── src/scy1101/   utilidades del curso, con tests
├── apps/          dashboards (Streamlit, Dash) y API del modelo (FastAPI)
├── docker/        Dockerfile y compose (API + dashboard)
├── proyecto/      plantilla del proyecto semestral
├── datos/         datos abiertos + fixtures de la API + MANIFEST.json
├── docs/          planificación y política de uso de IA
├── tests/         pytest del paquete, las apps y los datos
└── video/         genera el video explicativo (en inglés) con las apps reales
```

## Licencias

- Contenido (notebooks, textos, documentación): [CC BY-NC-SA 4.0](LICENSE).
- Código (`src/`, `apps/`, `docker/`, `proyecto/`, `tests/`): [MIT](LICENSE-CODE).
- Datos: la licencia de cada fuente, en [`datos/README.md`](datos/README.md).
