"""Registro de algoritmos.

Para agregar un algoritmo basta con crear su archivo y añadirlo a
``REGISTRO``; ningún otro módulo cambia (principio abierto/cerrado).
"""

from __future__ import annotations

from typing import Dict

from .a_estrella import AEstrella
from .base import Algoritmo
from .bfs import BFS
from .dfs import DFS
from .genetico import Genetico
from .greedy import Greedy
from .hill_climbing import HillClimbing
from .ucs import UCS

REGISTRO: Dict[str, Algoritmo] = {
    algoritmo.clave: algoritmo
    for algoritmo in (
        BFS(),
        DFS(),
        UCS(),
        Greedy(),
        AEstrella(),
        HillClimbing("hc", "Hill Climbing simple", usa_laterales=False, usa_reinicios=False),
        HillClimbing("hc_laterales", "Hill Climbing con laterales", usa_laterales=True, usa_reinicios=False),
        HillClimbing("hc_reinicios", "Hill Climbing con reinicios", usa_laterales=True, usa_reinicios=True),
        Genetico(),
    )
}


def obtener(clave: str) -> Algoritmo:
    """Devuelve el algoritmo registrado con esa clave."""
    if clave not in REGISTRO:
        raise KeyError(f"Algoritmo desconocido: {clave}")
    return REGISTRO[clave]


def nombre_visible(clave: str) -> str:
    """Nombre para mostrar de un algoritmo."""
    return REGISTRO[clave].nombre if clave in REGISTRO else clave
