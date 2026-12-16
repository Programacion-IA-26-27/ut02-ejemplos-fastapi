"""Transparencias de la sección 05: Streamlit, con el modelo del hipotiroidismo de los ejemplos.

Antes:  python entrenar.py
Uso:    streamlit run ej06_streamlit.py          (se abre en http://localhost:8501)

Qué mirar:
- Los contadores de abajo: el script entero se ejecuta en cada clic, pero el modelo se carga una vez
  (@st.cache_resource). Quita el decorador, guarda y mira cómo sube «cargas del modelo».
- st.form: nada se calcula hasta pulsar «Calcular».
- La pestaña «Desde la API» pide la predicción a ej03_servicio.py con httpx (arráncalo antes con uvicorn)
  y no se rompe si la API está apagada.

LA IDEA CLAVE: Streamlit no tiene «eventos» como una web normal. Cada vez que el usuario toca algo
(un clic, un número, una pestaña), Streamlit vuelve a ejecutar ESTE FICHERO ENTERO, de arriba abajo,
y vuelve a pintar la página. Todo lo de abajo está escrito pensando en eso.
"""
import json
import os
from pathlib import Path

import httpx            # para hablar con la API por HTTP, como ej04_cliente.py
import joblib
import pandas as pd
import streamlit as st  # costumbre: siempre se importa como st

# ------------------------------------------------------------------ 1. configuración
# Dónde están el modelo y la API. Se leen de variables de entorno para que el MISMO código funcione en
# el equipo y en Docker (compose.yaml define MODELOS_DIR=/modelos y API_URL=http://api:8000).
MODELOS = Path(os.getenv("MODELOS_DIR", Path(__file__).resolve().parent / "modelos"))   # en Docker: /modelos
URL = os.getenv("API_URL", "http://127.0.0.1:8000")          # en Docker: http://api:8000


# ------------------------------------------------------------------ 2. cargar el modelo UNA vez
# Sin el decorador, joblib.load se ejecutaría en CADA clic (el script entero se repite).
# @st.cache_resource guarda lo que devuelve la función la primera vez y, en las siguientes ejecuciones,
# lo devuelve sin volver a ejecutarla. Es el equivalente del lifespan de FastAPI (ej03_servicio.py).
# cache_resource es para objetos «pesados» que se comparten (modelos, conexiones); para datos que se
# copian (un DataFrame leído de un CSV) existe st.cache_data.
@st.cache_resource                       # se ejecuta UNA vez, aunque el script se repita en cada clic
def recursos():
    # Contador solo para la demo: sube cada vez que la función se ejecuta DE VERDAD.
    st.session_state["cargas"] = st.session_state.get("cargas", 0) + 1
    modelo = joblib.load(MODELOS / "modelo.joblib")
    ficha = json.loads((MODELOS / "modelo_meta.json").read_text(encoding="utf-8"))
    return modelo, ficha


# st.session_state es un diccionario que SOBREVIVE entre ejecuciones del script (las variables normales
# se pierden en cada clic). Aquí cuenta cuántas veces se ha ejecutado el fichero.
st.session_state["ejecuciones"] = st.session_state.get("ejecuciones", 0) + 1
modelo, ficha = recursos()               # la primera vez carga; las demás, sale de la caché
r = ficha["rangos"]                      # los rangos de entrenamiento: los mismos límites que el contrato de ej03

# ------------------------------------------------------------------ 3. la página
# Cada st.algo(...) pinta un elemento, en el orden en que se ejecuta. No hay HTML ni JavaScript.
st.title("Aviso de hipotiroidismo")
st.caption(ficha["advertencia"])         # la advertencia de la ficha, a la vista: no es un diagnóstico

# ------------------------------------------------------------------ 4. el formulario
# Sin st.form, cada número tecleado relanzaría el script y el cálculo. Dentro de un form, los cambios
# se acumulan y solo se envían al pulsar el botón: entonces «enviado» vale True durante UNA ejecución.
with st.form("paciente"):
    c1, c2 = st.columns(2)               # dos columnas: c1.xxx pinta a la izquierda, c2.xxx a la derecha
    # min_value y max_value salen de la ficha del modelo: el usuario no puede escribir algo fuera del rango
    # de entrenamiento (el 422 de la API casi nunca llegará, pero la API lo comprueba igualmente).
    age = c1.number_input("Edad (años)", min_value=r["age"][0], max_value=r["age"][1], value=58)
    # El modelo espera "F" o "M"; format_func solo cambia lo que se VE («Mujer», «Hombre»), no el valor.
    sex = c2.radio("Sexo", r["sex"], format_func={"F": "Mujer", "M": "Hombre"}.get, horizontal=True)
    # value=25.0 (float, no 25): number_input exige que value, min y max sean del mismo tipo.
    tsh = c1.number_input("TSH (mU/L)", min_value=r["TSH"][0], max_value=r["TSH"][1], value=25.0)
    fti = c2.number_input("FTI", min_value=r["FTI"][0], max_value=r["FTI"][1], value=40.0)
    enviado = st.form_submit_button("Calcular")

# El mismo dict sirve para el modelo local y como JSON para la API: las claves son las del contrato.
paciente = {"age": age, "sex": sex, "TSH": tsh, "FTI": fti}

# ------------------------------------------------------------------ 5. dos formas de usar el modelo
# st.tabs devuelve un objeto por pestaña; lo que se pinta dentro de «with local:» va a la primera.
local, api = st.tabs(["Modelo cargado aquí", "Desde la API"])

with local:
    # Forma 1: el modelo está DENTRO de la app (cargado con joblib). Sencillo, pero cada app que lo use
    # necesita el fichero y las mismas librerías.
    if enviado:
        # DataFrame de una fila con las columnas EN EL ORDEN de la ficha; [0, 1] = probabilidad de la clase 1.
        prob = float(modelo.predict_proba(pd.DataFrame([paciente])[ficha["features"]])[0, 1])
        st.metric("Probabilidad de hipotiroidismo", f"{prob:.1%}")     # :.1% -> 0.734 se ve como 73.4%
        # el resultado en texto, no solo en un número o un color (accesible con lector de pantalla)
        st.write(f"Con TSH {tsh:g} mU/L y FTI {fti:g}, el modelo da un {prob:.1%} de probabilidad. "
                 "No es un diagnóstico.")

with api:
    # Forma 2: la app es solo la interfaz y pide la predicción al SERVICIO (ej03) por HTTP.
    # Es la arquitectura cliente-servidor: el modelo vive en un sitio y lo usan muchos clientes.
    if enviado:
        try:
            # timeout=3: sin él, si la API se cuelga, la página se quedaría esperando para siempre.
            resp = httpx.post(URL + "/predict", json=paciente, timeout=3)
            # Cada código de estado se trata por separado: el usuario debe saber QUÉ ha pasado.
            if resp.status_code == 200:
                d = resp.json()
                st.success(f"La API da un {d['probabilidad']:.1%} de probabilidad (clase: {d['clase']}).")
            elif resp.status_code == 422:      # datos fuera del contrato: el msg de Pydantic dice por qué
                st.error(f"La API rechaza los datos: {resp.json()['detail'][0]['msg']}")
            else:                              # 500 u otro: fallo del servidor, sin detalles internos
                st.error(f"La API ha fallado (código {resp.status_code}).")
        except httpx.TransportError:      # incluye el timeout
            # La API está apagada, no se encuentra o tarda demasiado: se avisa, la app NO se rompe.
            st.warning(f"No hay API en {URL}. Arráncala con:  uvicorn ej03_servicio:app  (o docker compose up)")

# ------------------------------------------------------------------ 6. los contadores
# «Ejecuciones» sube en cada clic (el script entero se repite); «cargas del modelo» se queda en 1 gracias
# a @st.cache_resource. Prueba: borra el decorador del apartado 2, guarda, pulsa «Rerun» y vuelve a mirar.
st.divider()
st.caption(f"Ejecuciones del script: {st.session_state['ejecuciones']} · "
           f"cargas del modelo: {st.session_state.get('cargas', 0)}")
