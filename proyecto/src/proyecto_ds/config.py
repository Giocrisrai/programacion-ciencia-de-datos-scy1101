"""Configuración por variables de entorno (nunca secretos en el código)."""

from __future__ import annotations

import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
DATOS_CRUDOS = RAIZ / "datos" / "crudos"
SALIDAS = RAIZ / "salidas"

#: Variable objetivo y columnas del ejemplo. Cámbienlas por las de su caso.
OBJETIVO = "species"
NUMERICAS = ["bill_length_mm", "bill_depth_mm", "flipper_length_mm", "body_mass_g"]
CATEGORICAS = ["island", "sex"]
SEMILLA = 2027


def ruta_modelo() -> Path:
    """Ruta del modelo entrenado; se puede cambiar con ``PROYECTO_RUTA_MODELO``."""
    ruta = Path(os.environ.get("PROYECTO_RUTA_MODELO", "modelos/modelo.joblib"))
    return ruta if ruta.is_absolute() else RAIZ / ruta
