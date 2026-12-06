"""Datos de dibujo para la interfaz: posiciones de nodos, aristas y celdas."""

from __future__ import annotations

from collections import deque
from typing import Any, Dict, List

from .modelos import TIPO_LABERINTO, TIPO_OPTIMIZACION, Problema
from .validacion import celda_nodo


def _niveles(problema: Problema) -> Dict[str, int]:
    """Nivel BFS de cada nodo desde el inicio (o la raíz); los no alcanzados van al final."""
    raiz = problema.inicio or problema.nodos[0]
    niveles = {raiz: 0}
    cola = deque([raiz])
    while cola:
        actual = cola.popleft()
        for vecino, _ in problema.vecinos(actual):
            if vecino not in niveles:
                niveles[vecino] = niveles[actual] + 1
                cola.append(vecino)
    # Nodos que solo se alcanzan siguiendo aristas al revés o aislados.
    extra = max(niveles.values(), default=0) + 1
    for nodo in problema.nodos:
        niveles.setdefault(nodo, extra)
    return niveles


def escena(problema: Problema) -> Dict[str, Any]:
    """Describe lo que la interfaz debe dibujar para este problema."""
    if problema.tipo == TIPO_OPTIMIZACION:
        dominio = problema.dominio
        return {
            "tipo": "paisaje",
            "puntos": [
                {"id": f"x={dominio['min'] + i * dominio['paso']:g}", "valor": v}
                for i, v in enumerate(problema.valores_objetivo)
            ],
        }
    if problema.tipo == TIPO_LABERINTO:
        return {
            "tipo": "laberinto",
            "matriz": problema.matriz,
            "inicio": list(celda_nodo(problema.inicio)) if problema.inicio else None,
            "objetivo": list(celda_nodo(problema.objetivo)) if problema.objetivo else None,
            "heuristica": problema.heuristica,
        }

    niveles = _niveles(problema)
    por_nivel: Dict[int, List[str]] = {}
    for nodo in problema.nodos:
        por_nivel.setdefault(niveles[nodo], []).append(nodo)
    total_niveles = max(por_nivel) + 1
    posiciones = {}
    for nivel, nodos in por_nivel.items():
        for i, nodo in enumerate(nodos):
            posiciones[nodo] = {"x": (i + 1) / (len(nodos) + 1), "y": (nivel + 0.5) / total_niveles}

    aristas = []
    vistas = set()
    no_dirigido = problema.dirigido is False
    for origen, vecinos in problema.adyacencia.items():
        for destino, costo in vecinos:
            par = tuple(sorted((origen, destino)))
            reciproca = problema.costo_arista(destino, origen) == costo
            if no_dirigido and reciproca and par in vistas:
                continue
            vistas.add(par)
            aristas.append({"origen": origen, "destino": destino, "costo": costo,
                            "dirigida": not (no_dirigido and reciproca)})
    return {
        "tipo": "grafo",
        "nodos": [{"id": n, **posiciones[n], "h": problema.heuristica.get(n),
                   "f": problema.evaluacion_nodos.get(n)} for n in problema.nodos],
        "aristas": aristas,
        "mostrar_costos": problema.costos_explicitos,
        "inicio": problema.inicio,
        "objetivo": problema.objetivo,
    }
