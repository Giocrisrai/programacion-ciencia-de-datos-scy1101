"""Calcula lo que muestra el video con el paquete scy1101 y los datos del repositorio.

Los ejemplos son propios del video: no repiten los ejercicios ni revelan sus respuestas.
Cada afirmación se comprueba antes de dibujar; si deja de cumplirse, falla.
"""

import json
import tempfile
from pathlib import Path

import pandas as pd
from pandera.errors import SchemaErrors

from scy1101 import datos, esquemas, integracion, integridad

COLUMNAS = {
    "id_boleta": "Receipt",
    "id_producto": "Product",
    "cantidad": "Quantity",
    "precio_unitario": "Price (CLP)",
    "medio_pago": "Payment",
}
# fila -> (columna, valor malo sembrado por el video, explicación)
ERRORES = {
    1: ("cantidad", 500, "Nobody buys 500 at once"),
    2: ("id_producto", "P99", "This product does not exist"),
    3: ("precio_unitario", -4990, "A price cannot be negative"),
    4: ("medio_pago", "cheque", "Not an accepted payment type"),
}


def exigir(condicion, mensaje: str) -> None:
    if not condicion:
        raise SystemExit(f"El video afirmaría algo que no se cumple: {mensaje}")


def contrato() -> dict:
    """Seis ventas, cuatro con un error: el contrato pandera del curso encuentra los cuatro."""
    ventas = datos.generar_retail()["ventas"].drop_duplicates("id_boleta").head(6)
    ventas = ventas.reset_index(drop=True)
    esquemas.ESQUEMA_VENTAS.validate(ventas, lazy=True)  # antes de sembrar no hay errores
    for fila, (columna, valor, _) in ERRORES.items():
        ventas.loc[fila, columna] = valor
    try:
        esquemas.ESQUEMA_VENTAS.validate(ventas, lazy=True)
        fallas = set()
    except SchemaErrors as error:
        casos = error.failure_cases
        fallas = {(int(i), c) for i, c in zip(casos["index"], casos["column"], strict=True)}
    exigir(fallas == {(f, c) for f, (c, _, _) in ERRORES.items()}, "detecta justo los 4 errores")
    nombres = list(COLUMNAS)
    return {
        "head": list(COLUMNAS.values()),
        "rows": [[str(v) for v in fila] for fila in ventas[nombres].to_numpy().tolist()],
        "bad": [[f, nombres.index(c), motivo] for f, (c, _, motivo) in ERRORES.items()],
    }


def huella() -> dict:
    """Un solo dígito distinto en un archivo cambia casi toda su huella SHA-256."""
    original = datos.DATOS_ABIERTOS / "pinguinos.csv"
    texto = original.read_text(encoding="utf-8")
    linea = texto.split("\n")[1]
    alterada = linea.replace("39.1", "39.2", 1)
    exigir(sum(a != b for a, b in zip(linea, alterada, strict=True)) == 1, "cambia un carácter")
    with tempfile.TemporaryDirectory() as carpeta:
        copia = Path(carpeta) / original.name
        copia.write_bytes(original.read_bytes())
        manifiesto = integridad.crear_manifiesto([copia], Path(carpeta))
        exigir(not integridad.verificar_manifiesto(manifiesto, Path(carpeta)), "copia íntegra")
        copia.write_bytes(original.read_bytes().replace(linea.encode(), alterada.encode(), 1))
        exigir(integridad.verificar_manifiesto(manifiesto, Path(carpeta)), "detecta el cambio")
        huellas = [manifiesto[copia.name]["sha256"], integridad.sha256_archivo(copia)]
    cambian = sum(a != b for a, b in zip(*huellas, strict=True))
    exigir(cambian >= 50, "cambia la mayor parte de la huella")
    return {"lines": [linea, alterada], "hashes": huellas, "changed": cambian}


def cruce() -> dict:
    """Un día repetido en el clima duplica ventas en silencio; el curso exige que falle."""
    fechas = pd.to_datetime(["2025-06-02", "2025-06-03", "2025-06-04"])
    ventas = pd.DataFrame({"ciudad": "santiago", "fecha": fechas, "unidades": [10, 20, 30]})
    lluvia = [0.0, 6.0, 6.0, 0.0]
    clima = pd.DataFrame(
        {"ciudad": "santiago", "fecha": fechas[[0, 1, 1, 2]], "precipitacion_mm": lluvia}
    )
    unida = ventas.merge(clima, on=["ciudad", "fecha"], how="left")
    exigir(unida["unidades"].sum() == 80 and ventas["unidades"].sum() == 60, "infla el total")
    try:
        integracion.integrar_clima(ventas, clima)
        exigir(False, "el cruce del curso rechaza la fila repetida")
    except pd.errors.MergeError:
        pass

    def filas(tabla, columna, texto):
        return [
            [f.strftime("%a"), texto(v)]
            for f, v in zip(tabla["fecha"], tabla[columna], strict=True)
        ]

    return {
        "sales": filas(ventas, "unidades", str),
        "weather": filas(clima, "precipitacion_mm", lambda v: "rain" if v > 1 else "dry"),
        "joined": filas(unida, "unidades", str),
        "totals": [int(ventas["unidades"].sum()), int(unida["unidades"].sum())],
    }


def calcular() -> dict:
    return {"contract": contrato(), "hash": huella(), "join": cruce()}


if __name__ == "__main__":
    print(json.dumps(calcular()))
