"""Limpieza reproducible (IL1.3). Funciones puras: entra un DataFrame, sale otro."""

from __future__ import annotations

import pandas as pd

from proyecto_ds.config import NUMERICAS
from proyecto_ds.validacion import ESQUEMA_CRUDO, ESQUEMA_LIMPIO


def limpiar(crudo: pd.DataFrame) -> pd.DataFrame:
    """Valida la entrada, aplica las decisiones de limpieza y valida la salida.

    Decisiones del ejemplo (documentarlas en ``docs/decisiones.md``):

    1. Duplicados exactos: se eliminan.
    2. Filas sin ninguna medida numérica: se eliminan (no hay nada que imputar con sentido).
    3. ``sex`` faltante: categoría explícita ``"desconocido"`` (no se inventa el sexo).
    4. Las medidas faltantes restantes **no** se imputan aquí: se imputan dentro del
       Pipeline del modelo, para no filtrar información del conjunto de prueba.
    """
    datos = ESQUEMA_CRUDO.validate(crudo, lazy=True)
    datos = datos.drop_duplicates()
    datos = datos.dropna(subset=NUMERICAS, how="all")
    datos = datos.assign(sex=datos["sex"].fillna("desconocido").astype("str"))
    datos = datos.dropna(subset=NUMERICAS).reset_index(drop=True)
    return ESQUEMA_LIMPIO.validate(datos, lazy=True)
