import pandas as pd
import pytest

from proyecto_ds.config import DATOS_CRUDOS
from proyecto_ds.ingesta import leer_csv
from proyecto_ds.limpieza import limpiar
from proyecto_ds.modelo import entrenar


@pytest.fixture(scope="session")
def crudo() -> pd.DataFrame:
    return leer_csv(DATOS_CRUDOS / "ejemplo_pinguinos.csv")


@pytest.fixture(scope="session")
def entrenado(crudo):
    """Un solo entrenamiento para toda la sesión de tests (es lo más lento)."""
    return entrenar(limpiar(crudo))
