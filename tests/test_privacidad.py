"""Ningún archivo del repositorio agrega correos personales."""

import re
import subprocess

import pytest

from scy1101.rutas import RAIZ

#: example.com es un dominio reservado para ejemplos (RFC 2606): no es un correo real.
PERMITIDOS = {"gi.godoy@profesor.duoc.cl", "noreply@anthropic.com"}


def test_sin_correos_fuera_de_los_permitidos():
    try:
        archivos = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
            cwd=RAIZ,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.split()
    except (subprocess.CalledProcessError, FileNotFoundError):
        pytest.skip("sin git")
    patron = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[A-Za-z]{2,}\b")
    encontrados = set()
    for nombre in archivos:
        ruta = RAIZ / nombre
        if ruta.suffix in {".csv", ".json", ".lock"} or not ruta.is_file():
            continue
        texto = ruta.read_text(encoding="utf-8", errors="ignore")
        encontrados |= {
            c for c in patron.findall(texto) if not c.endswith(("example.com", ".py", ".md"))
        }
    assert encontrados <= PERMITIDOS, encontrados - PERMITIDOS
