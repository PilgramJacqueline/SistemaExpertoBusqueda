"""Módulo 5: algoritmos de búsqueda y optimización con registro de trazas."""

from __future__ import annotations

import heapq
import math
import random
import time
from collections import deque
from typing import Any, Dict, List, Optional, Tuple

from .modelos import Resultado, Traza

REQUIERE_HEURISTICA = {"Greedy", "A*", "HC"}
ALIAS = {
    "BFS": "BFS", "Anchura": "BFS", "DFS": "DFS", "Profundidad": "DFS",
    "UCS": "UCS", "Costo Uniforme": "UCS", "Greedy": "Greedy", "Voraz": "Greedy",
    "A*": "A*", "A Estrella": "A*", "HC": "HC", "Hill Climbing": "HC",
    "GA": "GA", "Genético": "GA", "Algoritmo Genético": "GA",
}


def nombre_canonico(nombre: str) -> str:
    return ALIAS.get(nombre, nombre)


def requiere_heuristica(nombre: str) -> bool:
    return nombre_canonico(nombre) in REQUIERE_HEURISTICA


def _arista(grafo: Dict[str, List[Dict[str, Any]]], origen: str, destino: str) -> Optional[Dict[str, Any]]:
    for candidata in grafo.get(origen, []):
        if candidata["destino"] == destino:
            return candidata
    return None


def costo_ruta(grafo: Dict[str, List[Dict[str, Any]]], ruta: List[str]) -> float:
    total = 0.0
    for origen, destino in zip(ruta, ruta[1:]):
        arista = _arista(grafo, origen, destino)
        if arista is None:
            return math.inf
        total += arista["costo"]
    return total


def _reconstruir(padres: Dict[str, Optional[str]], actual: str) -> List[str]:
    ruta = []
    while actual is not None:
        ruta.append(actual)
        actual = padres.get(actual)
    return ruta[::-1]


def _valor_local(datos: Dict[str, Any], origen: str, destino: str) -> float:
    """Evaluación local del movimiento: eval. declarada > heurística de destino > 1."""
    clave = f"{origen}->{destino}"
    evaluacion = datos.get("evaluacion_local", {})
    if clave in evaluacion:
        return float(evaluacion[clave])
    arista = _arista(datos["grafo"], origen, destino)
    if arista and "evaluacion" in arista:
        return float(arista["evaluacion"])
    heuristica = datos.get("heuristica", {})
    return float(heuristica.get(destino, 1.0)) if heuristica else 1.0


def _valor_optimizacion(datos: Dict[str, Any], origen: str, destino: str) -> float:
    """Función objetivo compartida por el GA: evaluación local o, si no hay, costo de arista."""
    clave = f"{origen}->{destino}"
    evaluacion = datos.get("evaluacion_local", {})
    if clave in evaluacion:
        return float(evaluacion[clave])
    arista = _arista(datos["grafo"], origen, destino)
    return float(arista["costo"]) if arista else math.inf


def _registrar(
    traza: List[Traza], paso: int, actual: str, frontera: List[str],
    accion: str, g: Optional[float] = None, h: Optional[float] = None,
    f: Optional[float] = None, evaluacion: Optional[float] = None,
) -> None:
    traza.append(Traza(
        paso=paso, actual=actual, frontera=list(frontera), accion=accion,
        g=g, h=h, f=f, evaluacion=evaluacion,
    ))


def _cerrar(resultado: Resultado, exito: bool, ruta: List[str], inicio: float, traza: List[Traza]) -> Resultado:
    resultado.exito = exito
    resultado.ruta = ruta
    resultado.pasos = max(0, len(ruta) - 1)
    resultado.costo = costo_ruta(resultado.grafo_local, ruta) if exito and ruta else 0.0
    resultado.traza = traza
    if exito:
        resultado.estado = "Objetivo alcanzado"
    return resultado


def _preparar(nombre: str, datos: Dict[str, Any]) -> Resultado:
    resultado = Resultado(algoritmo=nombre)
    resultado.grafo_local = datos["grafo"]  # type: ignore[attr-defined]
    return resultado


def bfs(datos: Dict[str, Any]) -> Resultado:
    nombre = "BFS"
    r = _preparar(nombre, datos)
    inicio, objetivo = datos["inicio"], datos["objetivo"]
    cola = deque([inicio])
    visitados = {inicio}
    padres: Dict[str, Optional[str]] = {inicio: None}
    traza: List[Traza] = []
    r.descubiertos = 1
    while cola:
        actual = cola.popleft()
        r.expandidos += 1
        acciones = []
        for arista in datos["grafo"].get(actual, []):
            destino = arista["destino"]
            if destino not in visitados:
                visitados.add(destino)
                r.descubiertos += 1
                padres[destino] = actual
                cola.append(destino)
                acciones.append(destino)
        _registrar(traza, r.expandidos, actual, list(cola),
                   f"Extrae {actual}; descubre {', '.join(acciones) if acciones else 'ningún nodo nuevo'}")
        if actual == objetivo:
            return _cerrar(r, True, _reconstruir(padres, actual), 0.0, traza)
    r.estado = "Sin camino: todos los nodos alcanzables fueron expandidos"
    r.traza = traza
    return r


def dfs(datos: Dict[str, Any]) -> Resultado:
    r = _preparar("DFS", datos)
    inicio, objetivo = datos["inicio"], datos["objetivo"]
    pila = [inicio]
    visitados: set = set()
    padres: Dict[str, Optional[str]] = {inicio: None}
    traza: List[Traza] = []
    while pila:
        actual = pila.pop()
        if actual in visitados:
            continue
        visitados.add(actual)
        r.expandidos += 1
        acciones = []
        for arista in reversed(datos["grafo"].get(actual, [])):
            destino = arista["destino"]
            if destino not in visitados:
                if destino not in padres:
                    r.descubiertos += 1
                padres[destino] = actual
                pila.append(destino)
                acciones.append(destino)
        _registrar(traza, r.expandidos, actual, list(reversed(pila)),
                   f"Extrae {actual}; apila {', '.join(acciones) if acciones else 'ningún vecino'}")
        if actual == objetivo:
            return _cerrar(r, True, _reconstruir(padres, actual), 0.0, traza)
    r.estado = "Sin camino: pila agotada"
    r.traza = traza
    return r


def ucs(datos: Dict[str, Any]) -> Resultado:
    r = _preparar("UCS", datos)
    inicio, objetivo = datos["inicio"], datos["objetivo"]
    contador = 0
    cola: List[Tuple[float, int, str]] = [(0.0, contador, inicio)]
    mejores = {inicio: 0.0}
    padres: Dict[str, Optional[str]] = {inicio: None}
    traza: List[Traza] = []
    r.descubiertos = 1
    while cola:
        g, _, actual = heapq.heappop(cola)
        if g > mejores.get(actual, math.inf) + 1e-12:
            continue
        r.expandidos += 1
        acciones = []
        for arista in datos["grafo"].get(actual, []):
            destino = arista["destino"]
            nuevo = g + arista["costo"]
            if nuevo < mejores.get(destino, math.inf) - 1e-12:
                if destino not in mejores:
                    r.descubiertos += 1
                mejores[destino] = nuevo
                padres[destino] = actual
                contador += 1
                heapq.heappush(cola, (nuevo, contador, destino))
                acciones.append(f"{destino}({nuevo:.2f})")
        frontera = [n for _, _, n in sorted(cola)]
        _registrar(traza, r.expandidos, actual, frontera,
                   f"Extrae {actual} con g={g:.2f}; actualiza {', '.join(acciones) if acciones else 'ningún nodo'}",
                   g=g)
        if actual == objetivo:
            r.exito = True
            r.ruta = _reconstruir(padres, actual)
            r.pasos = len(r.ruta) - 1
            r.costo = g
            r.estado = "Objetivo alcanzado"
            r.traza = traza
            return r
    r.estado = "Sin camino: cola de prioridad agotada"
    r.traza = traza
    return r


def greedy(datos: Dict[str, Any]) -> Resultado:
    r = _preparar("Greedy", datos)
    inicio, objetivo = datos["inicio"], datos["objetivo"]
    heuristica = datos.get("heuristica", {})
    contador = 0
    h_inicio = float(heuristica.get(inicio, math.inf))
    cola: List[Tuple[float, int, str]] = [(h_inicio, contador, inicio)]
    visitados = {inicio}
    padres: Dict[str, Optional[str]] = {inicio: None}
    traza: List[Traza] = []
    r.descubiertos = 1
    while cola:
        h, _, actual = heapq.heappop(cola)
        r.expandidos += 1
        acciones = []
        for arista in datos["grafo"].get(actual, []):
            destino = arista["destino"]
            if destino not in visitados:
                visitados.add(destino)
                r.descubiertos += 1
                padres[destino] = actual
                h_destino = float(heuristica.get(destino, math.inf))
                contador += 1
                heapq.heappush(cola, (h_destino, contador, destino))
                acciones.append(f"{destino}(h={h_destino:.2f})")
        frontera = [n for _, _, n in sorted(cola)]
        _registrar(traza, r.expandidos, actual, frontera,
                   f"Extrae {actual} con h={h:.2f}; descubre {', '.join(acciones) if acciones else 'ningún nodo'}",
                   h=h)
        if actual == objetivo:
            return _cerrar(r, True, _reconstruir(padres, actual), 0.0, traza)
    r.estado = "Sin camino: cola agotada"
    r.traza = traza
    return r


def a_estrella(datos: Dict[str, Any]) -> Resultado:
    r = _preparar("A*", datos)
    inicio, objetivo = datos["inicio"], datos["objetivo"]
    heuristica = datos.get("heuristica", {})
    contador = 0
    f_inicio = float(heuristica.get(inicio, 0.0))
    cola: List[Tuple[float, float, int, str]] = [(f_inicio, 0.0, contador, inicio)]
    mejores = {inicio: 0.0}
    padres: Dict[str, Optional[str]] = {inicio: None}
    traza: List[Traza] = []
    r.descubiertos = 1
    while cola:
        f, g, _, actual = heapq.heappop(cola)
        if g > mejores.get(actual, math.inf) + 1e-12:
            continue
        r.expandidos += 1
        h = float(heuristica.get(actual, math.inf))
        acciones = []
        for arista in datos["grafo"].get(actual, []):
            destino = arista["destino"]
            nuevo_g = g + arista["costo"]
            if nuevo_g < mejores.get(destino, math.inf) - 1e-12:
                if destino not in mejores:
                    r.descubiertos += 1
                mejores[destino] = nuevo_g
                padres[destino] = actual
                h_destino = float(heuristica.get(destino, math.inf))
                contador += 1
                heapq.heappush(cola, (nuevo_g + h_destino, nuevo_g, contador, destino))
                acciones.append(f"{destino}(f={nuevo_g + h_destino:.2f})")
        frontera = [n for _, _, _, n in sorted(cola)]
        _registrar(traza, r.expandidos, actual, frontera,
                   f"Extrae {actual}: f={f:.2f} = g={g:.2f} + h={h:.2f}; genera {', '.join(acciones) if acciones else 'ningún nodo'}",
                   g=g, h=h, f=f)
        if actual == objetivo:
            r.exito = True
            r.ruta = _reconstruir(padres, actual)
            r.pasos = len(r.ruta) - 1
            r.costo = g
            r.estado = "Objetivo alcanzado"
            r.traza = traza
            return r
    r.estado = "Sin camino: cola agotada"
    r.traza = traza
    return r


def hill_climbing(datos: Dict[str, Any], max_laterales: int = 3) -> Resultado:
    """Ascenso más pronunciado sin retroceso; evalúa cada movimiento de forma local."""
    r = _preparar("HC", datos)
    inicio, objetivo = datos["inicio"], datos["objetivo"]
    heuristica = datos.get("heuristica", {})
    actual = inicio
    valor_actual = float(heuristica.get(inicio, math.inf))
    ruta = [inicio]
    visitados = {inicio}
    laterales = 0
    traza: List[Traza] = []
    r.descubiertos = 1
    while actual != objetivo:
        r.expandidos += 1
        candidatos = []
        for arista in datos["grafo"].get(actual, []):
            destino = arista["destino"]
            if destino not in visitados:
                candidatos.append((_valor_local(datos, actual, destino), destino))
        if not candidatos:
            r.estado = f"Atascado en {actual}: no quedan vecinos no visitados"
            _registrar(traza, r.expandidos, actual, [], r.estado, h=float(heuristica.get(actual, math.inf)),
                       evaluacion=valor_actual)
            break
        mejor_valor, mejor_vecino = min(candidatos, key=lambda x: (x[0], x[1]))
        h_actual = float(heuristica.get(actual, math.inf))
        if mejor_valor < valor_actual - 1e-12:
            decision = f"Mejora: {actual} -> {mejor_vecino} ({valor_actual:.2f} a {mejor_valor:.2f})"
            laterales = 0
        elif abs(mejor_valor - valor_actual) <= 1e-12 and laterales < max_laterales:
            decision = f"Movimiento lateral {laterales + 1}/{max_laterales}: {actual} -> {mejor_vecino}"
            laterales += 1
        else:
            r.estado = f"Atascado en {actual}: mínimo local o meseta agotada"
            _registrar(traza, r.expandidos, actual, [v for _, v in candidatos], r.estado,
                       h=h_actual, evaluacion=valor_actual)
            break
        actual = mejor_vecino
        visitados.add(actual)
        r.descubiertos += 1
        valor_actual = mejor_valor
        ruta.append(actual)
        _registrar(traza, r.expandidos, actual, [v for _, v in candidatos], decision,
                   h=float(heuristica.get(actual, math.inf)), evaluacion=mejor_valor)
    if actual == objetivo:
        resultado = _cerrar(r, True, ruta, 0.0, traza)
        if datos.get("evaluacion_local"):
            resultado.costo = sum(_valor_local(datos, a, b) for a, b in zip(ruta, ruta[1:]))
            resultado.detalle["funcion_objetivo"] = "suma de evaluaciones locales de las transiciones"
        return resultado
    r.ruta = ruta
    r.traza = traza
    return r


def _camino_aleatorio(datos: Dict[str, Any], rng: random.Random, inicio: str, objetivo: str, max_pasos: int) -> List[str]:
    camino = [inicio]
    anterior = None
    for _ in range(max_pasos):
        if camino[-1] == objetivo:
            break
        vecinos = [a["destino"] for a in datos["grafo"].get(camino[-1], [])
                   if a["destino"] != anterior or len(datos["grafo"].get(camino[-1], [])) == 1]
        if not vecinos:
            vecinos = [a["destino"] for a in datos["grafo"].get(camino[-1], [])]
        if not vecinos:
            break
        anterior = camino[-1]
        camino.append(rng.choice(vecinos))
    return camino


def _reparar(datos: Dict[str, Any], camino: List[str], rng: random.Random, max_pasos: int) -> List[str]:
    inicio = datos["inicio"]
    valido = [inicio]
    for nodo in camino[1:]:
        if _arista(datos["grafo"], valido[-1], nodo) is not None:
            valido.append(nodo)
        else:
            vecinos = [a["destino"] for a in datos["grafo"].get(valido[-1], [])]
            if not vecinos:
                break
            valido.append(rng.choice(vecinos))
        if len(valido) >= max_pasos:
            break
    return valido


def genetico(
    datos: Dict[str, Any],
    semilla: int = 7,
    poblacion: int = 12,
    generaciones: int = 20,
    prob_cruce: float = 0.8,
    prob_mutacion: float = 0.15,
    evaluaciones: Optional[int] = None,
    max_pasos: Optional[int] = None,
) -> Resultado:
    """Algoritmo genético: cromosoma = camino; aptitud = -evaluación local acumulada."""
    r = _preparar("GA", datos)
    inicio, objetivo = datos["inicio"], datos["objetivo"]
    if evaluaciones:
        generaciones = max(1, evaluaciones // max(1, poblacion) - 1)
    pasos_max = max_pasos or max(4, len(datos["grafo"]) * 2)
    rng = random.Random(semilla)

    def aptitud(camino: List[str]) -> float:
        valor = sum(_valor_optimizacion(datos, a, b) for a, b in zip(camino, camino[1:]))
        penalizacion = 0.0 if camino[-1] == objetivo else 1000.0 + 10.0 * len(camino)
        return -(valor + penalizacion)

    def evaluar(individuos: List[List[str]]) -> List[float]:
        r.detalle["evaluaciones_realizadas"] = r.detalle.get("evaluaciones_realizadas", 0) + len(individuos)
        return [aptitud(i) for i in individuos]

    poblacion_actual = [_camino_aleatorio(datos, rng, inicio, objetivo, pasos_max) for _ in range(poblacion)]
    mejores: List[float] = []
    mejor_individuo = list(poblacion_actual[0])
    mejor_aptitud = -math.inf
    traza: List[Traza] = []

    for generacion in range(generaciones + 1):
        aptitudes = evaluar(poblacion_actual)
        for individuo, apt in zip(poblacion_actual, aptitudes):
            if apt > mejor_aptitud:
                mejor_aptitud, mejor_individuo = apt, list(individuo)
        mejores.append(mejor_aptitud)
        indice_mejor = max(range(len(aptitudes)), key=aptitudes.__getitem__)
        r.expandidos += 1
        _registrar(
            traza, generacion, f"Gen {generacion}", [f"mejor={aptitudes[indice_mejor]:.2f}"],
            f"Evaluación de {len(poblacion_actual)} individuos; mejor global {mejor_aptitud:.2f}",
            evaluacion=mejor_aptitud,
        )
        if generacion == generaciones:
            break
        minimo = min(aptitudes)
        pesos = [a - minimo + 1e-6 for a in aptitudes]
        total = sum(pesos)

        def seleccionar() -> List[str]:
            punto = rng.random() * total
            acumulado = 0.0
            for individuo, peso in zip(poblacion_actual, pesos):
                acumulado += peso
                if acumulado >= punto:
                    return list(individuo)
            return list(poblacion_actual[-1])

        descendientes: List[List[str]] = []
        orden = sorted(range(len(poblacion_actual)), key=aptitudes.__getitem__, reverse=True)
        descendientes.extend(list(poblacion_actual[i]) for i in orden[:2])  # elitismo

        while len(descendientes) < poblacion:
            padre, madre = seleccionar(), seleccionar()
            if rng.random() < prob_cruce and min(len(padre), len(madre)) > 1:
                punto = rng.randint(1, min(len(padre), len(madre)) - 1)
                hijo = _reparar(datos, padre[:punto] + madre[punto:], rng, pasos_max)
            else:
                hijo = list(padre)
            if rng.random() < prob_mutacion and len(hijo) > 1:
                punto = rng.randint(1, len(hijo) - 1)
                cola = _camino_aleatorio(datos, rng, hijo[punto - 1], objetivo, pasos_max)
                hijo = hijo[:punto] + cola[1:]
                hijo = _reparar(datos, hijo, rng, pasos_max)
            descendientes.append(hijo)
        poblacion_actual = descendientes[:poblacion]

    exito = mejor_individuo[-1] == objetivo
    r.exito = exito
    r.ruta = mejor_individuo if exito else mejor_individuo
    r.pasos = max(0, len(mejor_individuo) - 1)
    r.costo = sum(_valor_optimizacion(datos, a, b) for a, b in zip(mejor_individuo, mejor_individuo[1:]))
    r.estado = "Mejor solución encontrada (GA)" if exito else "No alcanzó la meta dentro del presupuesto"
    r.traza = traza
    r.detalle.update({
        "funcion_objetivo": "suma de evaluaciones locales" if datos.get("evaluacion_local") else "suma de costos de arista",
        "semilla": semilla,
        "poblacion": poblacion,
        "generaciones": generaciones,
        "evaluaciones": r.detalle.get("evaluaciones_realizadas", 0),
        "mejor_aptitud": round(mejor_aptitud, 4),
        "convergencia": [round(v, 3) for v in mejores],
    })
    return r


FUNCIONES = {
    "BFS": bfs,
    "DFS": dfs,
    "UCS": ucs,
    "Greedy": greedy,
    "A*": a_estrella,
    "HC": hill_climbing,
    "GA": genetico,
}


def ejecutar(nombre: str, datos: Dict[str, Any], **opciones: Any) -> Resultado:
    """Ejecuta un algoritmo y mide su tiempo con reloj de alta resolución."""
    canonico = nombre_canonico(nombre)
    funcion = FUNCIONES.get(canonico)
    if funcion is None:
        raise ValueError(f"Algoritmo desconocido: {nombre}")
    inicio = time.perf_counter()
    try:
        resultado = funcion(datos, **opciones) if canonico in ("HC", "GA") else funcion(datos)
    except Exception as exc:  # se documenta como fallo de ejecución, nunca se silencia
        resultado = Resultado(algoritmo=canonico, estado=f"Error: {exc}")
    resultado.tiempo_ms = (time.perf_counter() - inicio) * 1000.0
    resultado.algoritmo = canonico
    return resultado
