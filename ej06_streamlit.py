"""Transparencias de la sección 05: Streamlit, con el modelo del hipotiroidismo de los ejemplos.

Antes:  python entrenar.py
Uso:    streamlit run ej06_streamlit.py          (se abre en http://localhost:8501)

Qué mirar:
- Los contadores de abajo: el script entero se ejecuta en cada clic, pero el modelo se carga una vez
  (@st.cache_resource). Quita el decorador, guarda y mira cómo sube «cargas del modelo».
- st.form: nada se calcula hasta pulsar «Calcular».
- La pestaña «Desde la API» pide la predicción a ej03_servicio.py con httpx (arráncalo antes con uvicorn)
  y no se rompe si la API está apagada.
"""
import json
import os
from pathlib import Path

import httpx
import joblib
import pandas as pd
import streamlit as st

MODELOS = Path(os.getenv("MODELOS_DIR", Path(__file__).resolve().parent / "modelos"))   # en Docker: /modelos
URL = os.getenv("API_URL", "http://127.0.0.1:8000")          # en Docker: http://api:8000


@st.cache_resource                       # se ejecuta UNA vez, aunque el script se repita en cada clic
def recursos():
    st.session_state["cargas"] = st.session_state.get("cargas", 0) + 1
    modelo = joblib.load(MODELOS / "modelo.joblib")
    ficha = json.loads((MODELOS / "modelo_meta.json").read_text(encoding="utf-8"))
    return modelo, ficha


st.session_state["ejecuciones"] = st.session_state.get("ejecuciones", 0) + 1
modelo, ficha = recursos()
r = ficha["rangos"]

st.title("Aviso de hipotiroidismo")
st.caption(ficha["advertencia"])

with st.form("paciente"):
    c1, c2 = st.columns(2)
    age = c1.number_input("Edad (años)", min_value=r["age"][0], max_value=r["age"][1], value=58)
    sex = c2.radio("Sexo", r["sex"], format_func={"F": "Mujer", "M": "Hombre"}.get, horizontal=True)
    tsh = c1.number_input("TSH (mU/L)", min_value=r["TSH"][0], max_value=r["TSH"][1], value=25.0)
    fti = c2.number_input("FTI", min_value=r["FTI"][0], max_value=r["FTI"][1], value=40.0)
    enviado = st.form_submit_button("Calcular")

paciente = {"age": age, "sex": sex, "TSH": tsh, "FTI": fti}

local, api = st.tabs(["Modelo cargado aquí", "Desde la API"])

with local:
    if enviado:
        prob = float(modelo.predict_proba(pd.DataFrame([paciente])[ficha["features"]])[0, 1])
        st.metric("Probabilidad de hipotiroidismo", f"{prob:.1%}")
        # el resultado en texto, no solo en un número o un color
        st.write(f"Con TSH {tsh:g} mU/L y FTI {fti:g}, el modelo da un {prob:.1%} de probabilidad. "
                 "No es un diagnóstico.")

with api:
    if enviado:
        try:
            resp = httpx.post(URL + "/predict", json=paciente, timeout=3)
            if resp.status_code == 200:
                d = resp.json()
                st.success(f"La API da un {d['probabilidad']:.1%} de probabilidad (clase: {d['clase']}).")
            elif resp.status_code == 422:
                st.error(f"La API rechaza los datos: {resp.json()['detail'][0]['msg']}")
            else:
                st.error(f"La API ha fallado (código {resp.status_code}).")
        except httpx.TransportError:      # incluye el timeout
            st.warning(f"No hay API en {URL}. Arráncala con:  uvicorn ej03_servicio:app  (o docker compose up)")

st.divider()
st.caption(f"Ejecuciones del script: {st.session_state['ejecuciones']} · "
           f"cargas del modelo: {st.session_state.get('cargas', 0)}")
