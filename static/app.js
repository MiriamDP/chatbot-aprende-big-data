// Parte del navegador: muestra el chat y habla con nuestro servidor (app.py)

const chat = document.getElementById("chat");
const bienvenida = document.getElementById("bienvenida");
const lista = document.getElementById("mensajes");
const formulario = document.getElementById("formulario");
const entrada = document.getElementById("entrada");
const enviar = document.getElementById("enviar");
const nuevo = document.getElementById("nuevo");
const estado = document.getElementById("estado");

let historial = [];     // la conversación completa
let ocupado = false;    // true mientras el modelo está respondiendo
let control = null;     // sirve para cancelar una respuesta

// ---------- Dar formato a las respuestas ----------

// Convierte los símbolos especiales para que el texto no se ejecute como HTML
function limpiar(texto) {
  return texto
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

// Negrita y código dentro de una línea
function formatoLinea(texto) {
  return texto
    .split(/(`[^`]+`)/)
    .map((parte) => parte.length > 2 && parte.startsWith("`") && parte.endsWith("`")
      ? "<code>" + parte.slice(1, -1) + "</code>"
      : parte.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>"))
    .join("");
}

// Convierte el formato sencillo que usan los modelos (Markdown) en HTML
function formato(texto) {
  let html = "";
  let codigo = null;      // líneas del bloque de código abierto
  let tipoLista = null;   // "ul", "ol" o nada

  const cerrarLista = () => {
    if (tipoLista) html += `</${tipoLista}>`;
    tipoLista = null;
  };

  for (const linea of limpiar(texto).split("\n")) {
    if (linea.trim().startsWith("```")) {
      cerrarLista();
      if (codigo === null) {
        codigo = [];
      } else {
        html += `<pre><code>${codigo.join("\n")}</code></pre>`;
        codigo = null;
      }
      continue;
    }
    if (codigo !== null) { codigo.push(linea); continue; }

    const titulo = linea.match(/^#{1,6}\s+(.*)/);
    const punto = linea.match(/^\s*[-*]\s+(.*)/);
    const numero = linea.match(/^\s*(\d+)\.\s+(.*)/);

    if (punto || numero) {
      const tipo = punto ? "ul" : "ol";
      if (tipoLista !== tipo) {
        cerrarLista();
        html += punto ? "<ul>" : `<ol start="${numero[1]}">`;
        tipoLista = tipo;
      }
      html += `<li>${formatoLinea(punto ? punto[1] : numero[2])}</li>`;
      continue;
    }
    cerrarLista();
    if (titulo) html += `<h3>${formatoLinea(titulo[1])}</h3>`;
    else if (linea.trim()) html += `<p>${formatoLinea(linea)}</p>`;
  }

  cerrarLista();
  if (codigo !== null) html += `<pre><code>${codigo.join("\n")}</code></pre>`;
  return html;
}

// ---------- Mensajes ----------

function bajar() {
  chat.scrollTop = chat.scrollHeight;
}

function crearMensaje(clase, texto) {
  const div = document.createElement("div");
  div.className = "mensaje " + clase;
  div.textContent = texto;
  lista.appendChild(div);
  bajar();
  return div;
}

function bloquear(valor) {
  ocupado = valor;
  enviar.disabled = valor;
}

async function preguntar(pregunta) {
  pregunta = pregunta.trim();
  if (!pregunta || ocupado) return;

  bloquear(true);
  bienvenida.hidden = true;
  entrada.value = "";
  entrada.style.height = "auto";

  crearMensaje("usuario", pregunta);
  historial.push({ role: "user", content: pregunta });

  const burbuja = crearMensaje("bot", "Pensando...");
  let respuesta = "";
  let fallo = "";
  control = new AbortController();
  const señal = control.signal;

  try {
    const r = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mensajes: historial }),
      signal: señal,
    });

    if (!r.ok) {
      const datos = await r.json().catch(() => ({}));
      throw new Error(datos.error || "El servidor ha fallado.");
    }

    // Leemos la respuesta a trozos: cada línea es un pequeño JSON
    const lector = r.body.getReader();
    const decodificador = new TextDecoder();
    let pendiente = "";

    while (true) {
      const { value, done } = await lector.read();
      if (done) break;
      pendiente += decodificador.decode(value, { stream: true });
      const lineas = pendiente.split("\n");
      pendiente = lineas.pop(); // la última puede estar a medias

      for (const l of lineas) {
        if (!l) continue;
        const dato = JSON.parse(l);
        if (dato.error) fallo = dato.error;
        if (dato.texto) {
          respuesta += dato.texto;
          burbuja.innerHTML = formato(respuesta);
          bajar();
        }
      }
    }
  } catch (e) {
    fallo = e instanceof TypeError ? "No puedo conectar con el servidor." : e.message;
  }

  // Si se ha pulsado "Nuevo chat", esta respuesta ya no interesa
  if (señal.aborted) return;

  if (respuesta) {
    historial.push({ role: "assistant", content: respuesta });
  } else {
    burbuja.remove();
    historial.pop(); // la pregunta no tuvo respuesta
    entrada.value = pregunta; // así se puede volver a enviar
  }
  if (fallo) crearMensaje("error", fallo);

  bloquear(false);
  entrada.focus();
}

// ---------- Botones y teclado ----------

formulario.addEventListener("submit", (e) => {
  e.preventDefault();
  preguntar(entrada.value);
});

// Enter envía; Mayúsculas + Enter hace un salto de línea
entrada.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey && !e.isComposing) {
    e.preventDefault();
    preguntar(entrada.value);
  }
});

entrada.addEventListener("input", () => {
  entrada.style.height = "auto";
  entrada.style.height = entrada.scrollHeight + 2 + "px";
});

document.querySelectorAll("[data-pregunta]").forEach((boton) => {
  boton.addEventListener("click", () => preguntar(boton.dataset.pregunta));
});

nuevo.addEventListener("click", () => {
  if (control) control.abort();
  historial = [];
  lista.innerHTML = "";
  entrada.value = "";
  bienvenida.hidden = false;
  bloquear(false);
});

// Al abrir la web comprobamos la conexión
fetch("/api/estado")
  .then((r) => r.json())
  .then((d) => {
    estado.textContent = d.mensaje;
    estado.className = "estado " + (d.ok ? "bien" : "mal");
  })
  .catch(() => {
    estado.textContent = "No puedo conectar con el servidor.";
    estado.className = "estado mal";
  });
