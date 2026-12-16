"""Transparencias «Tres formas de probarlo», «Una entrada inválida: 422», «El endpoint /predict»
y «Códigos de estado y /model-info». Lo que hará un cliente de verdad: HTTP y JSON con httpx.

Antes, en otra terminal:   uvicorn ej03_servicio:app
Uso:                       python ej04_cliente.py  [URL]     (por defecto $API_URL o http://127.0.0.1:8000)
"""
import json
import os
import sys

import httpx

URL = sys.argv[1] if len(sys.argv) > 1 else os.getenv("API_URL", "http://127.0.0.1:8000")   # en Docker: http://api:8000

paciente = {"age": 58, "sex": "F", "TSH": 25, "FTI": 40}


def ver(titulo, r):
    print(f"\n--- {titulo}\n{r.request.method} {r.request.url.path} -> {r.status_code}")
    print(json.dumps(r.json(), ensure_ascii=False, indent=2))


try:
    ver("200: está vivo", httpx.get(URL + "/health", timeout=3))
except httpx.TransportError:
    sys.exit(f"No hay servicio en {URL}. Arráncalo antes con:  uvicorn ej03_servicio:app")

ver("200: TSH alta y FTI bajo", httpx.post(URL + "/predict", json=paciente))
ver("200: la misma, con análisis normales", httpx.post(URL + "/predict", json={**paciente, "TSH": 1.2, "FTI": 105}))

ver("422: edad imposible", httpx.post(URL + "/predict", json={**paciente, "age": 120}))
ver('422: "Mujer" no es "F"', httpx.post(URL + "/predict", json={**paciente, "sex": "Mujer"}))
ver("422: TSH fuera del rango de entrenamiento", httpx.post(URL + "/predict", json={**paciente, "TSH": 600}))

ver("404: ruta que no existe", httpx.get(URL + "/prediccion"))
ver("405: método equivocado (GET a una ruta POST)", httpx.get(URL + "/predict"))

r = httpx.get(URL + "/model-info")
ficha = r.json()
print(f"\n--- /model-info -> {r.status_code}")
print("features:", ficha["features"])
print("métricas:", ficha["metricas"])
print("advertencia:", ficha["advertencia"])
