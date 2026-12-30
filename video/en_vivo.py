"""Abre la API y el dashboard del curso y graba lo que responden de verdad."""

import base64
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from contextlib import contextmanager
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
API, TABLERO = 18000, 18501
PINGUINO = {
    "bill_length_mm": 44.0,
    "bill_depth_mm": 18.4,
    "flipper_length_mm": 195,
    "body_mass_g": 3700,
    "island": "Dream",
    "sex": "female",
}


@contextmanager
def servicio(argumentos: list[str], salud: str, **entorno):
    """Levanta un proceso solo en 127.0.0.1, espera a que responda y lo cierra al salir."""
    with tempfile.TemporaryFile("w+") as registro:
        proceso = subprocess.Popen(
            [sys.executable, "-m", *argumentos],
            cwd=RAIZ,
            env={**os.environ, **entorno},
            stdout=registro,
            stderr=subprocess.STDOUT,
        )
        try:
            for _ in range(240):
                try:
                    urllib.request.urlopen(salud, timeout=2).close()
                    break
                except OSError:
                    if proceso.poll() is not None:
                        break
                    time.sleep(0.25)
            else:
                proceso.kill()
            if proceso.poll() is not None:
                registro.seek(0)
                raise SystemExit(f"No arrancó {argumentos[0]}:\n{registro.read()[-600:]}")
            yield
        finally:
            proceso.terminate()
            proceso.wait(20)


def predecir(cuerpo: dict) -> tuple[int, dict]:
    pedido = urllib.request.Request(
        f"http://127.0.0.1:{API}/predict",
        json.dumps(cuerpo).encode(),
        {"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(pedido, timeout=20) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as error:
        return error.code, json.load(error)


def grabar_api() -> dict:
    with tempfile.TemporaryDirectory() as carpeta:
        orden = ["uvicorn", "--app-dir", "apps", "api_modelo:app", "--port", str(API)]
        modelo = f"{carpeta}/modelo.joblib"
        with servicio(orden, f"http://127.0.0.1:{API}/health", SCY1101_MODELO=modelo):
            bien, prediccion = predecir(PINGUINO)
            mal, rechazo = predecir({**PINGUINO, "body_mass_g": 3.7})
    if (bien, mal, len(rechazo["detail"])) != (200, 422, 1):
        raise SystemExit(f"La API no respondió lo esperado: {bien} {mal} {rechazo}")
    return {
        "request": list(PINGUINO.items()),
        "species": prediccion["especie"],
        "probabilities": list(prediccion["probabilidades"].items()),
        "wrong": ["body_mass_g", 3.7],
        "error": rechazo["detail"][0]["msg"],
    }


def grabar_tablero(navegador, escala: float) -> dict:
    """Usa el dashboard como una persona: tres fotos y los puntos donde hizo clic."""
    pagina = navegador.new_page(
        viewport={"width": 1660, "height": 720}, device_scale_factor=escala, locale="es-CL"
    )
    fotos, clics = [], []

    def foto():
        pagina.wait_for_function(
            "() => !document.querySelector('[data-testid=stStatusWidget]')", timeout=30_000
        )
        pagina.wait_for_timeout(1500)  # transición de los gráficos
        fotos.append("data:image/png;base64," + base64.b64encode(pagina.screenshot()).decode())

    def pulsar(elemento):
        caja = elemento.bounding_box()
        clics.append([caja["x"] + caja["width"] / 2, caja["y"] + caja["height"] / 2])
        elemento.click()

    orden = ["streamlit", "run", "apps/dashboard_streamlit.py", f"--server.port={TABLERO}"]
    orden += ["--server.address=127.0.0.1", "--server.headless=true"]
    orden += ["--browser.gatherUsageStats=false", "--client.toolbarMode=minimal"]
    with servicio(orden, f"http://127.0.0.1:{TABLERO}/_stcore/health"):
        pagina.goto(f"http://127.0.0.1:{TABLERO}")
        pagina.locator(".js-plotly-plot .legend").first.wait_for(timeout=60_000)
        foto()
        lateral = pagina.locator("[data-testid=stSidebar]")
        venta = pagina.locator("[data-testid=stMetricValue]").first
        antes = venta.inner_text()
        quitar = lateral.get_by_role("button", name="Remove Santiago")
        pulsar(quitar)
        quitar.wait_for(state="detached")
        foto()
        if venta.inner_text() == antes:
            raise SystemExit("El filtro de ciudad no cambió los indicadores")
        pulsar(lateral.get_by_text("Analista"))
        puntos = pagina.locator(".js-plotly-plot").nth(1)
        puntos.wait_for()
        puntos.scroll_into_view_if_needed()
        foto()
        errores = pagina.locator("[data-testid=stException]").count()
    pagina.close()
    if errores:
        raise SystemExit("El dashboard mostró un error")
    return {"shots": fotos, "clicks": clics}
