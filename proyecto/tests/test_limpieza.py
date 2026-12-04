import pandas as pd
import pandera.pandas as pa
import pytest

from proyecto_ds.config import NUMERICAS
from proyecto_ds.limpieza import limpiar


def test_limpieza_cumple_el_contrato(crudo):
    limpio = limpiar(crudo)
    assert limpio[NUMERICAS].notna().all().all()
    assert not limpio.duplicated().any()
    assert set(limpio["sex"]) <= {"male", "female", "desconocido"}
    # Solo se pierden las 2 filas sin medidas: el resto se conserva.
    assert len(limpio) == len(crudo) - 2


def test_limpieza_elimina_duplicados(crudo):
    duplicado = pd.concat([crudo, crudo.head(5)], ignore_index=True)
    assert len(limpiar(duplicado)) == len(limpiar(crudo))


def test_limpieza_rechaza_valores_imposibles(crudo):
    malo = crudo.copy()
    malo.loc[0, "body_mass_g"] = 99999.0
    with pytest.raises(pa.errors.SchemaErrors):
        limpiar(malo)
