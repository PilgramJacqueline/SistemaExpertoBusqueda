"""Módulo 5/6: ejecución de experimentos, métricas y conclusión razonada."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from . import algoritmos
from .modelos import Resultado

CRITERIOS_TEXTO = {
    "menor_costo": "menor costo acumulado",
    "menos_pasos": "menor número de pasos",
    "menos_expansiones": "menos nodos expandidos",
    "tiempo": "menor tiempo de ejecución",
    "optimizacion": "mejor valor de la función objetivo",
    "validación": "validación de la entrada",
}


def _opciones_geneticas(datos: Dict[str, Any]) -> Dict[str, Any]:
    cfg = dict(datos.get("genetico") or {})
    permitidas = {"semilla", "poblacion", "generaciones", "prob_cruce", "prob_mutacion", "evaluaciones", "max_pasos"}
    return {k: v for k, v in cfg.items() if k in permitidas}


def ejecutar_plan(plan: List[str], datos: Dict[str, Any]) -> List[Resultado]:
    """Ejecuta los algoritmos del experimento sobre exactamente la misma entrada."""
    resultados: List[Resultado] = []
    for nombre in plan:
        canonico = algoritmos.nombre_canonico(nombre)
        if algoritmos.requiere_heuristica(canonico) and not datos.get("heuristica"):
            resultados.append(Resultado(
                algoritmo=canonico,
                omitido=True,
                motivo_omision="El JSON no contiene heurística; la técnica requiere h(n) compatible con la meta.",
                estado="OMITIDO",
            ))
            continue
        opciones = _opciones_geneticas(datos) if canonico == "GA" else {}
        resultados.append(algoritmos.ejecutar(canonico, datos, **opciones))
    return resultados


def comparar(resultados: List[Resultado], criterio: str) -> Dict[str, Any]:
    """Selecciona el mejor resultado según el criterio declarado y redacta la conclusión."""
    filas = [r.fila() for r in resultados]
    exitosos = [r for r in resultados if r.exito and not r.omitido]
    ganador: Optional[Resultado] = None
    razon = ""

    if exitosos:
        if criterio in ("menor_costo", "optimizacion"):
            # Con costo igual, se prefiere quien conserva garantía de optimalidad.
            garantia = lambda r: 0 if r.algoritmo in ("A*", "UCS") else 1
            ganador = min(exitosos, key=lambda r: (r.costo, garantia(r), r.expandidos))
            razon = f"costo {ganador.costo:.2f}"
        elif criterio == "menos_pasos":
            ganador = min(exitosos, key=lambda r: (r.pasos, r.expandidos))
            razon = f"{ganador.pasos} pasos"
        elif criterio == "menos_expansiones":
            ganador = min(exitosos, key=lambda r: (r.expandidos, r.pasos))
            razon = f"{ganador.expandidos} nodos expandidos"
        elif criterio == "tiempo":
            ganador = min(exitosos, key=lambda r: r.tiempo_ms)
            razon = f"{ganador.tiempo_ms:.4f} ms"
        else:
            ganador = min(exitosos, key=lambda r: (r.costo, r.expandidos))
            razon = f"costo {ganador.costo:.2f}"

    texto_criterio = CRITERIOS_TEXTO.get(criterio, criterio)
    if not exitosos:
        conclusion = (
            "Ningún algoritmo alcanzó el objetivo bajo las condiciones dadas. "
            "La ausencia de ruta es una propiedad del grafo y no una falla de la implementación."
        )
    elif ganador is not None:
        conclusion = (
            f"Según el criterio de {texto_criterio}, {ganador.algoritmo} obtuvo el mejor resultado ({razon}). "
            "Este resultado no lo declara ganador universal: BFS minimiza pasos, UCS y A* minimizan costo "
            "bajo sus condiciones y HC/GA solo entregan soluciones locales. "
            "Las diferencias de tiempo en milisegundos en grafos pequeños no permiten generalizar sobre eficiencia."
        )
    return {
        "criterio": criterio,
        "criterio_texto": texto_criterio,
        "ganador": ganador.algoritmo if ganador else None,
        "razon": razon,
        "conclusion": conclusion,
        "filas": filas,
    }


def correr_experimentos(
    experimentos: List[Any],
    datos: Dict[str, Any],
    con_trazas: bool = True,
) -> Dict[str, Any]:
    """Ejecuta todos los experimentos diseñados y devuelve evidencia serializable."""
    salida: List[Dict[str, Any]] = []
    for exp in experimentos:
        resultados = ejecutar_plan(exp.algoritmos, datos)
        comparacion = comparar(resultados, exp.criterio)
        salida.append({
            "id": exp.id,
            "nombre": exp.nombre,
            "objetivo": exp.objetivo,
            "criterio": exp.criterio,
            "hipotesis": exp.hipotesis,
            "justificacion": exp.justificacion,
            "algoritmos": list(exp.algoritmos),
            "resultados": [r.a_dict(con_traza=con_trazas) for r in resultados],
            "comparacion": comparacion,
        })
    todos = [r for e in salida for r in e["resultados"]]
    return {
        "experimentos": salida,
        "resumen": {
            "total_algoritmos_ejecutados": sum(1 for r in todos if not r["omitido"]),
            "total_omitidos": sum(1 for r in todos if r["omitido"]),
            "total_exitosos": sum(1 for r in todos if r["exito"]),
        },
    }


def tabla_markdown(filas: List[Dict[str, Any]], columnas: Optional[List[str]] = None) -> str:
    if not filas:
        return "| Resultado |\n|---|\n| Sin datos |"
    columnas = columnas or list(filas[0].keys())
    lineas = ["| " + " | ".join(columnas) + " |", "|" + "|".join("---" for _ in columnas) + "|"]
    for fila in filas:
        lineas.append("| " + " | ".join(str(fila.get(c, "")) for c in columnas) + " |")
    return "\n".join(lineas)
