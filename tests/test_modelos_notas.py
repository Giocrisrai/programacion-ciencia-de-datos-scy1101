import numpy as np
import pandas as pd
import pytest
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold

from scy1101 import datos, modelos, notas


def test_pipeline_bank_sin_fuga_y_con_nombres():
    bank = datos.cargar_bank()
    X = bank[["age", "balance", "job", "housing"]]
    y = (bank["y"] == "yes").astype(int)
    pipe = modelos.construir_pipeline(
        LogisticRegression(max_iter=1000), ["age", "balance"], ["job", "housing"]
    )
    pipe.fit(X, y)
    columnas = pipe[:-1].transform(X.head()).columns
    assert "age" in columnas and "housing_yes" in columnas
    # Categoría nunca vista: no rompe.
    nuevo = X.head(1).assign(job="astronauta")
    assert pipe.predict_proba(nuevo).shape == (1, 2)


def test_resumen_cv():
    bank = datos.cargar_bank()
    X, y = bank[["age", "balance"]], (bank["y"] == "yes").astype(int)
    pipe = modelos.construir_pipeline(LogisticRegression(), ["age", "balance"], [])
    tabla = modelos.resumen_cv(
        pipe, X, y, StratifiedKFold(5, shuffle=True, random_state=0), ["roc_auc", "f1"]
    )
    assert set(tabla.index) == {"roc_auc", "f1"}
    assert 0.5 < tabla.loc["roc_auc", "media"] < 1


@pytest.mark.parametrize(
    ("puntaje", "esperada"),
    [(0, 1.0), (60, 4.0), (100, 7.0), (30, 2.5), (80, 5.5)],
)
def test_nota_desde_puntaje(puntaje, esperada):
    assert notas.nota_desde_puntaje(puntaje, 100) == esperada


def test_nota_desde_logros_y_validaciones():
    pesos = {"IL1.1": 0.5, "IL1.2": 0.5}
    assert notas.nota_desde_logros({"IL1.1": 100, "IL1.2": 60}, pesos) == 5.5
    with pytest.raises(ValueError, match="suman"):
        notas.nota_desde_logros({"IL1.1": 100, "IL1.2": 60}, {"IL1.1": 0.5, "IL1.2": 0.6})
    with pytest.raises(ValueError, match="inválidos"):
        notas.nota_desde_logros({"IL1.1": 90, "IL1.2": 60}, pesos)


def test_nota_final_pondera_60_40():
    assert notas.nota_final(7.0, 7.0, 7.0, 7.0) == 7.0
    # 0,6·(0,3·4 + 0,3·5 + 0,4·6) + 0,4·5 = 0,6·5,1 + 2,0 = 5,06 → 5,1
    assert notas.nota_final(4.0, 5.0, 6.0, 5.0) == 5.1
    assert np.isclose(sum(notas.PESOS_PARCIALES.values()), 1.0)
    assert pd.api.types.is_float(notas.nota_final(1, 1, 1, 1))
