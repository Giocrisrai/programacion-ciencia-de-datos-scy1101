import json

import httpx
import pytest

from scy1101 import bd, clima, datos


def test_fixture_sin_red_filtra_rango():
    cliente = clima.ClienteOpenMeteo(offline=True)
    tabla = cliente.diario("santiago", "2025-06-01", "2025-06-30")
    assert len(tabla) == 30
    assert list(tabla.columns) == ["ciudad", "fecha", "temp_max", "temp_min", "precipitacion_mm"]
    assert cliente.solicitudes_a_red == 0


def test_fixture_sin_red_rechaza_fechas_fuera_de_rango():
    with pytest.raises(ValueError, match="Sin red"):
        clima.ClienteOpenMeteo(offline=True).diario("santiago", "2024-12-01", "2025-01-10")


def test_ciudad_desconocida():
    with pytest.raises(KeyError):
        clima.ClienteOpenMeteo(offline=False)._parametros("arica", "2025-01-01", "2025-01-02")


def test_cache_evita_segunda_solicitud(tmp_path, monkeypatch):
    """Con un transporte simulado: la segunda llamada sale de la caché, no de la red."""
    respuesta = json.loads(
        (clima.FIXTURES / "open_meteo" / "santiago_2025.json").read_text(encoding="utf-8")
    )
    llamadas = []

    def manejador(solicitud: httpx.Request) -> httpx.Response:
        llamadas.append(solicitud.url.params["start_date"])
        return httpx.Response(200, json=respuesta)

    monkeypatch.setattr(httpx, "HTTPTransport", lambda retries=0: httpx.MockTransport(manejador))
    cliente = clima.ClienteOpenMeteo(carpeta_cache=tmp_path, offline=False)
    cliente.diario("santiago", "2025-01-01", "2025-12-31")
    cliente.diario("santiago", "2025-01-01", "2025-12-31")
    assert llamadas == ["2025-01-01"]
    assert cliente.solicitudes_a_red == 1
    assert len(list(tmp_path.glob("santiago_*.json"))) == 1


def test_bd_retail_sqlalchemy(tmp_path):
    retail = datos.generar_retail(n_clientes=100, boletas_por_dia=1)
    motor = bd.crear_bd_retail(f"sqlite:///{tmp_path / 'retail.db'}", retail)
    conteo = bd.consultar(motor, "SELECT COUNT(*) AS n FROM ventas")
    assert conteo.loc[0, "n"] == len(retail["ventas"])
    por_tienda = bd.consultar(
        motor, "SELECT COUNT(*) AS n FROM ventas WHERE id_tienda = :t", t="T01"
    )
    assert por_tienda.loc[0, "n"] == (retail["ventas"]["id_tienda"] == "T01").sum()
    # Idempotente: volver a crear no duplica filas.
    motor = bd.crear_bd_retail(f"sqlite:///{tmp_path / 'retail.db'}", retail)
    assert bd.consultar(motor, "SELECT COUNT(*) AS n FROM ventas").loc[0, "n"] == len(
        retail["ventas"]
    )
