"""
Aprende Big Data: servidor web del chatbot.

Cómo funciona:
    Navegador  ->  este servidor (Flask)  ->  OpenWebUI  ->  tu modelo

La clave de OpenWebUI se queda en el servidor. El navegador nunca la ve.
"""

import json
import os

import requests
from dotenv import load_dotenv
from flask import Flask, Response, jsonify, render_template, request

# Leemos la configuración del archivo .env
load_dotenv()

# La URL de la API se escribe en el archivo .env, no aquí
URL = os.getenv("OPENWEBUI_URL", "").strip().rstrip("/")
# Si la URL se ha pegado con la ruta incluida, la quitamos
URL = URL.removesuffix("/chat/completions").removesuffix("/models").removesuffix("/api")
CLAVE = os.getenv("OPENWEBUI_API_KEY", "").strip()
MODELO = os.getenv("OPENWEBUI_MODEL", "").strip()
PUERTO = int(os.getenv("PUERTO", "5000"))

# Instrucciones que recibe el modelo antes de cada conversación.
# Cambia este texto si quieres que el profesor responda de otra forma.
INSTRUCCIONES = """Eres un profesor de Big Data para estudiantes que están empezando.
- Responde siempre en español, con palabras sencillas.
- Explica primero la idea general y después pon un ejemplo corto.
- Si usas una palabra en inglés, explica qué significa.
- Si pones código, comenta las líneas en español.
- Si te piden un test, haz una sola pregunta y espera la respuesta.
- Si preguntan algo que no tiene que ver con Big Data o datos, dilo con amabilidad
  y vuelve al tema.
- Si no sabes algo, dilo. No te lo inventes."""

# Número de mensajes anteriores que se envían al modelo (su "memoria")
MAX_MENSAJES = 20

app = Flask(__name__)


def faltan_datos():
    """Devuelve un aviso si queda algo sin rellenar en el archivo .env."""
    datos = {"OPENWEBUI_URL": URL, "OPENWEBUI_API_KEY": CLAVE, "OPENWEBUI_MODEL": MODELO}
    vacios = [nombre for nombre, valor in datos.items() if not valor]
    if vacios:
        return "Falta rellenar en el archivo .env: " + ", ".join(vacios)
    return None


def cabeceras():
    """Cabeceras que pide OpenWebUI para saber quién hace la petición."""
    return {"Authorization": f"Bearer {CLAVE}"}


def explicar_error(codigo):
    """Convierte un código de error de OpenWebUI en una frase que se entienda."""
    if codigo in (401, 403):
        return "OpenWebUI no acepta la clave. Revisa OPENWEBUI_API_KEY en el archivo .env."
    if codigo == 404:
        return "No se encuentra la dirección o el modelo. Revisa OPENWEBUI_URL y OPENWEBUI_MODEL."
    return f"OpenWebUI ha devuelto el error {codigo}. Revisa el nombre del modelo y que esté encendido."


@app.route("/")
def inicio():
    return render_template("index.html")


@app.route("/api/estado")
def estado():
    """Comprueba que podemos conectar con OpenWebUI y que el modelo existe."""
    if faltan_datos():
        return jsonify(ok=False, mensaje=faltan_datos())

    try:
        r = requests.get(f"{URL}/api/models", headers=cabeceras(), timeout=10)
        if r.status_code != 200:
            return jsonify(ok=False, mensaje=explicar_error(r.status_code))
        modelos = [m["id"] for m in r.json().get("data", [])]
    except requests.RequestException:
        return jsonify(ok=False, mensaje=f"No puedo conectar con OpenWebUI en {URL}. ¿Está encendido?")
    except (ValueError, KeyError, TypeError, AttributeError):
        return jsonify(ok=False, mensaje=f"{URL} no responde como OpenWebUI. Revisa OPENWEBUI_URL.")

    if MODELO not in modelos:
        disponibles = ", ".join(modelos) or "ninguno"
        return jsonify(ok=False, mensaje=f"El modelo '{MODELO}' no existe. Modelos disponibles: {disponibles}")

    return jsonify(ok=True, mensaje=f"Conectado al modelo {MODELO}")


@app.route("/api/chat", methods=["POST"])
def chat():
    """Recibe la conversación del navegador y devuelve la respuesta poco a poco."""
    if faltan_datos():
        return jsonify(error=faltan_datos()), 500

    datos = request.get_json(silent=True)
    mensajes = datos.get("mensajes") if isinstance(datos, dict) else None
    if not isinstance(mensajes, list):
        return jsonify(error="No ha llegado ningún mensaje."), 400

    # Solo aceptamos mensajes del usuario y del asistente, y con texto
    historial = [
        {"role": m["role"], "content": m["content"]}
        for m in mensajes
        if isinstance(m, dict)
        and m.get("role") in ("user", "assistant")
        and isinstance(m.get("content"), str)
        and m["content"].strip()
    ][-MAX_MENSAJES:]

    if not historial:
        return jsonify(error="No ha llegado ningún mensaje."), 400

    peticion = {
        "model": MODELO,
        "messages": [{"role": "system", "content": INSTRUCCIONES}] + historial,
        "stream": True,  # la respuesta llega a trozos, como en ChatGPT
    }

    try:
        r = requests.post(
            f"{URL}/api/chat/completions",
            headers=cabeceras(),
            json=peticion,
            stream=True,
            timeout=(10, 300),  # 10 s para conectar, 300 s para esperar al modelo
        )
    except requests.RequestException:
        return jsonify(error=f"No puedo conectar con OpenWebUI en {URL}. ¿Está encendido?"), 502

    if r.status_code != 200:
        r.close()
        return jsonify(error=explicar_error(r.status_code)), 502

    return Response(leer_respuesta(r), mimetype="application/x-ndjson")


def linea(**datos):
    """Una línea de texto en formato JSON para enviar al navegador."""
    return json.dumps(datos, ensure_ascii=False) + "\n"


def leer_respuesta(r):
    """Lee lo que va mandando OpenWebUI y envía al navegador solo el texto."""
    hay_texto = False
    try:
        with r:
            for bruto in r.iter_lines():
                texto = bruto.decode("utf-8", errors="replace")
                if not texto.startswith("data:"):
                    continue
                contenido = texto[len("data:"):].strip()
                if contenido == "[DONE]":  # el modelo ha terminado
                    break
                try:
                    trozo = json.loads(contenido)["choices"][0]["delta"].get("content")
                except (ValueError, KeyError, IndexError, TypeError, AttributeError):
                    continue  # líneas que no traen texto
                if trozo:
                    hay_texto = True
                    yield linea(texto=trozo)
    except requests.RequestException:
        yield linea(error="Se ha cortado la conexión con OpenWebUI.")
        return

    if not hay_texto:
        yield linea(error="El modelo no ha devuelto ningún texto. Pruébalo directamente en OpenWebUI.")


if __name__ == "__main__":
    print(f"Abre en el navegador: http://localhost:{PUERTO}")
    app.run(host="127.0.0.1", port=PUERTO)
