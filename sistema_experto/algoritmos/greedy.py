"""Búsqueda voraz primero el mejor (Greedy Best-First Search): frontera ordenada por h(n)."""

from __future__ import annotations

import heapq
import itertools
from typing import Dict, List, Optional, Tuple

from ..modelos import Configuracion, Problema, ResultadoBusqueda
from .base import AlgoritmoBusqueda, formatear_lista, formatear_numero


class Greedy(AlgoritmoBusqueda):
    """Expande el nodo con menor h(n) e ignora el costo acumulado."""

    clave = "greedy"
    nombre = "Greedy Best-First"
    columnas = ["Paso", "Nodo expandido", "h(n)", "Frontera priorizada (nodo:h)", "Vecinos agregados", "Padre"]

    def resolver(self, problema: Problema, configuracion: Configuracion) -> ResultadoBusqueda:
        resultado = self.nuevo_resultado()
        h = problema.heuristica
        inicio, objetivo = problema.inicio, problema.objetivo
        contador = itertools.count()
        frontera: List[Tuple[float, int, str]] = [(h[inicio], next(contador), inicio)]
        en_frontera = {inicio}
        cerrados = set()
        padres: Dict[str, Optional[str]] = {inicio: None}
        resultado.traza.append({"Paso": 0, "Nodo expandido": "—", "h(n)": "—",
                                "Frontera priorizada (nodo:h)": self._frontera(frontera),
                                "Vecinos agregados": "—", "Padre": "—"})
        self.registrar_animacion(resultado, None, [inicio], padres)
        encontrado = False
        while frontera:
            valor, _, actual = heapq.heappop(frontera)
            en_frontera.discard(actual)
            cerrados.add(actual)
            resultado.orden_busqueda.append(actual)
            agregados = []
            if actual == objetivo:
                encontrado = True
            else:
                for vecino, _ in problema.vecinos(actual):
                    if vecino not in cerrados and vecino not in en_frontera:
                        padres[vecino] = actual
                        en_frontera.add(vecino)
                        heapq.heappush(frontera, (h[vecino], next(contador), vecino))
                        agregados.append(f"{vecino}(h={formatear_numero(h[vecino])})")
            resultado.traza.append({
                "Paso": len(resultado.orden_busqueda),
                "Nodo expandido": actual + (" (objetivo)" if encontrado else ""),
                "h(n)": formatear_numero(valor),
                "Frontera priorizada (nodo:h)": self._frontera(frontera),
                "Vecinos agregados": formatear_lista(agregados) if agregados else "—",
                "Padre": padres[actual] or "—",
            })
            self.registrar_animacion(resultado, actual, [n for _, _, n in sorted(frontera)], padres)
            if encontrado:
                break
        resultado.iteraciones = len(resultado.orden_busqueda)
        return self.cerrar(resultado, problema, padres, encontrado)

    @staticmethod
    def _frontera(frontera: List[Tuple[float, int, str]]) -> str:
        return "[" + ", ".join(f"{n}:{formatear_numero(v)}" for v, _, n in sorted(frontera)) + "]"
