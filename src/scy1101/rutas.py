"""Rutas del repositorio, válidas en local, en CI y en Google Colab.

Los notebooks se ejecutan desde ``notebooks/``, los tests desde la raíz y Colab desde
``/content``. Buscar la raíz subiendo hasta encontrar ``datos/abiertos`` evita rutas
relativas frágiles del tipo ``../datos``.
"""

from __future__ import annotations

from pathlib import Path


def raiz_repo(desde: Path | None = None) -> Path:
    """Devuelve la raíz del repositorio del curso.

    Busca hacia arriba, desde ``desde`` (o desde este archivo), la primera carpeta que
    contenga ``datos/abiertos``.

    Raises:
        FileNotFoundError: si no hay ninguna (el paquete se copió fuera del repo).
    """
    inicio = (desde or Path(__file__)).resolve()
    for carpeta in [inicio, *inicio.parents]:
        if (carpeta / "datos" / "abiertos").is_dir():
            return carpeta
    raise FileNotFoundError(
        "No encuentro la carpeta 'datos/abiertos'. ¿Clonaste el repositorio completo?"
    )


RAIZ = raiz_repo()
DATOS_ABIERTOS = RAIZ / "datos" / "abiertos"
FIXTURES = RAIZ / "datos" / "fixtures"
