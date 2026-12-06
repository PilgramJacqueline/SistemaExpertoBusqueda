"""Contenido del reporte técnico de la app FastAPI (rama feat/b-ui).

La evidencia se toma de evidencias.json, generado por preparar_evidencias.py a
partir de los resultados de scripts/ejecutar_experimentos.py de la aplicación.
"""

from __future__ import annotations

import json
from typing import Any, Dict, List

Bloque = Dict[str, Any]


def construir(evidencia: Dict[str, Any]) -> List[Bloque]:
    bloques: List[Bloque] = []
    numero_tabla = 0
    numero_figura = 0

    def h1(texto: str) -> None:
        bloques.append({"tipo": "h1", "texto": texto})

    def h2(texto: str) -> None:
        bloques.append({"tipo": "h2", "texto": texto})

    def h3(texto: str) -> None:
        bloques.append({"tipo": "h3", "texto": texto})

    def p(texto: str) -> None:
        bloques.append({"tipo": "p", "texto": texto})

    def nota(texto: str) -> None:
        bloques.append({"tipo": "nota", "texto": texto})

    def lista(elementos: List[str]) -> None:
        bloques.append({"tipo": "lista", "elementos": elementos})

    def tabla(titulo: str, cabeceras: List[str], filas: List[List[Any]]) -> int:
        nonlocal numero_tabla
        numero_tabla += 1
        bloques.append({"tipo": "tabla", "numero": numero_tabla, "titulo": titulo,
                        "cabeceras": cabeceras, "filas": [[str(c) for c in fila] for fila in filas]})
        return numero_tabla

    def figura(titulo: str, archivo: str, ancho_cm: float = 11.0) -> int:
        nonlocal numero_figura
        numero_figura += 1
        bloques.append({"tipo": "figura", "numero": numero_figura, "titulo": titulo,
                        "archivo": archivo, "ancho_cm": ancho_cm})
        return numero_figura

    def salto() -> None:
        bloques.append({"tipo": "salto"})

    def caso(prefijo: str) -> Dict[str, Any]:
        return next(c for c in evidencia["casos"] if c["archivo"].startswith(prefijo))

    def filas_de(caso_obj: Dict[str, Any]) -> List[Dict[str, Any]]:
        return caso_obj["resultado"]["comparacion"]["filas"]

    def resultado(caso_obj: Dict[str, Any], algoritmo: str) -> Dict[str, Any]:
        return next(r for r in caso_obj["resultado"]["resultados"] if r["algoritmo"] == algoritmo)

    def algoritmo(
        titulo: str, definicion: str, funcionamiento: str, pasos: List[str], decision: str,
        archivo_diagrama: str, requisitos: str, propiedades: List[List[str]],
        ventajas: List[str], limitaciones: List[str], aplicaciones: List[List[str]],
        ejemplo: str, iteraciones: List[List[Any]], interpretacion: str, referencias: str,
    ) -> None:
        h2(titulo)
        h3("Definición y fundamentos")
        p(definicion)
        h3("Funcionamiento del algoritmo")
        p(funcionamiento)
        numero = figura(f"Esquema de funcionamiento de {titulo.split('. ')[-1]}", archivo_diagrama, 7.5)
        p(
            f"La Figura {numero} resume el recorrido de {titulo.split('. ')[-1]}: recepción del JSON, "
            "selección del siguiente estado, actualización de la estructura auxiliar y prueba de meta. "
            "El esquema permite comparar su condición de parada con la de los demás algoritmos."
        )
        h3("Requisitos e información de entrada")
        p(requisitos)
        h3("Propiedades del algoritmo")
        tabla(f"Propiedades de {titulo.split('. ')[-1]}", ["Propiedad", "Comportamiento y condiciones"], propiedades)
        h3("Ventajas y limitaciones")
        lista([f"Ventaja {i}: {t}" for i, t in enumerate(ventajas, 1)])
        lista([f"Limitación {i}: {t}" for i, t in enumerate(limitaciones, 1)])
        h3("Aplicaciones")
        tabla(f"Aplicaciones de {titulo.split('. ')[-1]}",
              ["Aplicación", "Problema y datos", "Resultado esperado", "Por qué conviene y limitación"], aplicaciones)
        h3("Ejemplo de funcionamiento")
        p(ejemplo)
        n = tabla("Iteraciones principales del ejemplo", ["Paso", "Nodo/estado", "Decisión"], iteraciones)
        p(f"La Tabla {n} resume las iteraciones del ejemplo. {interpretacion}")
        nota(f"Referencias (fuentes indexadas en Google Scholar): {referencias}")

    c_grafos = caso("08_grafo")
    c_engannosa = caso("09_grafo")
    c_laberinto = caso("06_laberinto")
    c_salida = caso("07_laberinto")
    c_arbol = caso("10_arbol")
    c_dirigido = caso("11_arbol")
    c_opt = caso("12_optimizacion")
    c_neg = caso("13_grafo")
    c_simple = caso("01_grafo")
    c_ponderado = caso("04_grafo")

    # ---------------------------------------------------------------- 1, 2
    h1("1. Introducción")
    p(
        "Elegir un algoritmo de búsqueda requiere relacionar la forma del problema con la información disponible y "
        "el criterio de calidad. Un mismo grafo puede tener una ruta con menos pasos, otra de menor costo y otra "
        "obtenida con menos expansiones; ejecutar todas las técnicas sin discriminar entrega datos, pero no una "
        "recomendación ni una explicación."
    )
    p(
        "El proyecto desarrolla un sistema experto basado en IA simbólica que recibe grafos, árboles, laberintos y "
        "paisajes de optimización descritos en JSON, valida el formato, formula solo las preguntas pertinentes, "
        "aplica reglas IF–THEN, ejecuta los algoritmos compatibles con trazas animadas y contrasta resultados "
        "mediante seis experimentos. El reporte describe los fundamentos, la arquitectura, el diseño experimental "
        "y la evidencia obtenida."
    )

    h1("2. Objetivos")
    p(
        "Desarrollar e implementar un sistema experto basado en reglas que analice problemas en JSON, infiera la "
        "técnica adecuada según el objetivo declarado, ejecute experimentos con trazas reproducibles y compare "
        "resultados para justificar recomendaciones con evidencia."
    )
    p(
        "Los objetivos específicos son reconocer y validar los cinco formatos del manual, preguntar solo los datos "
        "faltantes, explicar las reglas activadas y los descartes, registrar iteraciones por algoritmo y emitir una "
        "conclusión que distinga empates, costos y límites."
    )

    # ------------------------------------------------------------ 3 marco
    h1("3. Marco teórico")
    p(
        "La actividad consistió en investigar fundamentos, características, funcionamiento y aplicaciones de los "
        "algoritmos de búsqueda y optimización para identificar criterios de selección. Cada algoritmo se presenta "
        "con la misma estructura y referencias verificables."
    )

    h2("3.1. Inteligencia artificial simbólica y sistemas expertos")
    p(
        "La IA simbólica representa el problema mediante símbolos y reglas; resolverlo equivale a buscar una "
        "secuencia de transformaciones hasta una meta. El sistema no aprende de ejemplos: guarda hechos obtenidos "
        "al validar el JSON y aplica reglas de producción SI condición ENTONCES acción (Newell & Simon, 1976)."
    )
    p(
        "El motor implementa 23 reglas de tres tipos: compatibilidad, pertinencia y experimento. Dispara por "
        "encadenamiento hacia adelante hasta que no hay reglas nuevas, y guarda el orden de activación para que la "
        "interfaz muestre la recomendación, los descartes y la justificación (Buchanan & Shortliffe, 1984; "
        "Russell & Norvig, 2021)."
    )

    h2("3.2. Representación de árboles, grafos y laberintos")
    p(
        "El espacio de estados se modela como G = (V, E) con costo no negativo por arista c: E → R≥0. La lista de "
        "adyacencia ocupa V + E; el sistema distingue dirección, detecta ciclos y calcula la heurística real "
        "cuando hace falta comprobar admisibilidad (Cormen et al., 2022)."
    )
    p(
        "Un laberinto se convierte en grafo de celdas libres con cuatro u ocho movimientos y costo unitario; un "
        "paisaje de optimización se codifica como dominio discreto con valores objetivo. El manual prevé cinco "
        "formatos (4.1 a 4.5) y todos son reconocidos por el validador (Lee, 1961; Russell & Norvig, 2021)."
    )

    h2("3.3. Criterios y notación")
    p(
        "La completitud, optimalidad, complejidad temporal y espacial se explican con sus condiciones. La notación "
        "usa b, d, m, C* y ε. El costo acumulado obedece g(n′) = g(n) + c(n, n′) y la evaluación f(n) = g(n) + "
        "h(n). Una heurística es admisible si h(n) ≤ h*(n) y consistente si h(n) ≤ c(n, n′) + h(n′) "
        "(Hart et al., 1968; Pearl, 1984)."
    )

    # ---------------------------------------------------------- algoritmos
    algoritmo(
        "3.4. Búsqueda en anchura (BFS)",
        "La búsqueda en anchura, Breadth-First Search en inglés, es una técnica no informada que expande por "
        "niveles. Su objetivo es la ruta con menos aristas; se distingue por la cola FIFO y por marcar visitados "
        "al encolar.",
        "Inicia con el nodo inicial en la cola. Extrae el frente, guarda el padre de cada vecino no visitado y "
        "repite hasta vaciar la cola o extraer la meta. La condición de parada es la prueba de meta al extraer; "
        "la ruta se reconstruye con los padres.",
        ["Insertar inicio y marcarlo visitado", "Extraer el frente y registrar la expansión",
         "Encolar vecinos no visitados"], "¿El nodo extraído es la meta?", "diagrama_bfs.png",
        "Requiere inicio, objetivo y lista de vecinos; no exige costos ni heurística. Funciona en el formato 4.1 "
        "del manual y en laberintos. Con costos implícitos, el sistema informa que usa costo unitario.",
        [
            ["Completitud", "Sí con ramificación finita; en grafos finitos termina por el control de visitados."],
            ["Optimalidad", "Mínimo número de aristas; solo minimiza costo si todas las aristas cuestan igual."],
            ["Complejidad temporal", "O(b^d) en árboles; O(V + E) en grafos finitos."],
            ["Complejidad espacial", "O(b^d) por la frontera; O(V) en grafos finitos."],
        ],
        ["Devuelve la ruta con menos pasos cuando cada conexión equivale a una unidad.",
         "Es completa y su orden por niveles es reproducible.",
         "El registro de padres permite reconstruir la ruta sin reexplorar."],
        ["Conserva toda la frontera y puede requerir mucha memoria.",
         "Ignora costos distintos: menos transbordos no implica menor tarifa.",
         "Explora muchos nodos antes de alcanzar soluciones profundas."],
        [
            ["Red de estaciones", "Problema: menos transbordos. Datos: estaciones y enlaces unitarios.",
             "Ruta con menos conexiones.", "Conviene por niveles; limitación: no minimiza tarifas."],
            ["Laberinto con salida", "Problema: menos celdas recorridas. Datos: matriz y cuatro direcciones.",
             "Camino mínimo en pasos.", "Conviene con costo unitario; limitación: memoria en mapas grandes."],
        ],
        "En el caso 01, un grafo sin costos no dirigido con inicio A y objetivo G, BFS procesa por niveles y "
        "devuelve una ruta de 3 pasos.",
        [["1", "A", "Descubre B y C"], ["2", "B", "Descubre D"], ["3", "D", "Descubre G"], ["4", "G", "Meta"]],
        "La ruta de tres aristas es la mínima del caso, en concordancia con la propiedad de BFS "
        "(Moore, 1959; Cormen et al., 2022).",
        "Moore (1959); Cormen et al. (2022); Russell & Norvig (2021).",
    )

    algoritmo(
        "3.5. Búsqueda en profundidad (DFS)",
        "La búsqueda en profundidad, Depth-First Search en inglés, expande el nodo más profundo de la frontera "
        "mediante una pila LIFO. No usa costos ni heurísticas y se distingue por avanzar por una rama hasta agotarla.",
        "Apila el inicio. Extrae el tope, lo marca como visitado y apila los vecinos en orden inverso para "
        "conservar el orden declarado. Continúa mientras haya nodos en la pila; la meta se detecta al extraer y "
        "la ruta se reconstruye con padres.",
        ["Apilar inicio", "Extraer el tope (LIFO)", "Apilar vecinos en orden inverso"],
        "¿El nodo extraído es la meta?", "diagrama_dfs.png",
        "Usa el mismo JSON que BFS. Requiere control de visitados para terminar en grafos finitos; en el caso 05 "
        "comprueba un grafo dirigido con ciclo sin entrar en un bucle infinito.",
        [
            ["Completitud", "Sí en grafos finitos con visitados; no en espacios infinitos."],
            ["Optimalidad", "No: la primera ruta hallada puede ser más larga o más cara."],
            ["Complejidad temporal", "O(b^m) en árboles; O(V + E) en grafos finitos."],
            ["Complejidad espacial", "O(bm) en árboles, menor que BFS; O(V) en grafos finitos."],
        ],
        ["Bajo consumo de memoria en árboles y codificación sencilla.",
         "Encuentra rápido soluciones profundas sin agotar niveles superficiales.",
         "El registro de visitados apoya la detección de ciclos."],
        ["No minimiza pasos ni costo.",
         "Puede recorrer una rama extensa antes de probar alternativas.",
         "Sin visitados podría ciclar indefinidamente."],
        [
            ["Dependencias entre tareas", "Problema: recorrer cadenas y detectar ciclos. Datos: tareas dirigidas.",
             "Orden y ciclos detectados.", "Conviene por su bajo consumo; limitación: no optimiza costo."],
            ["Laberinto con cualquier salida", "Problema: hallar una salida, no la mejor. Datos: matriz y movimientos.",
             "Cualquier camino válido.", "Conviene por rapidez; limitación: ruta posiblemente larga."],
        ],
        "En el caso 05, grafo dirigido con ciclo, DFS respeta las direcciones y termina con la ruta "
        "A → B → D → E, sin repetir nodos.",
        [["1", "A", "Apila B"], ["2", "B", "Apila D"], ["3", "D", "Apila E"], ["4", "E", "Meta"]],
        "El resultado confirma la terminación en presencia de ciclos; no demuestra optimalidad (Tarjan, 1972).",
        "Tarjan (1972); Cormen et al. (2022); Russell & Norvig (2021).",
    )

    algoritmo(
        "3.6. Búsqueda de costo uniforme (UCS)",
        "La búsqueda de costo uniforme, Uniform Cost Search en inglés, expande el nodo con menor g(n). Es una "
        "variante de Dijkstra que se detiene al extraer la meta y minimiza costo, no profundidad.",
        "Parte de inicio con g = 0 en una cola de prioridad. Extrae el menor g, descarta entradas obsoletas y "
        "actualiza mejores costos y padres cuando halla una alternativa más barata. La meta se prueba al extraer.",
        ["Insertar inicio con g = 0", "Extraer el menor g(n)", "Actualizar costos y reinsertar vecinos"],
        "¿El nodo extraído es la meta?", "diagrama_ucs.png",
        "Necesita costos no negativos; si no hay costos explícitos, el sistema asume 1 y lo informa. No requiere "
        "heurística. El caso 13 con costo negativo hace que la regla C4 lo descarte.",
        [
            ["Completitud", "Sí con costos no negativos y solución alcanzable; en árboles infinitos exige ε > 0."],
            ["Optimalidad", "Sí si la meta se prueba al extraer; se pierde con aristas negativas."],
            ["Complejidad temporal", "O(b^(1 + C*/ε)); O((V + E) log V) con montículo en grafos finitos."],
            ["Complejidad espacial", "Igual orden que el tiempo por la frontera y la tabla de mejores costos."],
        ],
        ["Encuentra el menor costo con pesos variables.",
         "Corrige alternativas más baratas al descubrirlas.",
         "No depende de estimaciones heurísticas."],
        ["Puede almacenar una frontera extensa.",
         "Explora en todas direcciones sin usar información de la meta.",
         "Costos negativos invalidan su garantía."],
        [
            ["Navegación por tarifa", "Problema: ruta más barata. Datos: nodos, enlaces y tarifas ≥ 0.",
             "Ruta de menor tarifa.", "Conviene por minimizar g(n); limitación: frontera grande."],
            ["Enrutamiento de redes", "Problema: menor métrica de costo. Datos: routers, enlaces y pesos.",
             "Camino óptimo por métrica.", "Conviene con pesos positivos; limitación: ignora la meta."],
        ],
        "En el caso 04, grafo ponderado dirigido con inicio S y objetivo G, UCS obtiene costo total 6 mientras "
        "BFS necesita solo dos pasos pero paga más.",
        [["1", "S (g=0)", "Descubre vecinos con g = costo de arista"],
         ["2", "A (g=2)", "Mejora el costo de G"], ["3", "G (g=6)", "Meta extraída"]],
        "La diferencia entre pasos y costo muestra por qué BFS no es óptimo cuando los pesos varían "
        "(Dijkstra, 1959; Felner, 2011).",
        "Dijkstra (1959); Felner (2011); Russell & Norvig (2021).",
    )

    algoritmo(
        "3.7. Búsqueda voraz primero el mejor (Greedy)",
        "La búsqueda voraz primero el mejor, Greedy Best-First Search en inglés, expande el menor h(n) e ignora "
        "el costo recorrido. Perteneciente a la búsqueda informada, se distingue por usar solo la heurística.",
        "Inserta el inicio por h(n). En cada paso extrae el menor valor, descubre vecinos y los ordena sin "
        "reinsertarlos aunque aparezca una ruta más barata. La prueba de meta se hace al extraer.",
        ["Insertar inicio por h(n)", "Extraer el menor h(n)", "Descubrir vecinos con su h(n)"],
        "¿El nodo extraído es la meta?", "diagrama_greedy.png",
        "Requiere h(n) completa para todos los nodos y h(objetivo) = 0; la regla C5 lo declara incompatible si "
        "falta. El caso 09 ilustra una heurística no admisible y la regla P5 advierte del riesgo.",
        [
            ["Completitud", "En grafos finitos con visitados; no garantizada en espacios infinitos."],
            ["Optimalidad", "No: ignora g(n) y una heurística engañosa puede elevar el costo."],
            ["Complejidad temporal", "O(b^m) en el peor caso; mejora con heurística informativa."],
            ["Complejidad espacial", "O(b^m) por la frontera y los visitados."],
        ],
        ["Expandir pocos nodos si h(n) es informativa.",
         "Llegar rápido a una solución en laberintos Manhattan.",
         "Implementación simple: una cola ordenada por h(n)."],
        ["No garantiza menor costo al ignorar el costo acumulado.",
         "Depende por completo de la calidad de la heurística.",
         "Puede desviarse con estimaciones engañosas."],
        [
            ["Laberintos con Manhattan", "Problema: acercarse a la salida. Datos: matriz y distancia Manhattan.",
             "Camino con pocas expansiones.", "Conviene por rapidez; limitación: no asegura minimalidad."],
            ["Rutas exploratorias", "Problema: obtener una ruta plausible de inmediato. Datos: grafo y h(n).",
             "Ruta rápida hacia la meta estimada.", "Conviene como aproximación; limitación: costo elevado."],
        ],
        "En el caso 09, con heurística no admisible, Greedy obtiene costo mayor que UCS/A*; el sistema muestra el "
        "motivo del descarte de la garantía.",
        [["1", "S (h alto)", "Descubre el vecino de menor h"],
         ["2", "Vecino engañoso", "Sigue acercándose según h"], ["3", "Meta", "Ruta costosa"]],
        "El resultado confirma que rapidez y calidad son criterios distintos (Doran & Michie, 1966; Pearl, 1984).",
        "Doran & Michie (1966); Pearl (1984); Russell & Norvig (2021).",
    )

    algoritmo(
        "3.8. Búsqueda A*",
        "A* es una técnica informada que ordena por f(n) = g(n) + h(n). Combina costo real y estimación; con h(n) = 0 "
        "se comporta como UCS. Es el algoritmo recomendado cuando la heurística es admisible.",
        "Parte con f = h(inicio). Extrae el menor f, descarta entradas obsoletas y reinserta nodos cuando "
        "encuentra un g menor. La meta se prueba al extraer y el costo devuelto es su g.",
        ["Insertar inicio con f = g + h", "Extraer el menor f(n)", "Reabrir nodos con mejor g"],
        "¿El nodo extraído es la meta?", "diagrama_astar.png",
        "Exige heurística admisible para optimalidad en árboles y consistente en grafos con visitados; además "
        "requiere costos no negativos. En laberintos, Manhattan se calcula automáticamente.",
        [
            ["Completitud", "Sí en grafos finitos; depende de ε > 0 en árboles infinitos."],
            ["Optimalidad", "Sí con h admisible o consistente según el tipo de búsqueda."],
            ["Complejidad temporal", "Exponencial en el peor caso; una buena h reduce las expansiones."],
            ["Complejidad espacial", "Alta: conserva frontera y visitados."],
        ],
        ["Garantiza menor costo bajo condiciones y expande menos que UCS.",
         "Con heurística consistente es óptima en expansiones entre técnicas con la misma información.",
         "Equilibra costo ya pagado y estimación futura."],
        ["Requiere una heurística válida y recalcularla si cambia la meta.",
         "Puede consumir mucha memoria.",
         "Sin admisibilidad pierde la garantía."],
        [
            ["Planeación de rutas", "Problema: ruta mínima. Datos: grafo vial, costos y distancia estimada.",
             "Ruta de menor costo.", "Conviene con Manhattan admisible; limitación: memoria en mapas grandes."],
            ["Laberintos", "Problema: salir expandiendo poco. Datos: matriz y Manhattan.",
             "Camino mínimo en pasos.", "Conviene por consistencia; limitación: recalcular si cambia la meta."],
        ],
        "En el caso 08, A* y UCS obtienen costo 9; A* expande menos nodos. Greedy expande aún menos pero paga "
        "costo 11, evidenciando la diferencia de criterios.",
        [["1", "S: f=7", "Descubre A y B"], ["2", "A: f=8", "Actualiza padres"],
         ["3", "B: f=9", "Genera meta"], ["4", "Meta: f=9", "Termina con costo 9"]],
        "La heurística del caso 08 es admisible, por lo que el costo óptimo está garantizado "
        "(Hart et al., 1968; Russell & Norvig, 2021).",
        "Hart et al. (1968); Pearl (1984); Russell & Norvig (2021).",
    )

    algoritmo(
        "3.9. Escalada de colinas (Hill Climbing)",
        "La escalada de colinas, Hill Climbing en inglés, es una búsqueda local que se mueve al mejor vecino. "
        "La implementación ofrece tres variantes: simple, con movimientos laterales y con reinicios aleatorios.",
        "Parte de un estado y evalúa sus vecinos con f(x) por nodo, números de transición como evaluación local, "
        "h(n) del laberinto o valores del paisaje. Acepta mejoras, permite laterales hasta un límite y, en la "
        "variante con reinicios, repite desde estados aleatorios conservando el mejor valor.",
        ["Partir del estado inicial", "Evaluar vecinos y elegir el mejor", "Aplicar laterales o reinicios"],
        "¿Mejoró o agotó los movimientos?", "diagrama_hc.png",
        "Necesita una función de evaluación y un estado inicial; en árboles pregunta modo (maximizar/minimizar), "
        "número de laterales y de reinicios. Los números de transición se tratan como evaluación local del "
        "movimiento y no como g(n).",
        [
            ["Completitud", "No: puede detenerse en óptimo local o meseta; los reinicios aumentan la probabilidad."],
            ["Optimalidad", "No garantiza el óptimo global salvo verificación externa."],
            ["Complejidad temporal", "O(kb) por movimiento; los reinicios multiplican el costo."],
            ["Complejidad espacial", "O(k) adicional, solo guarda el recorrido."],
        ],
        ["Evalúa solo vecinos inmediatos, con poco consumo de memoria.",
         "Los laterales permiten cruzar mesetas cortas.",
         "Los reinicios reducen el riesgo de óptimos locales."],
        ["Puede quedarse en un mínimo o máximo local.",
         "Depende del estado inicial y de la evaluación.",
         "El límite de laterales puede detenerlo antes de salir de una meseta."],
        [
            ["Ajuste de parámetros", "Problema: mejorar configuraciones. Datos: parámetros y evaluación local.",
             "Configuración con mejor valor.", "Conviene por rapidez; limitación: óptimo local."],
            ["Elaboración de horarios", "Problema: reducir conflictos. Datos: cursos, restricciones y evaluación.",
             "Horario con menos conflictos.", "Conviene por cambios locales; limitación: no garantiza el mejor."],
        ],
        "En el caso 10, árbol no dirigido en modo maximizar, la variante simple alcanza valor 6 y la de reinicios "
        "llega a 7; en el caso 11, con meseta, los laterales permiten avanzar hasta I.",
        [["1", "A", "Evalúa B y C"], ["2", "C", "Selecciona G"], ["3", "G", "Meta/óptimo local"]],
        "El resultado se presenta como solución local comparable, no como garantía global "
        "(Selman & Gomes, 2006; Russell & Norvig, 2021).",
        "Selman & Gomes (2006); Russell & Norvig (2021).",
    )

    algoritmo(
        "3.10. Algoritmo genético",
        "El algoritmo genético, Genetic Algorithm en inglés, es una metaheurística poblacional. Codifica cada "
        "individuo como un cromosoma binario sobre el dominio y usa aptitud, selección por torneo, cruce de un "
        "punto, mutación por bit y elitismo (Holland, 1992; Mitchell, 1998).",
        "Genera una población inicial, evalúa la función objetivo, selecciona dos padres por torneo, aplica cruce "
        "y mutación y conserva a los mejores. Repite por generaciones con semilla fija; reporta convergencia y "
        "mejor valor. La probabilidad de selección por ruleta es p_i = f_i / Σ_j f_j.",
        ["Generar población binaria", "Evaluar y seleccionar por torneo", "Cruce, mutación y elitismo"],
        "¿Se agotaron las generaciones?", "diagrama_ga.png",
        "Requiere el esquema de optimización 4.5 con dominio (mínimo, máximo, paso) y valores objetivo; la regla "
        "C10 lo descarta en problemas de rutas. La semilla hace reproducible la ejecución.",
        [
            ["Completitud", "No: depende del presupuesto y de la muestra aleatoria."],
            ["Optimalidad", "No garantiza el óptimo global; reporta el mejor valor encontrado."],
            ["Complejidad temporal", "O(P · G · L) evaluaciones, con población P, generaciones G y longitud L."],
            ["Complejidad espacial", "O(P · L) por la población de cromosomas."],
        ],
        ["Explora varias regiones del dominio simultáneamente.",
         "El elitismo conserva buenas soluciones entre generaciones.",
         "No exige heurística de grafo, solo función objetivo."],
        ["Resultados estocásticos si no se fija la semilla.",
         "Requiere ajustar población, cruce y mutación.",
         "No garantiza el óptimo global sin verificación."],
        [
            ["Optimización de paisajes", "Problema: maximizar o minimizar f(x). Datos: dominio y valores.",
             "Mejor valor y convergencia.", "Conviene por exploración múltiple; limitación: estocasticidad."],
            ["Diseño de configuraciones", "Problema: combinar parámetros discretos. Datos: dominio y aptitud.",
             "Configuración de alta aptitud.", "Conviene por cruce y mutación; limitación: muchas evaluaciones."],
        ],
        "En el caso 12, con semilla 7, el mejor valor obtenido fue 12, empatando con Hill Climbing con reinicios "
        "bajo el mismo criterio.",
        [["1", "Población inicial", "10 individuos binarios"], ["2", "Generación 5", "Mejor valor 12"],
         ["3", "Generación final", "Convergencia estable"]],
        "El empate impide declarar superioridad; ambas son técnicas locales o estocásticas sin garantía global "
        "(Mitchell, 1998; Goldberg, 1989).",
        "Holland (1992); Goldberg (1989); Mitchell (1998).",
    )

    salto()

    # ------------------------------------------------------- 4 metodología
    h1("4. Metodología y diseño del sistema")
    p(
        "La aplicación se desarrolló con una interfaz web en HTML, CSS y JavaScript sin dependencias externas, "
        "un servidor local FastAPI y un paquete sistema_experto con un archivo por módulo. La interfaz solo "
        "conoce el servicio, que coordina los seis módulos. Los resultados se comparan con métricas reproducibles."
    )
    n = figura("Arquitectura general: interfaz, API y seis módulos", "figura1_arquitectura.png", 15.0)
    p(
        f"La Figura {n} muestra el flujo. El módulo 1 carga el archivo; el 2 valida y clasifica; el 3 formula "
        "preguntas por etapas; el 4 dispara reglas y diseña experimentos; el 5 ejecuta con trazas y animación; "
        "el 6 compara métricas y emite conclusión."
    )
    n = tabla("Formatos JSON reconocidos (manual, secciones 4.1 a 4.5)", ["Sección", "Formato", "Uso principal"], [
        ["4.1", "Lista simple de vecinos", "Grafos sin costos; BFS y DFS"],
        ["4.2", "Diccionario con costos", "Grafos ponderados; UCS y A*"],
        ["4.3", "Matriz de laberinto", "Celdas, movimientos y Manhattan"],
        ["4.4", "Grafo con heurística", "Greedy y A* con h(n) compatible"],
        ["4.5", "Dominio y valores objetivo", "Hill Climbing y algoritmo genético"],
    ])
    p(
        f"La Tabla {n} resume las entradas admitidas. Los archivos defectuosos se explican con el tipo de error y "
        "la línea correspondiente; el validador distingue datos ambiguos, pide la dirección cuando no puede "
        "deducirla y rechaza celdas pared, nodos inexistentes y laberintos irregulares."
    )
    n = tabla("Base de conocimientos completa (23 reglas IF–THEN)",
              ["ID", "Tipo", "Condición IF", "Acción THEN", "Fundamento y referencia"],
              [[r["id"], r["tipo"], r["si"], r["entonces"],
                f"{r['fundamento']} ({r['referencia']})"]
               for r in c_grafos["plan"]["reglas"]])
    p(
        f"La Tabla {n} presenta las 23 reglas con su fundamento y referencia bibliográfica. Once son de "
        "compatibilidad (C1–C11) y doce de pertinencia (P1–P12). El plan expone además recomendados, "
        "contrastes, descartes con motivo, justificaciones y orden de activación."
    )

    # ------------------------------------------------- 5 diseño experimental
    h1("5. Diseño experimental")
    p(
        "Se prepararon 16 archivos en ejemplos_json/ que cubren todos los casos obligatorios de la sección 10 del "
        "manual: grafos sin costos y ponderados, dirigidos y no dirigidos, grafo con ciclo, laberintos con y sin "
        "salida, grafos con heurística admisible y no admisible, árboles para Hill Climbing, paisaje de "
        "optimización y tres entradas inválidas."
    )
    n = tabla("Casos de aceptación y resultado esperado", ["Caso", "Propiedad", "Resultado esperado"], [
        ["01-02", "Grafos sin costos", "Lista simple; BFS/DFS y UCS unitario"],
        ["03-04", "Grafos ponderados", "Costo acumulado distinto de longitud"],
        ["05", "Grafo dirigido con ciclo", "Respeta direcciones y evita ciclos"],
        ["06-07", "Laberintos con y sin salida", "Caminos y reporte de 'Sin camino'"],
        ["08-09", "Heurística admisible y engañosa", "h(n) compatible con el objetivo declarado"],
        ["10-11", "Árboles no dirigido y dirigido", "maximizar/minimizar, laterales y reinicios"],
        ["12", "Optimización 4.5", "Conversión y mejor valor reproducible"],
        ["13-16", "Entradas defectuosas", "Explica qué dato corregir, sin fallar silenciosamente"],
    ])
    p(
        f"La Tabla {n} vincula cada caso con su propósito. Las métricas se registran por algoritmo: éxito, ruta, "
        "pasos, costo, nodos expandidos, tiempo, memoria, garantía y condición de terminación. En optimización se "
        "añaden mejor valor, evaluaciones, reinicios y convergencia; las trazas incluyen padre, g(n), h(n) y f(n)."
    )
    n = tabla("Experimentos diseñados: pregunta, hipótesis y condiciones",
              ["ID", "Experimento", "Pregunta e hipótesis", "Algoritmos", "Métricas"],
              [[e["id"], e["nombre"], f"{e['pregunta']} Hipótesis: {e['hipotesis']}",
                ", ".join(a["nombre"] for a in e["algoritmos"]), ", ".join(e["metricas"])]
               for e in c_grafos["plan"]["experimentos"]])
    p(
        f"La Tabla {n} registra los seis experimentos con los elementos que exige el manual: pregunta, hipótesis "
        "formulada antes de ejecutar, algoritmos, métricas, condiciones comunes, reglas activadas y descartes."
    )

    # ------------------------------------------- 6 experimentación
    h1("6. Experimentación y resultados")
    filas = filas_de(c_grafos)
    n = tabla("Resultados del experimento EXP3 con heurística admisible",
              ["Algoritmo", "Pasos", "Costo total", "Expandidos", "Memoria (KB)"],
              [[f["Algoritmo"], f["Pasos"], f["Costo total"], f["Nodos expandidos"],
                f["Memoria (KB)"]] for f in filas])
    n2 = figura("Ruta obtenida por A* en el grafo con heurística admisible", "figura2_grafo_c1.png")
    p(
        f"La Tabla {n} y la Figura {n2} muestran que A* y UCS obtuvieron costo 9; A* expandió menos nodos. Greedy "
        "expandió menos aún pero pagó costo 11. La hipótesis se verificó y la conclusión registró un empate entre "
        "A* y UCS, sin declarar un ganador único."
    )
    n = tabla("Verificación explícita por algoritmo en EXP3",
              ["Algoritmo", "Verificado", "Comprobaciones"],
              [[r["algoritmo"], "Sí" if r["verificacion"]["verificado"] else "No",
                "; ".join(f"{k}: {'Sí' if v is True else ('No' if v is False else v)}"
                          for k, v in r["verificacion"]["comprobaciones"].items())]
               for r in c_grafos["resultado"]["resultados"]])
    p(
        f"La Tabla {n} hace verificable cada ejecución: traza, terminación, recursos medidos, coherencia de la "
        "ruta y reproducibilidad del costo. La interfaz muestra estas comprobaciones junto al resumen de cada algoritmo."
    )
    n = tabla("Traza de A* (pasos y frontera)", ["Paso", "Nodo expandido", "g(n)", "h(n)", "f(n)"], [
        [t["Paso"], t["Nodo expandido"], t["g(n)"], t["h(n)"], t["f(n)"]]
        for t in resultado(c_grafos, "A*")["traza"][:8]
    ])
    n2 = figura("Tamaño de la frontera en la traza de A*", "figura6_traza_astar.png")
    p(
        f"La Tabla {n} permite reconstruir la decisión de cada paso y la Figura {n2} muestra la evolución de la "
        "frontera. La interfaz reproduce esta información con animación y descarga en CSV."
    )
    filas = filas_de(c_engannosa)
    n = tabla("Resultados con heurística no admisible (caso 09)",
              ["Algoritmo", "Éxito", "Costo total", "Garantía"],
              [[f["Algoritmo"], f["Éxito"], f.get("Costo total", "—"), f.get("Garantía", "—")] for f in filas])
    p(
        f"La Tabla {n} confirma que la heurística engañosa activó la regla P5: el sistema advirtió del riesgo y "
        "mantuvo a UCS como técnica con garantía. Greedy y A* se ejecutaron como contraste informativo."
    )
    filas = filas_de(c_laberinto)
    n = tabla("Resultados en laberinto con salida", ["Algoritmo", "Éxito", "Pasos", "Expandidos"],
              [[f["Algoritmo"], f["Éxito"], f["Pasos"], f["Nodos expandidos"]] for f in filas])
    n2 = figura("Laberinto con salida y camino obtenido", "figura3_laberinto_c6.png")
    p(
        f"La Tabla {n} y la Figura {n2} muestran que A* logró el camino de 6 pasos. La heurística Manhattan se "
        "calculó automáticamente y la conclusión reconoció el empate entre técnicas óptimas."
    )
    filas = filas_de(c_salida)
    n = tabla("Laberinto sin salida", ["Algoritmo", "Éxito", "Terminación"],
              [[f["Algoritmo"], f["Éxito"], f.get("Terminación", "—")] for f in filas])
    p(
        f"La Tabla {n} documenta el caso sin solución: los algoritmos reportan 'Sin camino' y la comparación no "
        "selecciona favorecidos, evitando declarar un ganador entre ejecuciones fallidas."
    )
    filas = filas_de(c_arbol)
    n = tabla("Hill Climbing en árbol no dirigido (modo maximizar)",
              ["Algoritmo", "Mejor valor", "Evaluaciones", "Reinicios"],
              [[f["Algoritmo"], f.get("Mejor valor", "—"), f.get("Evaluaciones", "—"),
                f.get("Reinicios", "—")] for f in filas])
    p(
        f"La Tabla {n} muestra que la variante con reinicios superó a la simple (7 frente a 6). En el caso 11, la "
        "variante con laterales atravesó una meseta y alcanzó el valor 8."
    )
    filas = filas_de(c_opt)
    n = tabla("Optimización del paisaje (caso 12)",
              ["Algoritmo", "Mejor valor", "Evaluaciones", "Óptimo global"],
              [[f["Algoritmo"], f.get("Mejor valor", "—"), f.get("Evaluaciones", "—"),
                f.get("Óptimo global", "—")] for f in filas])
    n2 = figura("Evaluaciones por técnica de optimización", "figura5_optimizacion.png", 12.0)
    p(
        f"La Tabla {n} y la Figura {n2} comparan esfuerzo con igual presupuesto. El genético y HC con reinicios "
        "obtuvieron el mismo mejor valor; la conclusión señala el empate y la ausencia de garantía global."
    )
    n = tabla("Validación fallida (caso 13: costo negativo)", ["Hecho", "Resultado"], [
        ["Formato detectado", c_neg["validacion"].get("formato", "—")],
        ["Errores", "; ".join(c_neg["validacion"].get("errores", []))[:180]],
        ["Reglas activadas", ", ".join(c_neg["plan"].get("orden_activacion", []))],
        ["Decisión", "UCS y A* descartados; se solicita corregir el dato"],
    ])
    p(
        f"La Tabla {n} documenta la prueba de error. El sistema no falla silenciosamente: identifica la arista "
        "negativa, explica la consecuencia y bloquea la ejecución de las técnicas afectadas."
    )
    n = tabla("Conclusiones automáticas representativas", ["Caso", "Algoritmo favorecido", "Limitación"], [
        [c["archivo"].replace(".json", ""),
         c["resultado"]["comparacion"]["conclusion"]["Algoritmo favorecido"],
         c["resultado"]["comparacion"]["conclusion"]["Limitaciones del hallazgo"][:110]]
        for c in (c_grafos, c_laberinto, c_opt)
    ])
    n2 = figura("Comparación de expansiones y costo en el caso 08", "figura4_comparacion_c1.png")
    p(
        f"La Tabla {n} y la Figura {n2} muestran que la comparación es contextual: se registran empates, "
        "justificaciones por algoritmo y límites del hallazgo. No se declara un ganador universal porque el "
        "criterio cambia según el objetivo declarado (Russell & Norvig, 2021)."
    )

    # ---------------------------------------------------- 7 conclusiones
    h1("7. Conclusiones y trabajo futuro")
    p(
        "Se cumplió el objetivo general: el sistema reconoce cinco formatos JSON, pregunta solo lo pertinente, "
        "aplica 23 reglas justificadas, ejecuta siete algoritmos en nueve variantes, registra trazas animadas y "
        "compara métricas con conclusión contextual. La evidencia de 13 casos muestra recomendaciones distintas "
        "según el criterio y reconoce empates y límites."
    )
    p(
        "Entre las limitaciones están que la heurística de grafos generales debe declararse y verificarse, que los "
        "resultados de reinicios y genético dependen de la semilla y que una sola instancia no permite "
        "generalizar diferencias de tiempo o memoria. Como trabajo futuro se prevén más semillas con intervalos "
        "de confianza, heurísticas derivadas para grafos arbitrarios y exportación del reporte desde la interfaz."
    )

    # ---------------------------------------------------- 8 referencias
    h1("8. Referencias")
    for referencia in [
        "Brachman, R. J., & Levesque, H. J. (2004). Knowledge representation and reasoning. Morgan Kaufmann.",
        "Buchanan, B. G., & Shortliffe, E. H. (Eds.). (1984). Rule-based expert systems: The MYCIN experiments of the Stanford Heuristic Programming Project. Addison-Wesley.",
        "Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2022). Introduction to algorithms (4.ª ed.). MIT Press.",
        "Dijkstra, E. W. (1959). A note on two problems in connexion with graphs. Numerische Mathematik, 1(1), 269–271. https://doi.org/10.1007/BF01386390",
        "Doran, J. E., & Michie, D. (1966). Experiments with the Graph Traverser program. Proceedings of the Royal Society A, 294(1437), 235–259. https://doi.org/10.1098/rspa.1966.0205",
        "Felner, A. (2011). Dijkstra's algorithm versus uniform cost search. Proceedings of the International Symposium on Combinatorial Search, 2(1), 47–51. https://doi.org/10.1609/socs.v2i1.18191",
        "Goldberg, D. E. (1989). Genetic algorithms in search, optimization, and machine learning. Addison-Wesley.",
        "Hart, P. E., Nilsson, N. J., & Raphael, B. (1968). A formal basis for the heuristic determination of minimum cost paths. IEEE Transactions on Systems Science and Cybernetics, 4(2), 100–107. https://doi.org/10.1109/TSSC.1968.300136",
        "Holland, J. H. (1992). Adaptation in natural and artificial systems (2.ª ed.). MIT Press.",
        "Lee, C. Y. (1961). An algorithm for path connections and its applications. IRE Transactions on Electronic Computers, EC-10(3), 346–365. https://doi.org/10.1109/TEC.1961.5219222",
        "Mitchell, M. (1998). An introduction to genetic algorithms. MIT Press.",
        "Moore, E. F. (1959). The shortest path through a maze. En Proceedings of the International Symposium on the Theory of Switching (pp. 285–292). Harvard University Press.",
        "Newell, A., & Simon, H. A. (1976). Computer science as empirical inquiry: Symbols and search. Communications of the ACM, 19(3), 113–126. https://doi.org/10.1145/360018.360022",
        "Pearl, J. (1984). Heuristics: Intelligent search strategies for computer problem solving. Addison-Wesley.",
        "Russell, S. J., & Norvig, P. (2021). Artificial intelligence: A modern approach (4.ª ed.). Pearson.",
        "Selman, B., & Gomes, C. P. (2006). Hill-climbing search. En L. Nadel (Ed.), Encyclopedia of cognitive science. Wiley. https://doi.org/10.1002/0470018860.s00015",
        "Tarjan, R. (1972). Depth-first search and linear graph algorithms. SIAM Journal on Computing, 1(2), 146–160. https://doi.org/10.1137/0201010",
    ]:
        p(referencia)

    # -------------------------------------------------------------- Anexos
    salto()
    h1("Anexos")
    h2("A. Instrucciones de ejecución")
    lista([
        "Requisitos: Python 3.10 o superior; dependencias de requirements.txt (fastapi, uvicorn, python-multipart).",
        "Instalación: python -m pip install -r requirements.txt",
        "Interfaz: python app.py y abrir http://127.0.0.1:8000.",
        "Pruebas de aceptación: python -m unittest discover -s tests -v",
        "Evidencias: python scripts/ejecutar_experimentos.py (guarda resultados y trazas en evidencias/).",
    ])
    h2("B. JSON completo del caso 08")
    bloques.append({"tipo": "codigo", "texto": json.dumps(c_grafos["contenido"], ensure_ascii=False, indent=2)})
    h2("C. Traza de A* en el caso 08")
    n = tabla("Traza completa de A*", ["Paso", "Nodo", "g(n)", "h(n)", "f(n)", "Frontera"], [
        [t["Paso"], t["Nodo expandido"], t["g(n)"], t["h(n)"], t["f(n)"], t["Frontera (nodo:f)"]]
        for t in resultado(c_grafos, "A*")["traza"]
    ])
    p(f"La Tabla {n} complementa el ejemplo de A* con la frontera real en cada paso.")
    h2("D. Interfaz gráfica")
    n = figura("Módulo 1 de la interfaz web: carga de JSON y ejemplos", "figura7_interfaz.jpg", 14.0)
    p(f"La Figura {n} muestra la carga visible, los dieciséis ejemplos y la navegación por los seis módulos.")
    h2("E. Uso declarado de apoyos de IA")
    p(
        "Para la redacción y organización de este reporte y para apoyar la implementación del código se utilizaron "
        "herramientas de inteligencia artificial. Las fuentes bibliográficas fueron verificadas por los integrantes, "
        "el contenido fue revisado con comprensión propia y cada decisión del sistema puede explicarse durante la "
        "demostración con el guion de documentacion/demo/transcripcion.md."
    )

    return bloques
