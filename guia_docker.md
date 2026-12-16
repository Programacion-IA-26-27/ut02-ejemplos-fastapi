# Guía: ejecutar los ejemplos de FastAPI con Docker (Windows y Linux)

Guía paso a paso para ejecutar los ejemplos de esta carpeta con Docker. Las órdenes de `docker compose` son **las mismas en los dos sistemas**. Lo que cambia es cómo se instala Docker, cómo se abre la terminal en la carpeta y algunos problemas típicos. Esto se indica en cada paso con **Windows** / **Linux**.

> [!note] Qué se levanta
> - Servicio `api`: `ej03_servicio.py` con uvicorn en <http://localhost:8000/docs>.
> - Servicio `streamlit`: `ej06_streamlit.py` en <http://localhost:8501>.
> - El modelo se entrena al construir la imagen y queda dentro, en `/modelos`. No hace falta Python en el equipo.

---

## Paso 1. Tener Docker funcionando (una vez)

### Windows

1. Instala **Docker Desktop**: <https://www.docker.com/products/docker-desktop/>. Si el instalador lo pregunta, deja marcado **WSL 2**.
2. Reinicia si lo pide y abre Docker Desktop. Espera a que abajo a la izquierda ponga **Engine running**.
3. Comprueba en PowerShell:
   ```powershell
   docker version
   docker compose version
   ```

> [!tip] OneDrive
> Si la carpeta está en OneDrive y los ficheros solo están «en la nube» (icono de nube), Docker no los ve bien. Pulsa con el botón derecho en la carpeta del repositorio y elige **Mantener siempre en este dispositivo**.

### Linux (Debian / Ubuntu)

1. Instala Docker Engine y el plugin `compose`:
   ```bash
   sudo apt update
   sudo apt install docker.io docker-compose-v2
   ```
   Si `docker-compose-v2` no existe en tu versión, sigue la guía oficial: <https://docs.docker.com/engine/install/>.
2. Para usar `docker` sin `sudo`, añade tu usuario al grupo `docker` y **cierra sesión y vuelve a entrar**:
   ```bash
   sudo usermod -aG docker $USER
   ```
3. Comprueba:
   ```bash
   docker version
   docker compose version
   ```
   Si `docker version` no muestra la parte *Server*, arranca el servicio: `sudo systemctl enable --now docker`.

---

## Paso 2. Abrir una terminal en esta carpeta

Todas las órdenes se ejecutan **en la carpeta que contiene `compose.yaml`**.

| Windows (PowerShell) | Linux (terminal) |
| :--- | :--- |
| En el Explorador, botón derecho en la carpeta → **Abrir en Terminal**. O bien: | En el gestor de archivos, botón derecho → **Abrir en una terminal**. O bien: |
| `cd ut02-ejemplos-fastapi` (desde la carpeta donde lo clonaste o descomprimiste) | `cd ut02-ejemplos-fastapi` (ídem) |

Comprueba que estás en el sitio correcto: `ls` debe listar `compose.yaml`, `Dockerfile` y los `ej0X_*.py`.

> [!warning] Rutas con espacios
> Si la ruta lleva espacios (`Mis documentos`, `OneDrive - ...`), va **siempre entre comillas**. En Linux las rutas usan `/`, no `C:\...`.

---

## Paso 3. Construir la imagen (una vez, y cuando cambie `requirements.txt`)

```bash
docker compose build
```

- Instala los paquetes y **entrena el modelo**. Al final debe aparecer algo como `'modelo': {'accuracy': 0.978, 'precision': 0.861, 'recall': 0.756}`.
- Necesita red. La primera vez descarga la imagen base `carlostessier/ceiabd:pythonbase_latest` (unos 4 GB). Con la imagen ya descargada, tarda menos de un minuto.
- Después funciona sin conexión.

---

## Paso 4. Arrancar la API y Streamlit

```bash
docker compose up
```

Abre en el navegador:

| Qué | Dirección |
| :--- | :--- |
| Swagger UI (probar `/predict`) | <http://localhost:8000/docs> |
| Contrato en texto | <http://localhost:8000/openapi.json> |
| Salud del servicio | <http://localhost:8000/health> |
| App de Streamlit | <http://localhost:8501> |

Desde otra terminal, sin navegador:

| Windows (PowerShell) | Linux |
| :--- | :--- |
| `curl.exe http://localhost:8000/health` | `curl http://localhost:8000/health` |

En PowerShell, `curl` sin `.exe` es otro comando (`Invoke-WebRequest`).

**Editar en directo**: la carpeta está montada en el contenedor (`/app`). Si guardas un `.py`, la API se reinicia sola y Streamlit ofrece *Rerun*.

**Parar**: con **Ctrl+C** en la terminal de `docker compose up`. Para dejarla en segundo plano, usa `docker compose up -d` y párala con `docker compose down`.

---

## Paso 5. Los demás ejemplos

Ejecútalos en **otra terminal**, también en esta carpeta. Cada orden crea un contenedor de un solo uso (`--rm`) con la misma imagen.

| Ejemplo | ¿Necesita la API arrancada? | Orden |
| :--- | :---: | :--- |
| `ej04_cliente.py` | Sí | `docker compose run --rm api python ej04_cliente.py` |
| `ej02_contrato.py` | No | `docker compose run --rm --no-deps api python ej02_contrato.py` |
| `ej05_errores.py` | No | `docker compose run --rm --no-deps api python ej05_errores.py` |
| Tests (`test_ej03.py`) | No | `docker compose run --rm --no-deps api python -m pytest -v` |

**`ej01_minimo.py`** usa el puerto 8000. Primero para la API (`docker compose down`) y luego:

```bash
docker compose run --rm --no-deps --service-ports api uvicorn ej01_minimo:app --host 0.0.0.0
```

Prueba <http://localhost:8000/saludo/Ana?veces=3> y <http://localhost:8000/saludo/Ana?veces=tres> (422).

**`ej03` sin modelo**. Así se ve en el log por qué no arranca:

```bash
docker compose run --rm --no-deps -e MODELOS_DIR=no_existe api uvicorn ej03_servicio:app --host 0.0.0.0
```

> [!note] Una sola línea
> Las órdenes caben en una línea a propósito: así funcionan igual en PowerShell y en bash. Si las partes en varias líneas, la continuación es `` ` `` en PowerShell y `\` en bash.

---

## Paso 6. Al terminar

```bash
docker compose down                 # para y borra los contenedores (la imagen se queda)
```

Para liberar espacio cuando ya no se vayan a usar los ejemplos:

```bash
docker image rm ut02-ejemplos-fastapi
```

---

## Problemas frecuentes

| Mensaje | Sistema | Solución |
| :--- | :--- | :--- |
| `error during connect` / `Cannot connect to the Docker daemon` | Windows | Docker Desktop no está abierto: ábrelo y espera a *Engine running*. |
| `Cannot connect to the Docker daemon` | Linux | El servicio no está arrancado: `sudo systemctl start docker`. |
| `permission denied ... /var/run/docker.sock` | Linux | Tu usuario no está en el grupo `docker` (paso 1). Mientras tanto vale `sudo docker compose ...`. |
| `docker: 'compose' is not a docker command` | Linux | Falta el plugin: `sudo apt install docker-compose-v2`. El antiguo `docker-compose` (con guion) no se usa aquí. |
| `no configuration file provided: not found` | Los dos | La terminal no está en la carpeta de `compose.yaml` (paso 2). |
| `port is already allocated` / `address already in use` | Los dos | Ya hay algo en el 8000 o el 8501: otro `docker compose up`, un uvicorn del entorno virtual u otra práctica. Páralo o ejecuta `docker compose down`. |
| `No hay servicio en http://api:8000` (ej04) | Los dos | La API no está arrancada: `docker compose up` en otra terminal. |
| `ModuleNotFoundError` tras cambiar `requirements.txt` | Los dos | Vuelve a construir: `docker compose build`. |
| `can't open file '/app/ej0X...'` o la carpeta aparece vacía dentro | Windows | Los ficheros están solo en la nube de OneDrive: **Mantener siempre en este dispositivo** (paso 1). |
| `Permission denied` al leer `/app/...` | Linux (Fedora, RHEL) | Es SELinux: en `compose.yaml`, cambia el volumen a `./:/app:z`. |
| Al guardar un `.py` la API no se reinicia | Los dos | Ya está activado el modo *polling* (`WATCHFILES_FORCE_POLLING`). Si aun así no ocurre, para con Ctrl+C y vuelve a hacer `docker compose up`. |
| La descarga de la imagen se corta | Los dos | Vuelve a ejecutar `docker compose build`: continúa donde se quedó. |

Para ejecutar los ejemplos **sin Docker**, con un entorno virtual de Python, consulta la sección C del [README](README.md). Para trabajar desde VS Code con su terminal (recomendado), la sección A.
