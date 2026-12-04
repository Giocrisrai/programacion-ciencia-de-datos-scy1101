"""Diagnóstico y limpieza de datos (IL1.3).

Funciones puras: reciben datos y devuelven datos; no imprimen ni grafican. Así se pueden
testear y reutilizar en el proyecto semestral.
"""

from __future__ import annotations

import unicodedata

import numpy as np
import pandas as pd

from scy1101._texto import como_texto


def informe_calidad(datos: pd.DataFrame) -> pd.DataFrame:
    """Resumen por columna: tipo, nulos, porcentaje de nulos y valores distintos.

    Returns:
        Un DataFrame indexado por nombre de columna, ordenado por ``pct_nulos`` descendente.
    """
    informe = pd.DataFrame(
        {
            "dtype": datos.dtypes.astype(str),
            "nulos": datos.isna().sum(),
            "pct_nulos": (datos.isna().mean() * 100).round(2),
            "distintos": datos.nunique(dropna=True),
        }
    )
    return informe.sort_values("pct_nulos", ascending=False)


def outliers_iqr(serie: pd.Series, k: float = 1.5) -> pd.Series:
    """Marca valores fuera de las vallas de Tukey.

    .. math::

        x < Q_1 - k\\,\\mathrm{IQR} \\quad\\lor\\quad x > Q_3 + k\\,\\mathrm{IQR},
        \\qquad \\mathrm{IQR} = Q_3 - Q_1

    Los nulos no se marcan (se tratan aparte). Devuelve una máscara booleana alineada.
    """
    q1, q3 = serie.quantile([0.25, 0.75])
    iqr = q3 - q1
    return (serie < q1 - k * iqr) | (serie > q3 + k * iqr)


def outliers_mad(serie: pd.Series, umbral: float = 3.5) -> pd.Series:
    """Marca outliers con el z-score robusto de Iglewicz y Hoaglin.

    .. math::

        M_i = \\frac{0{,}6745\\,(x_i - \\tilde{x})}{\\mathrm{MAD}}, \\qquad
        \\mathrm{MAD} = \\operatorname{mediana}(|x_i - \\tilde{x}|)

    Se marca ``|M_i| > umbral``. A diferencia del z-score clásico, la mediana y la MAD no
    se dejan arrastrar por los propios outliers. Si ``MAD = 0`` no marca nada.
    """
    mediana = serie.median()
    mad = (serie - mediana).abs().median()
    if mad == 0 or np.isnan(mad):
        return pd.Series(False, index=serie.index)
    return (0.6745 * (serie - mediana) / mad).abs() > umbral


def normalizar_texto(serie: pd.Series) -> pd.Series:
    """Minúsculas, sin tildes y sin espacios sobrantes: ``" Débito "`` → ``"debito"``."""

    def _sin_tildes(texto: str) -> str:
        descompuesto = unicodedata.normalize("NFKD", texto)
        return "".join(c for c in descompuesto if not unicodedata.combining(c))

    limpia = como_texto(serie).str.strip().str.lower()
    return como_texto(limpia.map(_sin_tildes, na_action="ignore"))


def parsear_fechas_mixtas(serie: pd.Series) -> pd.Series:
    """Convierte texto con fechas ISO (``aaaa-mm-dd``) y chilenas (``dd/mm/aaaa``).

    Se prueba cada formato **explícito** por separado: ``format="mixed"`` adivina fila a
    fila y puede confundir ``03/04`` (¿3 de abril o 4 de marzo?). Lo que no calza con
    ninguno queda como ``NaT`` para revisarlo, en vez de inventar una fecha.
    """
    iso = pd.to_datetime(serie, format="%Y-%m-%d", errors="coerce")
    chilena = pd.to_datetime(serie, format="%d/%m/%Y", errors="coerce")
    return iso.fillna(chilena)
