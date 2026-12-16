"""Transparencias de las secciones 02 y 03: el servicio completo del aviso de hipotiroidismo.

Antes:      python entrenar.py                 (crea modelos/modelo.joblib y modelos/modelo_meta.json)
Arranque:   uvicorn ej03_servicio:app --reload
Prueba:     python ej04_cliente.py  ·  http://127.0.0.1:8000/docs  ·  python -m pytest -v

Sin la carpeta modelos/ el servicio NO arranca (y el log dice por qué). Pruébalo:
    MODELOS_DIR=no_existe uvicorn ej03_servicio:app            (PowerShell: $env:MODELOS_DIR="no_existe")
"""
import json
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("servicio")
MODELOS_DIR = Path(os.getenv("MODELOS_DIR", Path(__file__).resolve().parent / "modelos"))
estado = {}


# ------------------------------------------------------------------ 02 · el contrato
class Paciente(BaseModel):                    # entrada de /predict
    age: int = Field(ge=1, le=98)             # rango de entrenamiento (ficha: rangos)
    sex: Literal["F", "M"]
    TSH: float = Field(ge=0, le=530)          # mU/L
    FTI: float = Field(ge=0, le=450)          # índice de tiroxina libre


class Prediccion(BaseModel):                  # salida de /predict
    probabilidad: float = Field(ge=0, le=1)
    clase: Literal["hipotiroidismo", "negativo"]


# ------------------------------------------------------------------ 03 · cargar una vez
@asynccontextmanager
async def lifespan(app):
    try:
        estado["modelo"] = joblib.load(MODELOS_DIR / "modelo.joblib")      # al arrancar
        estado["meta"] = json.loads((MODELOS_DIR / "modelo_meta.json").read_text(encoding="utf-8"))
    except FileNotFoundError as e:
        log.error("Falta %s. Ejecuta primero entrenar.py", e.filename)
        raise RuntimeError("Modelo no disponible")                         # no arranca
    log.info("Modelo cargado desde %s", MODELOS_DIR)
    yield                                      # aquí el servicio atiende peticiones
    estado.clear()                             # al apagar


app = FastAPI(title="Servicio de aviso de hipotiroidismo", lifespan=lifespan)


@app.get("/health")
def health():
    return {"estado": "ok"}


@app.post("/predict", response_model=Prediccion)
def predict(paciente: Paciente):
    # paciente llega YA validado; la fila se ordena con las features de la ficha
    fila = pd.DataFrame([paciente.model_dump()])[estado["meta"]["features"]]
    try:
        prob = float(estado["modelo"].predict_proba(fila)[0, 1])    # float(): numpy.float64 no es el contrato
    except Exception:
        log.exception("Fallo en la inferencia")                      # el detalle, al log
        raise HTTPException(status_code=500, detail="Error interno al predecir")   # al cliente, no
    clase = "hipotiroidismo" if prob >= 0.5 else "negativo"
    return Prediccion(probabilidad=round(prob, 3), clase=clase)


@app.get("/model-info")
def model_info():
    return estado["meta"]
