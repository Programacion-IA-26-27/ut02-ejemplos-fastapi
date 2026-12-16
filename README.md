# Ejemplos ejecutables · Servir el modelo con FastAPI

Ejemplos de la teoría `teoria_fastapi_ut02.md`, en el orden de las transparencias. Todos usan un modelo de **regresión logística del hipotiroidismo** (`datos/hypothyroid.csv`, UCI *Thyroid Disease*) con solo cuatro columnas: edad, sexo, TSH y FTI. En la práctica ACT02_03 se hace lo mismo con **otro** modelo, el de la prima del seguro médico.

| Fichero | Transparencias | Necesita servidor |
| :--- | :--- | :---: |
| `ej01_minimo.py` | Un servicio mínimo · Tres formas de probarlo | Es el servidor |
| `ej02_contrato.py` | Qué datos acepta el servicio · ¿Por qué esos límites? | No |
| `ej03_servicio.py` | `lifespan` · El endpoint `/predict` · `/model-info` | Es el servidor |
| `ej04_cliente.py` | Una entrada inválida: 422 · Códigos de estado | Sí (`ej03`) |
| `ej05_errores.py` | Tres errores que no dan error · El más grave | No |
| `test_ej03.py` | Tests de contrato con `TestClient` · Ejecutar los tests | No |
| `ej06_streamlit.py` | Sección 05 (Streamlit) | Opcional (`ej03`, pestaña «Desde la API») |


Hay tres formas de ejecutarlos. **La A (VS Code) es la recomendada**: abres la carpeta en VS Code y trabajas con su terminal, con todo ya instalado en un contenedor Docker. La B usa Docker directamente desde una terminal (sin VS Code) y la C, un entorno virtual de Python sin Docker. Guía de instalación de Docker para Windows y Linux: [guia_docker.md](guia_docker.md).

### Obtener los ejemplos

Con Git (en PowerShell o en la terminal de Linux):

```bash
git clone https://github.com/Programacion-IA-26-27/ut02-ejemplos-fastapi.git
```

O desde VS Code: `F1` → *Git: Clone* y pega la dirección `https://github.com/Programacion-IA-26-27/ut02-ejemplos-fastapi.git`.

Sin Git: en la página del repositorio, **Code → Download ZIP** y descomprime. En todos los casos queda una carpeta `ut02-ejemplos-fastapi`: es la que se abre en VS Code (o en la que se abre la terminal en las opciones B y C).

---

## A. Con VS Code (recomendada)

VS Code abre la carpeta **dentro de un contenedor Docker** (Dev Container) con Python y todas las librerías ya instaladas, y el modelo ya entrenado. Desde ahí se trabaja como si fuera un proyecto local: editor, **terminal integrada**, depurador y tests. No hay que instalar Python ni escribir órdenes `docker`.

### A.1 Requisitos (una vez)

1. **Docker** instalado y arrancado: Docker Desktop en Windows (con WSL 2), Docker Engine en Linux. Paso a paso: [guia_docker.md](guia_docker.md), paso 1.
2. **VS Code**: <https://code.visualstudio.com/>.
3. La extensión **Dev Containers** (`ms-vscode-remote.remote-containers`). VS Code la propone al abrir la carpeta; si no, búscala en la vista de Extensiones (`Ctrl+Shift+X`).

### A.2 Abrir la carpeta en el contenedor

1. **Archivo → Abrir carpeta…** y elige `ut02-ejemplos-fastapi` (la carpeta que contiene `.devcontainer/`, no una superior).
2. Abajo a la derecha aparece *Folder contains a Dev Container configuration*: pulsa **Reopen in Container**. Si el aviso se ha ido: `F1` → *Dev Containers: Reopen in Container*.
3. Espera a que termine. **La primera vez tarda** (descarga la imagen y el servidor de VS Code; con la red del centro, varios minutos). Pulsa *Show log* en el aviso para ver el avance: no está bloqueado mientras el log siga moviéndose. Al final ejecuta `pip install -r requirements.txt` y `python entrenar.py`. El modelo se vuelve a entrenar **cada vez** que arranca el contenedor (uno o dos segundos), así que siempre está hecho con la versión de scikit-learn del contenedor.
4. Listo cuando abajo a la izquierda pone **Dev Container: UT02 · Ejemplos FastAPI**. Las siguientes veces se abre en segundos (VS Code recuerda la carpeta en *Archivo → Abrir reciente*).

### A.3 La terminal de VS Code

Abre la terminal con **Terminal → Nueva terminal** (`` Ctrl+Ñ `` en teclado español, `` Ctrl+` `` en inglés). Es una terminal **Linux dentro del contenedor**, ya situada en la carpeta del proyecto y con todo instalado: no hay que activar ningún entorno, y las órdenes son las mismas aunque tu equipo sea Windows.

| Ejemplo | Orden en la terminal de VS Code |
| :--- | :--- |
| ej01 | `uvicorn ej01_minimo:app --reload` |
| ej02 | `python ej02_contrato.py` |
| ej03 | `uvicorn ej03_servicio:app --reload` |
| ej04 | `python ej04_cliente.py` (con `ej03` arrancado en **otra** terminal) |
| ej05 | `python ej05_errores.py` |
| tests | `python -m pytest -v` |
| ej06 | `streamlit run ej06_streamlit.py` |
| ej03 sin modelo | `MODELOS_DIR=no_existe uvicorn ej03_servicio:app` |
| reentrenar | `python entrenar.py` |

**Dos terminales a la vez** (la API y el cliente, o la API y Streamlit):

1. En la primera terminal: `uvicorn ej03_servicio:app --reload`. Se queda ocupada mostrando el log.
2. Pulsa **+** en el panel de la terminal (o el icono de *dividir terminal*, `Ctrl+Shift+5`) para abrir otra al lado.
3. En la segunda: `python ej04_cliente.py` o `streamlit run ej06_streamlit.py`.

Un servidor se para con **Ctrl+C** en su terminal. Con `--reload`, al guardar un `.py` la API se reinicia sola (míralo en su terminal).

**El navegador.** Cuando arranca un servidor, VS Code reenvía el puerto al equipo y muestra un aviso **Open in Browser**. Las direcciones son las de siempre: <http://localhost:8000/docs>, <http://localhost:8000/health>, <http://localhost:8501>. La pestaña **Ports** (junto a la terminal) lista los puertos abiertos. También puedes hacer **Ctrl+clic** sobre la URL que imprime uvicorn o Streamlit.

Probar la API sin navegador, desde otra terminal: `curl http://localhost:8000/health`.

### A.4 Atajos de VS Code (opcional)

La carpeta trae configuración en `.vscode/` para no tener que escribir las órdenes:

| Para | Dónde | Qué hay |
| :--- | :--- | :--- |
| Ejecutar con `--reload` | **Terminal → Ejecutar tarea…** | Una tarea por ejemplo y **API + Streamlit** (abre las dos terminales a la vez) |
| Depurar con puntos de ruptura | **Ejecutar y depurar** (`Ctrl+Shift+D`), elegir y `F5` | Un lanzador por ejemplo, `ej03` sin modelo, los tests y **ej03 + ej06** |
| Tests | Panel **Testing** (el matraz) | `test_ej03.py`: verde o rojo por test |

Los lanzadores de depuración van **sin** `--reload` (si no, el depurador no se detiene en los puntos de ruptura).

### A.5 Problemas frecuentes

| Qué pasa | Solución |
| :--- | :--- |
| No aparece *Reopen in Container* | Falta la extensión Dev Containers, o has abierto otra carpeta (una superior). Abre la que contiene `.devcontainer/`. |
| Se queda en *Starting Dev Container* o *Downloading VS Code Server* | La primera vez descarga varios GB. Mira *Show log*: si avanza, espera. Si se corta, `F1` → *Dev Containers: Rebuild Container*. |
| `Docker returned an error` / `Cannot connect to the Docker daemon` | Docker no está arrancado (ver B.5). |
| La terminal dice `PS C:\...>` o `usuario@equipo` en vez de `root@...:/workspaces/...` | Es una terminal del equipo, no del contenedor: comprueba que abajo a la izquierda pone *Dev Container* y abre una terminal nueva. |
| `No hay servicio en http://127.0.0.1:8000` (ej04) | La API no está arrancada: `uvicorn ej03_servicio:app` en otra terminal. |
| `address already in use` / el puerto sale como 8001 en **Ports** | Ya hay algo en el 8000: otro uvicorn en otra terminal, un `docker compose up` o una práctica. Páralo con Ctrl+C. Solo un servicio en el 8000: no lances `ej01` y `ej03` a la vez. |
| `Falta modelos/modelo.joblib` | El paso final del arranque falló: `python entrenar.py`. |
| `/predict` responde 500 y el log de uvicorn dice `InconsistentVersionWarning` o `AttributeError` | El `modelo.joblib` se entrenó con otra versión de scikit-learn (por ejemplo, fuera del contenedor). `python entrenar.py` y vuelve a arrancar uvicorn (Ctrl+C): `--reload` no recarga el modelo. |
| Cambié `requirements.txt` y no se nota | `pip install -r requirements.txt` en la terminal, o `F1` → *Dev Containers: Rebuild Container*. |
| Linux: `modelos/` o `__pycache__` quedan de `root` | El contenedor corre como root. Bórralos desde la terminal de VS Code (`rm -rf modelos`) o con `sudo`. |
| Volver a trabajar en el equipo, fuera del contenedor | `F1` → *Dev Containers: Reopen Folder Locally*. |

---

## B. Con Docker desde la terminal (sin VS Code)

### B.1 Requisitos

- **Windows**: Docker Desktop instalado y **arrancado** (el icono de la ballena en la barra de tareas).
- **Linux**: Docker Engine con el plugin `compose` (`docker compose version` debe responder).

La imagen parte de `carlostessier/ceiabd:pythonbase_latest`, la misma del devcontainer de las prácticas. Si ya la tienes descargada, la construcción tarda menos de un minuto; si no, la primera vez descarga unos 4 GB.

### B.2 Construir (una vez, y cada vez que cambie `requirements.txt`)

Abre una terminal **en esta carpeta** (PowerShell en Windows, la terminal en Linux) y ejecuta:

```bash
docker compose build
```

Al construir se instalan los paquetes y **se entrena el modelo**, que queda dentro de la imagen (`/modelos`). Necesita red; después todo funciona sin conexión.

### B.3 Arrancar la API y Streamlit

```bash
docker compose up
```

- API: <http://localhost:8000/docs> (Swagger UI), <http://localhost:8000/openapi.json> (en texto), <http://localhost:8000/health>.
- Streamlit: <http://localhost:8501>.

Se para con **Ctrl+C** (o, si se arrancó con `docker compose up -d`, con `docker compose down`).

La carpeta está montada dentro del contenedor: si cambias un `.py` y guardas, la API se reinicia sola y Streamlit ofrece *Rerun*.

### B.4 Los demás ejemplos

Con `docker compose up` en marcha, **en otra terminal** en esta carpeta:

```bash
docker compose run --rm api python ej04_cliente.py      # cliente contra la API arrancada
```

Estos no necesitan la API (funcionan aunque no esté arrancada):

```bash
docker compose run --rm --no-deps api python ej02_contrato.py
docker compose run --rm --no-deps api python ej05_errores.py
docker compose run --rm --no-deps api python -m pytest -v
```

`ej01` usa el puerto 8000, así que antes hay que parar la API (`docker compose down`):

```bash
docker compose run --rm --no-deps --service-ports api uvicorn ej01_minimo:app --host 0.0.0.0
```

Para ver que `ej03` **no arranca sin modelo** (el log dice por qué):

```bash
docker compose run --rm --no-deps -e MODELOS_DIR=no_existe api uvicorn ej03_servicio:app --host 0.0.0.0
```

### B.5 Problemas frecuentes con Docker

| Mensaje | Solución |
| :--- | :--- |
| `Cannot connect to the Docker daemon` / `error during connect` | Docker no está arrancado. En Windows, abre Docker Desktop y espera a que diga *Engine running*. |
| `permission denied ... docker.sock` | Linux: tu usuario no está en el grupo `docker` (`sudo usermod -aG docker $USER` y vuelve a iniciar sesión). |
| `port is already allocated` / `address already in use` | Ya hay algo en el 8000 o el 8501 (otro uvicorn, otra práctica). Páralo o `docker compose down`. |
| `no configuration file provided: not found` | La terminal no está en esta carpeta: haz `cd` hasta la carpeta que tiene `compose.yaml`. |
| `No hay servicio en http://api:8000` (ej04) | La API no está arrancada: `docker compose up` en otra terminal. |
| Cambié `requirements.txt` y no se nota | `docker compose build` otra vez. |


---

## C. Sin Docker: entorno virtual de Python

### C.1 Requisitos

Python 3.10 o posterior. Comprueba la versión:

| Windows (PowerShell) | Linux (terminal) |
| :--- | :--- |
| `py --version` | `python3 --version` |

- **Windows**: si `py` no existe, instala Python desde <https://www.python.org/downloads/> y marca *Add python.exe to PATH*.
- **Linux (Debian/Ubuntu)**: hace falta el módulo de entornos virtuales: `sudo apt install python3-venv` (con Python 3.14 el paquete puede llamarse `python3.14-venv`).

### C.2 Preparación (una vez)

Si usas la misma carpeta desde los dos sistemas (por ejemplo, en OneDrive o en un disco compartido), cada uno tiene **su propio entorno**: `.venv-win` en Windows y `.venv-linux` en Linux. Un entorno creado en uno no funciona en el otro.

**Windows (PowerShell)**

```powershell
cd ut02-ejemplos-fastapi      # la carpeta del repositorio
py -m venv .venv-win
.\.venv-win\Scripts\Activate.ps1
pip install -r requirements.txt
python entrenar.py
```

Si la ruta tiene espacios, ponla entre comillas: `cd "C:\Users\<usuario>\Mis cosas\ut02-ejemplos-fastapi"`.

**Linux (terminal)**

```bash
cd ut02-ejemplos-fastapi      # la carpeta del repositorio
python3 -m venv .venv-linux
source .venv-linux/bin/activate
pip install -r requirements.txt
python entrenar.py
```

`entrenar.py` crea `modelos/` con `modelo.joblib` y `modelo_meta.json` y muestra las métricas (`'modelo': {'accuracy': 0.978, 'precision': 0.861, 'recall': 0.756}`).

### C.3 Cada vez que abras una terminal nueva

Entra en la carpeta y **activa el entorno** (el prompt empieza por `(.venv-win)` o `(.venv-linux)`):

| Windows (PowerShell) | Linux |
| :--- | :--- |
| `.\.venv-win\Scripts\Activate.ps1` | `source .venv-linux/bin/activate` |

Para salir: `deactivate`.

### C.4 Ejecutar

Con el entorno activado, las órdenes son iguales en los dos sistemas:

| Ejemplo | Orden |
| :--- | :--- |
| ej01 | `uvicorn ej01_minimo:app --reload` |
| ej02 | `python ej02_contrato.py` |
| ej03 | `uvicorn ej03_servicio:app --reload` |
| ej04 | `python ej04_cliente.py` (con `ej03` arrancado en otra terminal) |
| ej05 | `python ej05_errores.py` |
| tests | `python -m pytest -v` |
| ej06 | `streamlit run ej06_streamlit.py` |

- `uvicorn` y `streamlit` ocupan la terminal; se paran con **Ctrl+C**. Solo puede haber un servicio en el puerto 8000.
- `curl` en Linux: `curl http://127.0.0.1:8000/health`. En PowerShell, `curl` es un alias de `Invoke-WebRequest`: usa `curl.exe`.
- La primera vez Streamlit puede pedir un correo: se deja en blanco y se pulsa Intro.
- Servicio sin modelo: en Linux `MODELOS_DIR=no_existe uvicorn ej03_servicio:app`; en PowerShell `$env:MODELOS_DIR="no_existe"; uvicorn ej03_servicio:app` y después `Remove-Item Env:MODELOS_DIR`.

### C.5 Problemas frecuentes sin Docker

| Mensaje | Sistema | Solución |
| :--- | :--- | :--- |
| `Orden «python» no encontrada` | Linux | Fuera del entorno se llama `python3`. Activa el entorno y ya vale `python`. |
| `ensurepip is not available` | Linux | `sudo apt install python3-venv` (o `python3.X-venv`) y vuelve a crear el entorno. |
| `Permiso denegado` al crear `.venv-linux` o `modelos/` | Linux | La carpeta, montada desde la partición de Windows, ha quedado de solo lectura: `chmod u+w .` desde dentro. |
| `No se encontró la orden pip` | Linux | El entorno no está activado o se creó mal: bórralo (`rm -rf .venv-linux`) y repite C.2. |
| `.venvScriptsactivate: no se encontró la orden` | Linux | Es la orden de Windows. En Linux: `source .venv-linux/bin/activate`. |
| `No existe el archivo o el directorio` con una ruta `C:\...` | Linux | Las rutas de Windows no sirven en Linux: usa la ruta con `/`. |
| `la ejecución de scripts está deshabilitada en este sistema` | Windows | Una vez: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`. O usa `cmd` y `.venv-win\Scripts\activate.bat`. |
| `"py" no se reconoce` | Windows | Instala Python desde python.org (o prueba `python`). |
| `ModuleNotFoundError: No module named 'fastapi'` | Los dos | El entorno no está activado en esa terminal. |
| `Falta modelos/modelo.joblib` | Los dos | `python entrenar.py`. |
| `address already in use` / `[WinError 10048]` | Los dos | Ya hay algo en el 8000: páralo o usa `--port 8001` (y `python ej04_cliente.py http://127.0.0.1:8001`). |


---

## Qué probar en clase

- **ej01**: `/saludo/Ana?veces=3` funciona; `/saludo/Ana?veces=tres` da un 422 (`int_parsing`) sin escribir ninguna comprobación.
- **ej02**: los casos de la nota de la transparencia del 422 (edad 120, TSH 600, `"Mujer"`, `"f"`, `"25 mU/L"`, la edad con decimales, la TSH y el FTI intercambiados). Pydantic **acepta** `"58"` como edad: en modo normal convierte el texto numérico.
- **ej04**: las respuestas son las de las transparencias: probabilidad 0,734 (hipotiroidismo) con TSH 25 y FTI 40, 0,004 (negativo) con análisis normales, y el 422 con `loc` y `msg`.
- **ej05**:
  - Cargar en cada petición: unos 9 ms frente a 4 ms por petición con este modelo de 5 KB; la diferencia crece con el tamaño del modelo.
  - `predict_proba` devuelve `numpy.float64` y `predict`, `numpy.int64`; `numpy.float32` ni siquiera se puede pasar a JSON.
  - **Columnas**: con este pipeline, un DataFrame con las columnas en otro orden da **la misma** probabilidad, porque el `ColumnTransformer` las elige por nombre; sin nombres (array de NumPy) da un error. Lo que pasa **sin ningún aviso** es tener los valores cambiados de sitio: unos análisis normales (TSH 1,2 y FTI 105) pasan de 0,004 a 1,000 si se intercambian.
- **ej06**: los contadores del pie («Ejecuciones del script» sube con cada clic, «cargas del modelo» se queda en 1). Quitar `@st.cache_resource`, guardar y ver cómo sube. La pestaña «Desde la API» avisa si la API está apagada.

## Accesibilidad

Todo se puede comprobar sin navegador: `ej02`, `ej04`, `ej05` y los tests escriben el resultado en la terminal; `/openapi.json` es la alternativa en texto a `/docs`.
