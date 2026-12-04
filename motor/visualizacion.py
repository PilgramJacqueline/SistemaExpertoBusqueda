"""Generación de figuras: arquitectura, grafos, laberintos y comparaciones."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any, Dict, List, Optional

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


def _asegurar(ruta: str) -> Path:
    destino = Path(ruta)
    destino.parent.mkdir(parents=True, exist_ok=True)
    return destino


def dibujar_arquitectura(salida: str) -> str:
    modulos = [
        "1. Carga\nJSON",
        "2. Análisis y\nvalidación",
        "3. Preguntas\ndinámicas",
        "4. Inferencia\nsimbólica",
        "5. Ejecución\ny trazas",
        "6. Comparación\ny explicación",
    ]
    fig, ejes = plt.subplots(figsize=(13, 3.2))
    ejes.set_xlim(0, 18)
    ejes.set_ylim(0, 4)
    ejes.axis("off")
    colores = ["#dbeafe", "#dcfce7", "#fef9c3", "#fae8ff", "#ffedd5", "#e0e7ff"]
    for i, (modulo, color) in enumerate(zip(modulos, colores)):
        x = 0.3 + i * 3
        caja = FancyBboxPatch((x, 1.2), 2.5, 1.6, boxstyle="round,pad=0.12",
                              linewidth=1.2, edgecolor="#334155", facecolor=color)
        ejes.add_patch(caja)
        ejes.text(x + 1.25, 2.0, modulo, ha="center", va="center", fontsize=10)
        if i < 5:
            ejes.add_patch(FancyArrowPatch((x + 2.55, 2.0), (x + 2.95, 2.0),
                                           arrowstyle="->", mutation_scale=14, color="#475569"))
    ejes.set_title("Figura 1. Arquitectura general del sistema experto (seis módulos)", fontsize=11)
    fig.tight_layout()
    destino = _asegurar(salida)
    fig.savefig(destino, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return str(destino)


def dibujar_grafo(
    datos: Dict[str, Any],
    ruta: List[str],
    salida: str,
    titulo: str = "Ruta obtenida sobre el grafo",
    dirigido: bool = True,
) -> str:
    grafo = datos["grafo"]
    nodos = sorted(grafo)
    if not nodos:
        return ""
    n = len(nodos)
    pos = {
        nodo: (math.cos(2 * math.pi * i / n - math.pi / 2), math.sin(2 * math.pi * i / n - math.pi / 2))
        for i, nodo in enumerate(nodos)
    }
    fig, ejes = plt.subplots(figsize=(8, 6))
    aristas_en_ruta = {(a, b) for a, b in zip(ruta, ruta[1:])}
    dibujadas = set()
    for origen, aristas in grafo.items():
        for arista in aristas:
            destino = arista["destino"]
            clave = (origen, destino)
            if clave in dibujadas and not dirigido:
                continue
            dibujadas.add(clave)
            resaltada = clave in aristas_en_ruta
            x1, y1 = pos[origen]
            x2, y2 = pos[destino]
            patch = FancyArrowPatch(
                (x1, y1), (x2, y2),
                arrowstyle="->" if dirigido else "-",
                mutation_scale=12,
                linewidth=2.6 if resaltada else 1.0,
                color="#dc2626" if resaltada else "#94a3b8",
                connectionstyle="arc3,rad=0.06",
                alpha=1.0 if resaltada else 0.8,
                shrinkA=16, shrinkB=16,
            )
            ejes.add_patch(patch)
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            ejes.text(mx, my, f"{arista['costo']:g}", fontsize=8,
                      color="#b91c1c" if resaltada else "#475569",
                      bbox=dict(facecolor="white", edgecolor="none", alpha=0.75, pad=0.5))

    for nodo in nodos:
        x, y = pos[nodo]
        if nodo == datos.get("inicio"):
            color = "#22c55e"
        elif nodo == datos.get("objetivo"):
            color = "#f59e0b"
        elif nodo in ruta:
            color = "#ef4444"
        else:
            color = "#e2e8f0"
        ejes.scatter([x], [y], s=620, color=color, edgecolors="#1e293b", zorder=3)
        ejes.text(x, y, nodo, ha="center", va="center", fontsize=10, fontweight="bold", zorder=4)

    ejes.set_xlim(-1.35, 1.35)
    ejes.set_ylim(-1.35, 1.35)
    ejes.set_aspect("equal")
    ejes.axis("off")
    ejes.set_title(titulo + "\n(verde = inicio, ámbar = objetivo, rojo = ruta)", fontsize=11)
    fig.tight_layout()
    destino = _asegurar(salida)
    fig.savefig(destino, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return str(destino)


def dibujar_laberinto(datos: Dict[str, Any], ruta: List[str], salida: str, titulo: str = "Laberinto resuelto") -> str:
    matriz = datos.get("matriz")
    if not matriz:
        return ""
    filas = len(matriz)
    columnas = len(matriz[0])
    rejilla = [[1.0, 1.0, 1.0] for _ in range(filas * columnas)]
    inicio = datos.get("inicio")
    objetivo = datos.get("objetivo")
    for i, fila in enumerate(matriz):
        for j, simbolo in enumerate(fila):
            if str(simbolo) in {"1", "#", "X"}:
                color = [0.15, 0.18, 0.22]
            elif _celda(i, j) == inicio:
                color = [0.13, 0.77, 0.37]
            elif _celda(i, j) == objetivo:
                color = [0.96, 0.62, 0.04]
            else:
                color = [0.92, 0.95, 0.98]
            rejilla[i * columnas + j] = color
    for celda in ruta:
        try:
            i, j = (int(v) for v in celda.split(","))
            if str(matriz[i][j]) not in {"1", "#", "X"} and celda != inicio and celda != objetivo:
                rejilla[i * columnas + j] = [0.93, 0.25, 0.27]
        except (ValueError, IndexError):
            continue
    imagen = [rejilla[i * columnas:(i + 1) * columnas] for i in range(filas)]
    fig, ejes = plt.subplots(figsize=(7, 6))
    ejes.imshow(imagen, interpolation="nearest")
    for i in range(filas + 1):
        ejes.axhline(i - 0.5, color="#cbd5e1", linewidth=0.6)
    for j in range(columnas + 1):
        ejes.axvline(j - 0.5, color="#cbd5e1", linewidth=0.6)
    ejes.set_xticks([])
    ejes.set_yticks([])
    ejes.set_title(titulo + "\n(verde = inicio, ámbar = meta, rojo = camino)", fontsize=11)
    fig.tight_layout()
    destino = _asegurar(salida)
    fig.savefig(destino, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return str(destino)


def _celda(fila: int, columna: int) -> str:
    return f"{fila},{columna}"


def dibujar_comparacion(filas: List[Dict[str, Any]], salida: str, criterio: str = "menor_costo") -> str:
    utiles = [f for f in filas if f.get("Estado") in ("Éxito", "Sin ruta")]
    if not utiles:
        return ""
    nombres = [f["Algoritmo"] for f in utiles]
    expandidos = [f["Expandidos"] for f in utiles]
    costos = [f["Costo"] if isinstance(f["Costo"], (int, float)) else 0 for f in utiles]
    fig, ejes = plt.subplots(1, 2, figsize=(11, 4))
    ejes[0].bar(nombres, expandidos, color="#3b82f6")
    ejes[0].set_title("Nodos expandidos")
    ejes[0].set_ylabel("Nodos")
    ejes[1].bar(nombres, costos, color="#f97316")
    ejes[1].set_title("Costo de la ruta (solo éxitos)")
    ejes[1].set_ylabel("Costo")
    for eje in ejes:
        eje.tick_params(axis="x", rotation=35)
        eje.grid(axis="y", alpha=0.25)
    fig.suptitle("Figura de comparación de esfuerzo y calidad de solución", fontsize=11)
    fig.tight_layout()
    destino = _asegurar(salida)
    fig.savefig(destino, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return str(destino)


def dibujar_diagrama(pasos: List[str], decision: str, salida: str, titulo: str) -> str:
    """Diagrama de flujo compacto para la sección de funcionamiento de un algoritmo."""
    fig, ejes = plt.subplots(figsize=(5.4, 0.72 * (len(pasos) + 2)))
    ejes.set_xlim(0, 10)
    ejes.set_ylim(0, len(pasos) * 1.5 + 2.2)
    ejes.axis("off")
    y = len(pasos) * 1.5 + 1.4
    caja = FancyBboxPatch((2.0, y), 6.0, 0.75, boxstyle="round,pad=0.08",
                          linewidth=1.1, edgecolor="#334155", facecolor="#dbeafe")
    ejes.add_patch(caja)
    ejes.text(5.0, y + 0.37, "Inicio: recibir JSON", ha="center", va="center", fontsize=9)
    for i, paso in enumerate(pasos):
        y -= 1.5
        color = "#dcfce7" if i % 2 == 0 else "#f1f5f9"
        caja = FancyBboxPatch((1.2, y), 7.6, 0.85, boxstyle="round,pad=0.08",
                              linewidth=1.1, edgecolor="#334155", facecolor=color)
        ejes.add_patch(caja)
        ejes.text(5.0, y + 0.42, f"{i + 1}. {paso}", ha="center", va="center", fontsize=8.5)
        ejes.add_patch(FancyArrowPatch((5.0, y + 1.7), (5.0, y + 0.9),
                                       arrowstyle="->", mutation_scale=11, color="#475569"))
    y -= 1.15
    caja = FancyBboxPatch((1.2, y), 7.6, 0.8, boxstyle="round,pad=0.08",
                          linewidth=1.1, edgecolor="#b45309", facecolor="#fef3c7")
    ejes.add_patch(caja)
    ejes.text(5.0, y + 0.4, decision, ha="center", va="center", fontsize=8.5)
    ejes.add_patch(FancyArrowPatch((5.0, y + 1.5), (5.0, y + 0.85),
                                   arrowstyle="->", mutation_scale=11, color="#475569"))
    ejes.set_title(titulo, fontsize=10)
    fig.tight_layout()
    destino = _asegurar(salida)
    fig.savefig(destino, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return str(destino)


def dibujar_traza(resultado: Dict[str, Any], salida: str) -> str:
    pasos = [t["paso"] for t in resultado.get("traza", [])]
    if not pasos:
        return ""
    expandidos = [t["paso"] for t in resultado.get("traza", [])]
    fig, ejes = plt.subplots(figsize=(8, 3.2))
    ejes.plot(pasos, expandidos, marker="o", color="#8b5cf6", linewidth=1.6)
    ejes.set_xlabel("Paso registrado")
    ejes.set_ylabel("Nodos expandidos acumulados")
    ejes.set_title(f"Traza de ejecución: {resultado['algoritmo']}")
    ejes.grid(alpha=0.25)
    fig.tight_layout()
    destino = _asegurar(salida)
    fig.savefig(destino, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return str(destino)
