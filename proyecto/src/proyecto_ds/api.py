"""API REST del modelo con FastAPI (EP3/EFT).

uv run uvicorn proyecto_ds.api:app --reload
"""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from proyecto_ds import __version__
from proyecto_ds.config import ruta_modelo
from proyecto_ds.modelo import cargar

app = FastAPI(title="Proyecto SCY1101", version=__version__)


class Medidas(BaseModel):
    """Entrada validada: pydantic rechaza (422) tipos o rangos imposibles."""

    island: Literal["Biscoe", "Dream", "Torgersen"]
    sex: Literal["male", "female", "desconocido"] = "desconocido"
    bill_length_mm: float = Field(gt=0, lt=100)
    bill_depth_mm: float = Field(gt=0, lt=50)
    flipper_length_mm: float = Field(gt=0, lt=300)
    body_mass_g: float = Field(gt=0, lt=10000)


class Prediccion(BaseModel):
    especie: str
    probabilidades: dict[str, float]


@lru_cache(maxsize=1)
def _modelo():
    ruta = ruta_modelo()
    if not ruta.exists():
        raise HTTPException(503, f"No hay modelo en {ruta}. Ejecute: python -m proyecto_ds.modelo")
    return cargar(ruta)


@app.get("/health")
def salud() -> dict:
    return {"estado": "ok", "version": __version__, "modelo_disponible": ruta_modelo().exists()}


@app.post("/predict", response_model=Prediccion)
def predecir(medidas: Medidas) -> Prediccion:
    modelo = _modelo()
    fila = pd.DataFrame([medidas.model_dump()])
    probabilidades = modelo.predict_proba(fila)[0]
    clases = [str(c) for c in modelo.classes_]
    return Prediccion(
        especie=clases[int(probabilidades.argmax())],
        probabilidades={c: round(float(p), 4) for c, p in zip(clases, probabilidades, strict=True)},
    )
