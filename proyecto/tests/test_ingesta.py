import json

import httpx
import pandas as pd
import pytest

from proyecto_ds import ingesta


def test_leer_csv_verifica_la_huella(tmp_path):
    ruta = tmp_path / "datos.csv"
    ruta.write_text("a,b\n1,2\n")
    huella = ingesta.sha256(ruta)
    assert ingesta.leer_csv(ruta, sha256_esperado=huella).shape == (1, 2)
    ruta.write_text("a,b\n1,3\n")
    with pytest.raises(ValueError, match="cambió"):
        ingesta.leer_csv(ruta, sha256_esperado=huella)


def test_leer_sql_parametrizado(tmp_path):
    url = f"sqlite:///{tmp_path / 'p.db'}"
    from sqlalchemy import create_engine

    motor = create_engine(url)
    pd.DataFrame({"ciudad": ["a", "b", "a"], "v": [1, 2, 3]}).to_sql("t", motor, index=False)
    motor.dispose()
    tabla = ingesta.leer_sql(url, "SELECT SUM(v) AS total FROM t WHERE ciudad = :c", c="a")
    assert tabla.loc[0, "total"] == 4


def test_leer_api_json_usa_cache(tmp_path, monkeypatch):
    llamadas = []

    def manejador(solicitud):
        llamadas.append(str(solicitud.url))
        return httpx.Response(200, json={"ok": True})

    monkeypatch.setattr(httpx, "HTTPTransport", lambda retries=0: httpx.MockTransport(manejador))
    for _ in range(2):
        assert ingesta.leer_api_json("https://api.ejemplo.cl/x", {"q": 1}, tmp_path) == {"ok": True}
    assert len(llamadas) == 1
    assert json.loads(next(tmp_path.glob("*.json")).read_text()) == {"ok": True}
