"""Configuración común: los tests nunca usan la red."""

import os

os.environ.setdefault("SCY1101_SIN_RED", "1")
