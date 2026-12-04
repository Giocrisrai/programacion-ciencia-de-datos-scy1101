"""Conversión a texto que conserva los faltantes en pandas 2.x y 3."""

from __future__ import annotations

import numpy as np
import pandas as pd


def como_texto(serie: pd.Series) -> pd.Series:
    """Convierte a texto sin transformar los faltantes en ``"nan"`` o ``"None"``.

    En pandas 3 ``astype("str")`` devuelve el dtype ``str`` y deja ``NaN`` como faltante.
    En pandas 2.x (el de Google Colab) devuelve ``object`` y escribe ``"nan"``/``"None"``
    como texto, así que ahí se vuelven a marcar como faltantes.
    """
    faltan = serie.isna()
    texto = serie.astype("str")
    if texto.dtype == object:
        texto = texto.mask(faltan, np.nan)
    return texto
