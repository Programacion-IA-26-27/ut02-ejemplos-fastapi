"""Transparencias «Tests de contrato con TestClient» y «Ejecutar los tests».

Antes:  python entrenar.py
Uso:    python -m pytest -v
"""
import pytest
from fastapi.testclient import TestClient

import ej03_servicio
from ej03_servicio import app

VALIDO = {"age": 58, "sex": "F", "TSH": 25, "FTI": 40}


def test_health():
    with TestClient(app) as c:                 # arranca el lifespan
        r = c.get("/health")
    assert r.status_code == 200
    assert r.json() == {"estado": "ok"}


def test_predict_valido():
    with TestClient(app) as c:
        r = c.post("/predict", json=VALIDO)
    assert r.status_code == 200
    cuerpo = r.json()
    assert set(cuerpo) == {"probabilidad", "clase"}
    assert isinstance(cuerpo["probabilidad"], float) and 0 <= cuerpo["probabilidad"] <= 1


def test_rechaza_edad_imposible():
    with TestClient(app) as c:
        r = c.post("/predict", json={**VALIDO, "age": 120})
    assert r.status_code == 422
    assert r.json()["detail"][0]["loc"] == ["body", "age"]


@pytest.mark.parametrize("campo, valor", [
    ("age", 0), ("TSH", -1), ("TSH", 600),
    ("FTI", 900), ("sex", "Mujer"), ("sex", "f"),
])
def test_rechaza_fuera_de_contrato(campo, valor):
    with TestClient(app) as c:
        r = c.post("/predict", json={**VALIDO, campo: valor})
    assert r.status_code == 422


def test_tsh_alta_sube_la_probabilidad():
    with TestClient(app) as c:
        alta = c.post("/predict", json=VALIDO).json()["probabilidad"]
        normal = c.post("/predict", json={**VALIDO, "TSH": 1.2, "FTI": 105}).json()["probabilidad"]
    assert alta > normal


def test_model_info_trae_la_ficha():
    with TestClient(app) as c:
        ficha = c.get("/model-info").json()
    assert ficha["features"] == ["age", "sex", "TSH", "FTI"]
    assert ficha["metricas"]["modelo"]["recall"] > ficha["metricas"]["base"]["recall"]   # mejor que la línea base


def test_sin_modelo_no_arranca(tmp_path, monkeypatch):
    monkeypatch.setattr(ej03_servicio, "MODELOS_DIR", tmp_path)          # carpeta vacía
    with pytest.raises(RuntimeError, match="Modelo no disponible"):
        with TestClient(app):
            pass
