<img src="static/logo.svg" alt="Logo" width="100">

# Aprende Big Data

Chatbot web con **RAG (Retrieval-Augmented Generation)** que ayuda a estudiar el módulo **Sistemas de Big Data (SBD - 5074)** del Máster de FP en Inteligencia Artificial y Big Data.

El chatbot no responde "de memoria": antes de contestar, busca en los apuntes de las sesiones del módulo los fragmentos relacionados con la pregunta y genera la respuesta a partir de ellos.

---

## 👥 Equipo

- Gloria Sánchez Ramírez
- Miriam Díaz Plaza
- Lorena Herranz Pascual
- Lucía González Rosas
---

## 🎯 Descripción

La aplicación está pensada como herramienta de estudio para el alumnado del módulo. El usuario escribe una pregunta sobre cualquier tema visto en clase (las 5 V del Big Data, ETL, batch vs. streaming, KPIs…) o elige uno de los temas propuestos, y el chatbot responde con lenguaje sencillo, basándose en el contenido de las sesiones.

| Requisito de la práctica | Cómo se cumple |
|---|---|
| RAG creado con Open WebUI | Base de conocimiento en Open WebUI con los apuntes de las 11 sesiones |
| La aplicación usa la API de Open WebUI | `app.py` llama a `/api/chat/completions` con la clave API y el ID de la base de conocimiento |
| Modelo servido desde TextGen y conectado a Open WebUI | Qwen3 4B en TextGen, conectado como API compatible con OpenAI |
| Repositorio en GitHub con README, capturas y ejemplos | Este repositorio |

---

## 🏗️ Arquitectura

```mermaid
flowchart LR
    U[Navegador] --> A[app.py<br/>Flask · puerto 5001]
    A -- "POST /api/chat/completions<br/>clave API + ID base de conocimiento" --> O[Open WebUI<br/>Docker · puerto 3000]
    O -- "Búsqueda de fragmentos<br/>(embeddings)" --> K[(Base de conocimiento<br/>sesiones de Big Data)]
    O -- "Pregunta + fragmentos" --> T[TextGen<br/>API · puerto 5000]
    T --> M[Modelo Qwen3 4B]
```

**Flujo de una pregunta:**

1. El usuario escribe una pregunta en la web.
2. `app.py` la envía a la API de Open WebUI junto con las instrucciones del chatbot, la clave API y el ID de la base de conocimiento. La clave se queda en el servidor: el navegador nunca la ve.
3. Open WebUI busca en la base de conocimiento los fragmentos de los apuntes más parecidos a la pregunta.
4. Open WebUI envía a TextGen la pregunta junto con esos fragmentos.
5. El modelo genera la respuesta usando los apuntes como contexto.
6. La respuesta llega al navegador poco a poco (*streaming*), como en ChatGPT.

**Componentes:**

| Componente | Función | Detalles |
|---|---|---|
| **Aplicación** | Interfaz web del chatbot | Python + Flask, `http://localhost:5001` |
| **Open WebUI** | Gestiona el RAG y expone la API | Contenedor Docker, `http://localhost:3000` |
| **Modelo de embeddings** | Convierte los textos en vectores para la búsqueda | `sentence-transformers/all-MiniLM-L6-v2` |
| **TextGen** (v4.9, portable) | Sirve el modelo de lenguaje | API compatible con OpenAI, `http://127.0.0.1:5000/v1` |
| **Modelo** | Genera las respuestas | Qwen3 4B (`Qwen_Qwen3-4B-Q4_K_M.gguf`) |

---

## 📚 Base de conocimiento

Apuntes de las sesiones del módulo en PDF, procedentes de la web del curso ([juanarrow.github.io/BigData](https://juanarrow.github.io/BigData/)).

| Sesión | Bloque | Contenido |
|---|---|---|
| 01 | RA1 - Técnicas de análisis | Presentación del módulo + Matemática discreta y algorítmica (qué es Big Data, las 5 V) |
| 02 | RA1 - Técnicas de análisis | Matemática discreta (cont.) - Estructuras de datos |
| 03 | RA1 - Técnicas de análisis | Lógica algorítmica y complejidad computacional |
| 04 | RA1 - Técnicas de análisis | Técnicas y procesos de extracción de información (ETL) |
| 05 | RA1 - Técnicas de análisis | Modelado, razonamiento y resolución de problemas |
| 06 | RA1 - Técnicas de análisis | Análisis en tiempo real (batch vs. streaming) |
| 07 | RA1 - Técnicas de análisis | Costes y calidad en el análisis de información (TCO, ROI) |
| 08 | RA1 - Técnicas de análisis | Evaluación RA1 + Repaso |
| 09 | RA2 - Cuadros de mando | Técnicas de representación de información (tipos de gráficos, Matplotlib, Seaborn, Plotly) |
| 10 | RA2 - Cuadros de mando | Cuadro de mando: Fundamentos (principios de Stephen Few) |
| 11 | RA2 - Cuadros de mando | Métricas y KPIs (framework SMART) |

---

## ⚙️ Qué necesitas

- Python 3.9 o superior
- Visual Studio Code
- [Docker](https://www.docker.com/) (Docker Desktop en Windows y macOS)
- [TextGen](https://github.com/oobabooga/textgen/releases), versión portable
- GPU NVIDIA recomendada (probado con una RTX 5060 de 8 GB)

---

## 🚀 Puesta en marcha

Los pasos 1 a 6 preparan el modelo y el RAG; el paso 7 arranca la aplicación.

### 1. TextGen y el modelo

1. Descarga la versión portable de TextGen desde la [página de releases](https://github.com/oobabooga/textgen/releases), según tu hardware (por ejemplo, `windows-cuda13.1` para una GPU NVIDIA con CUDA 13.1 o superior).
2. Descomprímela y arráncala con la API activada:

   ```bash
   # Windows (PowerShell, dentro de la carpeta de TextGen)
   .\textgen.bat --api
   ```

3. En la pestaña **Model → Download**, descarga el modelo:
   - Repositorio: `bartowski/Qwen_Qwen3-4B-GGUF`
   - Archivo: `Qwen_Qwen3-4B-Q4_K_M.gguf`
4. Selecciona el modelo y pulsa **Load**.

La API de TextGen queda disponible en `http://127.0.0.1:5000/v1`.

### 2. Open WebUI

```bash
docker run -d --name open-webui -p 127.0.0.1:3000:8080 -v open-webui:/app/backend/data -e ENV=dev --restart unless-stopped ghcr.io/open-webui/open-webui:main
```

Abre `http://localhost:3000` y crea la cuenta de administrador.

### 3. Conectar Open WebUI con TextGen

En **Panel de administración → Configuración → Conexiones → API OpenAI → +**:

| Campo | Valor |
|---|---|
| URL | `http://host.docker.internal:5000/v1` |
| Autorización | Ninguno |
| Avanzado → Encabezados | `{"Host": "127.0.0.1:5000"}` |

- `host.docker.internal` permite al contenedor llegar al ordenador anfitrión, donde se ejecuta TextGen.
- El encabezado `Host` es necesario porque TextGen solo acepta peticiones dirigidas a `127.0.0.1`.

### 4. Base de conocimiento

1. **Espacio de Trabajo → Conocimiento → +**: crea la base de conocimiento.
2. Sube los PDF de las sesiones.
3. Copia el **ID de la base**: aparece en la dirección del navegador, después de `/knowledge/`.

### 5. Clave API

1. En **Panel de administración → Configuración → Autenticación**, habilita las claves API.
2. En **Ajustes → Cuenta → Claves API**, pulsa **Crear Nueva Clave Secreta** y cópiala (empieza por `sk-`).

### 6. Archivo `.env`

Copia `.env.example`, llama a la copia `.env` y rellena los datos:

| Dato | Qué hay que poner |
|---|---|
| `OPENWEBUI_URL` | La URL de Open WebUI: `http://localhost:3000` |
| `OPENWEBUI_API_KEY` | La clave API del paso 5 |
| `OPENWEBUI_MODEL` | El ID exacto del modelo: `Qwen_Qwen3-4B-Q4_K_M.gguf`. Si está mal, la web enseña los disponibles |
| `OPENWEBUI_KB_ID` | El ID de la base de conocimiento del paso 4 |
| `PUERTO` | `5001` (el 5000 lo usa la API de TextGen) |

> ⚠️ El archivo `.env` contiene la clave API y **no se sube a GitHub** (está en `.gitignore`).

### 7. Arrancar la aplicación con Visual Studio Code

1. Abre la carpeta del proyecto: **Archivo > Abrir carpeta**.
2. Instala la extensión **Python** (de Microsoft) si no la tienes.
3. Abre una terminal: **Terminal > Nuevo terminal**.
4. Instala las librerías:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Pulsa **F5** para arrancar (o escribe `python app.py` en la terminal).
6. Abre <http://localhost:5001> en el navegador.

Si cambias el archivo `.env`, para el programa y arráncalo otra vez.

---

## 🔌 Uso de la API de Open WebUI

`app.py` envía cada pregunta al endpoint `/api/chat/completions`. Esta es la petición equivalente con `curl`:

```bash
curl -X POST http://localhost:3000/api/chat/completions \
  -H "Authorization: Bearer $OPENWEBUI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "Qwen_Qwen3-4B-Q4_K_M.gguf",
    "stream": false,
    "messages": [
      { "role": "user", "content": "¿Cuáles son las 5 V del Big Data?" }
    ],
    "files": [
      { "type": "collection", "id": "'"$OPENWEBUI_KB_ID"'" }
    ],
    "params": { "function_calling": "legacy" }
  }'
```

| Campo | Función |
|---|---|
| `Authorization: Bearer` | Autentica la petición con la clave API |
| `model` | Modelo que genera la respuesta |
| `messages` | Instrucciones del chatbot y conversación |
| `files` → `collection` | Base de conocimiento en la que buscar (RAG) |
| `function_calling: legacy` | Inserta directamente en el contexto del modelo los fragmentos recuperados |
| `stream` | La aplicación usa `true` para mostrar la respuesta poco a poco |

---

## 📁 Archivos del proyecto

| Archivo | Para qué sirve |
|---|---|
| `app.py` | Servidor: recibe las preguntas y las envía a Open WebUI |
| `templates/index.html` | La página |
| `static/style.css` | Colores y diseño |
| `static/app.js` | El chat en el navegador |
| `static/logo.svg` | El logo |
| `capturas/` | Capturas de pantalla de este README |
| `.env` | Tu configuración: URL, clave, modelo y base de conocimiento (no se sube a GitHub) |
| `.env.example` | Plantilla de configuración |
| `.vscode/` | Permite arrancar con F5 |
| `requirements.txt` | Librerías de Python: Flask, requests y python-dotenv |

---

## 📸 Capturas de pantalla

### La aplicación respondiendo
![Aplicación](capturas/app.png)

### Base de conocimiento en Open WebUI
![Base de conocimiento](capturas/base-conocimiento.png)

### Conexión de Open WebUI con TextGen
![Conexión](capturas/conexion.png)

### Modelo cargado en TextGen
![TextGen](capturas/textgen.png)

---

## 💬 Ejemplos de preguntas y respuestas

| # | Pregunta | Respuesta del chatbot | Sesión |
|---|---|---|---|
| 1 | ¿Cuáles son las 5 V del Big Data? | [PENDIENTE] | 01 |
| 2 | ¿Qué significan las siglas ETL y en qué consiste cada fase? | [PENDIENTE] | 04 |
| 3 | ¿Qué diferencia hay entre procesamiento batch y streaming? | [PENDIENTE] | 06 |
| 4 | ¿Qué es el TCO y qué costes ocultos incluye? | [PENDIENTE] | 07 |
| 5 | ¿Qué librería de Python usarías para hacer gráficos interactivos: Matplotlib, Seaborn o Plotly? | [PENDIENTE] | 09 |
| 6 | Según Stephen Few, ¿cuántas visualizaciones debe tener como máximo un dashboard? | [PENDIENTE] | 10 |
| 7 | ¿Qué diferencia hay entre una métrica y un KPI? | [PENDIENTE] | 11 |
| 8 | ¿Cuál es la capital de Francia? *(fuera de temario)* | [PENDIENTE] | — |

La última pregunta comprueba que el chatbot reconoce cuándo algo no tiene que ver con Big Data y vuelve al tema.

---

## 🛠️ Problemas frecuentes

| Lo que pasa | Qué revisar |
|---|---|
| "No puedo conectar con OpenWebUI" | Que Open WebUI esté encendido y la dirección sea correcta |
| "OpenWebUI no acepta la clave" | La clave. Si no aparece la opción de crear claves, el administrador debe activarla |
| El modelo no existe | Copia uno de los nombres que muestra el mensaje |
| El modelo no aparece en Open WebUI | Que TextGen esté abierto con el modelo cargado (**Load**) |
| El puerto está ocupado | Cambia `PUERTO` en `.env`. No uses el 5000: lo usa TextGen |
| Responde sin usar los apuntes | Que `OPENWEBUI_KB_ID` esté relleno con el ID correcto de la base de conocimiento |

---

## 🎨 Personalizar

- Cómo responde el chatbot: texto `INSTRUCCIONES` en `app.py`.
- Botones de temas: `templates/index.html`.
- Colores: primeras líneas de `static/style.css`.

---

## ⚠️ Limitaciones

- El modelo es pequeño (4B parámetros): a veces mezcla información general con la de los apuntes.
- El modelo de embeddings por defecto (`all-MiniLM-L6-v2`) está entrenado principalmente en inglés, lo que puede empeorar la búsqueda en documentos en español.
- Todo se ejecuta en local: TextGen, Open WebUI y la aplicación deben estar en marcha en el mismo equipo.

---

## 📄 Créditos

- Contenido de las sesiones: módulo Sistemas de Big Data, Máster de FP en Inteligencia Artificial y Big Data ([juanarrow.github.io/BigData](https://juanarrow.github.io/BigData/)).
- [TextGen](https://github.com/oobabooga/textgen) · [Open WebUI](https://github.com/open-webui/open-webui) · [Flask](https://flask.palletsprojects.com/) · [Qwen3](https://huggingface.co/Qwen)
