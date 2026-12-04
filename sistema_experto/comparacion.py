"""Módulo 6: comparación con métricas, condiciones y conclusión automática.

La conclusión sigue la estructura del manual (9.6):
Criterio prioritario → Resultados medidos → Algoritmo favorecido →
Justificación → Limitaciones del hallazgo.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple

from .algoritmos.base import formatear_numero
from .inferencia import (
    CRITERIO_MEJOR_VALOR,
    CRITERIO_MENOR_COSTO,
    CRITERIO_MENOS_EXPANSIONES,
    CRITERIO_POCOS_PASOS,
    TEXTO_CRITERIO,
)
from .modelos import (
    FAMILIA_BUSQUEDA,
    Comparacion,
    Configuracion,
    Experimento,
    Resultado,
    ResultadoBusqueda,
    ResultadoOptimizacion,
)

EXPLICACIONES = {
    "BFS": "explora por niveles con una cola, así que la primera vez que extrae el objetivo lo hace con el mínimo de aristas",
    "DFS": "profundiza siempre por el primer vecino con una pila; no considera pasos ni costos, por eso su ruta depende del orden de los vecinos",
    "UCS": "expande siempre el nodo con menor costo acumulado g(n), lo que garantiza el costo mínimo con costos no negativos",
    "Greedy Best-First": "elige el nodo con menor h(n) e ignora g(n): expande pocos nodos si la heurística orienta bien, pero puede elegir rutas caras",
    "A*": "ordena por f(n) = g(n) + h(n): combina el costo real recorrido con la estimación restante",
    "Hill Climbing simple": "solo avanza mientras un vecino mejore el valor actual, por eso se detiene en el primer óptimo local o meseta",
    "Hill Climbing con laterales": "acepta movimientos de igual valor, lo que le permite cruzar mesetas",
    "Hill Climbing con reinicios": "repite la búsqueda desde estados aleatorios y conserva la mejor solución, lo que reduce el riesgo de quedar en un óptimo local",
    "Algoritmo genético": "mantiene una población de soluciones y las recombina, de modo que explora varias regiones del dominio a la vez",
}


# =========================================================================== tablas
def _fila_busqueda(r: ResultadoBusqueda) -> Dict[str, Any]:
    return {
        "Algoritmo": r.algoritmo,
        "Éxito": "Sí" if r.exito else "No",
        "Ruta": " → ".join(r.ruta) if r.exito else "Sin camino",
        "Pasos": r.longitud if r.exito else "—",
        "Costo total": formatear_numero(r.costo_total) if r.exito else "—",
        "Nodos expandidos": r.nodos_expandidos,
        "Tiempo (ms)": round(r.tiempo_ms, 3),
        "Memoria (KB)": round(r.memoria_kb, 1),
        "Garantía": r.garantia,
        "Terminación": r.condicion_terminacion,
    }


def _fila_optimizacion(r: ResultadoOptimizacion) -> Dict[str, Any]:
    return {
        "Algoritmo": r.algoritmo,
        "Mejor solución": r.mejor_solucion,
        "Mejor valor": formatear_numero(r.mejor_valor),
        "Iteraciones/generaciones": r.iteraciones,
        "Evaluaciones": r.evaluaciones,
        "Reinicios": r.reinicios,
        "Tiempo (ms)": round(r.tiempo_ms, 3),
        "Memoria (KB)": round(r.memoria_kb, 1),
        "Óptimo global": "Sí" if r.mejor_valor is not None and r.mejor_valor == r.optimo_global else "No",
        "Terminación": r.condicion_terminacion,
    }


def _graficas(resultados: List[Resultado], busqueda: bool) -> Dict[str, Dict[str, Any]]:
    if busqueda:
        graficas = {
            "Nodos expandidos": {r.algoritmo: r.nodos_expandidos for r in resultados},
            "Costo total": {r.algoritmo: r.costo_total for r in resultados if r.exito},
            "Pasos": {r.algoritmo: r.longitud for r in resultados if r.exito},
        }
    else:
        graficas = {
            "Mejor valor": {r.algoritmo: r.mejor_valor for r in resultados},
            "Evaluaciones": {r.algoritmo: r.evaluaciones for r in resultados},
            "Convergencia": {r.algoritmo: r.convergencia for r in resultados},
        }
    graficas["Tiempo (ms)"] = {r.algoritmo: round(r.tiempo_ms, 3) for r in resultados}
    graficas["Memoria (KB)"] = {r.algoritmo: round(r.memoria_kb, 1) for r in resultados}
    return graficas


# =========================================================================== criterio
def _metrica(criterio: str, modo: str) -> Tuple[Callable[[Resultado], Optional[float]], bool, str]:
    """Función que mide el criterio, si menor es mejor, y nombre de la métrica."""
    if criterio == CRITERIO_POCOS_PASOS:
        return (lambda r: r.longitud), True, "pasos"
    if criterio == CRITERIO_MENOR_COSTO:
        return (lambda r: r.costo_total), True, "costo total"
    if criterio == CRITERIO_MENOS_EXPANSIONES:
        return (lambda r: r.nodos_expandidos), True, "nodos expandidos"
    return (lambda r: r.mejor_valor), modo == "minimizar", "valor objetivo"


def _favorecidos(resultados: List[Resultado], criterio: str, modo: str) -> Tuple[List[Resultado], Optional[float]]:
    medir, menor_es_mejor, _ = _metrica(criterio, modo)
    validos = [r for r in resultados if r.exito and medir(r) is not None]
    if not validos:
        return [], None
    mejor = (min if menor_es_mejor else max)(medir(r) for r in validos)
    return [r for r in validos if medir(r) == mejor], mejor


# =========================================================================== hipótesis
def _por_nombre(resultados: List[Resultado]) -> Dict[str, Resultado]:
    return {r.parametros.get("algoritmo", r.algoritmo): r for r in resultados}


def verificar_hipotesis(experimento: Experimento, resultados: List[Resultado], admisible: bool,
                        modo: str) -> Tuple[Optional[bool], str]:
    """Contrasta la hipótesis formulada antes de ejecutar con los resultados medidos."""
    r = _por_nombre(resultados)

    def ok(*claves: str) -> bool:
        return all(c in r and r[c].exito for c in claves)

    if experimento.id == "EXP1" and ok("bfs", "dfs"):
        cumple = r["bfs"].longitud <= r["dfs"].longitud
        return cumple, f"BFS: {r['bfs'].longitud} pasos; DFS: {r['dfs'].longitud} pasos."
    if experimento.id == "EXP2" and ok("ucs"):
        otros = [r[c] for c in ("bfs", "dfs") if c in r and r[c].exito]
        cumple = all(r["ucs"].costo_total <= o.costo_total for o in otros)
        detalle = "; ".join(f"{o.algoritmo}: {formatear_numero(o.costo_total)}" for o in otros)
        return cumple, f"UCS: costo {formatear_numero(r['ucs'].costo_total)}; {detalle}."
    if experimento.id == "EXP3" and ok("a_estrella", "ucs"):
        a, u = r["a_estrella"], r["ucs"]
        if admisible:
            cumple = a.costo_total == u.costo_total and a.nodos_expandidos <= u.nodos_expandidos
        else:
            cumple = u.costo_total <= a.costo_total
        return cumple, (f"A*: costo {formatear_numero(a.costo_total)}, {a.nodos_expandidos} expandidos; "
                        f"UCS: costo {formatear_numero(u.costo_total)}, {u.nodos_expandidos} expandidos.")
    if experimento.id == "EXP4" and ok("greedy", "a_estrella"):
        g, a = r["greedy"], r["a_estrella"]
        cumple = g.nodos_expandidos <= a.nodos_expandidos and g.costo_total >= a.costo_total
        return cumple, (f"Greedy: {g.nodos_expandidos} expandidos, costo {formatear_numero(g.costo_total)}; "
                        f"A*: {a.nodos_expandidos} expandidos, costo {formatear_numero(a.costo_total)}.")
    if experimento.id in ("EXP5", "EXP6"):
        base = "hc" if experimento.id == "EXP5" else "hc_reinicios"
        retadores = ["hc_laterales", "hc_reinicios"] if experimento.id == "EXP5" else ["genetico"]
        if base in r and any(c in r for c in retadores):
            mejor = None
            for c in retadores:
                if c in r and (mejor is None or _mejor_valor(r[c].mejor_valor, mejor.mejor_valor, modo)):
                    mejor = r[c]
            cumple = not _mejor_valor(r[base].mejor_valor, mejor.mejor_valor, modo)
            return cumple, (f"{r[base].algoritmo}: {formatear_numero(r[base].mejor_valor)}; "
                            f"{mejor.algoritmo}: {formatear_numero(mejor.mejor_valor)}.")
    return None, "No comprobable: faltan resultados exitosos de los algoritmos que la hipótesis compara."


def _mejor_valor(a: Optional[float], b: Optional[float], modo: str) -> bool:
    if a is None:
        return False
    if b is None:
        return True
    return a > b if modo == "maximizar" else a < b


# =========================================================================== conclusión
def comparar(experimento: Experimento, resultados: List[Resultado], configuracion: Configuracion,
             hechos: Dict[str, Any]) -> Comparacion:
    """Compara los resultados de un experimento según su criterio declarado."""
    busqueda = experimento.familia == FAMILIA_BUSQUEDA
    modo = configuracion.modo_optimizacion
    criterio = experimento.criterio
    filas = [(_fila_busqueda if busqueda else _fila_optimizacion)(r) for r in resultados]
    familias = {r.familia for r in resultados}
    comparable = len(resultados) >= 2 and len(familias) == 1

    condiciones = [
        f"Objetivo común: todos se evalúan por {TEXTO_CRITERIO[criterio]}.",
        f"Entradas equivalentes: {experimento.condiciones}",
        "Configuración documentada: " + "; ".join(
            f"{r.algoritmo} {({k: v for k, v in r.parametros.items() if k != 'algoritmo'}) or '(sin parámetros)'}"
            for r in resultados),
        "Métricas consistentes: tiempo en ms (perf_counter), memoria pico en KB (tracemalloc), costo como suma de aristas.",
        f"Reproducibilidad: semilla {configuracion.semilla}." if not busqueda
        else "Reproducibilidad: algoritmos deterministas; el orden de vecinos es el del JSON.",
    ]
    if not comparable:
        condiciones.append("No comparable: se necesitan al menos dos ejecuciones del mismo grupo de evaluación.")

    favorecidos, mejor = _favorecidos(resultados, criterio, modo)
    _, _, nombre_metrica = _metrica(criterio, modo)
    medidos = "; ".join(
        f"{f['Algoritmo']}: " + (
            f"{f['Pasos']} pasos, costo {f['Costo total']}, {f['Nodos expandidos']} expandidos, {f['Tiempo (ms)']} ms"
            if busqueda else
            f"valor {f['Mejor valor']} en {f['Mejor solución']}, {f['Evaluaciones']} evaluaciones, {f['Tiempo (ms)']} ms"
        ) for f in filas)

    if not favorecidos:
        favorecido_txt = "Ninguno: ningún algoritmo alcanzó una solución válida."
        justificacion = ("La ausencia de ruta es una propiedad de los datos (el objetivo no es alcanzable), "
                         "no una falla de los algoritmos: todos terminaron al vaciar su frontera.")
    else:
        nombres = [r.algoritmo for r in favorecidos]
        if len(nombres) > 1:
            favorecido_txt = f"Empate entre {', '.join(nombres)} ({nombre_metrica} = {formatear_numero(mejor)}); no hay un ganador único."
        else:
            favorecido_txt = f"{nombres[0]} ({nombre_metrica} = {formatear_numero(mejor)})."
        justificacion = " ".join(
            f"{r.algoritmo} {EXPLICACIONES.get(r.algoritmo, 'obtuvo el mejor valor del criterio')}." for r in favorecidos)
        justificacion += _ventajas_cruzadas(resultados, favorecidos, busqueda)
        if busqueda and criterio == CRITERIO_MENOR_COSTO:
            justificacion += _optimalidad(favorecidos, resultados, hechos)

    limitaciones = [
        "Resultado de una sola instancia: no se generaliza a otros grafos ni tamaños.",
        "Con problemas pequeños, las diferencias de milisegundos y kilobytes dependen del equipo y del intérprete.",
    ]
    if busqueda and hechos.get("heuristica_admisible") is False:
        limitaciones.append("La heurística no es admisible: A* no garantiza el costo mínimo en este caso.")
    if busqueda and criterio == CRITERIO_POCOS_PASOS and not hechos.get("costos_unitarios"):
        limitaciones.append("Menos pasos no implica menor costo: los pesos de las aristas son distintos.")
    if not busqueda:
        limitaciones.append("Los algoritmos estocásticos se ejecutaron con una sola semilla; otra semilla puede cambiar el resultado.")
        if any(r.mejor_valor != r.optimo_global for r in resultados):
            limitaciones.append("Algunas ejecuciones terminaron en un óptimo local, no en el óptimo global.")

    admisible = hechos.get("heuristica_admisible") is True
    cumplida, verificacion = verificar_hipotesis(experimento, resultados, admisible, modo)
    conclusion = {
        "Criterio prioritario": f"{TEXTO_CRITERIO[criterio]}" + (f" ({modo})" if not busqueda else "") + ".",
        "Resultados medidos": medidos + ".",
        "Algoritmo favorecido": favorecido_txt,
        "Justificación": justificacion,
        "Limitaciones del hallazgo": " ".join(limitaciones),
    }
    return Comparacion(
        familia=experimento.familia,
        criterio=criterio,
        filas=filas,
        condiciones=condiciones,
        limitaciones=limitaciones,
        favorecidos=[r.algoritmo for r in favorecidos],
        conclusion=conclusion,
        hipotesis=experimento.hipotesis,
        hipotesis_cumplida=cumplida,
        verificacion_hipotesis=verificacion,
        comparable=comparable,
        graficas=_graficas(resultados, busqueda),
    )


def _ventajas_cruzadas(resultados: List[Resultado], favorecidos: List[Resultado], busqueda: bool) -> str:
    """Señala si otro algoritmo gana en una métrica distinta (no hay ganador universal)."""
    exitosos = [r for r in resultados if r.exito]
    if not busqueda or len(exitosos) < 2:
        return ""
    notas = []
    menos_expansiones = min(r.nodos_expandidos for r in exitosos)
    otros = [r.algoritmo for r in exitosos if r.nodos_expandidos == menos_expansiones and r not in favorecidos]
    if otros and all(f.nodos_expandidos > menos_expansiones for f in favorecidos):
        notas.append(f"En cambio, {', '.join(otros)} expandió menos nodos ({menos_expansiones}).")
    menos_pasos = min(r.longitud for r in exitosos)
    menor_costo = min(r.costo_total for r in exitosos)
    corta = [r for r in exitosos if r.longitud == menos_pasos]
    if all(r.costo_total > menor_costo for r in corta):
        notas.append("La ruta con menos pasos no es la de menor costo.")
    return (" " + " ".join(notas)) if notas else ""


def _optimalidad(favorecidos: List[Resultado], resultados: List[Resultado], hechos: Dict[str, Any]) -> str:
    """Distingue costo mínimo entre alternativas de costo óptimo demostrado."""
    garantes = [r for r in favorecidos if r.algoritmo == "UCS" or (r.algoritmo == "A*" and hechos.get("heuristica_admisible"))]
    if garantes:
        return (f" El costo es óptimo demostrado porque {garantes[0].algoritmo} garantiza la optimalidad "
                "bajo estas condiciones (costos no negativos" + (", heurística admisible)." if garantes[0].algoritmo == "A*" else ")."))
    return " Es el costo mínimo entre las alternativas ejecutadas, pero ninguna de ellas garantiza que sea el óptimo."
