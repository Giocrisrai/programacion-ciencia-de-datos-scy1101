import pandas as pd
import pytest

from scy1101 import datos


@pytest.fixture(scope="module")
def retail():
    return datos.generar_retail()


def test_conjuntos_abiertos_cargan_con_forma_conocida():
    assert datos.cargar_pinguinos().shape == (344, 8)
    bank = datos.cargar_bank()
    assert bank.shape == (4521, 17)
    assert set(bank["y"]) == {"yes", "no"}
    bicis = datos.cargar_bicicletas()
    assert len(bicis) == 731
    assert (bicis["casual"] + bicis["registered"] == bicis["cnt"]).all()


def test_retail_es_reproducible(retail):
    otra = datos.generar_retail()
    pd.testing.assert_frame_equal(retail["ventas"], otra["ventas"])
    distinta = datos.generar_retail(semilla=1)
    assert not retail["ventas"]["cantidad"].equals(distinta["ventas"]["cantidad"])


def test_retail_tiene_claves_validas(retail):
    ventas = retail["ventas"]
    assert not ventas.duplicated(["id_boleta", "linea"]).any()
    assert ventas["id_tienda"].isin(retail["tiendas"]["id_tienda"]).all()
    assert ventas["id_producto"].isin(retail["productos"]["id_producto"]).all()
    conocidos = ventas["id_cliente"].dropna()
    assert conocidos.isin(retail["clientes"]["id_cliente"]).all()
    assert 0.25 < ventas["id_cliente"].isna().mean() < 0.35


def test_la_lluvia_sube_la_categoria_lluvia(retail):
    """La señal que el EA3 descubre al cruzar con la API de clima tiene que existir."""
    from scy1101.clima import clima_2025_sin_red

    v = retail["ventas"].merge(retail["productos"], on="id_producto")
    v = v.merge(retail["tiendas"], on="id_tienda").merge(
        clima_2025_sin_red(), on=["ciudad", "fecha"]
    )
    con_lluvia = v["precipitacion_mm"] > 1
    cuota = v.assign(es_lluvia=v["categoria"] == "lluvia").groupby(con_lluvia)["es_lluvia"].mean()
    assert cuota[True] > 3 * cuota[False]


def test_ensuciar_registra_lo_que_siembra(retail):
    sucia, registro = datos.ensuciar(retail["ventas"])
    assert len(sucia) == len(retail["ventas"]) + registro["duplicados"]
    assert sucia.duplicated().sum() == registro["duplicados"]
    sin_dup = sucia.drop_duplicates()
    assert sin_dup["cantidad"].isna().sum() == registro["cantidad_nula"]
    assert (sin_dup["cantidad"] == 999).sum() == registro["cantidad_imposible"]
    assert (sin_dup["precio_unitario"] < 0).sum() == registro["precio_negativo"]
    assert sin_dup["fecha"].str.contains("/").sum() == registro["fecha_ddmmyyyy"]
