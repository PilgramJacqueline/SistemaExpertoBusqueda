// Comunicación con el servidor local (FastAPI).

async function pedir(url, opciones = {}) {
  const respuesta = await fetch(url, opciones);
  if (!respuesta.ok) {
    throw new Error(`El servidor respondió ${respuesta.status}`);
  }
  return respuesta.json();
}

function enviarJson(url, cuerpo) {
  return pedir(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(cuerpo),
  });
}

export const api = {
  /** Módulo 1: sube el archivo elegido por el usuario. */
  cargarArchivo(archivo) {
    const datos = new FormData();
    datos.append("archivo", archivo);
    return pedir("/api/cargar", { method: "POST", body: datos });
  },
  listarEjemplos: () => pedir("/api/ejemplos"),
  leerEjemplo: (nombre) => pedir(`/api/ejemplos/${encodeURIComponent(nombre)}`),
  /** Módulos 2, 3 y 4. */
  procesar: (contenido, respuestas) => enviarJson("/api/procesar", { contenido, respuestas }),
  /** Módulos 5 y 6. */
  ejecutar: (contenido, respuestas, experimento, algoritmos) =>
    enviarJson("/api/ejecutar", { contenido, respuestas, experimento, algoritmos }),
};
