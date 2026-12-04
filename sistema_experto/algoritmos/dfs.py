"""Búsqueda en profundidad (DFS): frontera LIFO (pila)."""

from __future__ import annotations

from typing import Dict, List, Optional

from ..modelos import Configuracion, Problema, ResultadoBusqueda
from .base import AlgoritmoBusqueda, formatear_lista


class DFS(AlgoritmoBusqueda):
    """Marca un nodo como visitado al extraerlo de la pila, lo que evita ciclos infinitos.

    Los vecinos se apilan en orden inverso para explorar primero el primer
    vecino declarado en el JSON. La frontera se muestra con el tope a la izquierda.
    """

    clave = "dfs"
    nombre = "DFS"
    columnas = ["Paso", "Nodo extraído", "Vecinos apilados", "Frontera (pila, tope primero)", "Visitados", "Padre"]

    def resolver(self, problema: Problema, configuracion: Configuracion) -> ResultadoBusqueda:
        resultado = self.nuevo_resultado()
        inicio, objetivo = problema.inicio, problema.objetivo
        pila: List[str] = [inicio]
        visitados: List[str] = []
        padres: Dict[str, Optional[str]] = {inicio: None}
        resultado.traza.append({"Paso": 0, "Nodo extraído": "—", "Vecinos apilados": "—",
                                "Frontera (pila, tope primero)": formatear_lista(pila), "Visitados": "[]",
                                "Padre": "—"})
        self.registrar_animacion(resultado, None, list(pila), padres)
        encontrado = False
        while pila:
            actual = pila.pop()
            if actual in visitados:
                continue
            visitados.append(actual)
            resultado.orden_busqueda.append(actual)
            apilados = []
            if actual == objetivo:
                encontrado = True
            else:
                for vecino, _ in reversed(problema.vecinos(actual)):
                    if vecino not in visitados:
                        padres[vecino] = actual
                        pila.append(vecino)
                        apilados.append(vecino)
            resultado.traza.append({
                "Paso": len(resultado.orden_busqueda),
                "Nodo extraído": actual + (" (objetivo)" if encontrado else ""),
                "Vecinos apilados": formatear_lista(reversed(apilados)) if not encontrado else "—",
                "Frontera (pila, tope primero)": formatear_lista(reversed(pila)),
                "Visitados": formatear_lista(visitados),
                "Padre": padres[actual] or "—",
            })
            self.registrar_animacion(resultado, actual, list(reversed(pila)), padres)
            if encontrado:
                break
        resultado.iteraciones = len(resultado.orden_busqueda)
        return self.cerrar(resultado, problema, padres, encontrado)
