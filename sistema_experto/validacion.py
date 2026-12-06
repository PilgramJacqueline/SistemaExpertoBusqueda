"""Módulo 2: identificación del formato, validación y deducción de hechos.

Formatos aceptados (manual, sección 4):

* 4.1 Grafo o árbol sin costos: ``{"A": ["B", "C"], ...}``
* 4.2 Grafo ponderado: ``{"A": {"B": 2, "C": 4}, ...}``
* 4.3 Laberinto: ``{"laberinto": [[0, 1], ...]}``
* 4.4 Grafo con heurística: ``{"grafo": {"S": [["A", 2], ...]}, "heuristica": {...}}``
* 4.5 Optimización: ``{"tipo": "optimizacion", "dominio": {...}, "valores_objetivo": [...]}``

Las listas de adyacencia 4.1 y 4.2 también pueden ir dentro de ``"grafo"``
junto con ``inicio``, ``objetivo``, ``dirigido``, ``heuristica`` o
``evaluacion`` (valor f(x) de cada nodo para Hill Climbing).
"""

from __future__ import annotations

import heapq
import math
from collections import deque
from typing import Any, Dict, List, Optional, Set, Tuple

from .modelos import (
    TIPO_GRAFO,
    TIPO_LABERINTO,
    TIPO_OPTIMIZACION,
    Adyacencia,
    Problema,
    Validacion,
)

FORMATO_LISTA_SIMPLE = "lista de adyacencia sin costos (4.1)"
FORMATO_LISTA_PONDERADA = "lista de adyacencia ponderada (4.2)"
FORMATO_PARES = "lista de pares (vecino, costo) (4.4)"
FORMATO_LABERINTO = "matriz de laberinto (4.3)"
FORMATO_PAISAJE = "esquema de optimización (4.5)"

CLAVES_GRAFO = {"grafo", "heuristica", "evaluacion", "inicio", "objetivo", "dirigido", "nombre", "descripcion"}
CLAVES_LABERINTO = {"laberinto", "inicio", "objetivo", "movimientos", "costo_movimiento", "nombre", "descripcion"}
CLAVES_OPTIMIZACION = {"tipo", "problema", "dominio", "valores_objetivo", "nombre", "descripcion"}

DESPLAZAMIENTOS_4 = [(-1, 0, "arriba"), (1, 0, "abajo"), (0, -1, "izquierda"), (0, 1, "derecha")]
DESPLAZAMIENTOS_8 = DESPLAZAMIENTOS_4 + [
    (-1, -1, "arriba-izquierda"), (-1, 1, "arriba-derecha"),
    (1, -1, "abajo-izquierda"), (1, 1, "abajo-derecha"),
]


class ErrorFormato(Exception):
    """Error de estructura que impide interpretar el JSON."""


# =========================================================================== utilidades
def es_numero(valor: Any) -> bool:
    """True si el valor es int o float finito (los booleanos no cuentan)."""
    return isinstance(valor, (int, float)) and not isinstance(valor, bool) and math.isfinite(valor)


def nodo_celda(fila: int, columna: int) -> str:
    """Nombre del nodo que representa una celda del laberinto."""
    return f"({fila},{columna})"


def celda_nodo(nodo: str) -> Tuple[int, int]:
    """Coordenadas (fila, columna) de un nodo de laberinto."""
    fila, columna = nodo.strip("()").split(",")
    return int(fila), int(columna)


# =========================================================================== detección
def detectar_formato(contenido: Dict[str, Any]) -> str:
    """Identifica cuál de los formatos del manual contiene el JSON."""
    if "laberinto" in contenido:
        return FORMATO_LABERINTO
    if str(contenido.get("tipo", "")).lower() == "optimizacion" or "valores_objetivo" in contenido:
        return FORMATO_PAISAJE
    adyacencia = contenido.get("grafo", contenido)
    if not isinstance(adyacencia, dict) or not adyacencia:
        raise ErrorFormato("No se reconoce el formato: se esperaba un grafo, un laberinto o un esquema de optimización.")
    return _formato_adyacencia(adyacencia)


def _formato_adyacencia(adyacencia: Dict[str, Any]) -> str:
    """Determina si la lista de adyacencia es simple, ponderada o de pares."""
    formatos: Set[str] = set()
    for nodo, vecinos in adyacencia.items():
        if isinstance(vecinos, dict):
            formatos.add(FORMATO_LISTA_PONDERADA)
        elif isinstance(vecinos, list):
            if not vecinos:
                continue
            if all(isinstance(v, str) for v in vecinos):
                formatos.add(FORMATO_LISTA_SIMPLE)
            elif all(isinstance(v, list) for v in vecinos):
                formatos.add(FORMATO_PARES)
            else:
                raise ErrorFormato(
                    f"Los vecinos de '{nodo}' mezclan formatos: usa solo nombres (\"B\") o solo pares ([\"B\", 2])."
                )
        else:
            raise ErrorFormato(
                f"Los vecinos de '{nodo}' deben ser una lista o un diccionario, no {type(vecinos).__name__}."
            )
    if len(formatos) > 1:
        raise ErrorFormato("El grafo mezcla nodos con y sin costos; todos los nodos deben usar el mismo formato.")
    return formatos.pop() if formatos else FORMATO_LISTA_SIMPLE


# =========================================================================== normalización
def _leer_adyacencia(adyacencia: Dict[str, Any], formato: str, errores: List[str]) -> Adyacencia:
    """Convierte cualquier lista de adyacencia al formato interno {nodo: [(vecino, costo)]}."""
    resultado: Adyacencia = {}
    for nodo, vecinos in adyacencia.items():
        aristas: List[Tuple[str, float]] = []
        if formato == FORMATO_LISTA_PONDERADA:
            elementos = list(vecinos.items())
        elif formato == FORMATO_PARES:
            elementos = []
            for par in vecinos:
                if len(par) != 2 or not isinstance(par[0], str):
                    errores.append(f"Arista inválida en '{nodo}': {par}. Cada par debe ser [\"vecino\", costo].")
                    continue
                elementos.append((par[0], par[1]))
        else:
            elementos = [(v, 1.0) for v in vecinos]

        vistos: Set[str] = set()
        for vecino, costo in elementos:
            if not es_numero(costo):
                errores.append(f"El costo de {nodo}→{vecino} debe ser un número; se recibió {costo!r}.")
                continue
            if vecino in vistos:
                errores.append(f"La arista {nodo}→{vecino} está repetida.")
                continue
            vistos.add(vecino)
            aristas.append((str(vecino), float(costo)))
        resultado[str(nodo)] = aristas
    return resultado


def _leer_diccionario_numerico(nombre: str, valores: Any, nodos: Set[str], errores: List[str]) -> Dict[str, float]:
    """Valida un diccionario nodo→número (heurística o evaluación)."""
    if not isinstance(valores, dict):
        errores.append(f"El campo '{nombre}' debe ser un diccionario {{nodo: valor}}.")
        return {}
    resultado: Dict[str, float] = {}
    for nodo, valor in valores.items():
        if nodo not in nodos:
            errores.append(f"'{nombre}' menciona el nodo '{nodo}', que no existe en el grafo.")
        elif not es_numero(valor):
            errores.append(f"El valor de '{nombre}' para '{nodo}' debe ser un número; se recibió {valor!r}.")
        else:
            resultado[nodo] = float(valor)
    return resultado


def _problema_grafo(contenido: Dict[str, Any], formato: str, errores: List[str], advertencias: List[str]) -> Problema:
    envuelto = "grafo" in contenido
    crudo = contenido["grafo"] if envuelto else contenido
    if envuelto:
        _advertir_claves(contenido, CLAVES_GRAFO, advertencias)

    adyacencia = _leer_adyacencia(crudo, formato, errores)
    nodos = set(adyacencia)
    for origen, aristas in adyacencia.items():
        for destino, _ in aristas:
            if destino not in nodos:
                errores.append(
                    f"El nodo '{destino}' aparece como vecino de '{origen}' pero no está declarado. "
                    f"Agrega \"{destino}\": [] al grafo."
                )
            if destino == origen:
                advertencias.append(f"El nodo '{origen}' tiene un lazo hacia sí mismo.")

    problema = Problema(
        tipo=TIPO_GRAFO,
        formato=formato,
        nombre=str(contenido.get("nombre", "Grafo")) if envuelto else "Grafo",
        adyacencia=adyacencia,
        costos_explicitos=formato != FORMATO_LISTA_SIMPLE,
    )
    if envuelto:
        if "heuristica" in contenido:
            problema.heuristica = _leer_diccionario_numerico("heuristica", contenido["heuristica"], nodos, errores)
        if "evaluacion" in contenido:
            problema.evaluacion_nodos = _leer_diccionario_numerico("evaluacion", contenido["evaluacion"], nodos, errores)
        for campo in ("inicio", "objetivo"):
            valor = contenido.get(campo)
            if valor is None:
                continue
            if str(valor) not in nodos:
                errores.append(f"El {campo} '{valor}' no existe en el grafo.")
            else:
                setattr(problema, campo, str(valor))
        if "dirigido" in contenido:
            if isinstance(contenido["dirigido"], bool):
                problema.dirigido = contenido["dirigido"]
            else:
                errores.append("El campo 'dirigido' debe ser true o false.")
    for nodo, valor in problema.heuristica.items():
        if valor < 0:
            errores.append(f"La heurística de '{nodo}' es negativa ({valor}); h(n) debe ser ≥ 0.")
    return problema


def _problema_laberinto(contenido: Dict[str, Any], errores: List[str], advertencias: List[str]) -> Problema:
    _advertir_claves(contenido, CLAVES_LABERINTO, advertencias)
    matriz = contenido["laberinto"]
    if not isinstance(matriz, list) or not matriz or not all(isinstance(f, list) for f in matriz):
        raise ErrorFormato("'laberinto' debe ser una lista de filas, y cada fila una lista de 0 y 1.")
    ancho = len(matriz[0])
    for i, fila in enumerate(matriz):
        if len(fila) != ancho:
            errores.append(f"La fila {i} tiene {len(fila)} columnas y la fila 0 tiene {ancho}: el laberinto es irregular.")
        for j, celda in enumerate(fila):
            if isinstance(celda, bool) or celda not in (0, 1):
                errores.append(f"La celda ({i},{j}) vale {celda!r}; solo se permiten 0 (libre) y 1 (obstáculo).")
    if not any(celda == 0 for fila in matriz for celda in fila):
        errores.append("El laberinto no tiene celdas libres.")

    problema = Problema(
        tipo=TIPO_LABERINTO,
        formato=FORMATO_LABERINTO,
        nombre=str(contenido.get("nombre", "Laberinto")),
        matriz=[list(f) for f in matriz],
        costos_explicitos=False,
    )
    movimientos = contenido.get("movimientos", 4)
    if movimientos not in (4, 8):
        errores.append("'movimientos' debe ser 4 u 8.")
    else:
        problema.movimientos = movimientos
    costo = contenido.get("costo_movimiento", 1)
    if not es_numero(costo) or costo <= 0:
        errores.append("'costo_movimiento' debe ser un número mayor que 0.")
    else:
        problema.costo_movimiento = float(costo)
        problema.costos_explicitos = "costo_movimiento" in contenido

    if errores:
        return problema
    for campo in ("inicio", "objetivo"):
        if campo in contenido:
            mensaje = validar_celda(problema, contenido[campo])
            if mensaje:
                errores.append(f"El {campo} del laberinto no es válido: {mensaje}")
            else:
                setattr(problema, campo, nodo_celda(*contenido[campo]))
    construir_grafo_laberinto(problema)
    return problema


def _problema_paisaje(contenido: Dict[str, Any], errores: List[str], advertencias: List[str]) -> Problema:
    _advertir_claves(contenido, CLAVES_OPTIMIZACION, advertencias)
    dominio = contenido.get("dominio")
    valores = contenido.get("valores_objetivo")
    problema = Problema(tipo=TIPO_OPTIMIZACION, formato=FORMATO_PAISAJE,
                        nombre=str(contenido.get("nombre", contenido.get("problema", "Paisaje discreto"))))
    if not isinstance(dominio, dict) or not all(es_numero(dominio.get(k)) for k in ("min", "max", "paso")):
        errores.append("'dominio' debe tener los números min, max y paso.")
        return problema
    if dominio["paso"] <= 0 or dominio["max"] < dominio["min"]:
        errores.append("El dominio requiere paso > 0 y max ≥ min.")
        return problema
    if not isinstance(valores, list) or not valores or not all(es_numero(v) for v in valores):
        errores.append("'valores_objetivo' debe ser una lista de números.")
        return problema
    puntos = int(round((dominio["max"] - dominio["min"]) / dominio["paso"])) + 1
    if len(valores) != puntos:
        errores.append(
            f"El dominio tiene {puntos} puntos ({dominio['min']} a {dominio['max']} con paso {dominio['paso']}) "
            f"pero 'valores_objetivo' tiene {len(valores)} valores."
        )
        return problema
    problema.dominio = {k: float(dominio[k]) for k in ("min", "max", "paso")}
    problema.valores_objetivo = [float(v) for v in valores]
    return problema


def _advertir_claves(contenido: Dict[str, Any], permitidas: Set[str], advertencias: List[str]) -> None:
    desconocidas = sorted(set(contenido) - permitidas)
    if desconocidas:
        advertencias.append(f"Se ignoran los campos desconocidos: {', '.join(desconocidas)}.")


# =========================================================================== laberinto
def validar_celda(problema: Problema, celda: Any) -> Optional[str]:
    """Devuelve un mensaje de error si la celda no es una coordenada libre del laberinto."""
    if not isinstance(celda, (list, tuple)) or len(celda) != 2 or not all(
        isinstance(v, int) and not isinstance(v, bool) for v in celda
    ):
        return "debe ser [fila, columna] con números enteros."
    fila, columna = celda
    if not (0 <= fila < len(problema.matriz) and 0 <= columna < len(problema.matriz[0])):
        return f"({fila},{columna}) está fuera del laberinto."
    if problema.matriz[fila][columna] == 1:
        return f"({fila},{columna}) es una pared."
    return None


def construir_grafo_laberinto(problema: Problema) -> None:
    """Convierte la matriz en grafo según los movimientos y su costo.

    El orden de vecinos es arriba, abajo, izquierda, derecha (y diagonales
    si se permiten ocho movimientos). Si hay objetivo, calcula la heurística:
    Manhattan con cuatro movimientos y Chebyshev con ocho.
    """
    desplazamientos = DESPLAZAMIENTOS_8 if problema.movimientos == 8 else DESPLAZAMIENTOS_4
    filas, columnas = len(problema.matriz), len(problema.matriz[0])
    adyacencia: Adyacencia = {}
    for i in range(filas):
        for j in range(columnas):
            if problema.matriz[i][j] == 1:
                continue
            vecinos = []
            for di, dj, _ in desplazamientos:
                ni, nj = i + di, j + dj
                if 0 <= ni < filas and 0 <= nj < columnas and problema.matriz[ni][nj] == 0:
                    vecinos.append((nodo_celda(ni, nj), problema.costo_movimiento))
            adyacencia[nodo_celda(i, j)] = vecinos
    problema.adyacencia = adyacencia
    problema.dirigido = False
    problema.heuristica = {}
    if problema.objetivo:
        fo, co = celda_nodo(problema.objetivo)
        for nodo in adyacencia:
            f, c = celda_nodo(nodo)
            if problema.movimientos == 4:
                distancia = abs(f - fo) + abs(c - co)
            else:
                distancia = max(abs(f - fo), abs(c - co))
            problema.heuristica[nodo] = distancia * problema.costo_movimiento


# =========================================================================== dirección
def aplicar_interpretacion_no_dirigida(problema: Problema) -> List[str]:
    """Agrega las aristas inversas que falten para tratar el grafo como no dirigido."""
    agregadas = []
    for origen, aristas in list(problema.adyacencia.items()):
        for destino, costo in aristas:
            if problema.costo_arista(destino, origen) is None and destino in problema.adyacencia:
                problema.adyacencia[destino].append((origen, costo))
                agregadas.append(f"{destino}→{origen}")
    return agregadas


def _reciprocidad(problema: Problema) -> str:
    """'total' si cada arista tiene su inversa con el mismo costo, 'parcial' o 'nula'."""
    total = reciprocas = 0
    for origen, aristas in problema.adyacencia.items():
        for destino, costo in aristas:
            total += 1
            if problema.costo_arista(destino, origen) == costo:
                reciprocas += 1
    if total == 0 or reciprocas == 0:
        return "nula"
    return "total" if reciprocas == total else "parcial"


# =========================================================================== estructura
def _aristas_no_dirigidas(problema: Problema) -> Set[Tuple[str, str]]:
    return {tuple(sorted((o, d))) for o, aristas in problema.adyacencia.items() for d, _ in aristas if o != d}


def _componentes_conexas(problema: Problema) -> int:
    vecinos: Dict[str, Set[str]] = {n: set() for n in problema.adyacencia}
    for a, b in _aristas_no_dirigidas(problema):
        vecinos[a].add(b)
        vecinos[b].add(a)
    vistos: Set[str] = set()
    componentes = 0
    for nodo in vecinos:
        if nodo in vistos:
            continue
        componentes += 1
        pila = [nodo]
        while pila:
            actual = pila.pop()
            if actual in vistos:
                continue
            vistos.add(actual)
            pila.extend(vecinos[actual] - vistos)
    return componentes


def _es_arbol_no_dirigido(problema: Problema) -> bool:
    """Conexo y sin ciclos en la interpretación no dirigida (|E| = |V| − 1)."""
    aristas = _aristas_no_dirigidas(problema)
    lazos = any(o == d for o, ar in problema.adyacencia.items() for d, _ in ar)
    return not lazos and _componentes_conexas(problema) == 1 and len(aristas) == len(problema.adyacencia) - 1


def _arbol_dirigido(problema: Problema) -> Tuple[bool, Optional[str]]:
    """Comprueba raíz única y que cada nodo (salvo la raíz) tenga un solo padre."""
    grados: Dict[str, int] = {n: 0 for n in problema.adyacencia}
    for aristas in problema.adyacencia.values():
        for destino, _ in aristas:
            if destino in grados:
                grados[destino] += 1
    raices = [n for n, g in grados.items() if g == 0]
    if len(raices) != 1 or any(g > 1 for g in grados.values()):
        return False, raices[0] if len(raices) == 1 else None
    alcanzados = alcanzables(problema, raices[0])
    return len(alcanzados) == len(problema.adyacencia), raices[0]


def _tiene_ciclo_dirigido(problema: Problema) -> bool:
    estado: Dict[str, int] = {n: 0 for n in problema.adyacencia}  # 0 sin ver, 1 en pila, 2 terminado
    for raiz in problema.adyacencia:
        if estado[raiz]:
            continue
        pila: List[Tuple[str, int]] = [(raiz, 0)]
        estado[raiz] = 1
        while pila:
            nodo, indice = pila[-1]
            vecinos = problema.vecinos(nodo)
            if indice < len(vecinos):
                pila[-1] = (nodo, indice + 1)
                destino = vecinos[indice][0]
                if estado.get(destino) == 1:
                    return True
                if estado.get(destino) == 0:
                    estado[destino] = 1
                    pila.append((destino, 0))
            else:
                estado[nodo] = 2
                pila.pop()
    return False


def alcanzables(problema: Problema, inicio: str) -> Set[str]:
    """Nodos alcanzables desde ``inicio`` respetando la dirección de las aristas."""
    vistos = {inicio}
    cola = deque([inicio])
    while cola:
        actual = cola.popleft()
        for destino, _ in problema.vecinos(actual):
            if destino not in vistos:
                vistos.add(destino)
                cola.append(destino)
    return vistos


def costos_reales_hasta(problema: Problema, objetivo: str) -> Dict[str, float]:
    """h*(n): costo mínimo real de cada nodo al objetivo (Dijkstra sobre el grafo inverso)."""
    inverso: Dict[str, List[Tuple[str, float]]] = {n: [] for n in problema.adyacencia}
    for origen, aristas in problema.adyacencia.items():
        for destino, costo in aristas:
            inverso.setdefault(destino, []).append((origen, costo))
    distancias = {objetivo: 0.0}
    cola = [(0.0, objetivo)]
    while cola:
        distancia, actual = heapq.heappop(cola)
        if distancia > distancias.get(actual, math.inf):
            continue
        for anterior, costo in inverso.get(actual, []):
            nueva = distancia + costo
            if nueva < distancias.get(anterior, math.inf):
                distancias[anterior] = nueva
                heapq.heappush(cola, (nueva, anterior))
    return distancias


# =========================================================================== hechos
def calcular_hechos(problema: Problema) -> Dict[str, Any]:
    """Deduce los hechos que usará la base de conocimientos.

    Se vuelve a llamar después del módulo 3, porque el inicio, el objetivo o
    la dirección pueden venir de las respuestas del usuario.
    """
    hechos: Dict[str, Any] = {
        "tipo": problema.tipo,
        "formato": problema.formato,
        "inicio": problema.inicio,
        "objetivo": problema.objetivo,
    }
    if problema.tipo == TIPO_OPTIMIZACION:
        hechos.update({
            "puntos_dominio": len(problema.valores_objetivo),
            "dominio": f"[{problema.dominio['min']:g}, {problema.dominio['max']:g}] paso {problema.dominio['paso']:g}",
            "evaluacion_disponible": True,
            "fuente_evaluacion": "valores_objetivo",
        })
        return hechos

    costos = [c for aristas in problema.adyacencia.values() for _, c in aristas]
    negativos = [
        f"{o}→{d} ({c:g})" for o, aristas in problema.adyacencia.items() for d, c in aristas if c < 0
    ]
    reciprocidad = _reciprocidad(problema)
    if problema.tipo == TIPO_LABERINTO:
        dirigido_detectado: Optional[bool] = False
    elif reciprocidad == "total":
        dirigido_detectado = None  # compatible con no dirigido, pero no se puede confirmar la intención
    else:
        dirigido_detectado = True
    dirigido = problema.dirigido if problema.dirigido is not None else dirigido_detectado

    arbol_dirigido, raiz = _arbol_dirigido(problema)
    hechos.update({
        "num_nodos": len(problema.adyacencia),
        "num_aristas": len(costos),
        "costos_explicitos": problema.costos_explicitos,
        "costos_unitarios": bool(costos) and len(set(costos)) == 1,
        "costos_no_negativos": not negativos,
        "aristas_negativas": negativos,
        "reciprocidad": reciprocidad,
        "dirigido_detectado": dirigido_detectado,
        "dirigido": dirigido,
        "direccion_declarada": problema.dirigido is not None,
        "es_arbol_no_dirigido": problema.tipo == TIPO_GRAFO and _es_arbol_no_dirigido(problema),
        "es_arbol_dirigido": problema.tipo == TIPO_GRAFO and arbol_dirigido,
        "raiz": raiz if arbol_dirigido else None,
        "ciclo_dirigido": _tiene_ciclo_dirigido(problema) if dirigido else None,
        "conexo": _componentes_conexas(problema) == 1,
        "evaluacion_nodos_disponible": bool(problema.evaluacion_nodos)
        and len(problema.evaluacion_nodos) == len(problema.adyacencia),
        "evaluacion_aristas_disponible": problema.costos_explicitos and problema.tipo == TIPO_GRAFO,
    })
    if dirigido is True:
        hechos["estructura"] = "árbol dirigido" if arbol_dirigido else "grafo dirigido"
    elif dirigido is False:
        hechos["estructura"] = "árbol no dirigido" if hechos["es_arbol_no_dirigido"] else (
            "laberinto" if problema.tipo == TIPO_LABERINTO else "grafo no dirigido")
    else:
        hechos["estructura"] = "árbol (dirección por confirmar)" if hechos["es_arbol_no_dirigido"] else (
            "grafo (dirección por confirmar)")
    hechos["evaluacion_disponible"] = (
        hechos["evaluacion_nodos_disponible"] or hechos["evaluacion_aristas_disponible"]
        or problema.tipo == TIPO_LABERINTO
    )

    # Alcanzabilidad
    if problema.inicio and problema.objetivo:
        hechos["objetivo_alcanzable"] = problema.objetivo in alcanzables(problema, problema.inicio)
    else:
        hechos["objetivo_alcanzable"] = None

    # Heurística
    sin_h = [n for n in problema.adyacencia if n not in problema.heuristica]
    hechos.update({
        "heuristica_disponible": bool(problema.heuristica),
        "heuristica_completa": bool(problema.heuristica) and not sin_h,
        "nodos_sin_heuristica": sin_h if problema.heuristica else [],
        "heuristica_origen": (
            ("Manhattan" if problema.movimientos == 4 else "Chebyshev") if problema.tipo == TIPO_LABERINTO
            else ("declarada en el JSON" if problema.heuristica else "no disponible")
        ),
        "heuristica_objetivo_cero": None,
        "heuristica_admisible": None,
        "heuristica_consistente": None,
    })
    if problema.heuristica and problema.objetivo:
        hechos["heuristica_objetivo_cero"] = problema.heuristica.get(problema.objetivo) == 0
        if not negativos and hechos["heuristica_completa"]:
            reales = costos_reales_hasta(problema, problema.objetivo)
            hechos["heuristica_admisible"] = all(
                problema.heuristica[n] <= reales.get(n, math.inf) + 1e-9 for n in problema.adyacencia
            )
            hechos["heuristica_consistente"] = all(
                problema.heuristica[o] <= c + problema.heuristica[d] + 1e-9
                for o, aristas in problema.adyacencia.items() for d, c in aristas
            )
    hechos["heuristica_usable"] = bool(
        hechos["heuristica_completa"] and hechos["heuristica_objetivo_cero"]
    )
    return hechos


def advertencias_de_hechos(hechos: Dict[str, Any]) -> List[str]:
    """Mensajes informativos derivados de los hechos (no impiden continuar)."""
    avisos: List[str] = []
    if hechos.get("tipo") == TIPO_OPTIMIZACION:
        return avisos
    if not hechos.get("costos_explicitos") and hechos.get("tipo") == TIPO_GRAFO:
        avisos.append("El grafo no declara costos: si se ejecuta UCS, cada arista tendrá costo unitario 1.")
    if hechos.get("aristas_negativas"):
        avisos.append(
            "Hay costos negativos (" + ", ".join(hechos["aristas_negativas"])
            + "): UCS y A* no pueden ejecutarse con estos datos."
        )
    if hechos.get("dirigido_detectado") is None and not hechos.get("direccion_declarada"):
        avisos.append("Todas las conexiones son recíprocas: el grafo es compatible con uno no dirigido, "
                      "pero el formato no confirma la intención. Se preguntará en el módulo 3.")
    if hechos.get("reciprocidad") == "parcial" and hechos.get("dirigido") is not False:
        avisos.append("Algunas conexiones no tienen su inversa: el grafo se interpreta como dirigido.")
    if hechos.get("ciclo_dirigido"):
        avisos.append("El grafo dirigido contiene al menos un ciclo: los algoritmos controlan los nodos visitados.")
    if not hechos.get("conexo"):
        avisos.append("El grafo no es conexo: hay nodos que no se pueden alcanzar entre sí.")
    if hechos.get("objetivo_alcanzable") is False:
        avisos.append(f"No existe camino de '{hechos['inicio']}' a '{hechos['objetivo']}'.")
    if hechos.get("nodos_sin_heuristica"):
        avisos.append("Faltan valores de heurística para: " + ", ".join(hechos["nodos_sin_heuristica"]) + ".")
    if hechos.get("heuristica_objetivo_cero") is False:
        avisos.append("h(objetivo) ≠ 0: la heurística no corresponde al objetivo elegido. Greedy y A* no se ejecutarán.")
    if hechos.get("heuristica_admisible") is False:
        avisos.append("La heurística sobreestima el costo real en algún nodo: no es admisible y A* pierde la garantía de optimalidad.")
    elif hechos.get("heuristica_admisible") and hechos.get("heuristica_consistente") is False:
        avisos.append("La heurística es admisible pero no consistente: A* puede reabrir nodos.")
    return avisos


# =========================================================================== punto de entrada
def analizar(contenido: Dict[str, Any]) -> Validacion:
    """Clasifica, valida y normaliza el JSON. Nunca lanza excepciones."""
    errores: List[str] = []
    advertencias: List[str] = []
    try:
        formato = detectar_formato(contenido)
        if formato == FORMATO_LABERINTO:
            problema = _problema_laberinto(contenido, errores, advertencias)
        elif formato == FORMATO_PAISAJE:
            problema = _problema_paisaje(contenido, errores, advertencias)
        else:
            problema = _problema_grafo(contenido, formato, errores, advertencias)
    except ErrorFormato as error:
        return Validacion(valido=False, errores=[str(error)])
    except (TypeError, AttributeError, ValueError) as error:
        return Validacion(valido=False, errores=[f"Estructura no válida: {error}"])

    if errores:
        return Validacion(valido=False, problema=problema, errores=errores, advertencias=advertencias,
                          hechos={"tipo": problema.tipo, "formato": problema.formato})
    hechos = calcular_hechos(problema)
    advertencias.extend(advertencias_de_hechos(hechos))
    return Validacion(valido=True, problema=problema, advertencias=advertencias, hechos=hechos)
