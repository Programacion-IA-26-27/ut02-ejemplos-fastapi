"""Transparencia «Un servicio mínimo».

Arranque:   uvicorn ej01_minimo:app --reload
Prueba:     curl http://127.0.0.1:8000/health          (en PowerShell: curl.exe)
            http://127.0.0.1:8000/docs                 (Swagger UI)
            http://127.0.0.1:8000/openapi.json         (la misma descripción, en texto)
"""
from fastapi import FastAPI

app = FastAPI()


@app.get("/health")              # ruta y método HTTP que atiende la función
def health():
    return {"estado": "ok"}      # el dict sale como JSON


@app.get("/saludo/{nombre}")     # extra: un parámetro en la ruta, con su tipo
def saludo(nombre: str, veces: int = 1):
    """Prueba /saludo/Ana?veces=3 y luego /saludo/Ana?veces=tres (422)."""
    return {"saludo": " ".join([f"Hola, {nombre}"] * veces)}
