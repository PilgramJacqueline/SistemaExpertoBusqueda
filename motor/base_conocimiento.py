"""Módulo 4: base de conocimientos, reglas IF-THEN y motor de inferencia."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from .modelos import Experimento, Recomendacion, Regla

# Cada regla se define con una función "when" sobre los hechos deducidos en el módulo 2.
# Las definiciones se construyen en cada llamada para no compartir estado entre ejecuciones.
def _definiciones():
    return [
        (
            "R1",
            "SI faltan datos obligatorios (inicio u objetivo) ENTONCES no ejecutar y solicitarlos",
            "Detener la ejecución y formular preguntas dinámicas; no asumir valores por defecto.",
            "Un sistema experto solo dispara reglas cuando sus condiciones son verificables; "
            "si falta un dato, debe pedirlo en lugar de suponerlo.",
            "Russell & Norvig (2021)",
            lambda h: bool(h.get("datos_faltantes")),
        ),
        (
            "R2",
            "SI hay costos negativos o aristas hacia nodos inexistentes ENTONCES rechazar la entrada",
            "Reportar el error de validación y suspender la ejecución.",
            "La optimalidad de UCS y A* exige costos no negativos y un grafo bien formado.",
            "Cormen et al. (2022); Russell & Norvig (2021)",
            lambda h: not h.get("costos_no_negativos", True),
        ),
        (
            "R3",
            "SI el objetivo es inalcanzable ENTONCES reportar 'Sin camino' y contrastar BFS/DFS/UCS",
            "Ejecutar BFS, DFS y UCS para confirmar la ausencia de ruta; HC reporta su atasco.",
            "BFS explora por niveles y termina en grafos finitos; la falta de ruta es un hecho del grafo.",
            "Moore (1959); Cormen et al. (2022)",
            lambda h: bool(h.get("objetivo_inalcanzable")),
        ),
        (
            "R4",
            "SI la heurística no es admisible y el objetivo es costo mínimo ENTONCES descartar Greedy y A* como garantes",
            "Recomendar UCS y ejecutar Greedy/A* solo como contraste informativo.",
            "Una heurística que sobreestima h*(n) invalida la garantía de optimalidad de A* y puede desviar a Greedy.",
            "Hart et al. (1968); Pearl (1984)",
            lambda h: bool(h.get("heuristica_engannosa")),
        ),
        (
            "R5",
            "SI el objetivo es menor costo, no hay heurística y los costos son no negativos ENTONCES usar UCS",
            "Recomendar UCS; contrastar con BFS y DFS para observar el efecto de ignorar los pesos.",
            "UCS expande el nodo de menor g(n) y es óptima con costos no negativos.",
            "Russell & Norvig (2021); Dijkstra (1959)",
            lambda h: bool(h.get("criterio_usuario") in ("menor_costo", "menos_expansiones", "tiempo"))
            and not h.get("heuristica_disponible")
            and not h.get("objetivo_inalcanzable"),
        ),
        (
            "R6",
            "SI el objetivo es menor costo y existe heurística admisible ENTONCES usar A*",
            "Recomendar A*; contrastar con UCS y Greedy para comparar costo y expansiones.",
            "Con heurística admisible, A* conserva la optimalidad y suele expandir menos nodos que UCS.",
            "Hart et al. (1968); Russell & Norvig (2021)",
            lambda h: bool(h.get("criterio_usuario") in ("menor_costo", "menos_expansiones", "tiempo"))
            and bool(h.get("heuristica_admisible"))
            and not h.get("heuristica_engannosa"),
        ),
        (
            "R7",
            "SI el objetivo es el menor número de pasos y los costos son unitarios ENTONCES usar BFS",
            "Recomendar BFS; contrastar con DFS para observar orden y número de expansiones.",
            "BFS explora por niveles y devuelve la ruta con menos aristas; con costos unitarios esa ruta también es la de menor costo.",
            "Moore (1959); Cormen et al. (2022)",
            lambda h: h.get("criterio_usuario") == "menos_pasos" and bool(h.get("costos_unitarios")),
        ),
        (
            "R8",
            "SI el problema es un laberinto con distancia Manhattan ENTONCES usar A*",
            "Recomendar A*; contrastar con BFS y Greedy sobre la misma matriz.",
            "Manhattan es admisible y consistente en laberintos de cuatro direcciones y costo unitario.",
            "Lee (1961); Russell & Norvig (2021)",
            lambda h: h.get("estructura") == "laberinto" and bool(h.get("heuristica_admisible")),
        ),
        (
            "R9",
            "SI el problema es de optimización local ENTONCES usar Hill Climbing con el algoritmo genético como contraste",
            "Recomendar HC; contrastar con GA con la misma función objetivo y presupuesto de evaluaciones.",
            "HC explora solo vecinos inmediatos y puede detenerse en mínimos locales; GA mantiene una población y reduce ese riesgo sin garantizar el óptimo global.",
            "Selman & Gomes (2006); Mitchell (1998)",
            lambda h: h.get("estructura") == "optimizacion",
        ),
        (
            "R10",
            "SI existe heurística y se prioriza rapidez sin garantía de optimalidad ENTONCES usar Greedy",
            "Recomendar Greedy; contrastar con A* para evaluar la calidad de la ruta.",
            "Greedy expande pocos nodos con una heurística informativa, pero ignora el costo acumulado.",
            "Doran & Michie (1966); Pearl (1984)",
            lambda h: bool(h.get("heuristica_disponible"))
            and h.get("criterio_usuario") == "tiempo"
            and not h.get("objetivo_inalcanzable"),
        ),
    ]


def todas_las_reglas() -> List[Regla]:
    return [Regla(*definicion) for definicion in _definiciones()]


def _seleccionar(hechos: Dict[str, Any]) -> tuple:
    """Devuelve (principal, contrastes, hipótesis, justificación)."""
    criterio = hechos.get("criterio_usuario")
    if hechos.get("datos_faltantes"):
        return ("Ninguno", [], "El sistema no ejecutará hasta recibir los datos faltantes.",
                "R1: las reglas requieren hechos verificables antes de dispararse.")
    if not hechos.get("costos_no_negativos", True):
        return ("Ninguno", [], "La entrada será rechazada por costos negativos.",
                "R2: la optimalidad depende de costos no negativos.")
    if hechos.get("objetivo_inalcanzable"):
        return ("BFS", ["DFS", "UCS"],
                "BFS, DFS y UCS terminarán sin ruta y HC reportará el nodo de atasco.",
                "R3: el grafo no contiene un camino dirigido hacia la meta.")
    if hechos.get("estructura") == "optimizacion":
        return ("HC", ["GA"],
                "GA obtendrá un valor objetivo igual o mejor que HC con el mismo presupuesto de evaluaciones, "
                "aunque ninguno garantiza el óptimo global.",
                "R9: HC es una búsqueda local; GA explora desde varios puntos de la población.")
    if hechos.get("heuristica_engannosa"):
        return ("UCS", ["BFS", "Greedy", "A*"],
                "UCS obtendrá el menor costo; Greedy y HC seguirán la heurística engañosa hacia rutas caras.",
                "R4: la heurística sobreestima y no puede garantizar optimalidad.")
    if hechos.get("estructura") == "laberinto" and hechos.get("heuristica_admisible"):
        return ("A*", ["BFS", "Greedy", "UCS"],
                "A* obtendrá el mismo costo óptimo que UCS pero expandirá menos nodos; BFS dará menos pasos.",
                "R8: Manhattan es admisible y consistente en el laberinto.")
    if hechos.get("heuristica_admisible") and criterio in ("menor_costo", "menos_expansiones", "tiempo", None):
        return ("A*", ["UCS", "Greedy"],
                "A* y UCS obtendrán el mismo costo mínimo, pero A* expandirá igual o menos nodos.",
                "R6: heurística admisible y costos no negativos.")
    if criterio == "menos_pasos" and hechos.get("costos_unitarios"):
        return ("BFS", ["DFS"],
                "BFS obtendrá la ruta con menos aristas; DFS podrá devolver una ruta más larga.",
                "R7: exploración por niveles con costos unitarios.")
    if not hechos.get("heuristica_disponible"):
        return ("UCS", ["BFS", "DFS"],
                "UCS obtendrá el menor costo; BFS el menor número de pasos y Greedy/A*/HC se omitirán.",
                "R5: sin heurística, UCS es la única opción óptima por costo.")
    return ("Greedy", ["A*"],
            "Greedy expandirá menos nodos que A*, pero A* obtendrá una ruta de costo menor o igual.",
            "R10: rapidez sin garantía de optimalidad.")


def _disenar_experimentos(principal: str, contrastes: List[str], hechos: Dict[str, Any], hipotesis: str) -> List[Experimento]:
    experimentos: List[Experimento] = []
    criterio = hechos.get("criterio_usuario") or "menor_costo"

    if hechos.get("datos_faltantes") or not hechos.get("costos_no_negativos", True):
        experimentos.append(Experimento(
            id="E0", nombre="Validación de entradas", objetivo="Comprobar que el sistema rechaza datos incompletos o inválidos.",
            algoritmos=[], criterio="validación", hipotesis="El sistema no ejecutará ningún algoritmo y reportará los errores.",
            justificacion="La inferencia solo opera sobre hechos válidos (R1, R2).",
        ))
        return experimentos

    plan = list(dict.fromkeys([principal] + contrastes))
    experimentos.append(Experimento(
        id="E1", nombre="Selección guiada por reglas", objetivo="Evaluar la recomendación frente a sus algoritmos de contraste sobre una misma entrada.",
        algoritmos=plan, criterio=criterio, hipotesis=hipotesis,
        justificacion="Todos los algoritmos reciben exactamente el mismo JSON, inicio y objetivo; solo cambia la regla de selección.",
    ))

    experimentos.append(Experimento(
        id="E2", nombre="Efecto de la información heurística", objetivo="Comparar el esfuerzo de búsqueda con y sin uso de heurística.",
        algoritmos=["BFS", "UCS", "Greedy", "A*", "HC"], criterio="menor_costo",
        hipotesis="Si la heurística es admisible, A* iguala el costo de UCS con menos expansiones; si no lo es, UCS conserva la optimalidad.",
        justificacion="Se aísla el efecto de g(n), h(n) y f(n) manteniendo fijas las demás condiciones (Hart et al., 1968).",
    ))

    experimentos.append(Experimento(
        id="E3", nombre="Optimización local con presupuesto igualado", objetivo="Contrastar una búsqueda local frente a una metaheurística poblacional.",
        algoritmos=["HC", "GA"], criterio="optimizacion",
        hipotesis="Con el mismo presupuesto de evaluaciones, GA no será peor que HC en promedio, sin garantizar el óptimo global.",
        justificacion="HC y GA optimizan la misma función sobre los mismos estados; se fijan semilla y evaluaciones para la reproducibilidad.",
    ))
    return experimentos


def inferir(hechos: Dict[str, Any]) -> Recomendacion:
    """Aplica encadenamiento hacia adelante y devuelve el plan justificado."""
    contexto = dict(hechos)
    contexto.setdefault("criterio_usuario", None)
    contexto.setdefault("datos_faltantes", [])

    activadas: List[Regla] = []
    for regla in todas_las_reglas():
        try:
            es_activada = bool(regla.when(contexto))
        except Exception:
            es_activada = False
        if es_activada:
            regla.activada = True
            activadas.append(regla)

    principal, contrastes, hipotesis, justificacion = _seleccionar(contexto)
    return Recomendacion(
        principal=principal,
        contrastes=contrastes,
        criterio=contexto.get("criterio_usuario") or "menor_costo",
        hipotesis=hipotesis,
        justificacion=justificacion,
        reglas_activadas=activadas,
        experimentos=_disenar_experimentos(principal, contrastes, contexto, hipotesis),
        datos_insuficientes=bool(contexto.get("datos_faltantes")),
    )
