"""Módulo 3: preguntas dinámicas y progresivas.

Las preguntas se organizan en tres etapas y una etapa solo aparece cuando la
anterior está respondida:

1. Objetivo del usuario (qué busca).
2. Datos faltantes del problema (inicio, objetivo, dirección, movimientos).
3. Parámetros de las técnicas que el objetivo vuelve pertinentes.

Así no se pide h(n) si no se evaluará búsqueda heurística, ni
maximizar/minimizar en una búsqueda común de rutas.
"""

from __future__ import annotations

import copy
import json
from typing import Any, Dict, List, Optional, Tuple

from . import validacion
from .modelos import TIPO_GRAFO, TIPO_LABERINTO, TIPO_OPTIMIZACION, Configuracion, Pregunta, Problema

CATEGORIA_OBJETIVO = "Objetivo del usuario"
CATEGORIA_DATO = "Dato faltante"
CATEGORIA_PARAMETRO = "Parámetro de la técnica"

META_POCOS_PASOS = "pocos_pasos"
META_MENOR_COSTO = "menor_costo"
META_EXPLORAR = "explorar"
META_HEURISTICA = "heuristica"
META_OPTIMIZAR = "optimizar"

ETIQUETAS_META = {
    META_POCOS_PASOS: "Camino con menos pasos",
    META_MENOR_COSTO: "Camino de menor costo total",
    META_EXPLORAR: "Comparar estrategias de exploración",
    META_HEURISTICA: "Evaluar heurísticas (explorar primero el menor h(n))",
    META_OPTIMIZAR: "Optimizar con evaluación local (Hill Climbing)",
}

SIN_OBJETIVO = "__sin_objetivo__"


def _respondida(respuestas: Dict[str, Any], clave: str) -> bool:
    return respuestas.get(clave) not in (None, "")


def _metas_disponibles(hechos: Dict[str, Any]) -> List[str]:
    metas = [META_POCOS_PASOS, META_MENOR_COSTO, META_EXPLORAR, META_HEURISTICA]
    if hechos.get("evaluacion_disponible"):
        metas.append(META_OPTIMIZAR)
    return metas


def meta_actual(problema: Problema, respuestas: Dict[str, Any]) -> Optional[str]:
    """Objetivo del usuario; en problemas de optimización siempre es optimizar."""
    if problema.tipo == TIPO_OPTIMIZACION:
        return META_OPTIMIZAR
    return respuestas.get("meta")


# =========================================================================== etapas
def _etapa_objetivo(problema: Problema, hechos: Dict[str, Any]) -> List[Pregunta]:
    if problema.tipo == TIPO_OPTIMIZACION:
        return []
    metas = _metas_disponibles(hechos)
    return [Pregunta(
        id="meta",
        texto="¿Qué buscas con este problema?",
        control="opcion",
        motivo="El objetivo decide qué técnicas son pertinentes y qué preguntas siguen.",
        categoria=CATEGORIA_OBJETIVO,
        opciones=metas,
        etiquetas={m: ETIQUETAS_META[m] for m in metas},
        etapa=1,
    )]


def _etapa_datos(problema: Problema, hechos: Dict[str, Any], respuestas: Dict[str, Any]) -> List[Pregunta]:
    preguntas: List[Pregunta] = []
    meta = meta_actual(problema, respuestas)
    if problema.tipo == TIPO_OPTIMIZACION:
        return preguntas

    if problema.tipo == TIPO_LABERINTO:
        filas, columnas = len(problema.matriz), len(problema.matriz[0])
        for campo, texto in (("inicio", "¿En qué celda empieza?"), ("objetivo", "¿En qué celda está la meta?")):
            actual = getattr(problema, campo)
            preguntas.append(Pregunta(
                id=campo,
                texto=f"{texto} (fila, columna)",
                control="coordenada",
                motivo="El laberinto no incluye inicio ni destino; deben ser celdas libres (0).",
                categoria=CATEGORIA_DATO,
                valor_sugerido=list(validacion.celda_nodo(actual)) if actual else None,
                minimo=0,
                maximo=max(filas, columnas) - 1,
                requerida=actual is None,
                etapa=2,
            ))
        preguntas.append(Pregunta(
            id="movimientos", texto="¿Qué movimientos están permitidos?", control="opcion",
            motivo="Define los vecinos de cada celda y la heurística (Manhattan con 4, Chebyshev con 8).",
            categoria=CATEGORIA_DATO, opciones=["4", "8"],
            etiquetas={"4": "4 direcciones (arriba, abajo, izquierda, derecha)", "8": "8 direcciones (incluye diagonales)"},
            valor_sugerido=str(problema.movimientos), requerida=False, etapa=2,
        ))
        preguntas.append(Pregunta(
            id="costo_movimiento", texto="¿Cuánto cuesta cada movimiento?", control="decimal",
            motivo="El manual pide declarar el costo por movimiento; por defecto es unitario.",
            categoria=CATEGORIA_DATO, valor_sugerido=problema.costo_movimiento, minimo=0.1, maximo=100,
            requerida=False, etapa=2,
        ))
        return preguntas

    nodos = problema.nodos
    if problema.inicio is None:
        preguntas.append(Pregunta(
            id="inicio", texto="¿Desde qué nodo se inicia?", control="opcion",
            motivo="El JSON no declara el nodo inicial.", categoria=CATEGORIA_DATO,
            opciones=nodos, requerida=True, etapa=2,
        ))
    if problema.objetivo is None:
        if meta == META_OPTIMIZAR:
            preguntas.append(Pregunta(
                id="objetivo", texto="¿Hay un nodo objetivo para Hill Climbing?", control="opcion",
                motivo="En optimización local el objetivo es opcional: sin él, el algoritmo se detiene en un óptimo local.",
                categoria=CATEGORIA_DATO, opciones=[SIN_OBJETIVO] + nodos,
                etiquetas={SIN_OBJETIVO: "Sin objetivo (buscar el mejor valor)"},
                valor_sugerido=SIN_OBJETIVO, requerida=False, etapa=2,
            ))
        else:
            preguntas.append(Pregunta(
                id="objetivo", texto="¿Qué nodo es el objetivo?", control="opcion",
                motivo="El JSON no declara el nodo objetivo.", categoria=CATEGORIA_DATO,
                opciones=nodos, requerida=True, etapa=2,
            ))
    if hechos.get("dirigido_detectado") is None and not hechos.get("direccion_declarada"):
        preguntas.append(Pregunta(
            id="dirigido", texto="Todas las conexiones son recíprocas. ¿El grafo es dirigido o no dirigido?",
            control="opcion",
            motivo="El formato no permite confirmar la intención (manual, sección 5).",
            categoria=CATEGORIA_DATO, opciones=["no", "si"],
            etiquetas={"no": "No dirigido", "si": "Dirigido"}, valor_sugerido="no", requerida=False, etapa=2,
        ))
    return preguntas


def _etapa_parametros(problema: Problema, hechos: Dict[str, Any], respuestas: Dict[str, Any]) -> List[Pregunta]:
    preguntas: List[Pregunta] = []
    meta = meta_actual(problema, respuestas)

    if meta in (META_MENOR_COSTO, META_HEURISTICA) and problema.tipo == TIPO_GRAFO and not hechos.get("heuristica_usable"):
        motivo = "Greedy y A* necesitan h(n) para todos los nodos con h(objetivo) = 0."
        if hechos.get("heuristica_objetivo_cero") is False:
            motivo = "La heurística del JSON no vale 0 en el objetivo elegido: no corresponde a este destino."
        preguntas.append(Pregunta(
            id="usar_heuristica", texto="¿Dispones de h(n) respecto al objetivo? ¿Deseas cargarla?",
            control="opcion", motivo=motivo, categoria=CATEGORIA_PARAMETRO,
            opciones=["no", "si"],
            etiquetas={"no": "No, usar solo técnicas compatibles", "si": "Sí, cargar la heurística"},
            valor_sugerido="no", requerida=False, etapa=3,
        ))
        if respuestas.get("usar_heuristica") == "si":
            preguntas.append(Pregunta(
                id="heuristica", texto="Escribe la heurística como JSON: {\"A\": 7, \"B\": 4, ...}",
                control="json", motivo="Debe tener un valor no negativo para cada nodo y 0 en el objetivo.",
                categoria=CATEGORIA_PARAMETRO,
                valor_sugerido=json.dumps({n: problema.heuristica.get(n, 0) for n in problema.nodos}),
                requerida=True, etapa=3,
            ))

    if meta == META_OPTIMIZAR:
        preguntas.append(Pregunta(
            id="modo", texto="¿Maximizar o minimizar la evaluación?", control="opcion",
            motivo="Hill Climbing sube o baja según la función de evaluación.", categoria=CATEGORIA_PARAMETRO,
            opciones=["maximizar", "minimizar"], etiquetas={"maximizar": "Maximizar", "minimizar": "Minimizar"},
            valor_sugerido="maximizar" if problema.tipo == TIPO_OPTIMIZACION else "minimizar",
            requerida=False, etapa=3,
        ))
        fuentes = _fuentes_evaluacion(problema, hechos)
        if len(fuentes) > 1:
            preguntas.append(Pregunta(
                id="fuente_evaluacion", texto="¿Qué valores evalúa Hill Climbing?", control="opcion",
                motivo="Hay más de una forma de evaluar los estados en este JSON.", categoria=CATEGORIA_PARAMETRO,
                opciones=list(fuentes), etiquetas=fuentes, valor_sugerido=list(fuentes)[0], requerida=False, etapa=3,
            ))
        preguntas.extend([
            Pregunta(id="max_laterales", texto="¿Cuántos movimientos laterales seguidos se permiten? (0 = ninguno)",
                     control="entero", motivo="Los laterales permiten cruzar mesetas de valores iguales.",
                     categoria=CATEGORIA_PARAMETRO, valor_sugerido=0, minimo=0, maximo=20, requerida=False, etapa=3),
            Pregunta(id="reinicios", texto="¿Cuántos reinicios aleatorios se permiten? (0 = ninguno)",
                     control="entero", motivo="Los reinicios ayudan a escapar de óptimos locales.",
                     categoria=CATEGORIA_PARAMETRO, valor_sugerido=0, minimo=0, maximo=50, requerida=False, etapa=3),
            Pregunta(id="max_iteraciones", texto="¿Límite de iteraciones por corrida?", control="entero",
                     motivo="Garantiza que el algoritmo termine.", categoria=CATEGORIA_PARAMETRO,
                     valor_sugerido=100, minimo=1, maximo=10000, requerida=False, etapa=3),
        ])
        if problema.tipo == TIPO_OPTIMIZACION:
            preguntas.extend([
                Pregunta(id="poblacion", texto="Algoritmo genético: tamaño de la población", control="entero",
                         motivo="Parámetro base del algoritmo genético.", categoria=CATEGORIA_PARAMETRO,
                         valor_sugerido=10, minimo=2, maximo=500, requerida=False, etapa=3),
                Pregunta(id="generaciones", texto="Algoritmo genético: número de generaciones", control="entero",
                         motivo="Criterio de detención del algoritmo genético.", categoria=CATEGORIA_PARAMETRO,
                         valor_sugerido=30, minimo=1, maximo=1000, requerida=False, etapa=3),
                Pregunta(id="prob_mutacion", texto="Algoritmo genético: probabilidad de mutación por bit",
                         control="decimal", motivo="Parámetro base del algoritmo genético.",
                         categoria=CATEGORIA_PARAMETRO, valor_sugerido=0.1, minimo=0, maximo=1, requerida=False, etapa=3),
                Pregunta(id="prob_cruce", texto="Algoritmo genético: probabilidad de cruce", control="decimal",
                         motivo="Parámetro base del algoritmo genético.", categoria=CATEGORIA_PARAMETRO,
                         valor_sugerido=0.8, minimo=0, maximo=1, requerida=False, etapa=3),
            ])
        preguntas.append(Pregunta(
            id="semilla", texto="Semilla aleatoria (reproducibilidad)", control="entero",
            motivo="Con la misma semilla se obtienen los mismos reinicios y generaciones.",
            categoria=CATEGORIA_PARAMETRO, valor_sugerido=42, minimo=0, maximo=10**6, requerida=False, etapa=3,
        ))
    return preguntas


def _fuentes_evaluacion(problema: Problema, hechos: Dict[str, Any]) -> Dict[str, str]:
    """Formas disponibles de evaluar estados para Hill Climbing."""
    fuentes: Dict[str, str] = {}
    if problema.tipo == TIPO_OPTIMIZACION:
        fuentes["paisaje"] = "Valores objetivo del dominio"
    if hechos.get("evaluacion_nodos_disponible"):
        fuentes["nodos"] = "Evaluación f(x) de cada nodo"
    if hechos.get("evaluacion_aristas_disponible"):
        fuentes["aristas"] = "Números de las transiciones como evaluación local del movimiento"
    if problema.tipo == TIPO_LABERINTO:
        fuentes["heuristica"] = "Distancia al objetivo h(n) de cada celda"
    return fuentes


# =========================================================================== API pública
def construir_preguntas(problema: Problema, hechos: Dict[str, Any], respuestas: Dict[str, Any]) -> List[Pregunta]:
    """Preguntas pertinentes para los datos y el objetivo; se revelan por etapas."""
    preguntas = _etapa_objetivo(problema, hechos)
    if any(p.requerida and not _respondida(respuestas, p.id) for p in preguntas):
        return preguntas
    datos = _etapa_datos(problema, hechos, respuestas)
    preguntas += datos
    if any(p.requerida and not _respondida(respuestas, p.id) for p in datos):
        return preguntas
    return preguntas + _etapa_parametros(problema, hechos, respuestas)


def preguntas_pendientes(preguntas: List[Pregunta], respuestas: Dict[str, Any]) -> List[str]:
    """Identificadores de las preguntas obligatorias sin responder."""
    return [p.id for p in preguntas if p.requerida and not _respondida(respuestas, p.id)]


def _valor(pregunta: Pregunta, respuestas: Dict[str, Any]) -> Any:
    return respuestas[pregunta.id] if _respondida(respuestas, pregunta.id) else pregunta.valor_sugerido


def aplicar_respuestas(
    problema: Problema, hechos: Dict[str, Any], respuestas: Dict[str, Any]
) -> Tuple[Problema, Configuracion, List[str]]:
    """Aplica las respuestas a una copia del problema y devuelve la configuración.

    Devuelve también la lista de errores de las respuestas (por ejemplo, una
    celda que es pared o una heurística mal escrita).
    """
    resuelto = copy.deepcopy(problema)
    errores: List[str] = []
    configuracion = Configuracion(meta=meta_actual(problema, respuestas), respuestas=dict(respuestas))
    preguntas = construir_preguntas(problema, hechos, respuestas)
    valores = {p.id: _valor(p, respuestas) for p in preguntas}

    if resuelto.tipo == TIPO_LABERINTO:
        if "movimientos" in valores and valores["movimientos"] is not None:
            resuelto.movimientos = int(valores["movimientos"])
        if valores.get("costo_movimiento") is not None:
            try:
                costo = float(valores["costo_movimiento"])
                if costo <= 0:
                    raise ValueError
                resuelto.costo_movimiento = costo
            except (TypeError, ValueError):
                errores.append("El costo por movimiento debe ser un número mayor que 0.")
        for campo in ("inicio", "objetivo"):
            celda = valores.get(campo)
            if celda is None:
                continue
            celda = [int(v) for v in celda] if isinstance(celda, (list, tuple)) and len(celda) == 2 else celda
            mensaje = validacion.validar_celda(resuelto, celda)
            if mensaje:
                errores.append(f"Celda de {campo}: {mensaje}")
            else:
                setattr(resuelto, campo, validacion.nodo_celda(*celda))
        if resuelto.inicio and resuelto.inicio == resuelto.objetivo:
            errores.append("El inicio y el objetivo son la misma celda.")
        validacion.construir_grafo_laberinto(resuelto)

    elif resuelto.tipo == TIPO_GRAFO:
        for campo in ("inicio", "objetivo"):
            valor = valores.get(campo)
            if valor and valor != SIN_OBJETIVO:
                if valor not in resuelto.adyacencia:
                    errores.append(f"El nodo '{valor}' no existe.")
                else:
                    setattr(resuelto, campo, valor)
        if "dirigido" in valores:
            resuelto.dirigido = valores["dirigido"] == "si"
        if resuelto.dirigido is False:
            validacion.aplicar_interpretacion_no_dirigida(resuelto)
        if valores.get("heuristica") and respuestas.get("usar_heuristica") == "si":
            errores.extend(_aplicar_heuristica(resuelto, valores["heuristica"]))

    if configuracion.meta == META_OPTIMIZAR:
        try:
            configuracion.modo_optimizacion = str(valores.get("modo", "maximizar"))
            configuracion.max_laterales = int(valores.get("max_laterales", 0))
            configuracion.reinicios = int(valores.get("reinicios", 0))
            configuracion.max_iteraciones = int(valores.get("max_iteraciones", 100))
            configuracion.semilla = int(valores.get("semilla", 42))
            configuracion.poblacion = int(valores.get("poblacion", 10))
            configuracion.generaciones = int(valores.get("generaciones", 30))
            configuracion.prob_mutacion = float(valores.get("prob_mutacion", 0.1))
            configuracion.prob_cruce = float(valores.get("prob_cruce", 0.8))
        except (TypeError, ValueError):
            errores.append("Los parámetros numéricos deben ser números válidos.")
        fuentes = _fuentes_evaluacion(resuelto, hechos)
        configuracion.fuente_evaluacion = valores.get("fuente_evaluacion") or (list(fuentes)[0] if fuentes else None)
        if configuracion.max_laterales < 0 or configuracion.reinicios < 0 or configuracion.max_iteraciones < 1:
            errores.append("Laterales y reinicios deben ser ≥ 0 y el límite de iteraciones ≥ 1.")
        if configuracion.poblacion < 2 or not (0 <= configuracion.prob_mutacion <= 1) or not (0 <= configuracion.prob_cruce <= 1):
            errores.append("La población debe ser ≥ 2 y las probabilidades deben estar entre 0 y 1.")
    return resuelto, configuracion, errores


def _aplicar_heuristica(problema: Problema, texto: Any) -> List[str]:
    """Valida y asigna la heurística escrita por el usuario."""
    try:
        valores = json.loads(texto) if isinstance(texto, str) else texto
    except json.JSONDecodeError as error:
        return [f"La heurística no es un JSON válido: {error.msg} (línea {error.lineno})."]
    errores: List[str] = []
    heuristica = validacion._leer_diccionario_numerico("heuristica", valores, set(problema.adyacencia), errores)
    errores += [f"h({n}) es negativa." for n, v in heuristica.items() if v < 0]
    if not errores:
        problema.heuristica = heuristica
    return errores
