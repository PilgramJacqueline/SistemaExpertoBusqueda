"""Servidor local del sistema experto (FastAPI).

Sirve la interfaz web de la carpeta ``interfaz/`` y expone una API JSON que
llama a los seis módulos del paquete ``sistema_experto``.

Ejecutar:
    python app.py
y abrir http://127.0.0.1:8000 (se abre solo en el navegador).
"""

from __future__ import annotations

import threading
import webbrowser
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from sistema_experto import carga, servicio

RAIZ = Path(__file__).resolve().parent
INTERFAZ = RAIZ / "interfaz"
EJEMPLOS = RAIZ / "ejemplos_json"
HOST, PUERTO = "127.0.0.1", 8000

app = FastAPI(title="Sistema experto de búsqueda y optimización", version="2.0")
app.mount("/static", StaticFiles(directory=INTERFAZ), name="static")


class SolicitudProceso(BaseModel):
    """Problema cargado y respuestas a las preguntas dinámicas."""

    contenido: Dict[str, Any]
    respuestas: Dict[str, Any] = Field(default_factory=dict)


class SolicitudEjecucion(SolicitudProceso):
    """Experimento a ejecutar y algoritmos elegidos."""

    experimento: str
    algoritmos: Optional[List[str]] = None


@app.get("/", include_in_schema=False)
def inicio() -> FileResponse:
    return FileResponse(INTERFAZ / "index.html")


@app.post("/api/cargar")
async def cargar(archivo: UploadFile = File(...)) -> Dict[str, Any]:
    """Módulo 1: recibe el archivo .json subido desde la interfaz."""
    resultado = carga.cargar_json(archivo.filename or "archivo.json", await archivo.read())
    return {"nombre": resultado.nombre, "texto": resultado.texto,
            "contenido": resultado.contenido if resultado.es_valido else None, "error": resultado.error}


@app.get("/api/ejemplos")
def listar_ejemplos() -> List[str]:
    """Archivos de ejemplo disponibles en ejemplos_json/."""
    return sorted(p.name for p in EJEMPLOS.glob("*.json"))


@app.get("/api/ejemplos/{nombre}")
def leer_ejemplo(nombre: str) -> Dict[str, Any]:
    """Carga un ejemplo con el mismo módulo 1 que los archivos subidos."""
    ruta = (EJEMPLOS / nombre).resolve()
    if ruta.parent != EJEMPLOS.resolve() or not ruta.is_file():
        raise HTTPException(404, "Ejemplo no encontrado")
    resultado = carga.cargar_json(nombre, ruta.read_bytes())
    return {"nombre": resultado.nombre, "texto": resultado.texto,
            "contenido": resultado.contenido if resultado.es_valido else None, "error": resultado.error}


@app.post("/api/procesar")
def procesar(solicitud: SolicitudProceso) -> Dict[str, Any]:
    """Módulos 2, 3 y 4: validación, preguntas pendientes y plan de ejecución."""
    return servicio.procesar(solicitud.contenido, solicitud.respuestas)


@app.post("/api/ejecutar")
def ejecutar(solicitud: SolicitudEjecucion) -> Dict[str, Any]:
    """Módulos 5 y 6: ejecución con trazas y comparación."""
    return servicio.ejecutar(solicitud.contenido, solicitud.respuestas, solicitud.experimento, solicitud.algoritmos)


def main() -> None:
    """Inicia el servidor local y abre el navegador."""
    import uvicorn

    url = f"http://{HOST}:{PUERTO}"
    print(f"Sistema experto disponible en {url}  (Ctrl+C para detener)")
    threading.Timer(1.2, lambda: webbrowser.open(url)).start()
    uvicorn.run(app, host=HOST, port=PUERTO, log_level="warning")


if __name__ == "__main__":
    main()
