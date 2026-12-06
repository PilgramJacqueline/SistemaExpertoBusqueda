"""Módulo 4: base de conocimientos, reglas IF–THEN y diseño de experimentos.

El motor usa encadenamiento hacia adelante: en cada ciclo dispara las reglas
cuyas condiciones se cumplen con los hechos de la memoria de trabajo, y
repite hasta que ninguna regla nueva se activa. Las reglas son de tres tipos:

* compatibilidad: ¿la técnica puede ejecutarse con estos datos?
* pertinencia: ¿la técnica sirve para el objetivo del usuario?
* experimento: ¿qué contraste permite comprobar una hipótesis?
"""

from __future__ import annotations

from typing import Callable, Dict, List

from .algoritmos import nombre_visible
from .modelos import (
    FAMILIA_BUSQUEDA,
    FAMILIA_OPTIMIZACION,
    TIPO_GRAFO,
    TIPO_LABERINTO,
    TIPO_OPTIMIZACION,
    Configuracion,
    Experimento,
    MemoriaTrabajo,
    PlanEjecucion,
    Regla,
)
from .preguntas import (
    META_EXPLORAR,
    META_HEURISTICA,
    META_MENOR_COSTO,
    META_OPTIMIZAR,
    META_POCOS_PASOS,
)

BUSQUEDAS = ["bfs", "dfs", "ucs", "greedy", "a_estrella"]
VARIANTES_HC = ["hc", "hc_laterales", "hc_reinicios"]

CRITERIO_POCOS_PASOS = "pocos_pasos"
CRITERIO_MENOR_COSTO = "menor_costo"
CRITERIO_MENOS_EXPANSIONES = "menos_expansiones"
CRITERIO_MEJOR_VALOR = "mejor_valor"

TEXTO_CRITERIO = {
    CRITERIO_POCOS_PASOS: "menor número de pasos",
    CRITERIO_MENOR_COSTO: "menor costo total",
    CRITERIO_MENOS_EXPANSIONES: "menos nodos expandidos",
    CRITERIO_MEJOR_VALOR: "mejor valor de la función objetivo",
}


# =========================================================================== utilidades
def _h(m: MemoriaTrabajo, clave: str):
    return m.hechos.get(clave)


def _es_ruta(m: MemoriaTrabajo) -> bool:
    return _h(m, "tipo") in (TIPO_GRAFO, TIPO_LABERINTO)


def _tiene_extremos(m: MemoriaTrabajo) -> bool:
    return bool(_h(m, "inicio")) and bool(_h(m, "objetivo"))


def _compatible(m: MemoriaTrabajo, *algoritmos: str, motivo: str) -> None:
    for algoritmo in algoritmos:
        if algoritmo not in m.incompatibles:
            m.compatibles[algoritmo] = motivo


def _incompatible(m: MemoriaTrabajo, *algoritmos: str, motivo: str) -> None:
    for algoritmo in algoritmos:
        m.incompatibles[algoritmo] = motivo
        m.compatibles.pop(algoritmo, None)


def _recomendar(m: MemoriaTrabajo, principal: List[str], contrastes: List[str], justificacion: str,
                experimento: str) -> None:
    m.recomendados = [a for a in principal if a in m.compatibles]
    m.contrastes = [a for a in contrastes if a in m.compatibles and a not in m.recomendados]
    m.justificaciones.append(justificacion)
    m.hechos["experimento_sugerido"] = experimento


def _solicitar(m: MemoriaTrabajo, texto: str) -> None:
    if texto not in m.solicitudes:
        m.solicitudes.append(texto)


def _meta(m: MemoriaTrabajo) -> str:
    return _h(m, "meta")


def _sin_recomendacion(m: MemoriaTrabajo) -> bool:
    return not m.recomendados


# Fundamento técnico y fuente de cada regla, mostrados en la interfaz y en el reporte.
FUNDAMENTOS = {
    "C1": ("BFS y DFS solo requieren la lista de vecinos, inicio y objetivo.", "Cormen et al. (2022)"),
    "C2": ("Una regla no puede dispararse sin hechos verificables; se solicita el dato ausente.", "Russell & Norvig (2021)"),
    "C3": ("UCS es óptima con costos no negativos; sin costos se asume 1 y se informa.", "Dijkstra (1959); Felner (2011)"),
    "C4": ("Costos negativos invalidan la optimalidad de UCS y A*.", "Cormen et al. (2022)"),
    "C5": ("Greedy usa solo h(n); la heurística debe ser completa y h(meta) = 0.", "Doran & Michie (1966)"),
    "C6": ("A* combina g(n) y h(n) y requiere costos no negativos.", "Hart et al. (1968)"),
    "C7": ("Una búsqueda informada sin h(n) válida no es ejecutable.", "Pearl (1984); Russell & Norvig (2021)"),
    "C8": ("HC evalúa una función de estados o movimientos, no requiere heurística de grafo.", "Selman & Gomes (2006)"),
    "C9": ("El GA necesita dominio y función objetivo propios, no un grafo de rutas.", "Mitchell (1998)"),
    "C10": ("El GA no se aplica a problemas de caminos sin esquema 4.5.", "Goldberg (1989)"),
    "C11": ("La ausencia de camino es un hecho del grafo; debe reportarse, no silenciarse.", "Moore (1959)"),
    "P1": ("BFS explora por niveles y minimiza aristas cuando el costo es unitario.", "Moore (1959)"),
    "P2": ("DFS se usa como contraste de BFS: no garantiza la ruta más corta.", "Tarjan (1972)"),
    "P3": ("UCS minimiza el costo acumulado cuando los pesos varían.", "Dijkstra (1959)"),
    "P4": ("Con h admisible, A* conserva la optimalidad y suele expandir menos que UCS.", "Hart et al. (1968)"),
    "P5": ("Una heurística no admisible hace perder la garantía a Greedy y A*.", "Pearl (1984)"),
    "P6": ("Comparar Greedy con A* aísla el efecto de ignorar g(n).", "Doran & Michie (1966); Hart et al. (1968)"),
    "P7": ("En laberintos, Manhattan es admisible y consistente con cuatro movimientos.", "Lee (1961)"),
    "P8": ("Sin heurística, UCS es la única técnica óptima por costo.", "Russell & Norvig (2021)"),
    "P9": ("La función de evaluación local del movimiento no equivale al costo acumulado.", "Selman & Gomes (2006)"),
    "P10": ("Los laterales permiten cruzar mesetas; los reinicios reducen óptimos locales.", "Selman & Gomes (2006)"),
    "P11": ("GA y HC se comparan solo con igual función objetivo y presupuesto.", "Mitchell (1998)"),
    "P12": ("La optimización local se contrasta con una metaheurística poblacional.", "Goldberg (1989); Mitchell (1998)"),
}


# =========================================================================== base de conocimientos
def base_de_conocimientos() -> List[Regla]:
    """Devuelve todas las reglas de producción del sistema."""
    reglas: List[Regla] = []

    def regla(id_: str, tipo: str, si: str, entonces: str,
              cuando: Callable[[MemoriaTrabajo], bool], accion: Callable[[MemoriaTrabajo], None]) -> None:
        fundamento, referencia = FUNDAMENTOS[id_]
        reglas.append(Regla(id_, tipo, si, entonces, cuando, accion, fundamento, referencia))

    # ------------------------------------------------------------ compatibilidad
    regla("C1", "compatibilidad",
          "el problema es un grafo, árbol o laberinto Y hay inicio y objetivo",
          "BFS y DFS son compatibles (solo usan la estructura de vecinos)",
          lambda m: _es_ruta(m) and _tiene_extremos(m),
          lambda m: _compatible(m, "bfs", "dfs", motivo="Solo requieren la lista de vecinos, inicio y objetivo."))
    regla("C2", "compatibilidad",
          "el problema es de rutas Y falta el inicio o el objetivo",
          "no ejecutar búsquedas de caminos y pedir el dato faltante",
          lambda m: _es_ruta(m) and not _tiene_extremos(m) and _meta(m) != META_OPTIMIZAR,
          lambda m: (_incompatible(m, *BUSQUEDAS, motivo="Falta el inicio o el objetivo de la búsqueda."),
                     _solicitar(m, "Indicar el nodo inicial y el nodo objetivo.")))
    regla("C3", "compatibilidad",
          "los costos son no negativos Y hay inicio y objetivo",
          "UCS es compatible (si no hay costos explícitos, se usa costo unitario 1 y se informa)",
          lambda m: _es_ruta(m) and _tiene_extremos(m) and bool(_h(m, "costos_no_negativos")),
          lambda m: _compatible(m, "ucs", motivo=(
              "Costos no negativos." if _h(m, "costos_explicitos")
              else "Sin costos explícitos: se asume costo unitario 1 por conexión.")))
    regla("C4", "compatibilidad",
          "existe al menos una arista con costo negativo",
          "UCS y A* no pueden ejecutarse: su optimalidad exige costos ≥ 0",
          lambda m: _es_ruta(m) and _h(m, "costos_no_negativos") is False,
          lambda m: _incompatible(m, "ucs", "a_estrella", motivo="Hay costos negativos: " + ", ".join(_h(m, "aristas_negativas") or []) + "."))
    regla("C5", "compatibilidad",
          "h(n) existe para todos los nodos Y h(objetivo) = 0",
          "Greedy es compatible",
          lambda m: _es_ruta(m) and _tiene_extremos(m) and bool(_h(m, "heuristica_usable")),
          lambda m: _compatible(m, "greedy", motivo=f"Heurística {_h(m, 'heuristica_origen')} completa y compatible con el objetivo."))
    regla("C6", "compatibilidad",
          "Greedy es compatible Y los costos son no negativos",
          "A* es compatible (usa f(n) = g(n) + h(n))",
          lambda m: "greedy" in m.compatibles and bool(_h(m, "costos_no_negativos")),
          lambda m: _compatible(m, "a_estrella", motivo="Heurística usable y costos no negativos."))
    regla("C7", "compatibilidad",
          "el problema es de rutas Y la heurística falta, está incompleta o no corresponde al objetivo",
          "Greedy y A* no se ejecutan; se informa qué dato falta",
          lambda m: _es_ruta(m) and not _h(m, "heuristica_usable"),
          lambda m: (_incompatible(m, "greedy", "a_estrella", motivo=_motivo_heuristica(m)),
                     _solicitar(m, "Cargar h(n) para todos los nodos con h(objetivo) = 0 si se desea búsqueda informada.")
                     if _meta(m) in (META_MENOR_COSTO, META_HEURISTICA) else None))
    regla("C8", "compatibilidad",
          "hay una función de evaluación (f(x) por nodo, números de transición, h(n) del laberinto o valores objetivo) Y un estado inicial",
          "Hill Climbing es compatible en sus tres variantes",
          lambda m: bool(_h(m, "evaluacion_disponible")) and (bool(_h(m, "inicio")) or _h(m, "tipo") == TIPO_OPTIMIZACION)
          and (_h(m, "tipo") != TIPO_LABERINTO or bool(_h(m, "objetivo"))),
          lambda m: _compatible(m, *VARIANTES_HC, motivo="Existe una función de evaluación de estados o movimientos."))
    regla("C9", "compatibilidad",
          "el problema es el esquema de optimización 4.5",
          "el algoritmo genético es compatible y las búsquedas de caminos no aplican",
          lambda m: _h(m, "tipo") == TIPO_OPTIMIZACION,
          lambda m: (_compatible(m, "genetico", motivo="Esquema de optimización con dominio y valores objetivo."),
                     _incompatible(m, *BUSQUEDAS, motivo="El esquema de optimización no tiene grafo ni ruta.")))
    regla("C10", "compatibilidad",
          "el problema NO es el esquema de optimización 4.5",
          "el algoritmo genético no se ejecuta (necesita dominio y función objetivo propios)",
          lambda m: _h(m, "tipo") != TIPO_OPTIMIZACION,
          lambda m: _incompatible(m, "genetico", motivo="El genético requiere el esquema de optimización (sección 4.5)."))
    regla("C11", "compatibilidad",
          "no existe camino dirigido del inicio al objetivo",
          "las búsquedas se ejecutan igual y deben reportar 'Sin camino'",
          lambda m: _h(m, "objetivo_alcanzable") is False,
          lambda m: m.justificaciones.append(
              "C11: el objetivo no es alcanzable; cada algoritmo de caminos debe terminar e informar 'Sin camino'."))

    # ------------------------------------------------------------ pertinencia
    regla("P1", "pertinencia",
          "objetivo = menos pasos Y costos unitarios",
          "recomendar BFS; contrastar con DFS por orden y expansión",
          lambda m: _meta(m) == META_POCOS_PASOS and bool(_h(m, "costos_unitarios")) and "bfs" in m.compatibles,
          lambda m: _recomendar(m, ["bfs"], ["dfs"],
                                "P1: BFS explora por niveles y encuentra la ruta con menos aristas; con costos unitarios también es la de menor costo.",
                                "EXP1"))
    regla("P2", "pertinencia",
          "objetivo = menos pasos Y los costos NO son unitarios",
          "recomendar BFS; contrastar con UCS para mostrar que menos pasos no implica menor costo",
          lambda m: _meta(m) == META_POCOS_PASOS and not _h(m, "costos_unitarios") and "bfs" in m.compatibles,
          lambda m: _recomendar(m, ["bfs"], ["dfs", "ucs"],
                                "P2: BFS minimiza aristas, no costo; UCS sirve de contraste porque con pesos distintos la ruta más corta puede ser más cara.",
                                "EXP1"))
    regla("P3", "pertinencia",
          "objetivo = menor costo Y pesos no negativos Y sin heurística usable",
          "recomendar UCS; contrastar con BFS y DFS para ver el efecto de ignorar los pesos",
          lambda m: _meta(m) == META_MENOR_COSTO and "ucs" in m.compatibles and "a_estrella" not in m.compatibles,
          lambda m: _recomendar(m, ["ucs"], ["bfs", "dfs"],
                                "P3: UCS expande el nodo de menor g(n) y es óptimo con costos no negativos; BFS y DFS ignoran los pesos.",
                                "EXP2"))
    regla("P4", "pertinencia",
          "objetivo = menor costo Y pesos no negativos Y heurística admisible",
          "recomendar A*; contrastar con UCS y Greedy; explicar g(n), h(n) y f(n)",
          lambda m: _meta(m) == META_MENOR_COSTO and "a_estrella" in m.compatibles and _h(m, "heuristica_admisible") is True,
          lambda m: _recomendar(m, ["a_estrella"], ["ucs", "greedy"],
                                "P4: A* ordena por f(n) = g(n) + h(n), donde g(n) es el costo acumulado y h(n) la estimación restante. "
                                "Con h admisible (nunca sobreestima) y costos ≥ 0, A* garantiza la ruta de costo mínimo; UCS (h = 0) y Greedy (solo h) sirven de contraste.",
                                "EXP3"))
    regla("P5", "pertinencia",
          "objetivo = menor costo Y la heurística NO es admisible",
          "recomendar UCS; ejecutar A* y Greedy solo como contraste sin garantía de optimalidad",
          lambda m: _meta(m) == META_MENOR_COSTO and "a_estrella" in m.compatibles and _h(m, "heuristica_admisible") is not True,
          lambda m: _recomendar(m, ["ucs"], ["a_estrella", "greedy"],
                                "P5: la heurística sobreestima el costo real, así que A* puede devolver una ruta no óptima; UCS conserva la garantía.",
                                "EXP3"))
    regla("P6", "pertinencia",
          "objetivo = evaluar heurísticas Y Greedy es compatible",
          "recomendar Greedy; contrastar con A* por calidad de ruta y expansiones",
          lambda m: _meta(m) == META_HEURISTICA and "greedy" in m.compatibles,
          lambda m: _recomendar(m, ["greedy"], ["a_estrella"],
                                "P6: Greedy expande primero el menor h(n) e ignora g(n); A* muestra cuánto cambia la ruta al sumar el costo acumulado.",
                                "EXP4"))
    regla("P7", "pertinencia",
          "objetivo = evaluar heurísticas Y NO hay heurística usable",
          "no ejecutar Greedy; proponer BFS/UCS como alternativa válida y pedir h(n)",
          lambda m: _meta(m) == META_HEURISTICA and "greedy" not in m.compatibles and "bfs" in m.compatibles,
          lambda m: _recomendar(m, ["ucs" if "ucs" in m.compatibles else "bfs"], ["bfs", "dfs"],
                                "P7: sin h(n) no se puede evaluar una heurística; se propone la alternativa no informada y se solicita la heurística.",
                                "EXP2" if "ucs" in m.compatibles else "EXP1"))
    regla("P8", "pertinencia",
          "objetivo = comparar estrategias de exploración",
          "recomendar BFS y DFS; añadir UCS si los costos lo permiten",
          lambda m: _meta(m) == META_EXPLORAR and "bfs" in m.compatibles,
          lambda m: _recomendar(m, ["bfs", "dfs"], ["ucs"],
                                "P8: BFS (cola) y DFS (pila) muestran dos órdenes de expansión opuestos sobre la misma entrada.",
                                "EXP1"))
    regla("P9", "pertinencia",
          "objetivo = optimizar Y Hill Climbing es compatible Y el problema es de grafo o laberinto",
          "recomendar Hill Climbing con laterales y reinicios; documentar el alcance (óptimo local)",
          lambda m: _meta(m) == META_OPTIMIZAR and "hc" in m.compatibles and _h(m, "tipo") != TIPO_OPTIMIZACION,
          lambda m: _recomendar(m, ["hc_reinicios"], ["hc", "hc_laterales"],
                                "P9: Hill Climbing solo mira vecinos inmediatos y puede quedar en un óptimo local o meseta; "
                                "los laterales cruzan mesetas y los reinicios prueban otros puntos de partida.",
                                "EXP5"))
    regla("P10", "pertinencia",
          "el problema es de optimización Y Hill Climbing y el genético son compatibles",
          "comparar Hill Climbing y el genético sobre la misma función objetivo",
          lambda m: _h(m, "tipo") == TIPO_OPTIMIZACION and "genetico" in m.compatibles and "hc" in m.compatibles,
          lambda m: _recomendar(m, ["genetico"], ["hc_reinicios", "hc"],
                                "P10: ambos optimizan el mismo paisaje con la misma codificación (posición en el dominio), así que la comparación es válida.",
                                "EXP6"))
    regla("P11", "pertinencia",
          "objetivo = menor costo Y UCS y A* son incompatibles por costos negativos",
          "proponer BFS y DFS como alternativa válida, sin garantía de costo mínimo",
          lambda m: _meta(m) == META_MENOR_COSTO and _h(m, "costos_no_negativos") is False and "bfs" in m.compatibles,
          lambda m: _recomendar(m, ["bfs"], ["dfs"],
                                "P11: con costos negativos ninguna técnica disponible garantiza el costo mínimo; "
                                "BFS y DFS encuentran una ruta válida y se reporta su costo sin afirmar que sea óptimo.",
                                "EXP1"))
    regla("P12", "pertinencia",
          "no se activó ninguna regla de recomendación",
          "no ejecutar y explicar qué dato adicional se necesita",
          lambda m: _sin_recomendacion(m) and bool(_meta(m)),
          lambda m: (_solicitar(m, "Con estos datos no hay técnica pertinente para el objetivo elegido: revisa el objetivo o completa los datos."),
                     m.justificaciones.append("P12: ninguna técnica cumple compatibilidad y pertinencia a la vez.")))
    return reglas


def _motivo_heuristica(m: MemoriaTrabajo) -> str:
    if not _h(m, "heuristica_disponible"):
        return "No hay heurística h(n) y en grafos generales no se inventa."
    if _h(m, "nodos_sin_heuristica"):
        return "Faltan valores de h(n) para: " + ", ".join(_h(m, "nodos_sin_heuristica")) + "."
    if _h(m, "heuristica_objetivo_cero") is False:
        return "h(objetivo) ≠ 0: la heurística corresponde a otro destino."
    return "Falta el objetivo para validar la heurística."


# =========================================================================== catálogo de experimentos
def catalogo_experimentos(m: MemoriaTrabajo, configuracion: Configuracion) -> List[Experimento]:
    """Experimentos posibles; cada uno con pregunta, hipótesis, métricas y condiciones."""
    metricas_busqueda = ["Éxito", "Longitud del camino", "Costo total", "Nodos expandidos", "Tiempo (ms)", "Memoria (KB)"]
    metricas_opt = ["Mejor valor", "Iteraciones/generaciones", "Evaluaciones", "Reinicios", "Tiempo (ms)", "Memoria (KB)"]
    condiciones_ruta = (f"Mismo {'laberinto' if _h(m, 'tipo') == TIPO_LABERINTO else 'grafo'}, inicio "
                        f"{_h(m, 'inicio')}, objetivo {_h(m, 'objetivo')} y orden de vecinos del JSON.")
    admisible = _h(m, "heuristica_admisible") is True
    modo = configuracion.modo_optimizacion
    return [
        Experimento(
            id="EXP1", nombre="Menos pasos: BFS frente a DFS",
            pregunta="¿Qué estrategia encuentra la ruta con menos aristas y cuántos nodos expande cada una?",
            hipotesis="BFS encontrará una ruta con igual o menor número de pasos que DFS.",
            algoritmos=["bfs", "dfs"], alternativas=["ucs"], metricas=metricas_busqueda,
            condiciones=condiciones_ruta, criterio=CRITERIO_POCOS_PASOS, familia=FAMILIA_BUSQUEDA,
            justificacion="BFS usa una cola (por niveles) y DFS una pila (en profundidad): el contraste aísla el efecto del orden de expansión.",
        ),
        Experimento(
            id="EXP2", nombre="Efecto de ignorar los pesos: UCS frente a BFS y DFS",
            pregunta="¿Cuánto cuesta ignorar los pesos de las aristas?",
            hipotesis="UCS obtendrá un costo total menor o igual que BFS y DFS.",
            algoritmos=["ucs", "bfs", "dfs"], alternativas=[], metricas=metricas_busqueda,
            condiciones=condiciones_ruta, criterio=CRITERIO_MENOR_COSTO, familia=FAMILIA_BUSQUEDA,
            justificacion="Los tres reciben los mismos datos; solo UCS ordena la frontera por g(n).",
        ),
        Experimento(
            id="EXP3", nombre="Costo y expansión con heurística: A* frente a UCS y Greedy",
            pregunta="¿La heurística reduce las expansiones sin perder el costo mínimo?",
            hipotesis=("A* obtendrá el mismo costo que UCS expandiendo igual o menos nodos; Greedy puede devolver una ruta más cara."
                       if admisible else
                       "Como h(n) no es admisible, A* podría obtener un costo mayor que UCS; UCS conservará el costo mínimo."),
            algoritmos=["a_estrella", "ucs", "greedy"], alternativas=["bfs"], metricas=metricas_busqueda,
            condiciones=condiciones_ruta + f" Heurística {_h(m, 'heuristica_origen')}.",
            criterio=CRITERIO_MENOR_COSTO, familia=FAMILIA_BUSQUEDA,
            justificacion="UCS equivale a A* con h = 0 y Greedy a usar solo h: el contraste separa el efecto de g(n), h(n) y g(n)+h(n).",
        ),
        Experimento(
            id="EXP4", nombre="Voracidad heurística: Greedy frente a A*",
            pregunta="¿Cuántas expansiones ahorra Greedy y qué calidad de ruta sacrifica?",
            hipotesis="Greedy expandirá igual o menos nodos que A*, con una ruta de costo mayor o igual.",
            algoritmos=["greedy", "a_estrella"], alternativas=["ucs"], metricas=metricas_busqueda,
            condiciones=condiciones_ruta + f" Heurística {_h(m, 'heuristica_origen')}.",
            criterio=CRITERIO_MENOS_EXPANSIONES, familia=FAMILIA_BUSQUEDA,
            justificacion="Ambos usan la misma h(n); solo A* suma el costo acumulado g(n).",
        ),
        Experimento(
            id="EXP5", nombre="Hill Climbing: simple, con laterales y con reinicios",
            pregunta="¿Los movimientos laterales y los reinicios mejoran el valor alcanzado?",
            hipotesis=f"Las variantes con laterales y reinicios alcanzarán un valor igual o mejor ({modo}) que la versión simple, con más evaluaciones.",
            algoritmos=["hc", "hc_laterales", "hc_reinicios"], alternativas=[], metricas=metricas_opt,
            condiciones=f"Misma función de evaluación, estado inicial {_h(m, 'inicio') or 'del dominio'}, modo {modo}, semilla {configuracion.semilla}.",
            criterio=CRITERIO_MEJOR_VALOR, familia=FAMILIA_OPTIMIZACION,
            justificacion="Las tres variantes comparten evaluación y estado inicial; solo cambia la estrategia para escapar de óptimos locales.",
        ),
        Experimento(
            id="EXP6", nombre="Búsqueda local frente a poblacional: Hill Climbing frente al genético",
            pregunta="¿Una población de soluciones encuentra un mejor valor que la búsqueda local?",
            hipotesis=f"El genético alcanzará un valor igual o mejor ({modo}) que Hill Climbing con reinicios, usando más evaluaciones.",
            algoritmos=["genetico", "hc_reinicios", "hc"], alternativas=[], metricas=metricas_opt,
            condiciones=f"Mismo paisaje y codificación (índice del dominio), modo {modo}, semilla {configuracion.semilla}.",
            criterio=CRITERIO_MEJOR_VALOR, familia=FAMILIA_OPTIMIZACION,
            justificacion="Solo se comparan porque optimizan la misma función objetivo con la misma representación.",
        ),
    ]


def _completar_experimentos(m: MemoriaTrabajo, configuracion: Configuracion, reglas: Dict[str, Regla]) -> None:
    """Regla de experimento: conserva los experimentos con al menos dos técnicas compatibles."""
    for experimento in catalogo_experimentos(m, configuracion):
        candidatos = experimento.algoritmos + experimento.alternativas
        experimento.descartados = {
            nombre_visible(a): m.incompatibles[a] for a in candidatos if a in m.incompatibles
        }
        experimento.algoritmos = [a for a in experimento.algoritmos if a in m.compatibles]
        experimento.alternativas = [a for a in experimento.alternativas if a in m.compatibles]
        if len(experimento.algoritmos) < 2 or experimento.algoritmos[0] != _principal(experimento.id):
            continue
        if experimento.familia not in _familias_pertinentes(m):
            continue
        experimento.reglas = [r for r in m.reglas_activadas if reglas[r].tipo == "compatibilidad"
                              and _regla_toca(reglas[r], experimento)]
        if _h(m, "experimento_sugerido") == experimento.id:
            experimento.reglas += [r for r in m.reglas_activadas if reglas[r].tipo == "pertinencia"]
        experimento.datos_requeridos = list(m.solicitudes)
        m.experimentos.append(experimento)


PRINCIPAL = {"EXP1": "bfs", "EXP2": "ucs", "EXP3": "a_estrella", "EXP4": "greedy", "EXP5": "hc", "EXP6": "genetico"}


def _principal(id_experimento: str) -> str:
    return PRINCIPAL[id_experimento]


def _familias_pertinentes(m: MemoriaTrabajo) -> set:
    """La meta del usuario decide si son pertinentes los experimentos de rutas, de optimización o ambos."""
    if _h(m, "tipo") == TIPO_OPTIMIZACION or _meta(m) == META_OPTIMIZAR:
        return {FAMILIA_OPTIMIZACION}
    return {FAMILIA_BUSQUEDA}


def _regla_toca(regla: Regla, experimento: Experimento) -> bool:
    texto = (regla.si + regla.entonces).lower()
    claves = {"bfs": "bfs", "dfs": "dfs", "ucs": "ucs", "greedy": "greedy", "a_estrella": "a*",
              "hc": "hill climbing", "hc_laterales": "hill climbing", "hc_reinicios": "hill climbing", "genetico": "genético"}
    return any(claves[a] in texto for a in experimento.algoritmos)


# =========================================================================== motor
def inferir(hechos: Dict, configuracion: Configuracion) -> PlanEjecucion:
    """Encadenamiento hacia adelante sobre la base de conocimientos."""
    memoria = MemoriaTrabajo(hechos=dict(hechos))
    memoria.hechos["meta"] = configuracion.meta
    reglas = base_de_conocimientos()
    por_id = {r.id: r for r in reglas}

    disparadas = set()
    cambio = True
    while cambio:
        cambio = False
        for regla in reglas:
            if regla.id in disparadas:
                continue
            # Las reglas de pertinencia solo eligen una recomendación.
            if regla.tipo == "pertinencia" and memoria.recomendados and regla.id != "P12":
                continue
            if regla.cuando(memoria):
                regla.accion(memoria)
                disparadas.add(regla.id)
                memoria.reglas_activadas.append(regla.id)
                cambio = True

    _completar_experimentos(memoria, configuracion, por_id)
    sugerido = memoria.hechos.get("experimento_sugerido")
    if sugerido not in {e.id for e in memoria.experimentos}:
        sugerido = memoria.experimentos[0].id if memoria.experimentos else None
    return PlanEjecucion(
        recomendados=memoria.recomendados,
        contrastes=memoria.contrastes,
        compatibles=memoria.compatibles,
        incompatibles=memoria.incompatibles,
        justificaciones=memoria.justificaciones,
        solicitudes=memoria.solicitudes,
        experimentos=memoria.experimentos,
        reglas_activadas=[por_id[r] for r in memoria.reglas_activadas],
        experimento_sugerido=sugerido,
    )
