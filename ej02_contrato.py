"""Transparencias «Qué datos acepta el servicio» y «¿Por qué esos límites?».

El contrato con Pydantic, SIN servidor: model_validate hace la misma comprobación que FastAPI
hará antes de llamar a /predict. Los errores son los mismos que luego salen en el 422.
Uso:  python ej02_contrato.py
"""
from typing import Literal

from pydantic import BaseModel, Field, ValidationError


class Paciente(BaseModel):                    # entrada de /predict
    age: int = Field(ge=1, le=98)             # rango de entrenamiento
    sex: Literal["F", "M"]
    TSH: float = Field(ge=0, le=530)          # mU/L
    FTI: float = Field(ge=0, le=450)          # índice de tiroxina libre


class Prediccion(BaseModel):                  # salida de /predict
    probabilidad: float = Field(ge=0, le=1)
    clase: Literal["hipotiroidismo", "negativo"]


VALIDO = {"age": 58, "sex": "F", "TSH": 25, "FTI": 40}

CASOS = {
    "válido": VALIDO,
    "edad imposible (120)": {**VALIDO, "age": 120},
    "TSH fuera del rango de entrenamiento (600)": {**VALIDO, "TSH": 600},
    'sexo "Mujer" en vez de "F"': {**VALIDO, "sex": "Mujer"},
    '"f" en minúscula': {**VALIDO, "sex": "f"},
    'TSH con la unidad: "25 mU/L"': {**VALIDO, "TSH": "25 mU/L"},
    "edad con decimales (58.5)": {**VALIDO, "age": 58.5},
    "análisis normales con TSH y FTI intercambiados": {**VALIDO, "TSH": 105, "FTI": 1.2},
    "falta un campo": {k: v for k, v in VALIDO.items() if k != "FTI"},
    'edad como texto "58"': {**VALIDO, "age": "58"},
}

if __name__ == "__main__":
    for nombre, datos in CASOS.items():
        try:
            p = Paciente.model_validate(datos)
            print(f"✅ {nombre}: aceptado -> {p.model_dump()}")
        except ValidationError as e:
            print(f"❌ {nombre}:")
            for err in e.errors():
                print(f"     loc={err['loc']}  type={err['type']}  msg={err['msg']}")

    print("\nLa salida también tiene contrato:")
    print("  ", Prediccion(probabilidad=0.734, clase="hipotiroidismo").model_dump())
    try:
        Prediccion(probabilidad=1.3, clase="hipotiroidismo")
    except ValidationError as e:
        print("   probabilidad 1.3 ->", e.errors()[0]["msg"])

    print("\nEl contrato también genera la documentación (lo que verás en /docs):")
    print("  ", Paciente.model_json_schema()["properties"]["age"])
