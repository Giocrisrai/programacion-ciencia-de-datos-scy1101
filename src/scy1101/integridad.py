"""Integridad y procedencia de datos (IL1.5).

- :func:`sha256_archivo` y el **manifiesto** (``MANIFEST.json``) detectan si un archivo
  cambió desde que se registró: un solo byte distinto cambia por completo la huella.
- :func:`huella_dataframe` hace lo mismo con una tabla en memoria (independiente del
  formato en disco).
- :class:`RegistroProcedencia` deja por escrito de dónde vino cada tabla y qué se le hizo.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

TAM_BLOQUE = 1 << 16  # 64 KiB: lee archivos grandes sin cargarlos enteros en memoria


def sha256_archivo(ruta: str | Path) -> str:
    """Huella SHA-256 (hexadecimal) de un archivo, leído por bloques."""
    resumen = hashlib.sha256()
    with Path(ruta).open("rb") as archivo:
        for bloque in iter(lambda: archivo.read(TAM_BLOQUE), b""):
            resumen.update(bloque)
    return resumen.hexdigest()


def crear_manifiesto(rutas: list[Path], base: Path) -> dict[str, dict]:
    """Manifiesto ``{ruta_relativa: {"sha256", "bytes"}}`` de una lista de archivos."""
    return {
        Path(r).relative_to(base).as_posix(): {
            "sha256": sha256_archivo(r),
            "bytes": Path(r).stat().st_size,
        }
        for r in sorted(rutas)
    }


def guardar_manifiesto(manifiesto: dict, destino: Path) -> None:
    destino.write_text(json.dumps(manifiesto, indent=2, ensure_ascii=False) + "\n", "utf-8")


def verificar_manifiesto(manifiesto: dict[str, dict], base: Path) -> list[str]:
    """Compara el manifiesto con el disco. Devuelve la lista de problemas (vacía = íntegro)."""
    problemas = []
    for relativa, esperado in manifiesto.items():
        ruta = base / relativa
        if not ruta.exists():
            problemas.append(f"falta: {relativa}")
        elif sha256_archivo(ruta) != esperado["sha256"]:
            problemas.append(f"modificado: {relativa}")
    return problemas


def huella_dataframe(datos: pd.DataFrame) -> str:
    """Huella SHA-256 del contenido de un DataFrame (incluye índice y nombres de columnas).

    Usa ``pd.util.hash_pandas_object``, que es determinista para el mismo contenido y los
    mismos dtypes. Dos tablas con los mismos valores pero distinto orden de filas tienen
    huellas distintas: si el orden no importa, ordénalas antes.
    """
    resumen = hashlib.sha256()
    resumen.update("|".join(map(str, datos.columns)).encode("utf-8"))
    resumen.update(pd.util.hash_pandas_object(datos, index=True).to_numpy().tobytes())
    return resumen.hexdigest()


@dataclass
class PasoProcedencia:
    paso: str
    detalle: str
    filas_antes: int
    filas_despues: int
    huella: str
    momento: str


@dataclass
class RegistroProcedencia:
    """Bitácora de auditoría: qué se hizo a la tabla, cuántas filas cambió y su huella."""

    fuente: str
    licencia: str
    pasos: list[PasoProcedencia] = field(default_factory=list)

    def registrar(self, paso: str, detalle: str, antes: pd.DataFrame, despues: pd.DataFrame):
        self.pasos.append(
            PasoProcedencia(
                paso=paso,
                detalle=detalle,
                filas_antes=len(antes),
                filas_despues=len(despues),
                huella=huella_dataframe(despues)[:12],
                momento=datetime.now(UTC).isoformat(timespec="seconds"),
            )
        )
        return despues

    def como_tabla(self) -> pd.DataFrame:
        return pd.DataFrame([asdict(p) for p in self.pasos])

    def a_json(self) -> str:
        return json.dumps(asdict(self), indent=2, ensure_ascii=False)
