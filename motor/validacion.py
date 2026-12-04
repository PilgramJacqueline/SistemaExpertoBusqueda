"""Módulo 2: análisis, clasificación y validación de la entrada JSON."""

from __future__ import annotations

import heapq
import math
from collections import defaultdict, deque
from typing import Any, Dict, Iterable, List, Tuple

from .modelos import Validacion

SIMBOLOS_LIBRES = {"0", ".", " ", "-", "L"}
SIMBOLOS_MURO = {"1", "#", "X"}
SIMBOLOS_INICIO = {"S", "I", "E"}
SIMBOLOS_META = {"M", "G", "T"}


def _celda(fila: int, columna: int) -> str:
    return f"{fila},{columna}"


def _grafo_desde_laberinto(matriz: List[Any]) -> Dict[str, Any]:
    """Convierte una matriz de celdas en un grafo de 4 vecindades con costo 1."""
    if not isinstance(matriz, list) or not matriz:
        raise ValueError("La matriz del laberinto debe ser una lista no vacía.")

    filas = []
    for fila in matriz:
        if isinstance(fila, str):
            filas.append(list(fila.strip()))
        elif isinstance(fila, (list, tuple)):
            filas.append([str(c) for c in fila])
        else:
            raise ValueError("Cada fila del laberinto debe ser texto o una lista.")

    ancho = len(filas[0])
    if any(len(f) != ancho for f in filas):
        raise ValueError("Todas las filas del laberinto deben tener la misma longitud.")

    inicio = objetivo = None
    libres = set()
    for i, fila in enumerate(filas):
        for j, simbolo in enumerate(fila):
            celda = _celda(i, j)
            if simbolo in SIMBOLOS_INICIO:
                inicio = celda
                libres.add(celda)
            elif simbolo in SIMBOLOS_META:
                objetivo = celda
                libres.add(celda)
            elif simbolo in SIMBOLOS_MURO:
                continue
            else:
                libres.add(celda)

    if inicio is None or objetivo is None:
        raise ValueError("El laberinto debe contener un inicio (S) y una meta (M/G).")

    grafo: Dict[str, List[Dict[str, Any]]] = {c: [] for c in sorted(libres)}
    for fila, columna in [(i, j) for i in range(len(filas)) for j in range(ancho)]:
        actual = _celda(fila, columna)
        if actual not in libres:
            continue
        for df, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            vecino = _celda(fila + df, columna + dc)
            if vecino in libres:
                grafo[actual].append({"destino": vecino, "costo": 1.0, "explicito": False})

    filas_total, columnas_total = len(filas), ancho
    meta_f, meta_c = (int(x) for x in objetivo.split(","))
    heuristica = {
        celda: float(abs(int(celda.split(",")[0]) - meta_f) + abs(int(celda.split(",")[1]) - meta_c))
        for celda in grafo
    }
    return {
        "grafo": grafo,
        "inicio": inicio,
        "objetivo": objetivo,
        "heuristica": heuristica,
        "matriz": [list(f) for f in filas],
        "dimensiones": {"filas": filas_total, "columnas": columnas_total},
    }


def normalizar_entrada(datos: Dict[str, Any]) -> Dict[str, Any]:
    """Acepta todos los formatos del manual y produce una representación única."""
    if not isinstance(datos, dict):
        raise ValueError("La entrada debe ser un objeto JSON.")

    trabajo = dict(datos)
    if "matriz" in datos:
        trabajo.update(_grafo_desde_laberinto(datos["matriz"]))

    grafo_crudo = trabajo.get("grafo") or trabajo.get("arbol") or {}
    if not isinstance(grafo_crudo, dict):
        raise ValueError("El campo 'grafo' debe ser un diccionario de adyacencia.")

    grafo: Dict[str, List[Dict[str, Any]]] = {}
    evaluacion_local: Dict[str, float] = {}
    for nodo, vecinos in grafo_crudo.items():
        if not isinstance(vecinos, (list, tuple)):
            raise ValueError(f"La lista de vecinos de '{nodo}' debe ser una lista.")
        aristas = []
        for vecino in vecinos:
            if isinstance(vecino, str):
                arista = {"destino": vecino, "costo": 1.0, "explicito": False}
            elif isinstance(vecino, dict) and "destino" in vecino:
                arista = {
                    "destino": str(vecino["destino"]),
                    "costo": float(vecino.get("costo", 1.0)),
                    "explicito": "costo" in vecino,
                }
                if "evaluacion" in vecino:
                    arista["evaluacion"] = float(vecino["evaluacion"])
            else:
                raise ValueError(f"Arista inválida en '{nodo}': {vecino!r}")
            aristas.append(arista)
            if "evaluacion" in arista:
                evaluacion_local[f"{nodo}->{arista['destino']}"] = arista["evaluacion"]
        grafo[str(nodo)] = aristas

    heuristica = trabajo.get("heuristica") or {}
    if not isinstance(heuristica, dict):
        raise ValueError("El campo 'heuristica' debe ser un diccionario.")
    heuristica = {str(k): float(v) for k, v in heuristica.items()}

    parametros_ga = dict(trabajo.get("genetico", {}) or {})
    return {
        "inicio": str(trabajo["inicio"]) if trabajo.get("inicio") is not None else None,
        "objetivo": str(trabajo["objetivo"]) if trabajo.get("objetivo") is not None else None,
        "grafo": grafo,
        "heuristica": heuristica,
        "evaluacion_local": evaluacion_local,
        "tipo_problema": str(trabajo.get("tipo", trabajo.get("tipo_problema", "grafo"))).lower(),
        "matriz": trabajo.get("matriz"),
        "dimensiones": trabajo.get("dimensiones"),
        "criterio": trabajo.get("criterio"),
        "genetico": parametros_ga,
        "nombre": trabajo.get("nombre", "Caso sin nombre"),
    }


def _vecinos(grafo: Dict[str, List[Dict[str, Any]]], nodo: str) -> Iterable[Tuple[str, float]]:
    for arista in grafo.get(nodo, []):
        yield arista["destino"], arista["costo"]


def _alcance(grafo: Dict[str, List[Dict[str, Any]]], inicio: str) -> set:
    visitados = {inicio}
    cola = deque([inicio])
    while cola:
        actual = cola.popleft()
        for destino, _ in _vecinos(grafo, actual):
            if destino not in visitados:
                visitados.add(destino)
                cola.append(destino)
    return visitados


def _distancias_hasta_meta(grafo: Dict[str, List[Dict[str, Any]]], objetivo: str) -> Dict[str, float]:
    """Dijkstra sobre el grafo inverso: h*(n) = costo real óptimo de n a la meta."""
    inverso: Dict[str, List[Tuple[str, float]]] = defaultdict(list)
    for origen, aristas in grafo.items():
        for arista in aristas:
            if arista["costo"] >= 0:
                inverso[arista["destino"]].append((origen, arista["costo"]))
    distancias = {objetivo: 0.0}
    cola = [(0.0, objetivo)]
    while cola:
        distancia, actual = heapq.heappop(cola)
        if distancia > distancias.get(actual, math.inf):
            continue
        for anterior, costo in inverso.get(actual, []):
            nuevo = distancia + costo
            if nuevo < distancias.get(anterior, math.inf):
                distancias[anterior] = nuevo
                heapq.heappush(cola, (nuevo, anterior))
    return distancias


def _es_arbol(grafo: Dict[str, List[Dict[str, Any]]]) -> Tuple[bool, bool]:
    """Devuelve (es_árbol, tiene_ciclos) considerando las aristas como no dirigidas."""
    padre = {n: n for n in grafo}

    def encontrar(n: str) -> str:
        while padre[n] != n:
            padre[n] = padre[padre[n]]
            n = padre[n]
        return n

    ciclos = False
    pares_vistos = set()
    for origen, aristas in grafo.items():
        for arista in aristas:
            destino = arista["destino"]
            if origen == destino:
                ciclos = True
                continue
            par = tuple(sorted((origen, destino)))
            if par in pares_vistos:
                continue  # la misma arista declarada en ambos sentidos no es un ciclo
            pares_vistos.add(par)
            a, b = encontrar(origen), encontrar(destino)
            if a == b:
                ciclos = True
            else:
                padre[a] = b
    raices = {encontrar(n) for n in grafo}
    conectado = len(raices) <= 1
    return (conectado and not ciclos), ciclos


def analizar(datos: Dict[str, Any]) -> Validacion:
    """Clasifica el problema, valida los datos y deduce los hechos para la inferencia."""
    errores: List[str] = []
    advertencias: List[str] = []
    faltantes: List[str] = []

    try:
        normalizado = normalizar_entrada(datos)
    except (ValueError, TypeError, KeyError) as exc:
        return Validacion(valido=False, errores=[f"Formato de entrada inválido: {exc}"])

    grafo = normalizado["grafo"]
    inicio = normalizado["inicio"]
    objetivo = normalizado["objetivo"]
    heuristica = normalizado["heuristica"]

    if inicio is None:
        faltantes.append("inicio")
    if objetivo is None:
        faltantes.append("objetivo")

    nodos = set(grafo)
    for origen, aristas in grafo.items():
        vistos = set()
        for arista in aristas:
            destino = arista["destino"]
            if destino not in nodos:
                errores.append(f"El nodo '{destino}' (vecino de '{origen}') no está declarado en el grafo.")
                grafo[destino] = []
                nodos.add(destino)
            if arista["costo"] < 0:
                errores.append(
                    f"Costo negativo en la arista {origen}->{destino}: {arista['costo']}. "
                    "UCS y A* requieren costos no negativos."
                )
            if destino in vistos:
                advertencias.append(f"Arista duplicada {origen}->{destino}; se conserva la primera.")
            vistos.add(destino)

    for campo, valor in (("inicio", inicio), ("objetivo", objetivo)):
        if valor is not None and valor not in grafo:
            errores.append(f"El nodo '{valor}' indicado como {campo} no existe en el grafo.")

    if heuristica:
        for nodo, valor in heuristica.items():
            if valor < 0 or math.isinf(valor) or math.isnan(valor):
                errores.append(f"Heurística inválida en '{nodo}': {valor}.")

    for nodo in list(grafo):
        for arista in grafo[nodo]:
            if "evaluacion" in arista and math.isnan(arista["evaluacion"]):
                errores.append(f"Evaluación local inválida en {nodo}->{arista['destino']}.")

    costos = [a["costo"] for aristas in grafo.values() for a in aristas]
    costos_unitarios = bool(costos) and all(abs(c - 1.0) < 1e-9 for c in costos)
    costos_explicitos = any(a.get("explicito", False) for aristas in grafo.values() for a in aristas)
    if not costos_explicitos and costos_unitarios:
        advertencias.append(
            "El JSON no declara costos: se asume costo unitario por arista (costos implícitos)."
        )

    dirigido = True
    aristas_totales = 0
    for origen, aristas in grafo.items():
        for arista in aristas:
            aristas_totales += 1
            destino = arista["destino"]
            if any(a["destino"] == origen for a in grafo.get(destino, [])):
                dirigido = False

    es_arbol, con_ciclos = _es_arbol(grafo)
    if normalizado["tipo_problema"] == "laberinto":
        estructura = "laberinto"
    elif normalizado["tipo_problema"] == "optimizacion":
        estructura = "optimizacion"
    elif es_arbol:
        estructura = "árbol"
    else:
        estructura = "grafo"

    alcanzables = _alcance(grafo, inicio) if inicio in grafo else set()
    inalcanzable = objetivo is not None and objetivo not in alcanzables
    if inalcanzable:
        advertencias.append(
            f"No existe camino dirigido de '{inicio}' a '{objetivo}'. "
            "Los algoritmos reportarán 'Sin ruta'."
        )

    admisible = consistente = None
    if heuristica and objetivo in grafo:
        reales = _distancias_hasta_meta(grafo, objetivo)
        admisible = all(valor <= reales.get(n, math.inf) + 1e-9 for n, valor in heuristica.items())
        consistente = True
        for origen, aristas in grafo.items():
            if origen not in heuristica:
                continue
            for arista in aristas:
                destino = arista["destino"]
                if destino in heuristica:
                    if heuristica[origen] > arista["costo"] + heuristica[destino] + 1e-9:
                        consistente = False
        if not admisible:
            advertencias.append(
                "La heurística sobreestima el costo real en algún nodo: no es admisible. "
                "Greedy y A* pueden perder la garantía de optimalidad."
            )
        elif not consistente:
            advertencias.append("La heurística es admisible pero no consistente; A* reabrirá nodos.")

    hechos = {
        "estructura": estructura,
        "tipo_problema": normalizado["tipo_problema"],
        "nodos": sorted(grafo),
        "num_nodos": len(grafo),
        "num_aristas": aristas_totales,
        "dirigido": dirigido,
        "con_ciclos": con_ciclos,
        "conectado": _es_arbol(grafo)[0] or len(_alcance(grafo, next(iter(grafo)))) == len(grafo) if grafo else False,
        "costos_unitarios": costos_unitarios,
        "costos_explicitos": costos_explicitos,
        "costos_no_negativos": all(c >= 0 for c in costos),
        "heuristica_disponible": bool(heuristica),
        "heuristica_admisible": admisible,
        "heuristica_consistente": consistente,
        "heuristica_engannosa": bool(heuristica) and admisible is False,
        "evaluacion_local_disponible": bool(normalizado["evaluacion_local"]),
        "objetivo_inalcanzable": inalcanzable,
        "inicio": inicio,
        "objetivo": objetivo,
        "datos_faltantes": list(faltantes),
        "descripcion_heuristica": "distancia Manhattan" if estructura == "laberinto" else "declarada en el JSON",
    }
    return Validacion(
        valido=not errores,
        errores=errores,
        advertencias=advertencias,
        faltantes=faltantes,
        hechos=hechos,
        tipo_problema=estructura,
        datos=normalizado,
    )
