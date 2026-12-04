"""Extracción de datos desde las tres fuentes que pide el proyecto (IL3.1).

- :func:`leer_csv`: archivo local, verificado contra su SHA-256 (IL1.5).
- :func:`leer_sql`: base relacional vía SQLAlchemy 2.x con consulta parametrizada.
- :func:`leer_api_json`: API REST con caché en disco, reintentos y tiempo límite.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd


def sha256(ruta: Path) -> str:
    resumen = hashlib.sha256()
    with ruta.open("rb") as archivo:
        for bloque in iter(lambda: archivo.read(1 << 16), b""):
            resumen.update(bloque)
    return resumen.hexdigest()


def leer_csv(ruta: Path, sha256_esperado: str | None = None, **opciones) -> pd.DataFrame:
    """Lee un CSV; si se entrega la huella esperada y no coincide, se detiene."""
    if sha256_esperado is not None and sha256(ruta) != sha256_esperado:
        raise ValueError(f"{ruta.name} cambió: su SHA-256 no coincide con el registrado.")
    return pd.read_csv(ruta, **opciones)


def leer_sql(url: str, consulta: str, **parametros) -> pd.DataFrame:
    """Consulta SQL parametrizada (``:nombre``) contra cualquier motor de SQLAlchemy."""
    from sqlalchemy import create_engine, text

    motor = create_engine(url)
    try:
        with motor.connect() as conexion:
            return pd.read_sql(text(consulta), conexion, params=parametros)
    finally:
        motor.dispose()


def leer_api_json(
    url: str,
    parametros: dict,
    carpeta_cache: Path | None = None,
    reintentos: int = 3,
    timeout: float = 20.0,
) -> dict:
    """GET a una API REST que responde JSON, con caché por parámetros."""
    import httpx

    clave = hashlib.sha256(json.dumps([url, parametros], sort_keys=True).encode()).hexdigest()
    ruta_cache = carpeta_cache / f"{clave[:16]}.json" if carpeta_cache else None
    if ruta_cache is not None and ruta_cache.exists():
        return json.loads(ruta_cache.read_text(encoding="utf-8"))
    transporte = httpx.HTTPTransport(retries=reintentos)
    with httpx.Client(transport=transporte, timeout=timeout) as cliente:
        respuesta = cliente.get(url, params=parametros)
        respuesta.raise_for_status()
        datos = respuesta.json()
    if ruta_cache is not None:
        ruta_cache.parent.mkdir(parents=True, exist_ok=True)
        ruta_cache.write_text(json.dumps(datos), encoding="utf-8")
    return datos
