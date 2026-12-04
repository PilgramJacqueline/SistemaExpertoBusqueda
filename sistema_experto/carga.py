"""Módulo 1: carga de archivos JSON subidos desde la interfaz."""

from __future__ import annotations

import json

from .modelos import ArchivoCargado

TAMANO_MAXIMO_BYTES = 2 * 1024 * 1024


def cargar_json(nombre: str, contenido_bytes: bytes) -> ArchivoCargado:
    """Lee los bytes de un archivo subido y los convierte en un objeto JSON.

    Nunca lanza excepciones: cualquier problema se devuelve en ``error`` con
    un mensaje que explica qué debe corregirse.
    """
    if not nombre.lower().endswith(".json"):
        return ArchivoCargado(nombre, "", error="El archivo debe tener extensión .json.")
    if len(contenido_bytes) > TAMANO_MAXIMO_BYTES:
        return ArchivoCargado(nombre, "", error="El archivo supera el tamaño máximo de 2 MB.")
    if not contenido_bytes.strip():
        return ArchivoCargado(nombre, "", error="El archivo está vacío.")

    try:
        texto = contenido_bytes.decode("utf-8-sig")
    except UnicodeDecodeError:
        try:
            texto = contenido_bytes.decode("latin-1")
        except UnicodeDecodeError:
            return ArchivoCargado(nombre, "", error="No se pudo leer el archivo: guárdalo con codificación UTF-8.")

    return cargar_texto(nombre, texto)


def cargar_texto(nombre: str, texto: str) -> ArchivoCargado:
    """Convierte texto JSON en un objeto, informando línea y columna si está mal formado."""
    try:
        contenido = json.loads(texto)
    except json.JSONDecodeError as error:
        return ArchivoCargado(
            nombre,
            texto,
            error=(
                f"JSON mal formado en la línea {error.lineno}, columna {error.colno}: {error.msg}. "
                "Revisa comas, comillas dobles y llaves o corchetes sin cerrar."
            ),
        )
    if not isinstance(contenido, dict):
        return ArchivoCargado(
            nombre, texto, contenido,
            error="El JSON debe ser un objeto entre llaves { }, no una lista ni un valor suelto.",
        )
    return ArchivoCargado(nombre, texto, contenido)
