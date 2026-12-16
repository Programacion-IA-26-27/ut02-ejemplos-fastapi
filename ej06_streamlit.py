"""Transparencias de la sección 05: Streamlit, con el modelo del hipotiroidismo de los ejemplos.

Antes:  python entrenar.py
Uso:    streamlit run ej06_streamlit.py          (se abre en http://localhost:8501)

LA IDEA CLAVE: cada vez que el usuario toca algo, Streamlit vuelve a ejecutar ESTE FICHERO ENTERO,
de arriba abajo, y vuelve a pintar la página.

Prueba:
- Mira los contadores del pie y luego quita @st.cache_resource: «cargas del modelo» sube en cada clic.
- La pestaña «Desde la API» necesita ej03 arrancado (uvicorn ej03_servicio:app). Pruébala también sin él.
"""
import os

import httpx
import joblib
import pandas as pd
import streamlit as st

MODELOS = os.getenv("MODELOS_DIR", "modelos")             # en Docker: /modelos
URL = os.getenv("API_URL", "http://127.0.0.1:8000")       # en Docker: http://api:8000


# 1. Cargar el modelo UNA vez (como el lifespan de FastAPI). Sin el decorador, se cargaría en cada clic.
@st.cache_resource
def cargar_modelo():
    st.session_state["cargas"] = st.session_state.get("cargas", 0) + 1     # contador para la demo
    return joblib.load(f"{MODELOS}/modelo.joblib")


modelo = cargar_modelo()
# session_state es un dict que sobrevive entre ejecuciones; las variables normales se pierden en cada clic
st.session_state["ejecuciones"] = st.session_state.get("ejecuciones", 0) + 1

st.title("Aviso de hipotiroidismo")

# 2. Un formulario: nada se envía hasta pulsar el botón (sin él, cada número tecleado relanzaría el cálculo)
with st.form("paciente"):
    age = st.number_input("Edad (años)", min_value=1, max_value=98, value=58)
    sex = st.selectbox("Sexo (F o M)", ["F", "M"])
    tsh = st.number_input("TSH (mU/L)", min_value=0.0, max_value=530.0, value=25.0)
    fti = st.number_input("FTI", min_value=0.0, max_value=450.0, value=40.0)
    enviado = st.form_submit_button("Calcular")

paciente = {"age": age, "sex": sex, "TSH": tsh, "FTI": fti}   # las mismas claves que el contrato de ej03

# 3. Dos formas de usar el modelo
local, api = st.tabs(["Modelo cargado aquí", "Desde la API"])

with local:                              # el modelo está dentro de la app
    if enviado:
        prob = float(modelo.predict_proba(pd.DataFrame([paciente]))[0, 1])
        st.metric("Probabilidad de hipotiroidismo", f"{prob:.1%}")
        st.write(f"El modelo da un {prob:.1%} de probabilidad. No es un diagnóstico.")   # también en texto

with api:                                # la app solo es la interfaz: pide la predicción al servicio
    if enviado:
        try:
            r = httpx.post(URL + "/predict", json=paciente, timeout=3)
            if r.status_code == 200:
                st.success(f"La API da un {r.json()['probabilidad']:.1%} de probabilidad.")
            else:
                st.error(f"La API responde con el código {r.status_code}.")
        except httpx.TransportError:     # API apagada o timeout: se avisa y la app no se rompe
            st.warning(f"No hay API en {URL}. Arráncala con:  uvicorn ej03_servicio:app")

st.divider()
st.caption(f"Ejecuciones del script: {st.session_state['ejecuciones']} · "
           f"cargas del modelo: {st.session_state.get('cargas', 0)}")
