import pandas as pd
import pytest

from scy1101 import integracion
from scy1101.clima import clima_2025_sin_red
from scy1101.datos import generar_retail


@pytest.fixture(scope="module")
def retail():
    return generar_retail(n_clientes=300, boletas_por_dia=4)


def test_ventas_diarias_suman_el_total(retail):
    diarias = integracion.ventas_diarias_por_categoria(
        retail["ventas"], retail["productos"], retail["tiendas"]
    )
    assert diarias["unidades"].sum() == retail["ventas"]["cantidad"].sum()
    assert not diarias.duplicated(["ciudad", "fecha", "categoria"]).any()


def test_integrar_clima_no_multiplica_filas(retail):
    diarias = integracion.ventas_diarias_por_categoria(
        retail["ventas"], retail["productos"], retail["tiendas"]
    )
    tabla = integracion.integrar_clima(diarias, clima_2025_sin_red())
    assert len(tabla) == len(diarias)
    assert tabla["precipitacion_mm"].notna().all()
    clima_duplicado = pd.concat([clima_2025_sin_red()] * 2)
    with pytest.raises(pd.errors.MergeError):
        integracion.integrar_clima(diarias, clima_duplicado)


def test_cuota_por_clima_muestra_el_efecto_lluvia():
    cuota = integracion.cuota_por_clima(integracion.tabla_integrada())
    assert cuota["lluvia"] > 3 * cuota["seco"]
