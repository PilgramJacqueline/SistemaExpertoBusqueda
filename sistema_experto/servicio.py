"""Coordinador de los seis módulos para la interfaz.

La interfaz solo conoce estas funciones y recibe diccionarios listos para
JSON; no depende de cómo está implementado cada módulo.
"""

from __future__ import annotations

from dataclasses import asdict
from typing import Any, Dict, List, Optional

from . import algoritmos, comparacion, ejecucion, inferencia, preguntas, validacion, visualizacion
from .modelos import Experimento, PlanEjecucion, Pregunta, Validacion

ORIGEN_DETECTADO = "Dato detectado"
ORIGEN_RESPUESTA = "Respuesta del usuario"


def _pregunta_a_dict(pregunta: Pregunta) -> Dict[str, Any]:
    return asdict(pregunta)


def _experimento_a_dict(experimento: Experimento) -> Dict[str, Any]:
    datos = asdict(experimento)
    datos["algoritmos"] = [{"clave": a, "nombre": algoritmos.nombre_visible(a)} for a in experimento.algoritmos]
    datos["alternativas"] = [{"clave": a, "nombre": algoritmos.nombre_visible(a)} for a in experimento.alternativas]
    datos["texto_criterio"] = inferencia.TEXTO_CRITERIO[experimento.criterio]
    return datos


def _plan_a_dict(plan: PlanEjecucion) -> Dict[str, Any]:
    nombres = algoritmos.nombre_visible
    activadas = {r.id for r in plan.reglas_activadas}
    return {
        "recomendados": [nombres(a) for a in plan.recomendados],
        "contrastes": [nombres(a) for a in plan.contrastes],
        "compatibles": {nombres(a): m for a, m in plan.compatibles.items()},
        "incompatibles": {nombres(a): m for a, m in plan.incompatibles.items()},
        "justificaciones": plan.justificaciones,
        "solicitudes": plan.solicitudes,
        "experimentos": [_experimento_a_dict(e) for e in plan.experimentos],
        "experimento_sugerido": plan.experimento_sugerido,
        "reglas": [
            {"id": r.id, "tipo": r.tipo, "si": r.si, "entonces": r.entonces,
             "fundamento": r.fundamento, "referencia": r.referencia,
             "activada": r.id in activadas}
            for r in inferencia.base_de_conocimientos()
        ],
        "orden_activacion": [r.id for r in plan.reglas_activadas],
    }


def _hechos_a_lista(hechos: Dict[str, Any], iniciales: Dict[str, Any]) -> List[Dict[str, Any]]:
    filas = []
    for clave, valor in hechos.items():
        if clave in ("meta", "experimento_sugerido"):
            continue
        origen = ORIGEN_DETECTADO if iniciales.get(clave) == valor else ORIGEN_RESPUESTA
        filas.append({"hecho": clave, "valor": valor, "origen": origen})
    return filas


def _validacion_a_dict(v: Validacion) -> Dict[str, Any]:
    return {
        "valido": v.valido,
        "errores": v.errores,
        "advertencias": v.advertencias,
        "formato": v.hechos.get("formato"),
        "tipo": v.hechos.get("tipo"),
        "estructura": v.hechos.get("estructura"),
        "hechos": _hechos_a_lista(v.hechos, v.hechos) if v.valido else [],
    }


def _preparar(contenido: Dict[str, Any], respuestas: Dict[str, Any]) -> Dict[str, Any]:
    """Ejecuta los módulos 2, 3 y 4 y devuelve los objetos internos."""
    estado: Dict[str, Any] = {"validacion": validacion.analizar(contenido)}
    v = estado["validacion"]
    if not v.valido:
        return estado
    lista = preguntas.construir_preguntas(v.problema, v.hechos, respuestas)
    estado["preguntas"] = lista
    estado["pendientes"] = preguntas.preguntas_pendientes(lista, respuestas)
    if estado["pendientes"]:
        return estado
    problema, configuracion, errores = preguntas.aplicar_respuestas(v.problema, v.hechos, respuestas)
    estado["errores_respuestas"] = errores
    if errores:
        return estado
    hechos = validacion.calcular_hechos(problema)
    estado.update({
        "problema": problema,
        "configuracion": configuracion,
        "hechos": hechos,
        "avisos": validacion.advertencias_de_hechos(hechos),
        "plan": inferencia.inferir(hechos, configuracion),
    })
    return estado


def procesar(contenido: Dict[str, Any], respuestas: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Validación, preguntas pendientes y plan de ejecución para la interfaz."""
    respuestas = respuestas or {}
    estado = _preparar(contenido, respuestas)
    v: Validacion = estado["validacion"]
    salida: Dict[str, Any] = {"validacion": _validacion_a_dict(v)}
    if not v.valido:
        return salida
    salida["escena"] = visualizacion.escena(v.problema)
    salida["preguntas"] = [_pregunta_a_dict(p) for p in estado["preguntas"]]
    salida["pendientes"] = estado["pendientes"]
    salida["errores_respuestas"] = estado.get("errores_respuestas", [])
    if "plan" in estado:
        salida["escena"] = visualizacion.escena(estado["problema"])
        salida["hechos_finales"] = _hechos_a_lista(estado["hechos"], v.hechos)
        salida["avisos"] = estado["avisos"]
        salida["plan"] = _plan_a_dict(estado["plan"])
        salida["meta"] = estado["configuracion"].meta
    return salida


def ejecutar(contenido: Dict[str, Any], respuestas: Dict[str, Any], experimento_id: str,
             claves: Optional[List[str]] = None) -> Dict[str, Any]:
    """Módulos 5 y 6: ejecuta un experimento y compara sus resultados."""
    estado = _preparar(contenido, respuestas or {})
    plan: Optional[PlanEjecucion] = estado.get("plan")
    if plan is None:
        return {"error": "El problema no está listo: revisa la validación y las preguntas pendientes."}
    experimento = next((e for e in plan.experimentos if e.id == experimento_id), None)
    if experimento is None:
        return {"error": f"El experimento {experimento_id} no es aplicable a estos datos."}
    claves = claves or experimento.algoritmos
    resultados = ejecucion.ejecutar_experimento(experimento, claves, plan, estado["problema"],
                                                estado["configuracion"], estado["hechos"])
    if not resultados:
        return {"error": "Selecciona al menos un algoritmo compatible del experimento."}
    resumen = comparacion.comparar(experimento, resultados, estado["configuracion"], estado["hechos"])
    return {
        "experimento": _experimento_a_dict(experimento),
        "resultados": [{**asdict(r), "longitud": getattr(r, "longitud", None)} for r in resultados],
        "comparacion": asdict(resumen),
        "escena": visualizacion.escena(estado["problema"]),
    }
