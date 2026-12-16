"""Ejemplos de la teoría de FastAPI. Entrena el modelo del hipotiroidismo y guarda modelos/modelo.joblib y modelos/modelo_meta.json.

Es una regresión logística como la del cuaderno de Sistemas de Aprendizaje Automático (UCI Thyroid Disease), pero
más pequeña: solo cuatro columnas (edad, sexo, TSH y FTI), para que el contrato quepa en una transparencia.
Partición 70/30 estratificada con random_state=42. Todo el preprocesado va dentro del pipeline (el logaritmo
de TSH y FTI, el escalado y el sexo a 0/1), así que el servicio le pasa los valores del análisis tal cual.
Uso:  python entrenar.py      (lee datos/hypothyroid.csv y guarda en modelos/ o en $MODELOS_DIR)
"""
import json
import os
import sys
from datetime import date
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

RAIZ = Path(__file__).resolve().parent
NOMBRES = ("response age sex on_thyroxine query_on_thyroxine antithyroid_medication thyroid_surgery "
           "query_hypothyroid query_hyperthyroid pregnant sick tumor lithium goitre TSH_measured TSH "
           "T3_measured T3 TT4_measured TT4 T4U_measured T4U FTI_measured FTI TBG_measured TBG").split()
FEATURES = ["age", "sex", "TSH", "FTI"]
CATEGORICAS = {"sex": ["F", "M"]}


def metricas_de(y, pred):
    return {"accuracy": round(float(accuracy_score(y, pred)), 3),
            "precision": round(float(precision_score(y, pred, zero_division=0)), 3),
            "recall": round(float(recall_score(y, pred)), 3)}


def pipeline_tiroides():
    log_y_escala = Pipeline([("log1p", FunctionTransformer(np.log1p)), ("escala", StandardScaler())])
    return Pipeline([
        ("prep", ColumnTransformer([
            ("analisis", log_y_escala, ["TSH", "FTI"]),               # muy asimétricas: log1p, como en el cuaderno
            ("edad", StandardScaler(), ["age"]),
            ("sexo", OneHotEncoder(categories=[CATEGORICAS["sex"]], drop="first"), ["sex"]),   # 1 = hombre
        ])),
        ("modelo", LogisticRegression()),
    ])


def entrenar(ruta_csv, salida):
    salida = Path(salida); salida.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(ruta_csv, index_col=False, names=NOMBRES, na_values=["?"])
    df = df.dropna(subset=FEATURES)
    X = df[FEATURES].astype({"age": int})
    y = (df["response"] == "hypothyroid").astype(int)
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.30, random_state=42, stratify=y)
    modelos = {
        "base": DummyClassifier(strategy="most_frequent"),            # dice siempre «negativo»
        "modelo": pipeline_tiroides(),
    }
    metricas = {nombre: metricas_de(y_te, m.fit(X_tr, y_tr).predict(X_te)) for nombre, m in modelos.items()}
    joblib.dump(modelos["modelo"], salida / "modelo.joblib")
    meta = {
        "nombre": "clasificador_hipotiroidismo",
        "features": FEATURES,
        "rangos": {"age": [int(X["age"].min()), int(X["age"].max())], **CATEGORICAS,     # rango de entrenamiento
                   **{c: [float(X[c].min()), float(X[c].max())] for c in ["TSH", "FTI"]}},
        "objetivo": "probabilidad de hipotiroidismo (de 0 a 1); clase 1 si es 0,5 o más",
        "positivos_prueba": int(y_te.sum()), "filas_prueba": int(len(y_te)),
        "versiones": {"scikit-learn": sklearn.__version__},
        "entrenado": date.today().isoformat(),
        "metricas": metricas,
        "advertencia": ("Modelo docente con datos de los años 80 (UCI Thyroid Disease). No es un diagnóstico: "
                        "no usar con pacientes reales."),
    }
    (salida / "modelo_meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return metricas


if __name__ == "__main__":
    csv = sys.argv[1] if len(sys.argv) > 1 else RAIZ / "datos" / "hypothyroid.csv"
    out = sys.argv[2] if len(sys.argv) > 2 else os.getenv("MODELOS_DIR", RAIZ / "modelos")
    print(entrenar(csv, out))
