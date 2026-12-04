"""Hill Climbing de máximo ascenso (o descenso) con laterales y reinicios aleatorios.

Puede evaluar los estados de cuatro formas:

* ``nodos``: f(x) declarado para cada nodo (campo ``evaluacion``).
* ``aristas``: el número de la transición A→B es la evaluación local del
  movimiento, no un costo acumulado g(n) (manual, sección 2).
* ``heuristica``: h(n) de cada celda del laberinto.
* ``paisaje``: valores objetivo del esquema de optimización 4.5.
"""

from __future__ import annotations

import random
from typing import Any, Dict, List, Optional, Tuple

from ..modelos import TIPO_OPTIMIZACION, Configuracion, Problema, ResultadoOptimizacion
from .base import AlgoritmoOptimizacion, formatear_numero


class EspacioLocal:
    """Adapta cualquier problema a estados, vecinos y valores para la búsqueda local."""

    def __init__(self, problema: Problema, fuente: str) -> None:
        self.problema = problema
        self.fuente = fuente

    # Estados -------------------------------------------------------------
    def estados(self) -> List[str]:
        """Todos los estados posibles (para reinicios y óptimo global)."""
        if self.fuente == "paisaje":
            return [self.etiqueta_paisaje(i) for i in range(len(self.problema.valores_objetivo))]
        return self.problema.nodos

    def etiqueta_paisaje(self, indice: int) -> str:
        dominio = self.problema.dominio
        return f"x={dominio['min'] + indice * dominio['paso']:g}"

    def indice_paisaje(self, estado: str) -> int:
        dominio = self.problema.dominio
        return int(round((float(estado[2:]) - dominio["min"]) / dominio["paso"]))

    def estado_inicial(self) -> str:
        if self.fuente == "paisaje":
            return self.estados()[0]
        return self.problema.inicio

    # Valores -------------------------------------------------------------
    def valor_estado(self, estado: str) -> Optional[float]:
        """Valor propio del estado (None en evaluación por aristas: depende del movimiento)."""
        if self.fuente == "paisaje":
            return self.problema.valores_objetivo[self.indice_paisaje(estado)]
        if self.fuente == "nodos":
            return self.problema.evaluacion_nodos.get(estado)
        if self.fuente == "heuristica":
            return self.problema.heuristica.get(estado)
        return None

    def vecinos(self, estado: str) -> List[Tuple[str, float]]:
        """Vecinos con el valor que se compara al elegir el movimiento."""
        if self.fuente == "paisaje":
            i = self.indice_paisaje(estado)
            indices = [j for j in (i - 1, i + 1) if 0 <= j < len(self.problema.valores_objetivo)]
            return [(self.etiqueta_paisaje(j), self.problema.valores_objetivo[j]) for j in indices]
        if self.fuente == "aristas":
            return list(self.problema.vecinos(estado))
        return [(v, self.valor_estado(v)) for v, _ in self.problema.vecinos(estado)]

    def mejor_global(self, modo: str) -> Optional[float]:
        """Mejor valor posible, para saber si se alcanzó el óptimo global."""
        if self.fuente == "aristas":
            valores = [c for aristas in self.problema.adyacencia.values() for _, c in aristas]
        else:
            valores = [v for v in (self.valor_estado(e) for e in self.estados()) if v is not None]
        if not valores:
            return None
        return max(valores) if modo == "maximizar" else min(valores)


class HillClimbing(AlgoritmoOptimizacion):
    """Una clase sirve para las tres variantes; cada instancia fija laterales y reinicios."""

    columnas = ["Paso", "Corrida", "Estado", "Valor estado", "Vecinos evaluados",
                "Movimiento elegido", "Tipo", "Mejor valor conocido"]

    def __init__(self, clave: str, nombre: str, usa_laterales: bool, usa_reinicios: bool) -> None:
        self.clave = clave
        self.nombre = nombre
        self.usa_laterales = usa_laterales
        self.usa_reinicios = usa_reinicios

    def parametros(self, configuracion: Configuracion) -> Dict[str, Any]:
        """Laterales y reinicios efectivos de esta variante."""
        laterales = (configuracion.max_laterales or 3) if self.usa_laterales else 0
        if self.usa_reinicios:
            laterales = configuracion.max_laterales
        reinicios = (configuracion.reinicios or 5) if self.usa_reinicios else 0
        return {
            "modo": configuracion.modo_optimizacion,
            "evaluacion": configuracion.fuente_evaluacion,
            "max_laterales": laterales,
            "reinicios": reinicios,
            "max_iteraciones": configuracion.max_iteraciones,
            "semilla": configuracion.semilla,
        }

    def resolver(self, problema: Problema, configuracion: Configuracion) -> ResultadoOptimizacion:
        fuente = configuracion.fuente_evaluacion or ("paisaje" if problema.tipo == TIPO_OPTIMIZACION else "nodos")
        espacio = EspacioLocal(problema, fuente)
        parametros = self.parametros(configuracion)
        parametros["evaluacion"] = fuente
        modo = parametros["modo"]
        rng = random.Random(configuracion.semilla)
        objetivo = problema.objetivo if problema.tipo != TIPO_OPTIMIZACION else None

        resultado = ResultadoOptimizacion(algoritmo=self.nombre, familia=self.familia,
                                          columnas_traza=list(self.columnas), parametros=parametros)
        if fuente == "aristas":
            resultado.notas.append("Los números de las transiciones se usan como evaluación local del movimiento, no como costo acumulado g(n).")

        inicios_usados: List[str] = []
        inicio = espacio.estado_inicial()
        mejor: Optional[Tuple[str, Optional[float], List[str], str]] = None
        alcanzo_objetivo = False
        for corrida in range(parametros["reinicios"] + 1):
            if corrida > 0:
                disponibles = [e for e in espacio.estados() if e not in inicios_usados]
                if not disponibles:
                    resultado.notas.append("No quedan estados nuevos para reiniciar.")
                    break
                inicio = rng.choice(disponibles)
                resultado.reinicios += 1
                self._fila(resultado, corrida + 1, inicio, espacio.valor_estado(inicio), "—", "—", "Reinicio aleatorio",
                           mejor[1] if mejor else None)
            inicios_usados.append(inicio)
            final, valor, recorrido, condicion = self._corrida(espacio, inicio, objetivo, modo, parametros,
                                                               resultado, corrida + 1, mejor)
            if objetivo and final == objetivo:
                alcanzo_objetivo = True
            mejor_actual = mejor is None or self.es_mejor(valor, mejor[1], modo) or (
                objetivo and final == objetivo and mejor[0] != objetivo)
            if mejor_actual:
                mejor = (final, valor, recorrido, condicion)
            if objetivo and final == objetivo:
                break

        resultado.mejor_solucion = mejor[0]
        resultado.mejor_valor = mejor[1]
        resultado.recorrido = mejor[2]
        resultado.optimo_global = espacio.mejor_global(modo)
        resultado.exito = alcanzo_objetivo if objetivo else mejor[1] is not None
        condicion = mejor[3]
        if parametros["reinicios"] and not alcanzo_objetivo:
            condicion += f"; reinicios agotados ({resultado.reinicios})"
        resultado.condicion_terminacion = condicion
        if resultado.optimo_global is not None and resultado.mejor_valor is not None:
            global_alcanzado = resultado.mejor_valor == resultado.optimo_global
            resultado.notas.append(
                f"Óptimo global del problema: {formatear_numero(resultado.optimo_global)}; "
                + ("alcanzado." if global_alcanzado else "no alcanzado (la solución es un óptimo local).")
            )
        resultado.iteraciones = len([f for f in resultado.traza if f["Tipo"] in ("Mejora", "Movimiento lateral")])
        return resultado

    def _corrida(self, espacio: EspacioLocal, inicio: str, objetivo: Optional[str], modo: str,
                 parametros: Dict[str, Any], resultado: ResultadoOptimizacion, corrida: int,
                 mejor_previo) -> Tuple[str, Optional[float], List[str], str]:
        actual = inicio
        valor = espacio.valor_estado(inicio)
        recorrido = [inicio]
        laterales = 0
        mejor_conocido = mejor_previo[1] if mejor_previo else None
        if self.es_mejor(valor, mejor_conocido, modo):
            mejor_conocido = valor
        resultado.estados_evaluados.append(inicio)
        resultado.evaluaciones += 1
        self._fila(resultado, corrida, actual, valor, "—", "—", "Estado inicial", mejor_conocido)
        self._animar(resultado, actual, [], recorrido, corrida)

        for _ in range(parametros["max_iteraciones"]):
            if objetivo and actual == objetivo:
                return actual, valor, recorrido, "Objetivo alcanzado"
            candidatos = [(v, val) for v, val in espacio.vecinos(actual) if v not in recorrido and val is not None]
            resultado.evaluaciones += len(candidatos)
            resultado.estados_evaluados.extend(v for v, _ in candidatos)
            evaluados = ", ".join(f"{v}={formatear_numero(val)}" for v, val in candidatos) or "ninguno"
            if not candidatos:
                self._fila(resultado, corrida, actual, valor, evaluados, "—", "Detención: sin vecinos nuevos", mejor_conocido)
                return actual, valor, recorrido, "Sin vecinos nuevos por evaluar"
            siguiente, valor_siguiente = self.mejor_de(candidatos, modo)
            if self.es_mejor(valor_siguiente, valor, modo):
                tipo, laterales = "Mejora", 0
            elif valor_siguiente == valor and laterales < parametros["max_laterales"]:
                tipo, laterales = "Movimiento lateral", laterales + 1
            else:
                motivo = ("Meseta: se agotaron los movimientos laterales"
                          if valor_siguiente == valor else "Óptimo local: ningún vecino mejora el valor actual")
                self._fila(resultado, corrida, actual, valor, evaluados, "—", "Detención", mejor_conocido)
                self._animar(resultado, actual, [v for v, _ in candidatos], recorrido, corrida)
                return actual, valor, recorrido, motivo
            actual, valor = siguiente, valor_siguiente
            recorrido.append(actual)
            if self.es_mejor(valor, mejor_conocido, modo):
                mejor_conocido = valor
            resultado.convergencia.append(mejor_conocido)
            self._fila(resultado, corrida, recorrido[-2], espacio.valor_estado(recorrido[-2]) if espacio.fuente != "aristas"
                       else None, evaluados, f"{recorrido[-2]} → {actual} ({formatear_numero(valor)})", tipo, mejor_conocido)
            self._animar(resultado, actual, [v for v, _ in candidatos], recorrido, corrida)
        if objetivo and actual == objetivo:
            return actual, valor, recorrido, "Objetivo alcanzado"
        return actual, valor, recorrido, "Límite de iteraciones alcanzado"

    @staticmethod
    def _fila(resultado: ResultadoOptimizacion, corrida: int, estado: str, valor: Optional[float], evaluados: str,
              movimiento: str, tipo: str, mejor: Optional[float]) -> None:
        resultado.traza.append({
            "Paso": len(resultado.traza),
            "Corrida": corrida,
            "Estado": estado,
            "Valor estado": formatear_numero(valor),
            "Vecinos evaluados": evaluados,
            "Movimiento elegido": movimiento,
            "Tipo": tipo,
            "Mejor valor conocido": formatear_numero(mejor),
        })

    @staticmethod
    def _animar(resultado: ResultadoOptimizacion, actual: str, evaluados: List[str], recorrido: List[str],
                corrida: int) -> None:
        resultado.animacion.append({
            "actual": actual, "frontera": evaluados, "expandidos": list(recorrido), "corrida": corrida,
        })
