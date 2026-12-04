"""Entrenamiento, evaluación y persistencia del modelo (IL2.1-IL2.3).

uv run python -m proyecto_ds.modelo     # entrena y guarda en modelos/modelo.joblib
"""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from proyecto_ds.config import (
    CATEGORICAS,
    DATOS_CRUDOS,
    NUMERICAS,
    OBJETIVO,
    SEMILLA,
    ruta_modelo,
)
from proyecto_ds.ingesta import leer_csv
from proyecto_ds.limpieza import limpiar


def construir_pipeline(estimador=None) -> Pipeline:
    """Preprocesamiento dentro del Pipeline: se ajusta solo con entrenamiento."""
    preprocesador = ColumnTransformer(
        [
            ("num", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), NUMERICAS),
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAS),
        ],
        verbose_feature_names_out=False,
    )
    estimador = estimador or LogisticRegression(max_iter=2000)
    return Pipeline([("prep", preprocesador), ("modelo", estimador)]).set_output(transform="pandas")


def entrenar(datos: pd.DataFrame) -> tuple[Pipeline, dict]:
    """Partición estratificada, búsqueda con validación cruzada y una evaluación final."""
    X, y = datos[NUMERICAS + CATEGORICAS], datos[OBJETIVO]
    X_ent, X_pru, y_ent, y_pru = train_test_split(
        X, y, test_size=0.25, stratify=y, random_state=SEMILLA
    )
    rejilla = [
        {"modelo": [LogisticRegression(max_iter=2000)], "modelo__C": [0.1, 1.0, 10.0]},
        {
            "modelo": [RandomForestClassifier(n_estimators=200, random_state=SEMILLA)],
            "modelo__max_depth": [3, None],
        },
    ]
    busqueda = GridSearchCV(
        construir_pipeline(),
        rejilla,
        scoring="f1_macro",
        cv=StratifiedKFold(5, shuffle=True, random_state=SEMILLA),
        n_jobs=1,
    )
    busqueda.fit(X_ent, y_ent)
    metricas = {
        "f1_macro_cv": round(float(busqueda.best_score_), 4),
        "f1_macro_prueba": round(
            float(f1_score(y_pru, busqueda.predict(X_pru), average="macro")), 4
        ),
        "mejor_modelo": type(busqueda.best_params_["modelo"]).__name__,
        "n_entrenamiento": len(X_ent),
        "n_prueba": len(X_pru),
    }
    return busqueda.best_estimator_, metricas


def guardar(modelo: Pipeline, metricas: dict, ruta: Path) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(modelo, ruta)
    ruta.with_suffix(".json").write_text(json.dumps(metricas, indent=2), encoding="utf-8")


def cargar(ruta: Path | None = None) -> Pipeline:
    return joblib.load(ruta or ruta_modelo())


def main() -> None:
    datos = limpiar(leer_csv(DATOS_CRUDOS / "ejemplo_pinguinos.csv"))
    modelo, metricas = entrenar(datos)
    guardar(modelo, metricas, ruta_modelo())
    print(json.dumps(metricas, indent=2))


if __name__ == "__main__":
    main()
