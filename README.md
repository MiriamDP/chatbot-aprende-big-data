<img src="static/logo.svg" alt="Logo" width="100">

# Aprende Big Data

Web sencilla con un chatbot que ayuda a aprender Big Data. Usa un modelo conectado a OpenWebUI.

```
Navegador  ->  app.py (Flask)  ->  OpenWebUI  ->  modelo
```

## Qué necesitas

- Python 3.9 o superior
- Visual Studio Code
- OpenWebUI encendido, con tu modelo funcionando

## Pasos para arrancar con Visual Studio Code

1. Abre la carpeta del proyecto: **Archivo > Abrir carpeta**.
2. Instala la extensión **Python** (de Microsoft) si no la tienes.
3. Abre una terminal: **Terminal > Nuevo terminal**.
4. Instala las librerías:

   ```bash
   python -m pip install -r requirements.txt
   ```

5. Abre el archivo `.env`, rellena estos datos y guarda. Si no tienes ese archivo, copia `.env.example` y llama a la copia `.env`.

   | Dato | Qué hay que poner |
   |---|---|
   | `OPENWEBUI_URL` | **La URL de vuestra API**, por ejemplo `http://localhost:3000` |
   | `OPENWEBUI_API_KEY` | En OpenWebUI: **Ajustes > Cuenta > Claves API** |
   | `OPENWEBUI_MODEL` | El ID exacto del modelo. Si está mal, la web enseña los disponibles |

6. Pulsa **F5** para arrancar (o escribe `python app.py` en la terminal).
7. Abre <http://localhost:5000> en el navegador.

Si cambias el archivo `.env`, para el programa y arráncalo otra vez.

## Archivos del proyecto

| Archivo | Para qué sirve |
|---|---|
| `app.py` | Servidor: recibe las preguntas y las envía a OpenWebUI |
| `templates/index.html` | La página |
| `static/style.css` | Colores y diseño |
| `static/app.js` | El chat en el navegador |
| `static/logo.svg` | El logo |
| `.env` | Tu configuración: URL, clave y modelo (no se sube a GitHub) |
| `.env.example` | Plantilla de configuración |
| `.vscode/` | Permite arrancar con F5 |

## Problemas frecuentes

| Lo que pasa | Qué revisar |
|---|---|
| "No puedo conectar con OpenWebUI" | Que OpenWebUI esté encendido y la dirección sea correcta |
| "OpenWebUI no acepta la clave" | La clave. Si no aparece la opción de crear claves, el administrador debe activarla |
| El modelo no existe | Copia uno de los nombres que muestra el mensaje |
| El puerto 5000 está ocupado | Cambia `PUERTO` en `.env`, por ejemplo a `5001` |

## Personalizar

- Cómo responde el chatbot: texto `INSTRUCCIONES` en `app.py`.
- Botones de temas: `templates/index.html`.
- Colores: primeras líneas de `static/style.css`.
