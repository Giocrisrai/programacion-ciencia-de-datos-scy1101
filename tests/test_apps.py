"""Apps del curso: dashboard Streamlit, dashboard Dash y API FastAPI, sin navegador ni red."""

import pytest
from fastapi.testclient import TestClient
from streamlit.testing.v1 import AppTest

from scy1101.integracion import tabla_integrada
from scy1101.rutas import RAIZ

RUTA_STREAMLIT = str(RAIZ / "apps" / "dashboard_streamlit.py")
PINGUINO = {
    "bill_length_mm": 45.2,
    "bill_depth_mm": 14.8,
    "flipper_length_mm": 215,
    "body_mass_g": 5100,
    "island": "Biscoe",
    "sex": "female",
}


@pytest.fixture(scope="module")
def tabla():
    return tabla_integrada()


# --- Streamlit -------------------------------------------------------------


def test_streamlit_arranca_y_muestra_kpis():
    app = AppTest.from_file(RUTA_STREAMLIT, default_timeout=60).run()
    assert not app.exception
    assert len(app.metric) == 3
    assert app.metric[2].value.startswith("x")
    assert "lluvia" in app.title[0].value


def test_streamlit_audiencia_y_filtro_vacio():
    app = AppTest.from_file(RUTA_STREAMLIT, default_timeout=60).run()
    app.sidebar.radio[0].set_value("Analista").run()
    assert not app.exception
    assert len(app.dataframe) == 1  # el analista ve la tabla; la gerencia no
    app.sidebar.multiselect[0].set_value([]).run()
    assert "No hay datos" in app.warning[0].value


def test_kpis_y_filtrar(tabla):
    import dashboard_streamlit as ds

    indicadores = ds.kpis(tabla)
    assert indicadores["multiplicador_lluvia"] > 3
    sin_lluvia = ds.filtrar(tabla, ["santiago"], ["abrigo", "hogar"])
    assert set(sin_lluvia["ciudad"]) == {"santiago"}
    assert (
        ds.kpis(sin_lluvia)["multiplicador_lluvia"] != ds.kpis(sin_lluvia)["multiplicador_lluvia"]
    )  # NaN: sin la categoría lluvia no hay multiplicador


# --- Dash ------------------------------------------------------------------


def test_dash_layout_y_callback(tabla):
    import dashboard_dash as dd
    from dash.exceptions import ObsoleteAttributeException

    app = dd.crear_app(tabla)
    assert "grafico-categorias.figure" in app.callback_map
    with pytest.raises(ObsoleteAttributeException):
        app.run_server  # noqa: B018 - eliminado en Dash 3: se arranca con app.run
    figura = dd.figura_categorias(tabla, "valparaiso")
    assert "Valparaíso" in figura.layout.title.text
    assert {traza.name for traza in figura.data} == set(dd.COLORES)


# --- FastAPI ---------------------------------------------------------------


@pytest.fixture()
def cliente(tmp_path, monkeypatch):
    monkeypatch.setenv("SCY1101_MODELO", str(tmp_path / "modelo.joblib"))
    import api_modelo

    with TestClient(api_modelo.app) as cliente:
        yield cliente


def test_api_health_y_modelo_guardado(cliente, tmp_path):
    respuesta = cliente.get("/health")
    assert respuesta.status_code == 200
    assert respuesta.json()["estado"] == "ok"
    assert (tmp_path / "modelo.joblib").exists()


def test_api_predice_gentoo(cliente):
    respuesta = cliente.post("/predict", json=PINGUINO)
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["especie"] == "Gentoo"
    assert sum(cuerpo["probabilidades"].values()) == pytest.approx(1, abs=1e-3)


def test_api_acepta_sexo_desconocido(cliente):
    sin_sexo = {k: v for k, v in PINGUINO.items() if k != "sex"}
    assert cliente.post("/predict", json=sin_sexo).status_code == 200


@pytest.mark.parametrize(
    ("cambio", "campo"),
    [({"bill_length_mm": 450}, "bill_length_mm"), ({"island": "Marte"}, "island")],
)
def test_api_rechaza_entradas_invalidas(cliente, cambio, campo):
    respuesta = cliente.post("/predict", json={**PINGUINO, **cambio})
    assert respuesta.status_code == 422
    assert respuesta.json()["detail"][0]["loc"][-1] == campo
