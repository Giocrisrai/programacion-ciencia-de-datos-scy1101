# Planificación propia · 18 semanas · 2027-1

Cinco horas pedagógicas por semana (90 en total), todas prácticas en laboratorio, más unas
dos horas cronológicas de trabajo autónomo semanal. Cada semana tiene un notebook, un
producto que avanza el proyecto semestral (`proyecto/`) y una evidencia concreta para el
indicador que se trabaja.

Principios que ordenan el calendario:

1. **El entorno y Git van primero** (semana 1), no al final: todo lo demás se entrega en un
   repositorio que otra persona puede reproducir.
2. **Un solo proyecto** que crece: EP1, EP2 y EP3 son cortes del mismo repositorio.
3. Lo que se evalúa se enseña antes: validación de esquemas, SQL, API REST, tests, CI y
   Docker tienen su semana antes de la evaluación que los pide.

## EA1 · Manipulación de datos (RA1)

| Sem. | Notebook | Foco de la clase | Producto del proyecto | Evidencia / IL |
|---|---|---|---|---|
| 1 | 01 entornos · 02 estructuras (inicio) | uv, lockfile, semillas, primer repositorio; listas, diccionarios y NumPy | Repositorio del equipo creado desde la plantilla; `uv run pytest` en verde en dos computadores | IL1.4 |
| 2 | 02 estructuras (cierre) · 03 pandas | Vectorización y broadcasting; selección, filtros, `groupby`, `merge` con `validate=`; Polars y DuckDB | Caso del equipo elegido; datos crudos con licencia | IL1.1, IL1.2 |
| 3 | 04 transformaciones | Datos ordenados, `melt`/`pivot_table`, ventanas, dtypes, Parquet, lectura por bloques | Primeras consultas de negocio en `src/`, con test | IL1.2 |
| 4 | 05 limpieza | Diagnóstico → decisión → aplicación → verificación; IQR vs MAD vs dominio | `limpieza.py` y `docs/decisiones.md` | IL1.3 |
| 5 | 06 validación · **EP1** | SHA-256, manifiesto, procedencia, pandera. Segunda mitad: presentaciones EP1 | **EP1**: ingesta + limpieza + validación + entorno reproducible | IL1.1-IL1.5 |

Formativa 1 (semana 4, 30 min): cada equipo clona el repositorio de otro y lo reproduce con
tres comandos; anota qué falló. Retroalimentación inmediata, sin nota.

## EA2 · Modelos (RA2)

| Sem. | Notebook | Foco de la clase | Producto del proyecto | Evidencia / IL |
|---|---|---|---|---|
| 6 | 07 supervisado | Planteamiento del problema, partición, `Pipeline` + `ColumnTransformer`, baselines; clasificación y regresión | Primer Pipeline del caso con baseline | IL2.1 |
| 7 | 08 evaluación y fuga | Validación cruzada multimétrica, matriz de confusión, ROC/PR, umbral con costo; tres fugas comparadas con sus cifras | Tabla de métricas del caso con media ± desviación | IL2.2 |
| 8 | 09 hiperparámetros | Grid, Randomized, validación anidada, Optuna; ¿la ganancia supera el ruido? | Búsqueda documentada; prueba usada una vez | IL2.3 |
| 9 | 10 no supervisado | K-Means, DBSCAN, PCA, t-SNE; silhouette y estabilidad; segmentación RFM | Exploración no supervisada que aporte al caso | IL2.4 |
| 10 | 11 informe de modelado | Comparación final, persistencia, importancia por permutación, model card | `modelos/modelo.joblib` + `docs/model_card.md` | IL2.1-IL2.4 |
| 11 | **EP2** | Presentaciones y defensa individual | **EP2**: modelos honestos sobre el caso del equipo | IL2.1-IL2.4 |

Formativa 2 (semana 9, 30 min): "encuentra la fuga" en tres fragmentos de código; se
discute en plenario.

## EA3 · Proyecto integrador (RA3)

| Sem. | Notebook | Foco de la clase | Producto del proyecto | Evidencia / IL |
|---|---|---|---|---|
| 12 | 12 integración | CSV + SQL (SQLAlchemy 2) + API REST con caché; ETL idempotente con validación en los bordes | `ingesta.py` con tres fuentes y tests sin red | IL3.1 |
| 13 | 13 dashboards | Audiencia, elección de gráfico, accesibilidad; Streamlit y Dash; prueba de usabilidad | Dashboard del caso probado con 2 usuarios | IL3.2 |
| 14 | 14 Git, calidad e IA | Ramas, PR, revisión, conflicto; pytest, ruff, GitHub Actions; uso responsable de asistentes | CI en verde; `docs/uso_ia.md` al día | IL3.3 |
| 15 | 15 API y contenedores | FastAPI con pydantic, Dockerfile multi-etapa con uv, compose, healthcheck | `docker compose up --build` levanta API + dashboard | IL3.4 |
| 16 | **EP3** · instrucciones EFT | Defensa del producto integrado; se entrega el caso de la EFT | **EP3**: producto integrado | IL3.1-IL3.4 |

Formativa 3 (semana 15, 45 min): revisión cruzada de pull requests entre equipos con la
plantilla de PR; cada revisión deja al menos un comentario accionable.

## EFT (semanas 17-18)

| Sem. | Trabajo | Entregable |
|---|---|---|
| 17 | Taller guiado: aplicar la plantilla al caso de la EFT; revisión de avance a mitad de semana | Repositorio con CI en verde y API funcionando |
| 18 | Defensa: demo en vivo desde contenedores, informe ejecutivo, pregunta individual sobre el código | Producto completo + informe + registro de uso de IA |

## Distribución de horas

| Bloque | Semanas | Horas pedagógicas |
|---|---|---|
| EA1 | 1-5 | 25 (incluye EP1) |
| EA2 | 6-11 | 30 (incluye EP2) |
| EA3 | 12-16 | 25 (incluye EP3) |
| EFT | 17-18 | 10 |
| **Total** | | **90** |
