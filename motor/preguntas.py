"""Módulo 3: preguntas dinámicas. Solo se solicita la información que falta."""

from __future__ import annotations

from copy import deepcopy
from typing import Any, Dict, List, Optional

from .modelos import Pregunta, Validacion

CRITERIOS = ["menor_costo", "menos_pasos", "menos_expansiones", "tiempo"]
ETIQUETAS_CRITERIO = {
    "menor_costo": "Menor costo acumulado",
    "menos_pasos": "Menor número de pasos",
    "menos_expansiones": "Menos nodos expandidos",
    "tiempo": "Menor tiempo de ejecución",
    "optimizacion": "Mejor valor de la función objetivo",
}


def _criterio_recomendado(hechos: Dict[str, Any]) -> str:
    if hechos.get("estructura") == "optimizacion":
        return "optimizacion"
    if hechos.get("heuristica_disponible") and hechos.get("heuristica_admisible"):
        return "menor_costo"
    if not hechos.get("costos_unitarios"):
        return "menor_costo"
    return "menos_pasos"


def construir_preguntas(
    validacion: Validacion,
    datos: Dict[str, Any],
    criterio_usuario: Optional[str] = None,
) -> List[Pregunta]:
    """Devuelve únicamente las preguntas necesarias según los hechos detectados."""
    preguntas: List[Pregunta] = []
    hechos = validacion.hechos
    nodos = hechos.get("nodos", [])

    if "inicio" in validacion.faltantes and nodos:
        preguntas.append(Pregunta(
            id="inicio",
            texto="No se declaró el nodo inicial. ¿Desde qué nodo se inicia la búsqueda?",
            opciones=list(nodos),
            recomendada=nodos[0],
            campo="inicio",
            explicacion="El sistema no supone el inicio: forma parte de los hechos del problema.",
        ))

    if "objetivo" in validacion.faltantes and nodos:
        preguntas.append(Pregunta(
            id="objetivo",
            texto="No se declaró el objetivo. ¿Qué nodo se desea alcanzar?",
            opciones=list(nodos),
            recomendada=nodos[-1],
            campo="objetivo",
            explicacion="La heurística y la prueba de meta se definen respecto de este nodo.",
        ))

    if not hechos.get("heuristica_disponible") and hechos.get("estructura") != "laberinto":
        preguntas.append(Pregunta(
            id="heuristica",
            texto="El JSON no contiene heurística. ¿Desea ejecutar búsquedas informadas?",
            opciones=["No: usar solo BFS, DFS y UCS", "Sí: agregar el campo 'heuristica'"],
            recomendada="No: usar solo BFS, DFS y UCS",
            campo="heuristica",
            explicacion="Greedy, A* y Hill Climbing requieren h(n); sin ella se omiten y se explica el motivo.",
        ))

    if hechos.get("costos_unitarios") and not hechos.get("costos_explicitos"):
        preguntas.append(Pregunta(
            id="costos",
            texto="No hay costos declarados. ¿Cómo se interpretarán las aristas?",
            opciones=["Costo unitario por arista (minimizar pasos)", "Asignar costos distintos (minimizar costo)"],
            recomendada="Costo unitario por arista (minimizar pasos)",
            campo="costos",
            explicacion="Con costos unitarios, BFS ya minimiza el costo; con pesos distintos se requiere UCS.",
        ))

    if criterio_usuario is None:
        preguntas.append(Pregunta(
            id="criterio",
            texto="¿Qué criterio desea usar para seleccionar el algoritmo más adecuado?",
            opciones=[ETIQUETAS_CRITERIO[c] for c in CRITERIOS if c != "optimizacion"]
            + ([ETIQUETAS_CRITERIO["optimizacion"]] if hechos.get("estructura") == "optimizacion" else []),
            recomendada=ETIQUETAS_CRITERIO[_criterio_recomendado(hechos)],
            campo="criterio",
            explicacion="El criterio define qué significa 'mejor' y evita declarar un ganador universal.",
        ))

    if hechos.get("estructura") == "optimizacion":
        preguntas.append(Pregunta(
            id="presupuesto",
            texto="¿Qué presupuesto de evaluaciones se usa para comparar HC y el algoritmo genético?",
            opciones=["120 evaluaciones", "240 evaluaciones", "480 evaluaciones"],
            recomendada="240 evaluaciones",
            campo="presupuesto",
            explicacion="Igualar el presupuesto hace comparable el esfuerzo de ambas técnicas estocásticas.",
        ))

    return preguntas


def apply_respuestas(
    datos: Dict[str, Any],
    respuestas: Dict[str, str],
) -> Dict[str, Any]:
    """Aplica las respuestas del usuario a una copia del JSON original."""
    resultado = deepcopy(datos)
    invertido = {v: k for k, v in ETIQUETAS_CRITERIO.items()}
    for id_pregunta, respuesta in respuestas.items():
        if not respuesta:
            continue
        if id_pregunta in ("inicio", "objetivo"):
            resultado[id_pregunta] = respuesta
        elif id_pregunta == "criterio":
            resultado["criterio"] = invertido.get(respuesta, respuesta)
        elif id_pregunta == "presupuesto":
            genetico = resultado.setdefault("genetico", {})
            genetico["evaluaciones"] = int(str(respuesta).split()[0])
        elif id_pregunta == "costos" and respuesta.startswith("Asignar"):
            resultado["criterio"] = "menor_costo"
    return resultado


def respuesta_por_defecto(pregunta: Pregunta) -> str:
    """Respuesta automática usada por el modo CLI (queda registrada como supuesto)."""
    return pregunta.recomendada
