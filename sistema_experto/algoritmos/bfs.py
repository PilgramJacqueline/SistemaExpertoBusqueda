"""Búsqueda en anchura (BFS): frontera FIFO, explora por niveles."""

from __future__ import annotations

from collections import deque
from typing import Dict, Optional

from ..modelos import Configuracion, Problema, ResultadoBusqueda
from .base import AlgoritmoBusqueda, formatear_lista


class BFS(AlgoritmoBusqueda):
    """Marca un nodo como visitado al agregarlo a la cola y prueba la meta al extraerlo."""

    clave = "bfs"
    nombre = "BFS"
    columnas = ["Paso", "Nodo extraído", "Vecinos agregados", "Frontera (cola)", "Visitados", "Padre"]

    def resolver(self, problema: Problema, configuracion: Configuracion) -> ResultadoBusqueda:
        resultado = self.nuevo_resultado()
        resultado.garantia = "Mínimo número de pasos (aristas)"
        inicio, objetivo = problema.inicio, problema.objetivo
        frontera = deque([inicio])
        visitados = [inicio]
        padres: Dict[str, Optional[str]] = {inicio: None}
        resultado.traza.append({"Paso": 0, "Nodo extraído": "—", "Vecinos agregados": "—",
                                "Frontera (cola)": formatear_lista(frontera), "Visitados": formatear_lista(visitados),
                                "Padre": "—"})
        self.registrar_animacion(resultado, None, list(frontera), padres)
        encontrado = False
        while frontera:
            actual = frontera.popleft()
            resultado.orden_busqueda.append(actual)
            agregados = []
            if actual == objetivo:
                encontrado = True
            else:
                for vecino, _ in problema.vecinos(actual):
                    if vecino not in padres:
                        padres[vecino] = actual
                        visitados.append(vecino)
                        frontera.append(vecino)
                        agregados.append(vecino)
            resultado.traza.append({
                "Paso": len(resultado.orden_busqueda),
                "Nodo extraído": actual + (" (objetivo)" if encontrado else ""),
                "Vecinos agregados": formatear_lista(agregados) if not encontrado else "—",
                "Frontera (cola)": formatear_lista(frontera),
                "Visitados": formatear_lista(visitados),
                "Padre": padres[actual] or "—",
            })
            self.registrar_animacion(resultado, actual, list(frontera), padres)
            if encontrado:
                break
        resultado.iteraciones = len(resultado.orden_busqueda)
        return self.cerrar(resultado, problema, padres, encontrado)
