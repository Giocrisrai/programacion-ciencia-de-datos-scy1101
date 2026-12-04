"""Constructores de pipelines de scikit-learn sin fuga de datos (IL2.1-IL2.3).

La regla que protege todo el EA2: **cualquier cosa que aprenda de los datos** (media para
imputar, desviación para escalar, categorías para codificar) **va dentro del Pipeline**.
Así ``fit`` solo la ve en los pliegues de entrenamiento y la validación cruzada mide lo
que pasaría con datos nuevos.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import cross_validate
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def construir_preprocesador(
    numericas: list[str],
    categoricas: list[str],
    escalar: bool = True,
) -> ColumnTransformer:
    """Imputa y escala las numéricas; imputa y codifica *one-hot* las categóricas.

    - ``OneHotEncoder(handle_unknown="ignore")``: una categoría nueva en producción se
      codifica como todo ceros en vez de romper la predicción.
    - ``verbose_feature_names_out=False``: nombres de columna legibles (``age`` en vez de
      ``num__age``) cuando se usa ``set_output(transform="pandas")``.
    """
    pasos_num = [SimpleImputer(strategy="median")]
    if escalar:
        pasos_num.append(StandardScaler())
    return ColumnTransformer(
        [
            ("num", make_pipeline(*pasos_num), numericas),
            (
                "cat",
                make_pipeline(
                    SimpleImputer(strategy="most_frequent"),
                    OneHotEncoder(handle_unknown="ignore", sparse_output=False),
                ),
                categoricas,
            ),
        ],
        verbose_feature_names_out=False,
    )


def construir_pipeline(
    estimador: BaseEstimator,
    numericas: list[str],
    categoricas: list[str],
    escalar: bool = True,
) -> Pipeline:
    """``Pipeline(preprocesamiento → estimador)`` con salida en pandas."""
    return Pipeline(
        [
            ("prep", construir_preprocesador(numericas, categoricas, escalar=escalar)),
            ("modelo", estimador),
        ]
    ).set_output(transform="pandas")


def resumen_cv(
    modelo: BaseEstimator,
    X: pd.DataFrame,
    y: pd.Series | np.ndarray,
    cv,
    metricas: list[str] | dict,
) -> pd.DataFrame:
    """Validación cruzada con varias métricas, resumida en media y desviación estándar.

    Returns:
        DataFrame con índice = métrica y columnas ``media``, ``desv``.
    """
    resultado = cross_validate(modelo, X, y, cv=cv, scoring=metricas, n_jobs=1)
    filas = {
        clave.removeprefix("test_"): {"media": valores.mean(), "desv": valores.std(ddof=1)}
        for clave, valores in resultado.items()
        if clave.startswith("test_")
    }
    return pd.DataFrame(filas).T
