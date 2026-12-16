# Ejemplos de la teoría de FastAPI (UT02). La misma imagen base que el devcontainer de las prácticas.
FROM carlostessier/ceiabd:pythonbase_latest

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    MODELOS_DIR=/modelos

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# El modelo se entrena al construir y queda DENTRO de la imagen (/modelos),
# fuera de la carpeta del proyecto, que en desarrollo se monta como volumen en /app.
COPY . .
RUN python entrenar.py datos/hypothyroid.csv /modelos

EXPOSE 8000 8501
CMD ["uvicorn", "ej03_servicio:app", "--host", "0.0.0.0", "--port", "8000"]
