"""Clases base de los algoritmos.

Todos los algoritmos exponen el mismo método ``resolver`` y devuelven un
``Resultado``, así que el resto del sistema puede usarlos de forma
intercambiable (principio de sustitución de Liskov).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, Iterable, List, Optional, Tuple

from ..modelos import (
    FAMILIA_BUSQUEDA,
    FAMILIA_OPTIMIZACION,
    Configuracion,
    Problema,
    Resultado,
    ResultadoBusqueda,
)


def formatear_numero(valor: Optional[float]) -> str:
    """Muestra enteros sin decimales y el resto con dos decimales."""
    if valor is None:
        return "—"
    if valor in (float("inf"), float("-inf")):
        return "∞" if valor > 0 else "−∞"
    return f"{valor:g}" if float(valor).is_integer() else f"{valor:.2f}"


def formatear_lista(elementos: Iterable[Any]) -> str:
    """Lista legible entre corchetes."""
    return "[" + ", ".join(str(e) for e in elementos) + "]"


class Algoritmo(ABC):
    """Interfaz común de todos los algoritmos."""

    clave: str = ""
    nombre: str = ""
    familia: str = ""
    columnas: List[str] = []

    @abstractmethod
    def resolver(self, problema: Problema, configuracion: Configuracion) -> Resultado:
        """Ejecuta el algoritmo y devuelve sus evidencias."""


class AlgoritmoBusqueda(Algoritmo, ABC):
    """Base de los algoritmos de búsqueda de caminos."""

    familia = FAMILIA_BUSQUEDA

    def nuevo_resultado(self) -> ResultadoBusqueda:
        """Resultado vacío con el nombre y las columnas del algoritmo."""
        return ResultadoBusqueda(algoritmo=self.nombre, familia=self.familia, columnas_traza=list(self.columnas))

    @staticmethod
    def reconstruir_ruta(padres: Dict[str, Optional[str]], nodo: str) -> List[str]:
        """Sigue los padres desde el objetivo hasta el inicio."""
        ruta: List[str] = []
        actual: Optional[str] = nodo
        while actual is not None:
            ruta.append(actual)
            actual = padres.get(actual)
        return ruta[::-1]

    @staticmethod
    def registrar_animacion(resultado: ResultadoBusqueda, actual: Optional[str], frontera: List[str],
                            padres: Dict[str, Optional[str]]) -> None:
        """Guarda el estado de la búsqueda para animarla en la interfaz."""
        resultado.animacion.append({
            "actual": actual,
            "frontera": list(dict.fromkeys(frontera)),
            "expandidos": list(resultado.orden_busqueda),
            "padres": {n: p for n, p in padres.items() if p is not None},
        })

    @staticmethod
    def cerrar(resultado: ResultadoBusqueda, problema: Problema, padres: Dict[str, Optional[str]],
               encontrado: bool) -> ResultadoBusqueda:
        """Completa ruta, costo y condición de terminación."""
        resultado.exito = encontrado
        if encontrado and problema.objetivo:
            resultado.ruta = AlgoritmoBusqueda.reconstruir_ruta(padres, problema.objetivo)
            resultado.costo_total = problema.costo_ruta(resultado.ruta)
            resultado.condicion_terminacion = "Objetivo alcanzado"
        else:
            resultado.ruta = []
            resultado.costo_total = None
            resultado.condicion_terminacion = "Sin camino: la frontera quedó vacía sin alcanzar el objetivo"
        resultado.nodos_expandidos = len(resultado.orden_busqueda)
        if not problema.costos_explicitos and problema.tipo == "grafo":
            resultado.notas.append("Sin costos explícitos: cada conexión cuenta con costo unitario 1.")
        return resultado


class AlgoritmoOptimizacion(Algoritmo, ABC):
    """Base de Hill Climbing y del algoritmo genético."""

    familia = FAMILIA_OPTIMIZACION

    @staticmethod
    def es_mejor(a: Optional[float], b: Optional[float], modo: str) -> bool:
        """True si ``a`` es estrictamente mejor que ``b`` según el modo."""
        if a is None:
            return False
        if b is None:
            return True
        return a > b if modo == "maximizar" else a < b

    @staticmethod
    def mejor_de(valores: List[Tuple[Any, float]], modo: str) -> Tuple[Any, float]:
        """Elemento con el mejor valor; ante empate, el primero en el orden dado."""
        mejor = valores[0]
        for candidato in valores[1:]:
            if AlgoritmoOptimizacion.es_mejor(candidato[1], mejor[1], modo):
                mejor = candidato
        return mejor
