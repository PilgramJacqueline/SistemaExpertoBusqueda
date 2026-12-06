"""Módulo 5: ejecución de los algoritmos de un experimento con medición de recursos."""

from __future__ import annotations

import time
import tracemalloc
from typing import Any, Dict, List

from . import algoritmos
from .modelos import Configuracion, Experimento, PlanEjecucion, Problema, Resultado, ResultadoBusqueda


def verificar_resultado(resultado: Resultado, problema: Problema) -> Dict[str, Any]:
    """Comprobaciones explícitas que acompañan a cada algoritmo ejecutado."""
    comprobaciones: Dict[str, Any] = {
        "Traza registrada": len(resultado.traza) > 0,
        "Condición de terminación": bool(resultado.condicion_terminacion),
        "Tiempo y memoria medidos": resultado.tiempo_ms >= 0 and resultado.memoria_kb >= 0,
    }
    if isinstance(resultado, ResultadoBusqueda):
        if resultado.exito:
            ruta = resultado.ruta
            valida = bool(ruta) and ruta[0] == problema.inicio and ruta[-1] == problema.objetivo
            if valida:
                for origen, destino in zip(ruta, ruta[1:]):
                    if not any(vecino == destino for vecino, _ in problema.vecinos(origen)):
                        valida = False
                        break
            comprobaciones["Ruta válida de inicio a meta"] = valida
            calculado = sum(problema.costo_arista(o, d) or 0 for o, d in zip(ruta, ruta[1:]))
            comprobaciones["Costo acumulado reproducible"] = abs(calculado - (resultado.costo_total or 0)) < 1e-6
            comprobaciones["Pasos coherentes con la ruta"] = resultado.longitud == len(ruta) - 1
        else:
            comprobaciones["Ruta válida de inicio a meta"] = "No aplica: el algoritmo no alcanzó la meta"
    else:
        comprobaciones["Evaluaciones contabilizadas"] = resultado.evaluaciones > 0
        comprobaciones["Mejor valor registrado"] = resultado.mejor_valor is not None
        comprobaciones["Configuración reproducible"] = "semilla" in resultado.parametros
    exitos = [v for v in comprobaciones.values() if isinstance(v, bool)]
    return {"verificado": all(exitos), "comprobaciones": comprobaciones}


def ejecutar_algoritmo(clave: str, problema: Problema, configuracion: Configuracion,
                       hechos: Dict[str, Any]) -> Resultado:
    """Ejecuta un algoritmo midiendo tiempo (ms) y memoria pico (KB).

    Si el algoritmo falla, el error se devuelve como condición de terminación
    en lugar de detener la aplicación.
    """
    algoritmo = algoritmos.obtener(clave)
    tracemalloc.start()
    inicio = time.perf_counter()
    try:
        resultado = algoritmo.resolver(problema, configuracion)
    except Exception as error:  # se informa, nunca se oculta
        resultado = Resultado(algoritmo=algoritmo.nombre, familia=algoritmo.familia,
                              condicion_terminacion=f"Error de ejecución: {error}")
    finally:
        tiempo = (time.perf_counter() - inicio) * 1000
        _, pico = tracemalloc.get_traced_memory()
        tracemalloc.stop()
    resultado.tiempo_ms = tiempo
    resultado.memoria_kb = pico / 1024
    resultado.parametros.setdefault("algoritmo", clave)
    resultado.verificacion = verificar_resultado(resultado, problema)
    if isinstance(resultado, ResultadoBusqueda) and clave == "a_estrella":
        resultado.garantia = (
            "Costo mínimo (heurística admisible y costos no negativos)"
            if hechos.get("heuristica_admisible") else "Sin garantía: la heurística no es admisible"
        )
    return resultado


def ejecutar_experimento(experimento: Experimento, algoritmos_elegidos: List[str], plan: PlanEjecucion,
                         problema: Problema, configuracion: Configuracion,
                         hechos: Dict[str, Any]) -> List[Resultado]:
    """Ejecuta, sobre la misma entrada, solo los algoritmos compatibles del experimento."""
    permitidos = set(experimento.algoritmos) | set(experimento.alternativas)
    resultados = []
    for clave in algoritmos_elegidos:
        if clave not in permitidos or clave not in plan.compatibles:
            continue
        resultados.append(ejecutar_algoritmo(clave, problema, configuracion, hechos))
    return resultados
