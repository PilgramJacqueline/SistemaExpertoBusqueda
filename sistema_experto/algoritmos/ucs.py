"""Búsqueda de costo uniforme (UCS): frontera ordenada por g(n)."""

from __future__ import annotations

import heapq
import itertools
from typing import Dict, List, Optional, Tuple

from ..modelos import Configuracion, Problema, ResultadoBusqueda
from .base import AlgoritmoBusqueda, formatear_numero


class UCS(AlgoritmoBusqueda):
    """Expande el nodo con menor costo acumulado g(n); ante empate, el que entró primero."""

    clave = "ucs"
    nombre = "UCS"
    columnas = ["Paso", "Nodo extraído", "g(n)", "Frontera (nodo:g)", "Actualización de costos y padres", "Padre"]

    def resolver(self, problema: Problema, configuracion: Configuracion) -> ResultadoBusqueda:
        resultado = self.nuevo_resultado()
        resultado.garantia = "Costo mínimo (costos no negativos)"
        inicio, objetivo = problema.inicio, problema.objetivo
        contador = itertools.count()
        frontera: List[Tuple[float, int, str]] = [(0.0, next(contador), inicio)]
        g: Dict[str, float] = {inicio: 0.0}
        padres: Dict[str, Optional[str]] = {inicio: None}
        cerrados = set()
        resultado.traza.append({"Paso": 0, "Nodo extraído": "—", "g(n)": "—",
                                "Frontera (nodo:g)": self._frontera(frontera),
                                "Actualización de costos y padres": f"g({inicio}) = 0", "Padre": "—"})
        self.registrar_animacion(resultado, None, [inicio], padres)
        encontrado = False
        while frontera:
            costo, _, actual = heapq.heappop(frontera)
            if actual in cerrados or costo > g[actual]:
                continue
            cerrados.add(actual)
            resultado.orden_busqueda.append(actual)
            cambios = []
            if actual == objetivo:
                encontrado = True
            else:
                for vecino, peso in problema.vecinos(actual):
                    nuevo = costo + peso
                    if vecino not in cerrados and nuevo < g.get(vecino, float("inf")):
                        anterior = g.get(vecino)
                        g[vecino] = nuevo
                        padres[vecino] = actual
                        heapq.heappush(frontera, (nuevo, next(contador), vecino))
                        cambios.append(
                            f"{vecino}: g={formatear_numero(nuevo)}, padre={actual}"
                            + (f" (antes {formatear_numero(anterior)})" if anterior is not None else "")
                        )
            resultado.traza.append({
                "Paso": len(resultado.orden_busqueda),
                "Nodo extraído": actual + (" (objetivo)" if encontrado else ""),
                "g(n)": formatear_numero(costo),
                "Frontera (nodo:g)": self._frontera(frontera, cerrados),
                "Actualización de costos y padres": "; ".join(cambios) if cambios else "—",
                "Padre": padres[actual] or "—",
            })
            self.registrar_animacion(resultado, actual, [n for _, _, n in sorted(frontera) if n not in cerrados], padres)
            if encontrado:
                break
        resultado.iteraciones = len(resultado.orden_busqueda)
        return self.cerrar(resultado, problema, padres, encontrado)

    @staticmethod
    def _frontera(frontera: List[Tuple[float, int, str]], cerrados=frozenset()) -> str:
        vigentes = {}
        for costo, _, nodo in sorted(frontera):
            if nodo not in cerrados and nodo not in vigentes:
                vigentes[nodo] = costo
        return "[" + ", ".join(f"{n}:{formatear_numero(c)}" for n, c in vigentes.items()) + "]"
