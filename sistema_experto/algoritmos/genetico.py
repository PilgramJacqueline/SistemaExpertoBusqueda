"""Algoritmo genético sobre el paisaje discreto del esquema 4.5 (opcional).

Codificación: cada individuo es el índice del dominio escrito en binario.
Si un cromosoma decodifica un índice fuera del dominio, se repara al último
punto válido. Selección por torneo de dos, cruce de un punto, mutación por
bit y elitismo de un individuo.
"""

from __future__ import annotations

import math
import random
from typing import List

from ..modelos import Configuracion, Problema, ResultadoOptimizacion
from .base import AlgoritmoOptimizacion, formatear_numero


class Genetico(AlgoritmoOptimizacion):
    """Optimiza los valores objetivo con una población de soluciones candidatas."""

    clave = "genetico"
    nombre = "Algoritmo genético"
    columnas = ["Generación", "Mejor fitness", "Fitness promedio", "Tamaño de población",
                "Evaluaciones acumuladas", "Mejor individuo"]

    def resolver(self, problema: Problema, configuracion: Configuracion) -> ResultadoOptimizacion:
        valores = problema.valores_objetivo
        dominio = problema.dominio
        modo = configuracion.modo_optimizacion
        bits = max(1, math.ceil(math.log2(len(valores))))
        rng = random.Random(configuracion.semilla)
        parametros = {
            "modo": modo, "poblacion": configuracion.poblacion, "generaciones": configuracion.generaciones,
            "prob_cruce": configuracion.prob_cruce, "prob_mutacion": configuracion.prob_mutacion,
            "semilla": configuracion.semilla, "bits_por_individuo": bits,
            "codificacion": "índice del dominio en binario", "seleccion": "torneo de 2", "elitismo": 1,
        }
        resultado = ResultadoOptimizacion(algoritmo=self.nombre, familia=self.familia,
                                          columnas_traza=list(self.columnas), parametros=parametros)

        def decodificar(cromosoma: List[int]) -> int:
            return min(int("".join(map(str, cromosoma)), 2), len(valores) - 1)

        def etiqueta(indice: int) -> str:
            return f"x={dominio['min'] + indice * dominio['paso']:g}"

        def torneo(poblacion: List[List[int]], aptitudes: List[float]) -> List[int]:
            a, b = rng.randrange(len(poblacion)), rng.randrange(len(poblacion))
            return list(poblacion[a] if not self.es_mejor(aptitudes[b], aptitudes[a], modo) else poblacion[b])

        poblacion = [[rng.randint(0, 1) for _ in range(bits)] for _ in range(configuracion.poblacion)]
        mejor_indice, mejor_valor = None, None
        condicion = f"Límite de generaciones alcanzado ({configuracion.generaciones})"

        for generacion in range(configuracion.generaciones + 1):
            indices = [decodificar(c) for c in poblacion]
            aptitudes = [valores[i] for i in indices]
            resultado.evaluaciones += len(poblacion)
            resultado.estados_evaluados.extend(etiqueta(i) for i in indices)
            indice_gen, valor_gen = self.mejor_de(list(zip(indices, aptitudes)), modo)
            if self.es_mejor(valor_gen, mejor_valor, modo):
                mejor_indice, mejor_valor = indice_gen, valor_gen
            resultado.convergencia.append(mejor_valor)
            resultado.traza.append({
                "Generación": generacion,
                "Mejor fitness": formatear_numero(valor_gen),
                "Fitness promedio": formatear_numero(sum(aptitudes) / len(aptitudes)),
                "Tamaño de población": len(poblacion),
                "Evaluaciones acumuladas": resultado.evaluaciones,
                "Mejor individuo": f"{etiqueta(indice_gen)} ({''.join(map(str, poblacion[indices.index(indice_gen)]))})",
            })
            resultado.animacion.append({"generacion": generacion, "poblacion": [etiqueta(i) for i in indices],
                                        "actual": etiqueta(indice_gen), "mejor": etiqueta(mejor_indice)})
            resultado.recorrido.append(etiqueta(mejor_indice))
            if generacion == configuracion.generaciones:
                break
            if len(set(indices)) == 1:
                condicion = f"Convergencia: toda la población es {etiqueta(indices[0])} (generación {generacion})"
                break

            elite = poblacion[indices.index(indice_gen)]
            nueva = [list(elite)]
            while len(nueva) < len(poblacion):
                padre, madre = torneo(poblacion, aptitudes), torneo(poblacion, aptitudes)
                if bits > 1 and rng.random() < configuracion.prob_cruce:
                    punto = rng.randint(1, bits - 1)
                    hijo = padre[:punto] + madre[punto:]
                else:
                    hijo = padre
                hijo = [1 - b if rng.random() < configuracion.prob_mutacion else b for b in hijo]
                nueva.append(hijo)
            poblacion = nueva

        resultado.iteraciones = len(resultado.traza) - 1
        resultado.mejor_solucion = etiqueta(mejor_indice)
        resultado.mejor_valor = mejor_valor
        resultado.optimo_global = max(valores) if modo == "maximizar" else min(valores)
        resultado.exito = True
        resultado.condicion_terminacion = condicion
        resultado.notas.append(
            f"Óptimo global del paisaje: {formatear_numero(resultado.optimo_global)}; "
            + ("alcanzado." if mejor_valor == resultado.optimo_global else "no alcanzado.")
        )
        return resultado
