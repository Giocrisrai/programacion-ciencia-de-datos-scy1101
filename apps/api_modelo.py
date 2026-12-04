"""API REST del modelo de especies de pingüinos con FastAPI (IL3.4, API de la EFT).

    uv run uvicorn apps.api_modelo:app --reload        # local, desde la raíz del repo
    docker compose -f docker/compose.yaml up --build    # en contenedor

Rutas:

- ``GET /health``: el servicio está vivo y el modelo cargado (lo usa el *healthcheck*).
- ``POST /predict``: recibe las medidas de un pingüino y devuelve especie y probabilidades.
- ``GET /docs``: documentación interactiva generada desde los modelos pydantic.

El modelo se lee de ``SCY1101_MODELO`` (ruta a un ``.joblib``). Si no existe, se entrena
con Palmer Penguins y se guarda ahí: el contenedor arranca aunque nadie haya entrenado antes.
"""

from __future__ import annotations

import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

from scy1101.datos import cargar_pinguinos
from scy1101.modelos import construir_pipeline
from scy1101.rutas import RAIZ

NUMERICAS = ["bill_length_mm", "bill_depth_mm", "flipper_length_mm", "body_mass_g"]
CATEGORICAS = ["island", "sex"]
VERSION_MODELO = "pinguinos-logistica-1"


def ruta_modelo() -> Path:
    return Path(os.environ.get("SCY1101_MODELO", RAIZ / "salidas" / "modelo_pinguinos.joblib"))


def entrenar_modelo() -> Pipeline:
    """Regresión logística sobre Palmer Penguins (filas sin especie no existen; NaN se imputan)."""
    datos = cargar_pinguinos()
    modelo = construir_pipeline(LogisticRegression(max_iter=2000), NUMERICAS, CATEGORICAS)
    return modelo.fit(datos[NUMERICAS + CATEGORICAS], datos["species"])


def cargar_o_entrenar(ruta: Path) -> Pipeline:
    # joblib usa pickle: cargar un archivo ejecuta código. Solo se cargan modelos que
    # generamos nosotros (misma imagen o misma carpeta), nunca uno subido por un usuario.
    if ruta.exists():
        return joblib.load(ruta)
    modelo = entrenar_modelo()
    ruta.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(modelo, ruta)
    return modelo


class Pinguino(BaseModel):
    """Medidas de entrada. Los rangos rechazan errores de digitación con un 422 claro."""

    bill_length_mm: float = Field(gt=20, lt=80, examples=[45.2])
    bill_depth_mm: float = Field(gt=10, lt=30, examples=[14.8])
    flipper_length_mm: float = Field(gt=150, lt=260, examples=[215])
    body_mass_g: float = Field(gt=2000, lt=7500, examples=[5100])
    island: Literal["Biscoe", "Dream", "Torgersen"]
    sex: Literal["male", "female"] | None = None


class Prediccion(BaseModel):
    especie: str
    probabilidades: dict[str, float]
    version_modelo: str


ESTADO: dict[str, Pipeline] = {}


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI):
    ESTADO["modelo"] = cargar_o_entrenar(ruta_modelo())  # una vez al arrancar, no por solicitud
    yield
    ESTADO.clear()


app = FastAPI(title="SCY1101 · Especies de pingüinos", version="1.0", lifespan=ciclo_de_vida)


@app.get("/health")
def health() -> dict[str, str]:
    return {"estado": "ok" if "modelo" in ESTADO else "sin modelo", "version": VERSION_MODELO}


@app.post("/predict", response_model=Prediccion)
def predecir(pinguino: Pinguino) -> Prediccion:
    modelo = ESTADO["modelo"]
    entrada = pd.DataFrame([pinguino.model_dump()])
    probabilidades = modelo.predict_proba(entrada)[0]
    clases = [str(c) for c in modelo.classes_]
    return Prediccion(
        especie=clases[int(probabilidades.argmax())],
        probabilidades={c: round(float(p), 4) for c, p in zip(clases, probabilidades, strict=True)},
        version_modelo=VERSION_MODELO,
    )
