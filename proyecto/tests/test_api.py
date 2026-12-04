import pytest
from fastapi.testclient import TestClient

from proyecto_ds import api
from proyecto_ds.modelo import guardar

GENTOO = {
    "island": "Biscoe",
    "sex": "female",
    "bill_length_mm": 46.5,
    "bill_depth_mm": 14.5,
    "flipper_length_mm": 215,
    "body_mass_g": 5000,
}


@pytest.fixture(scope="module")
def cliente(entrenado, tmp_path_factory):
    ruta = tmp_path_factory.mktemp("modelo") / "modelo.joblib"
    guardar(*entrenado, ruta)
    with pytest.MonkeyPatch.context() as parche:
        parche.setenv("PROYECTO_RUTA_MODELO", str(ruta))
        api._modelo.cache_clear()
        yield TestClient(api.app)
        api._modelo.cache_clear()


def test_health(cliente):
    respuesta = cliente.get("/health")
    assert respuesta.status_code == 200
    assert respuesta.json()["modelo_disponible"] is True


def test_predict_gentoo(cliente):
    respuesta = cliente.post("/predict", json=GENTOO)
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["especie"] == "Gentoo"
    assert sum(cuerpo["probabilidades"].values()) == pytest.approx(1, abs=1e-3)


@pytest.mark.parametrize(
    "cambio", [{"island": "Chiloé"}, {"body_mass_g": -3}, {"bill_length_mm": "largo"}]
)
def test_predict_rechaza_entradas_invalidas(cliente, cambio):
    assert cliente.post("/predict", json=GENTOO | cambio).status_code == 422
