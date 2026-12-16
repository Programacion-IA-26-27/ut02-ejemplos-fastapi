"""Transparencias «Tres errores que no dan error» y «El más grave».

Sin servidor: TestClient llama a la app directamente.
Antes:  python entrenar.py
Uso:    python ej05_errores.py
"""
import json
import logging
import os
import time
import warnings
from contextlib import asynccontextmanager
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI

warnings.filterwarnings("ignore", message=".*httpx2.*")    # aviso de Starlette, no afecta
from fastapi.testclient import TestClient

from ej03_servicio import Paciente, Prediccion

MODELOS = Path(os.getenv("MODELOS_DIR", Path(__file__).resolve().parent / "modelos"))   # en Docker: /modelos
RUTA = MODELOS / "modelo.joblib"
if not RUTA.exists():
    raise SystemExit("Falta modelos/modelo.joblib. Ejecuta primero:  python entrenar.py")
FEATURES = json.loads((MODELOS / "modelo_meta.json").read_text(encoding="utf-8"))["features"]
PACIENTE = {"age": 58, "sex": "F", "TSH": 25, "FTI": 40}
N = 200
logging.getLogger("httpx").setLevel(logging.WARNING)     # sin una línea por cada una de las 400 peticiones

# ------------------------------------------------------------------ 1. cargar en cada petición
print("1. Cargar el modelo en cada petición\n")

mala = FastAPI()


@mala.post("/predict")
def predict_mal(p: Paciente):                     # ❌ cada petición carga
    m = joblib.load(RUTA)
    return {"prob": m.predict_proba(pd.DataFrame([p.model_dump()])[FEATURES])[0, 1]}


estado = {}


@asynccontextmanager
async def lifespan(app):                          # ✅ una vez, al arrancar
    estado["modelo"] = joblib.load(RUTA)
    yield


buena = FastAPI(lifespan=lifespan)


@buena.post("/predict", response_model=Prediccion)
def predict_bien(p: Paciente):
    prob = float(estado["modelo"].predict_proba(pd.DataFrame([p.model_dump()])[FEATURES])[0, 1])
    return Prediccion(probabilidad=round(prob, 3), clase="hipotiroidismo" if prob >= 0.5 else "negativo")


for nombre, app in [("❌ carga en cada petición", mala), ("✅ carga en el lifespan  ", buena)]:
    with TestClient(app) as c:
        t0 = time.perf_counter()
        for _ in range(N):
            r = c.post("/predict", json=PACIENTE)
        ms = (time.perf_counter() - t0) / N * 1000
    print(f"   {nombre}: {ms:5.2f} ms por petición  ->  {r.json()}")
t0 = time.perf_counter(); joblib.load(RUTA); carga = (time.perf_counter() - t0) * 1000
print(f"   Cargar el fichero ({RUTA.stat().st_size / 1024:.0f} KB) tarda {carga:.1f} ms. "
      "Con un modelo de cientos de MB serían segundos POR PETICIÓN.")

# ------------------------------------------------------------------ 2. tipos de NumPy
print("\n2. Devolver tipos de NumPy\n")
modelo = joblib.load(RUTA)
p = modelo.predict_proba(pd.DataFrame([PACIENTE])[FEATURES])[0, 1]
c = modelo.predict(pd.DataFrame([PACIENTE])[FEATURES])[0]
print(f"   predict_proba(...)[0, 1] es {type(p).__module__}.{type(p).__name__}; float(...) es {type(float(p)).__name__}")
print(f"   predict(...)[0] es {type(c).__module__}.{type(c).__name__} (vale {c}): ni float ni la clase en palabras")
try:
    json.dumps({"prob": np.float32(p)})           # otros tipos de NumPy ni siquiera se pasan a JSON
except TypeError as e:
    print(f"   json.dumps con numpy.float32 -> TypeError: {e}")
print(f"   Sin round(): {p!r}   Con round(float(p), 3): {round(float(p), 3)}")

# ------------------------------------------------------------------ 3. columnas desordenadas
print("\n3. Columnas desordenadas\n")
bien = pd.DataFrame([PACIENTE])[FEATURES]
print(f"   Orden correcto                       -> {modelo.predict_proba(bien)[0, 1]:.3f}")

desordenada = pd.DataFrame([PACIENTE])[list(reversed(FEATURES))]
try:
    print(f"   Mismas columnas, otro orden          -> {modelo.predict_proba(desordenada)[0, 1]:.3f}")
except ValueError as e:
    print(f"   Mismas columnas, otro orden          -> ValueError: {str(e).splitlines()[0]}")
print("   (este pipeline elige las columnas POR NOMBRE: con un DataFrame, el orden no le afecta)")

try:                                              # sin nombres de columna (array de NumPy o lista)
    print(f"   Sin nombres (array de NumPy)         -> {modelo.predict_proba(bien.to_numpy())[0, 1]:.3f}")
except ValueError as e:
    print(f"   Sin nombres (array de NumPy)         -> ValueError: {str(e).splitlines()[0]}")

# Los nombres están bien, pero los VALORES van cambiados de sitio (la TSH en FTI y el FTI en TSH):
# scikit-learn no puede saberlo. Por eso el contrato pone límites a cada campo.
normal = {**PACIENTE, "TSH": 1.2, "FTI": 105}
cambiada = {**normal, "TSH": normal["FTI"], "FTI": normal["TSH"]}
print(f"   Análisis normales (TSH 1.2, FTI 105) -> {modelo.predict_proba(pd.DataFrame([normal])[FEATURES])[0, 1]:.3f}")
print(f"   TSH y FTI intercambiados (105 y 1.2) -> {modelo.predict_proba(pd.DataFrame([cambiada])[FEATURES])[0, 1]:.3f}   <- sin ningún aviso")
print("   Con el contrato: TSH=105 y FTI=1.2 son ambos válidos, así que esto solo lo evita un cliente bien hecho.")
