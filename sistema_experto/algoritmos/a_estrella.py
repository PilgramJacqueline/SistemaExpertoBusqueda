"""A*: frontera ordenada por f(n) = g(n) + h(n)."""

from __future__ import annotations

import heapq
import itertools
from typing import Dict, List, Optional, Tuple

from ..modelos import Configuracion, Problema, ResultadoBusqueda
from .base import AlgoritmoBusqueda, formatear_numero


class AEstrella(AlgoritmoBusqueda):
    """Expande el menor f(n); ante empate, el menor h(n) y después el que entró primero.

    Si encuentra un camino más barato a un nodo ya cerrado, lo reabre, de modo
    que conserva la optimalidad con heurísticas admisibles aunque no sean consistentes.
    """

    clave = "a_estrella"
    nombre = "A*"
    columnas = ["Paso", "Nodo expandido", "g(n)", "h(n)", "f(n)", "Frontera (nodo:f)", "Actualización de padres"]

    def resolver(self, problema: Problema, configuracion: Configuracion) -> ResultadoBusqueda:
        resultado = self.nuevo_resultado()
        h = problema.heuristica
        inicio, objetivo = problema.inicio, problema.objetivo
        contador = itertools.count()
        frontera: List[Tuple[float, float, int, str]] = [(h[inicio], h[inicio], next(contador), inicio)]
        g: Dict[str, float] = {inicio: 0.0}
        padres: Dict[str, Optional[str]] = {inicio: None}
        cerrados: Dict[str, float] = {}
        resultado.traza.append({"Paso": 0, "Nodo expandido": "—", "g(n)": "—", "h(n)": "—", "f(n)": "—",
                                "Frontera (nodo:f)": self._frontera(frontera, g),
                                "Actualización de padres": f"g({inicio}) = 0"})
        self.registrar_animacion(resultado, None, [inicio], padres)
        encontrado = False
        while frontera:
            f, _, _, actual = heapq.heappop(frontera)
            costo = g[actual]
            if f > costo + h[actual] + 1e-12 or cerrados.get(actual, float("inf")) <= costo:
                continue
            cerrados[actual] = costo
            resultado.orden_busqueda.append(actual)
            cambios = []
            if actual == objetivo:
                encontrado = True
            else:
                for vecino, peso in problema.vecinos(actual):
                    nuevo = costo + peso
                    if nuevo < g.get(vecino, float("inf")):
                        reabre = vecino in cerrados
                        g[vecino] = nuevo
                        padres[vecino] = actual
                        cerrados.pop(vecino, None)
                        f_vecino = nuevo + h[vecino]
                        heapq.heappush(frontera, (f_vecino, h[vecino], next(contador), vecino))
                        cambios.append(f"{vecino}: padre={actual}, g={formatear_numero(nuevo)}, f={formatear_numero(f_vecino)}"
                                       + (" (reabierto)" if reabre else ""))
            resultado.traza.append({
                "Paso": len(resultado.orden_busqueda),
                "Nodo expandido": actual + (" (objetivo)" if encontrado else ""),
                "g(n)": formatear_numero(costo),
                "h(n)": formatear_numero(h[actual]),
                "f(n)": formatear_numero(f),
                "Frontera (nodo:f)": self._frontera(frontera, g, cerrados),
                "Actualización de padres": "; ".join(cambios) if cambios else "—",
            })
            self.registrar_animacion(resultado, actual, self._nodos_frontera(frontera, g, cerrados), padres)
            if encontrado:
                break
        resultado.iteraciones = len(resultado.orden_busqueda)
        return self.cerrar(resultado, problema, padres, encontrado)

    @staticmethod
    def _nodos_frontera(frontera, g, cerrados=None) -> List[str]:
        cerrados = cerrados or {}
        vistos: List[str] = []
        for f, h, _, nodo in sorted(frontera):
            if nodo in vistos or nodo in cerrados or f > g[nodo] + h + 1e-12:
                continue
            vistos.append(nodo)
        return vistos

    @classmethod
    def _frontera(cls, frontera, g, cerrados=None) -> str:
        nodos = cls._nodos_frontera(frontera, g, cerrados)
        valores = {n: f for f, _, _, n in sorted(frontera, reverse=True)}
        return "[" + ", ".join(f"{n}:{formatear_numero(valores[n])}" for n in nodos) + "]"
