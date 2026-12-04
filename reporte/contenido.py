"""Contenido del reporte técnico. Se arma con los datos reales de evidencias.json."""

from __future__ import annotations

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

    def p(texto: str) -> None:
        bloques.append({"tipo": "p", "texto": texto})

    def nota(texto: str) -> None:
        bloques.append({"tipo": "nota", "texto": texto})

    def lista(elementos: List[str]) -> None:
        bloques.append({"tipo": "lista", "elementos": elementos})

    def tabla(titulo: str, cabeceras: List[str], filas: List[List[Any]]) -> int:
        nonlocal numero_tabla
        numero_tabla += 1
        bloques.append({
            "tipo": "tabla", "numero": numero_tabla, "titulo": titulo,
            "cabeceras": cabeceras, "filas": [[str(c) for c in fila] for fila in filas],
        })
        return numero_tabla

    def figura(titulo: str, archivo: str, ancho_cm: float = 14.0) -> int:
        nonlocal numero_figura
        numero_figura += 1
        bloques.append({"tipo": "figura", "numero": numero_figura,
                        "titulo": titulo, "archivo": archivo, "ancho_cm": ancho_cm})
        return numero_figura

    def salto() -> None:
        bloques.append({"tipo": "salto"})

    def caso(prefijo: str) -> Dict[str, Any]:
        return next(c for c in evidencia["casos"] if c["archivo"].startswith(prefijo))

    def filas_e1(registro: Dict[str, Any]) -> List[Dict[str, Any]]:
        if not registro.get("experimentos"):
            return []
        return registro["experimentos"][0]["comparacion"]["filas"]

    c1, c2, c3 = caso("caso1"), caso("caso2"), caso("caso3")
    c4, c5, c6 = caso("caso4"), caso("caso5"), caso("caso6")
    c7, c8 = caso("caso7"), caso("caso8")

    # ---------------------------------------------------------- Introducción
    h1("1. Introducción")
    p(
        "Resolver un problema de búsqueda no consiste únicamente en recorrer un grafo hasta encontrar una meta: "
        "también requiere decidir qué recorrido conviene según la información disponible. Un mismo problema puede "
        "tener una ruta con menos pasos, otra de menor costo y otra que se obtiene expandiendo menos nodos; "
        "ninguna de ellas es mejor en todos los sentidos (Russell & Norvig, 2021). Cuando una herramienta ejecuta "
        "todas las técnicas disponibles sin distinción, entrega datos pero no una recomendación, y deja al usuario "
        "la tarea de interpretarlos."
    )
    p(
        "Este proyecto atiende esa necesidad mediante un sistema experto basado en IA simbólica: un componente que "
        "representa explícitamente las propiedades del problema y aplica reglas IF–THEN para recomendar un algoritmo, "
        "elegir algoritmos de contraste, ejecutarlos y explicar la comparación. El sistema recibe problemas descritos "
        "en JSON —grafos, árboles, laberintos y problemas de optimización—, valida la entrada, formula solo las "
        "preguntas necesarias, registra trazas paso a paso y presenta una conclusión razonada (Newell & Simon, 1976; "
        "Buchanan & Shortliffe, 1984)."
    )
    p(
        "El reporte se organiza en ocho secciones. El marco teórico presenta los fundamentos y los siete algoritmos "
        "implementados; la metodología describe la arquitectura de seis módulos y la base de conocimientos; el diseño "
        "experimental define casos, hipótesis y métricas; la experimentación muestra evidencia real de ocho casos, "
        "incluida una validación fallida; y las conclusiones sintetizan los hallazgos, las limitaciones y el trabajo futuro."
    )

    # ------------------------------------------------------------- Objetivos
    h1("2. Objetivos")
    p(
        "El objetivo general fue desarrollar e implementar un sistema experto basado en reglas que analice problemas "
        "descritos en JSON, infiera el algoritmo más pertinente según un criterio declarado, ejecute las técnicas "
        "seleccionadas con trazas reproducibles y comparar sus resultados para justificar recomendaciones con evidencia."
    )
    p("Los objetivos específicos se formularon con verbos verificables:")
    lista([
        "Analizar la estructura, dirección, costos y heurísticas de un archivo JSON y detectar datos faltantes o inválidos.",
        "Inferir algoritmos apropiados mediante reglas IF–THEN, distinguiendo compatibilidad, pertinencia y finalidad.",
        "Registrar iteraciones, fronteras, costos y evaluaciones locales de cada ejecución.",
        "Comparar resultados con métricas homogéneas sobre entradas idénticas.",
        "Justificar la recomendación y explicar por qué otra técnica resultó más adecuada en cada criterio.",
    ])

    # -------------------------------------------------------- Marco teórico
    h1("3. Marco teórico")
    p(
        "Este capítulo reúne los fundamentos que sustentan las decisiones del sistema: la IA simbólica y las reglas de "
        "inferencia, la representación de problemas como grafos y laberintos, los criterios de comparación y los "
        "principios de los algoritmos que el sistema recomienda, ejecuta y contrasta."
    )

    h2("3.1. Inteligencia artificial simbólica y sistemas expertos")
    p(
        "La inteligencia artificial simbólica parte de la hipótesis de que un sistema que manipula símbolos mediante "
        "reglas puede exhibir comportamiento inteligente y de que resolver un problema equivale a buscar, en un espacio "
        "de estados, una secuencia de transformaciones que lleve del estado inicial a uno que cumpla la meta "
        "(Newell & Simon, 1976). El proyecto sigue esa tradición: no aprende de ejemplos, sino que representa de forma "
        "explícita el conocimiento sobre el problema y los algoritmos, y razona con él."
    )
    p(
        "Un sistema experto organiza ese razonamiento en una base de conocimientos y un motor de inferencia. La base "
        "contiene hechos —propiedades detectadas al validar el JSON— y reglas que codifican el criterio de un "
        "especialista; el motor aplica las reglas a los hechos para obtener conclusiones (Buchanan & Shortliffe, 1984; "
        "Brachman & Levesque, 2004). Una regla de producción tiene la forma SI c1 ∧ c2 ∧ … ∧ cn ENTONCES a. Cuando el "
        "motor parte de los hechos y dispara las reglas cuyas condiciones se cumplen, se habla de encadenamiento hacia "
        "adelante, estrategia adecuada cuando los datos se conocen primero y la conclusión se deduce de ellos "
        "(Russell & Norvig, 2021). Esta decisión se aplica en el módulo 4: si falta un dato, la regla no se dispara y "
        "el sistema lo solicita en lugar de suponerlo."
    )

    h2("3.2. Representación de árboles, grafos y laberintos")
    p(
        "Los algoritmos operan sobre un espacio de estados modelado como un grafo G = (V, E), donde V es el conjunto de "
        "vértices o estados y E el de aristas o transiciones permitidas, con un costo no negativo por arista "
        "c: E → ℝ≥0 (Cormen et al., 2022). El grafo es no dirigido si cada conexión se recorre en ambos sentidos y "
        "dirigido si las aristas tienen sentido; en este proyecto la dirección se detecta al validar y se conserva en "
        "la representación interna."
    )
    p(
        "Un árbol es un grafo conexo y sin ciclos, por lo que existe un único camino entre dos nodos. En un grafo "
        "general un nodo puede alcanzarse por varios caminos y pueden existir ciclos, de modo que los algoritmos "
        "registran visitados para no explorarlos dos veces (Cormen et al., 2022; Russell & Norvig, 2021). En memoria, "
        "la lista de adyacencia ocupa un espacio proporcional a V + E y conviene en grafos dispersos, mientras que la "
        "matriz requiere V² posiciones. El proyecto adopta la lista de adyacencia y admite además el formato simplificado "
        "del manual, donde cada nodo se asocia solo con una lista de vecinos y se asume costo unitario."
    )
    p(
        "Un laberinto se representa como una matriz de celdas libres u obstáculos y se convierte en grafo tomando cada "
        "celda libre como vértice y conectándola con sus vecinas libres en cuatro direcciones con costo unitario "
        "(Lee, 1961; Russell & Norvig, 2021). Un laberinto de r filas y c columnas tiene a lo sumo r × c vértices y los "
        "mismos algoritmos resuelven ambos tipos de problema. Esta equivalencia permite al sistema tratar árboles, "
        "grafos y laberintos con una sola representación y reportar la ausencia de camino como «Sin camino»."
    )

    h2("3.3. Criterios y notación")
    p(
        "Para comparar algoritmos se emplean cuatro criterios: completitud, si garantiza encontrar solución cuando "
        "existe; optimalidad, si la solución es la mejor según un criterio definido; complejidad en tiempo, medida por "
        "los nodos generados; y complejidad en espacio, medida por la memoria necesaria (Russell & Norvig, 2021). La "
        "notación usa b como factor de ramificación máximo, d como profundidad de la solución menos profunda, m como "
        "profundidad máxima, C* como costo de la solución óptima, ε como costo mínimo positivo de una acción, y V y E "
        "para vértices y aristas. Los resultados en función de b, d y m corresponden al árbol de búsqueda; los escritos "
        "en función de V y E corresponden a un grafo finito con visitados, y ambos no deben compararse directamente "
        "(Cormen et al., 2022)."
    )
    p(
        "El costo acumulado g(n) es la suma de las aristas recorridas desde el inicio hasta n; si n′ es sucesor de n, "
        "entonces g(n′) = g(n) + c(n, n′). Conviene distinguir ese valor del costo de una sola arista y de la longitud "
        "de la ruta, que solo cuenta pasos: una ruta con menos pasos no es necesariamente la de menor costo (Russell & "
        "Norvig, 2021). Los algoritmos informados usan además una heurística h(n), estimación del costo restante hasta "
        "la meta, y la función de evaluación f(n) = g(n) + h(n). Para conservar la optimalidad, h(n) debe ser "
        "admisible, es decir, no sobreestimar nunca el costo real h*(n): h(n) ≤ h*(n) (Hart et al., 1968). Es además "
        "consistente si cumple la desigualdad triangular h(n) ≤ c(n, n′) + h(n′); toda heurística consistente es "
        "admisible (Hart et al., 1968; Pearl, 1984). En un laberinto de cuatro direcciones y costo unitario, la "
        "distancia de Manhattan h(n) = |xn − xmeta| + |yn − ymeta| es admisible y consistente, y el sistema la calcula "
        "automáticamente. En grafos generales la heurística no puede inventarse: debe provenir del problema y "
        "actualizarse si cambia la meta."
    )

    h2("3.4. Búsqueda en anchura")
    p(
        "La búsqueda en anchura (BFS) es una técnica no informada que explora todos los nodos de un nivel antes de "
        "pasar al siguiente. Utiliza una cola FIFO y guarda el padre de cada nodo para reconstruir la ruta al llegar a "
        "la meta (Moore, 1959; Cormen et al., 2022). Es completa con ramificación finita y termina en grafos finitos si "
        "registra visitados. Devuelve la ruta con menor número de aristas, por lo que solo minimiza costo cuando todas "
        "cuestan igual. En un árbol genera 1 + b + … + b^d nodos y su tiempo y espacio son O(b^d); en un grafo finito "
        "el tiempo es O(V + E) y el espacio O(V) (Russell & Norvig, 2021)."
    )
    p(
        "Sus ventajas son la garantía de menos pasos y un orden predecible; sus desventajas, el alto consumo de memoria "
        "y el hecho de ignorar diferencias de costo. En el sistema se recomienda cuando el objetivo es minimizar pasos "
        "con costos unitarios y se contrasta con DFS para observar la diferencia de orden y de expansiones (regla R7)."
    )

    h2("3.5. Búsqueda en profundidad")
    p(
        "La búsqueda en profundidad (DFS) expande primero el nodo más profundo de la frontera mediante una pila LIFO: "
        "avanza por una rama hasta agotarla y retrocede después (Tarjan, 1972; Cormen et al., 2022). No usa costos ni "
        "heurísticas. En espacios infinitos o con ramas infinitas no es completa; en un grafo finito, el conjunto de "
        "visitados garantiza que termine y encuentre cualquier objetivo alcanzable. Tampoco es óptima: la primera ruta "
        "encontrada puede no ser la más corta. Su tiempo y espacio son O(b^m) en árboles y O(V + E) y O(V) en grafos "
        "finitos (Russell & Norvig, 2021)."
    )
    p(
        "Destaca por su simplicidad y bajo consumo de memoria en árboles, pero puede recorrer una rama extensa sin "
        "hallar solución y, sin control de ciclos, quedar atrapada. En este proyecto funciona como contraste de BFS: "
        "con la misma entrada se observa cómo cambian el orden, la ruta y los nodos expandidos, y se comprueba que su "
        "primera ruta no es necesariamente la más corta."
    )

    h2("3.6. Búsqueda de costo uniforme")
    p(
        "La búsqueda de costo uniforme (UCS) expande siempre el nodo de menor costo acumulado, mediante una cola de "
        "prioridad: n* = arg min_{n∈F} g(n) (Russell & Norvig, 2021). Cuando descubre un nodo conocido por una ruta "
        "más barata, actualiza su costo y su padre. Es una variante de Dijkstra que se detiene al extraer la meta y no "
        "al procesar todo el grafo (Dijkstra, 1959; Felner, 2011). Es completa y óptima si los costos son no negativos "
        "y la prueba de meta se hace al extraer, no al descubrir; en árboles requiere además un paso mínimo ε > 0. En "
        "un grafo finito con montículo su tiempo es aproximadamente O((V + E) log V) (Russell & Norvig, 2021)."
    )
    p(
        "Encuentra la ruta de menor costo, admite pesos distintos y corrige rutas al descubrir alternativas más "
        "económicas, pero puede almacenar una frontera grande y explora sin información sobre la meta; las aristas "
        "negativas invalidan su garantía. El sistema la recomienda cuando el objetivo es costo mínimo, los pesos son no "
        "negativos y no hay heurística (regla R5); si el JSON no trae costos, asume costo unitario y lo informa."
    )

    h2("3.7. Búsqueda voraz primero el mejor")
    p(
        "La búsqueda voraz primero el mejor (Greedy Best-First Search) expande el nodo que parece más cercano a la "
        "meta, es decir, el de menor h(n), e ignora el costo ya recorrido: n* = arg min_{n∈F} h(n) (Doran & Michie, "
        "1966). No es óptima, porque una estimación atractiva puede conducir por una ruta cara, y no es completa en "
        "espacios infinitos o con ciclos si no se registran visitados. Su tiempo y espacio son O(b^m) en el peor caso, "
        "aunque una buena heurística los reduce notablemente (Russell & Norvig, 2021)."
    )
    p(
        "Suele expandir pocos nodos y llegar rápido cuando h(n) es informativa, pero depende por completo de su calidad "
        "y una heurística engañosa puede desviarla (Pearl, 1984). El sistema solo la ejecuta si el JSON declara una "
        "heurística compatible con la meta y la contrasta con A* para evaluar costo y expansiones; si la heurística no "
        "es admisible, se reporta el riesgo antes de ejecutarla."
    )

    h2("3.8. Búsqueda A*")
    p(
        "A* combina la información acumulada y la estimada: ordena la frontera por f(n) = g(n) + h(n) (Hart et al., "
        "1968). Si h(n) es cero en todos los nodos, se comporta como UCS; si g(n) se ignora, se comporta como Greedy. "
        "Es completa en grafos finitos y óptima con heurística admisible en árboles o consistente en grafos con "
        "visitados. Su complejidad es exponencial en el peor caso, pero una heurística precisa reduce mucho las "
        "expansiones: con consistencia, ningún algoritmo con la misma información expande menos nodos que A* (Hart et "
        "al., 1968; Russell & Norvig, 2021)."
    )
    p(
        "Sus desventajas son exigir una heurística válida para la meta —que debe actualizarse si la meta cambia— y "
        "consumir memoria al conservar frontera y visitados. En el proyecto se recomienda con heurística admisible y "
        "costos no negativos (regla R6) y en laberintos con Manhattan (regla R8); se contrasta con UCS y Greedy. La "
        "implementación conserva el mejor g conocido y permite reabrir nodos, de modo que mantiene la optimalidad aun "
        "cuando la heurística es admisible pero no consistente (Hart et al., 1968; Pearl, 1984)."
    )

    h2("3.9. Escalada de colinas")
    p(
        "La escalada de colinas (Hill Climbing, HC) es una búsqueda local heurítica que parte de un estado y se mueve "
        "al mejor de sus vecinos sin conservar un árbol de búsqueda: x_{t+1} = arg min_{y∈N(x_t)} f(y) (Selman & "
        "Gomes, 2006). El movimiento se acepta si mejora la evaluación; la variante con movimientos laterales lo "
        "acepta también cuando los valores son iguales, hasta un límite que permite atravesar mesetas sin ciclar. Se "
        "detiene cuando ningún vecino mejora, cuando no hay vecinos o cuando se agota el límite lateral."
    )
    p(
        "En la implementación trabajada en clase, los números de las transiciones —por ejemplo A→B = 2— se interpretan "
        "como evaluaciones locales del movimiento y no como el costo acumulado g(n) de una ruta; por ello no deben "
        "confundirse con los costos de UCS o A* (Russell & Norvig, 2021). HC no garantiza el óptimo global: solo ve "
        "los vecinos inmediatos y puede detenerse en un mínimo local. Con k movimientos y hasta b vecinos, su tiempo es "
        "O(kb) y su espacio adicional O(k); los reinicios aleatorios aumentan la probabilidad de éxito, con un número "
        "esperado de intentos 1/p, pero no garantizan el óptimo sin verificación adicional (Russell & Norvig, 2021). "
        "El sistema recomienda HC en optimización local, registra los movimientos laterales y contrasta su resultado "
        "con el algoritmo genético (regla R9)."
    )

    h2("3.10. Algoritmo genético")
    p(
        "El algoritmo genético es una metaheurística de optimización inspirada en la evolución natural: mantiene una "
        "población de soluciones candidatas codificadas como cromosomas y las mejora a lo largo de generaciones "
        "(Holland, 1992; Mitchell, 1998). Cada individuo se evalúa con una función de aptitud. En la selección por "
        "ruleta, la probabilidad de elegir al individuo i es p_i = f_i / Σ_j f_j (Goldberg, 1989). Los padres se "
        "combinan mediante cruce, la mutación modifica genes con probabilidad pequeña para mantener diversidad y el "
        "elitismo conserva a los mejores entre generaciones."
    )
    p(
        "El esfuerzo se mide por evaluaciones de aptitud: con una población de P individuos y G generaciones además de "
        "la inicial, el total es T_eval = P(G + 1) (Mitchell, 1998), medida que permite igualar el presupuesto al "
        "comparar HC y GA. Sus ventajas son explorar desde varios puntos y ser menos propenso que HC a quedarse en un "
        "óptimo local; sus desventajas son la estocasticidad —exige registrar semillas—, el ajuste de parámetros y la "
        "ausencia de garantía global (Goldberg, 1989; Mitchell, 1998). En este proyecto es opcional y se compara con "
        "HC solo cuando ambos optimizan el mismo problema con la misma función objetivo, usando como cromosoma un "
        "camino y como aptitud la suma de evaluaciones locales de sus movimientos."
    )

    salto()

    # ------------------------------------------------- Metodología y diseño
    h1("4. Metodología y diseño del sistema")
    p(
        "El sistema se desarrolló en Python como un conjunto de componentes que reciben la descripción del problema en "
        "un archivo JSON, aplican reglas para decidir qué ejecutar y presentan trazas, figuras y una conclusión. La "
        "interfaz gráfica es obligatoria en el proyecto y se implementó con Streamlit: incluye un componente visible "
        "para subir archivos .json, paneles por módulo, tablas descargables y figuras generadas con matplotlib. Un "
        "notebook de consola no satisfaría el requisito de interfaz (Manual del proyecto integrador)."
    )

    h2("4.1. Arquitectura general")
    n = figura("Arquitectura general del sistema experto (seis módulos)", "figura1_arquitectura.png", 15.0)
    p(
        f"La Figura {n} muestra el flujo completo. El módulo 1 recibe el archivo desde la interfaz; el módulo 2 "
        "clasifica la estructura y valida dirección, costos, heurísticas y consistencia; el módulo 3 formula únicamente "
        "las preguntas de los datos faltantes; el módulo 4 aplica la base de conocimientos y diseña los experimentos; "
        "el módulo 5 ejecuta los algoritmos y registra cada paso; y el módulo 6 compara métricas y emite una conclusión."
    )
    filas_modulos = [
        ["1. Carga de datos", "Subir .json desde la interfaz", "JSON disponible y visible"],
        ["2. Análisis y validación", "Clasificar y detectar errores y hechos", "Resumen de validaciones y hechos"],
        ["3. Preguntas dinámicas", "Solicitar solo parámetros ausentes", "Respuestas estructuradas"],
        ["4. Inferencia simbólica", "Aplicar reglas IF–THEN y diseñar experimentos", "Plan con hipótesis y justificación"],
        ["5. Ejecución y trazas", "Correr los algoritmos del plan", "Tablas de iteraciones y rutas"],
        ["6. Comparación y explicación", "Evaluar métricas contra el criterio", "Tabla comparativa y conclusión"],
    ]
    n = tabla("Responsabilidad y salida de los seis módulos", ["Módulo", "Responsabilidad", "Salida"], filas_modulos)
    p(
        f"Como se resume en la Tabla {n}, los seis módulos quedaron implementados. A diferencia de una versión previa "
        "que solo ejecutaba algoritmos sobre grafos, la versión final valida entradas, pregunta datos ausentes, "
        "explicita reglas, registra trazas y genera figuras y conclusión automática. Los algoritmos no leen el archivo: "
        "consultan los atributos normalizados por el validador, de modo que todos reciben exactamente la misma entrada, "
        "condición necesaria para comparar (Russell & Norvig, 2021)."
    )

    h2("4.2. Formato de los datos de entrada")
    n = tabla("Campos del archivo JSON de entrada", ["Campo", "Tipo", "Obligatorio", "Descripción"], [
        ["inicio", "Texto", "Sí", "Nodo o celda desde la que comienza la búsqueda"],
        ["objetivo", "Texto", "Sí", "Nodo o celda que se desea alcanzar"],
        ["grafo", "Diccionario", "Sí", "Lista de adyacencia con destino y costo; también se aceptan listas de vecinos"],
        ["heuristica", "Diccionario", "No", "Estimación h(n) del costo restante; requerida por Greedy, A* y HC"],
        ["matriz", "Lista", "No", "Laberinto con S, M, celdas libres y obstáculos; genera grafo y Manhattan"],
        ["evaluacion", "Número", "No", "Evaluación local de una transición, usada por HC y el GA"],
        ["genetico", "Diccionario", "No", "Semilla, población, generaciones o presupuesto de evaluaciones"],
    ])
    p(
        f"La Tabla {n} resume los campos admitidos. Se aceptan dos formatos de grafo: el de objetos con destino y costo "
        "descrito en la documentación y el de listas de vecinos del manual, al que se asigna costo unitario. En un "
        "grafo dirigido, A→B no implica B→A: cada lista declara solo los destinos alcanzables. La validación rechaza "
        "costos negativos, destinos no declarados, nodos de inicio o meta inexistentes y heurísticas inválidas; "
        "advierte sobre aristas duplicadas, costos implícitos, heurísticas no admisibles y metas inalcanzables."
    )
    p(
        "La heurística se verifica contra el costo real: el sistema calcula, con Dijkstra sobre el grafo inverso, la "
        "distancia óptima de cada nodo a la meta y comprueba h(n) ≤ h*(n) y la desigualdad de consistencia en cada "
        "arista (Hart et al., 1968; Cormen et al., 2022). Este análisis convierte una conjetura del usuario en un hecho "
        "explicable: si la heurística sobreestima, la regla R4 desactiva la garantía de optimalidad de A* y advierte "
        "sobre Greedy y HC antes de ejecutarlos."
    )

    h2("4.3. Base de conocimientos e inferencia")
    p(
        "La base de conocimientos contiene diez reglas de producción. El motor aplica encadenamiento hacia adelante "
        "sobre los hechos del módulo 2: dispara todas las reglas cuyas condiciones se cumplen y construye con ellas la "
        "recomendación, los algoritmos de contraste y la hipótesis. La Tabla 3 presenta identificador, condición, acción "
        "y fundamento técnico de cada regla."
    )
    n = tabla("Reglas IF–THEN de la base de conocimientos", ["ID", "Condición IF", "Acción THEN", "Fundamento"], [
        ["R1", "Faltan datos obligatorios", "No ejecutar y solicitarlos", "Las reglas requieren hechos verificables (Russell & Norvig, 2021)"],
        ["R2", "Costos negativos o nodos inexistentes", "Rechazar la entrada", "UCS y A* exigen costos no negativos (Cormen et al., 2022)"],
        ["R3", "Objetivo inalcanzable", "Reportar 'Sin camino' y contrastar BFS/DFS/UCS", "BFS termina en grafos finitos (Moore, 1959)"],
        ["R4", "Heurística no admisible y objetivo de costo", "Descartar Greedy/A* como garantes; usar UCS", "h no debe sobreestimar h* (Hart et al., 1968; Pearl, 1984)"],
        ["R5", "Menor costo, sin heurística, costos ≥ 0", "Recomendar UCS; contrastar BFS y DFS", "UCS es óptima por costo (Dijkstra, 1959)"],
        ["R6", "Menor costo con heurística admisible", "Recomendar A*; contrastar UCS y Greedy", "A* conserva optimalidad (Hart et al., 1968)"],
        ["R7", "Menos pasos con costos unitarios", "Recomendar BFS; contrastar DFS", "BFS minimiza aristas (Moore, 1959)"],
        ["R8", "Laberinto con Manhattan", "Recomendar A*; contrastar BFS y Greedy", "Manhattan admisible y consistente (Lee, 1961)"],
        ["R9", "Optimización local", "Recomendar HC; contrastar con GA", "HC puede atascarse; GA explora población (Selman & Gomes, 2006; Mitchell, 1998)"],
        ["R10", "Heurística disponible y prioridad de rapidez", "Recomendar Greedy; contrastar con A*", "Greedy expande pocos nodos sin garantía (Doran & Michie, 1966)"],
    ])
    p(
        f"La Tabla {n} muestra que la compatibilidad no se confunde con pertinencia: una técnica compatible puede no "
        "ser adecuada para el objetivo declarado. Greedy, A* y HC son técnicamente ejecutables en C1, pero la regla R6 "
        "selecciona A* por el criterio de costo; en C3 se omiten porque no hay h(n), y en C2 se activa R4 porque la "
        "heurística es engañosa. Cuando falta inicio u objetivo, R1 bloquea la ejecución y el módulo 3 solicita el dato: "
        "el sistema nunca lo inventa. La interfaz muestra las reglas activadas y la hipótesis derivada, de modo que la "
        "recomendación puede auditarse."
    )

    h2("4.4. Ejecución, trazas y presentación")
    p(
        "Cada algoritmo devuelve el mismo conjunto de campos: éxito, ruta, longitud, costo total, nodos descubiertos, "
        "nodos expandidos, tiempo con time.perf_counter y una traza con el nodo actual, la frontera, g(n), h(n), f(n) y "
        "la evaluación local de cada paso. Se distingue entre nodos descubiertos —incorporados por primera vez a la "
        "frontera— y expandidos —extraídos para procesar sus vecinos—, porque el primero mide generación y el segundo "
        "mide trabajo efectivo (Russell & Norvig, 2021). Las figuras resaltan inicio, meta y camino realmente obtenido."
    )
    p(
        "El módulo 6 calcula la mejor opción según el criterio declarado —costo, pasos, expansiones, tiempo u objetivo— "
        "y redacta una conclusión que advierte que un ganador en un criterio no lo es en todos. En HC y GA se registra "
        "la semilla y se reconoce la aleatoriedad y la ausencia de garantía global. La interfaz permite descargar las "
        "trazas en CSV y la evidencia completa en JSON; el script scripts/ejecutar_experimentos.py reproduce todos los "
        "resultados del capítulo 6 y las figuras del anexo."
    )

    salto()

    # ------------------------------------------------- Diseño experimental
    h1("5. Diseño experimental")
    p(
        "La pregunta guía fue: ¿bajo qué condiciones obtiene cada algoritmo el mejor resultado según el criterio "
        "evaluado? Para responderla se definieron ocho casos con propiedades distintas. Todas las comparaciones "
        "pertinentes usan la misma entrada, el mismo inicio y el mismo objetivo; solo cambia la regla de selección del "
        "algoritmo. La Tabla 4 registra los casos, los algoritmos seleccionados y la hipótesis formulada antes de ejecutar."
    )
    filas_casos = [
        ["C1", "Grafo ponderado con heurística admisible", "A → H", "A*, UCS, Greedy, HC, GA",
         "A* y UCS minimizan costo; A* expande igual o menos"],
        ["C2", "Grafo con heurística engañosa", "A → H", "UCS, BFS, Greedy, A*, HC",
         "Greedy y HC siguen h y obtienen peor costo; UCS es óptimo"],
        ["C3", "Grafo ponderado sin heurística", "A → H", "UCS, BFS, DFS",
         "UCS minimiza costo; las informadas se omiten"],
        ["C4", "Objetivo inalcanzable", "A → Z", "BFS, DFS, UCS",
         "Todos terminan sin ruta; HC reporta atasco"],
        ["C5", "Archivo defectuoso", "A → (falta)", "Ninguno",
         "El sistema rechaza la entrada y documenta el error"],
        ["C6", "Laberinto con Manhattan", "0,0 → 6,6", "A*, BFS, Greedy, UCS",
         "A* iguala el costo de UCS con menos expansiones"],
        ["C7", "Optimización con evaluaciones locales", "A → H", "HC, GA",
         "GA no será peor que HC con igual presupuesto"],
        ["C8", "Árbol sin costos (listas)", "A → D", "BFS, DFS",
         "BFS y DFS hallan la ruta; DFS expande menos"],
    ]
    n = tabla("Casos de prueba, algoritmos e hipótesis", ["Caso", "Tipo de JSON", "Inicio/objetivo", "Algoritmos", "Hipótesis"], filas_casos)
    p(
        f"La Tabla {n} cubre un árbol y un grafo (C1, C8), grafos ponderados (C1, C2, C3), un laberinto (C6), un "
        "problema de optimización (C7), una meta inalcanzable (C4) y una prueba de error (C5), conforme a lo solicitado en la "
        "rúbrica. Cada caso declara su criterio, de modo que la comparación se hace contra un objetivo explícito y no "
        "contra una noción vaga de algoritmo superior."
    )
    n = tabla("Métricas registradas", ["Métrica", "Obtención", "Uso"], [
        ["Éxito", "Valor lógico devuelto", "Filtra las comparaciones de calidad"],
        ["Ruta y pasos", "Diccionario de padres; aristas = nodos − 1", "Calidad por número de conexiones"],
        ["Costo total", "Suma de costos de la ruta o de evaluaciones locales", "Calidad por costo"],
        ["Descubiertos", "Nodos insertados por primera vez en la frontera", "Generación"],
        ["Expandidos", "Nodos extraídos para explorar vecinos", "Esfuerzo efectivo"],
        ["Tiempo (ms)", "time.perf_counter", "Esfuerzo observado, con cautela"],
        ["Generaciones/evaluaciones", "Contador del GA", "Presupuesto comparable en optimización"],
    ])
    p(
        f"La Tabla {n} separa calidad de solución y esfuerzo computacional. Los tiempos en milisegundos se interpretan "
        "con cautela: en grafos pequeños dependen más del intérprete y del sistema operativo que del algoritmo, por lo "
        "que no se usan para generalizar eficiencia. En optimización se iguala el presupuesto de evaluaciones, siguiendo "
        "T_eval = P(G + 1) (Mitchell, 1998)."
    )

    salto()

    # ------------------------------------------- Experimentación y resultados
    h1("6. Experimentación y resultados")
    p(
        "Esta sección presenta evidencia real generada por scripts/ejecutar_experimentos.py sobre los ocho casos. "
        "Cada resultado se describe primero y se interpreta después; cuando un algoritmo no se ejecutó se explica la "
        "decisión del sistema experto."
    )

    h2("6.1. Caso C1: grafo ponderado con heurística admisible")
    filas = filas_e1(c1)
    n = tabla("Resultados de la selección en C1 (A → H)",
              ["Algoritmo", "Estado", "Pasos", "Costo", "Descub.", "Expand.", "Tiempo (ms)", "Ruta"],
              [[f["Algoritmo"], f["Estado"], f["Pasos"], f["Costo"], f["Descubiertos"],
                f["Expandidos"], f["Tiempo (ms)"], f["Ruta"]] for f in filas])
    p(
        f"La Tabla {n} muestra que A* y UCS alcanzaron la meta con costo 9, mientras A* expandió "
        f"{next((f['Expandidos'] for f in filas if f['Algoritmo'] == 'A*'), '—')} nodos frente a "
        f"{next((f['Expandidos'] for f in filas if f['Algoritmo'] == 'UCS'), '—')} de UCS. Greedy encontró también "
        "costo 9 en este caso, pero su garantía es distinta: no optimiza g(n) (Doran & Michie, 1966)."
    )
    n = figura("Ruta de menor costo obtenida en C1 (verde: inicio, ámbar: meta, rojo: camino)",
               "figura2_grafo_c1.png")
    p(
        f"La Figura {n} resalta el camino A → C → E → H, de 3 aristas y costo 5 + 1 + 3 = 9. La ruta coincide con la "
        "de UCS porque la heurística es admisible y consistente: A* conserva la optimalidad (Hart et al., 1968)."
    )
    n = tabla("Iteraciones registradas por A* en C1", ["Paso", "Nodo", "g(n)", "h(n)", "f(n)", "Acción"], [
        [t["paso"], t["actual"], t["g"], t["h"], t["f"], t["accion"][:72]]
        for t in next(r for r in c1["experimentos"][0]["resultados"] if r["algoritmo"] == "A*")["traza"]
    ])
    p(
        f"La Tabla {n} es la traza real del algoritmo recomendado. Cada fila identifica el nodo extraído, su costo "
        "acumulado, su estimación y el valor f con el que se ordenó la frontera; esta tabla permite reconstruir por "
        "qué se expandió cada nodo."
    )
    n = figura("Expansiones acumuladas de A* en C1", "figura6_traza_astar.png")
    n2 = figura("Comparación de expansiones y costo en C1", "figura4_comparacion_c1.png")
    p(
        f"Las Figuras {n} y {n2} resumen esfuerzo y calidad. La hipótesis de la regla R6 se cumplió en el costo, pero "
        "la diferencia de expansiones a favor de A* es pequeña porque el grafo tiene ocho nodos: debe interpretarse "
        "como tendencia teórica y no como una medición general (Russell & Norvig, 2021)."
    )

    h2("6.2. Caso C2: heurística engañosa")
    filas = filas_e1(c2)
    n = tabla("Resultados con heurística no admisible (C2)",
              ["Algoritmo", "Estado", "Costo", "Expandidos", "Ruta"],
              [[f["Algoritmo"], f["Estado"], f["Costo"], f["Expandidos"], f["Ruta"]] for f in filas])
    p(
        f"Como se observa en la Tabla {n}, UCS y A* obtuvieron costo 4 con la ruta A → C → H, mientras Greedy y HC "
        "siguieron el valor engañoso de h(B) = 0, tomaron A → B → H y pagaron costo 21. El validador detectó que h(C) "
        "= 10 sobreestima el costo real 1, activó R4 y advirtió antes de la ejecución."
    )
    n = figura("Ruta de UCS frente a la heurística engañosa en C2", "figura5_grafo_c2.png")
    p(
        f"La Figura {n} muestra la ruta correcta de UCS. La interpretación es conceptual: Greedy ignora el costo ya "
        "recorrido y HC solo mira el mejor vecino, de modo que una heurística atractiva pero falsa los desvía; UCS no "
        "usa h(n) y conserva la optimalidad con costos no negativos (Pearl, 1984; Russell & Norvig, 2021). A* logró el "
        "mismo costo en esta instancia, pero la teoría no se lo garantiza sin admisibilidad (Hart et al., 1968)."
    )

    h2("6.3. Caso C3: ausencia de heurística")
    filas = filas_e1(c3)
    n = tabla("Resultados sin campo heuristica (C3)",
              ["Algoritmo", "Estado", "Costo", "Expandidos", "Ruta o motivo"],
              [[f["Algoritmo"], f["Estado"], f["Costo"], f["Expandidos"], f["Ruta"] or f["Detalle"]] for f in filas])
    p(
        f"La Tabla {n} muestra que UCS obtuvo el menor costo (9), BFS la ruta de menos pasos y DFS una ruta válida de "
        "costo mayor. Greedy, A* y HC aparecen como OMITIDOS con el motivo explícito: el JSON no contiene h(n). La "
        "decisión corresponde a la regla R5 y a la condición de compatibilidad del módulo 4; ejecutar una búsqueda "
        "informada sin información sería una simulación sin fundamento (Russell & Norvig, 2021)."
    )

    h2("6.4. Caso C4: objetivo inalcanzable y C5: validación fallida")
    filas = filas_e1(c4)
    n = tabla("Comportamiento ante una meta inalcanzable (C4)",
              ["Algoritmo", "Estado", "Expandidos", "Ruta"],
              [[f["Algoritmo"], f["Estado"], f["Expandidos"], f["Ruta"]] for f in filas])
    p(
        f"La Tabla {n} confirma que BFS, DFS y UCS agotaron los nodos alcanzables y terminaron sin camino. El sistema "
        "había detectado la condición en el módulo 2 y activó R3, por lo que la ausencia de ruta se reportó como un "
        "hecho del grafo y no como un error de los algoritmos. HC, que requiere heurística, se omitió."
    )
    n = tabla("Validación fallida del caso C5", ["Comprobación", "Resultado"], [
        ["Campo objetivo", "Ausente: se solicita mediante pregunta dinámica"],
        ["Costo de A→B", "−2: error, se suspende la ejecución"],
        ["Reglas activadas", ", ".join(c5["reglas_activadas"])],
        ["Decisión", "No se ejecuta ningún algoritmo (R1 y R2)"],
    ])
    p(
        f"La Tabla {n} documenta la prueba de error exigida. A diferencia de una versión anterior que terminaba con "
        "una excepción, el sistema identifica ahora el dato faltante y el costo inválido, los muestra en la interfaz y "
        "bloquea la inferencia. Esta conducta es la aplicación directa de R1 y R2 y hace verificable el módulo 2."
    )

    h2("6.5. Caso C6: laberinto")
    filas = filas_e1(c6)
    n = tabla("Resultados sobre el laberinto (C6)",
              ["Algoritmo", "Estado", "Pasos", "Expandidos", "Ruta (inicio)"],
              [[f["Algoritmo"], f["Estado"], f["Pasos"], f["Expandidos"], f["Ruta"][:34] + " ..."] for f in filas])
    p(
        f"La Tabla {n} indica que los cuatro algoritmos encontraron un camino de 18 pasos, que es el mínimo porque el "
        "laberinto tiene una sola salida alcanzable. A* y Greedy expandieron menos nodos que BFS y UCS, gracias a la "
        "distancia Manhattan calculada automáticamente por el validador. La regla R8 seleccionó A* y la hipótesis se "
        "cumplió en esfuerzo, no en costo, porque todos los movimientos cuestan 1 (Lee, 1961; Russell & Norvig, 2021)."
    )
    n = figura("Laberinto C6 con el camino obtenido", "figura3_laberinto_c6.png")
    p(
        f"La Figura {n} resalta inicio, meta y camino sobre la matriz original. La imagen se genera con el mismo JSON "
        "que consumen los algoritmos: la celda libre se convierte en vértice y cada movimiento permitido en una arista "
        "de costo unitario, sin duplicar representaciones."
    )

    h2("6.6. Caso C7: optimización local con presupuesto igualado")
    filas = filas_e1(c7)
    n = tabla("HC frente al algoritmo genético en C7",
              ["Algoritmo", "Estado", "Valor objetivo", "Expandidos/Evaluaciones", "Ruta"],
              [[f["Algoritmo"], f["Estado"], f["Costo"],
                f["Expandidos"], f["Ruta"]] for f in filas])
    p(
        f"La Tabla {n} muestra que HC alcanzó el objetivo con valor 11 mediante la ruta A → B → D → H, y que el GA "
        "encontró el mismo valor con una población de 12 individuos y un presupuesto de 240 evaluaciones. El GA "
        "registró la semilla 7 para hacer reproducible el resultado. La hipótesis de R9 —GA no peor que HC— se cumplió "
        "en igualdad en esta instancia, pero el resultado no demuestra superioridad general: ambos son estocásticos o "
        "locales y ninguno garantiza el óptimo global (Selman & Gomes, 2006; Mitchell, 1998)."
    )
    p(
        "La comparación es válida porque HC y GA optimizan la misma suma de evaluaciones locales de las transiciones "
        "sobre los mismos estados. Los números de las aristas se trataron como evaluaciones del movimiento y no como "
        "el costo acumulado de una ruta, siguiendo la precisión del manual sobre la implementación vista en clase."
    )

    h2("6.7. Discusión comparativa global")
    filas = filas_e1(c1)
    n = tabla("Comparación global de algoritmos sobre C1",
              ["Algoritmo", "Estado", "Pasos", "Costo", "Expandidos", "Tiempo (ms)"],
              [[f["Algoritmo"], f["Estado"], f["Pasos"], f["Costo"], f["Expandidos"], f["Tiempo (ms)"]]
               for f in filas])
    n2 = figura("Esfuerzo y calidad de la solución en C1", "figura4_comparacion_c1.png")
    p(
        f"La Tabla {n} y la Figura {n2} muestran que la elección depende del criterio. Para menos pasos, BFS es la "
        "referencia; para menor costo con costos no negativos, UCS y A*; para rapidez con heurística informativa, "
        "Greedy; para optimización local, HC y GA. Ningún algoritmo gana en todas las comparaciones: declarar un "
        "ganador universal sería confundir criterios distintos (Russell & Norvig, 2021). Las diferencias de "
        "milisegundos observadas no se generalizan por el tamaño reducido de los grafos."
    )

    salto()

    # ------------------------------------------------------ Conclusiones
    h1("7. Conclusiones y trabajo futuro")
    p(
        "El sistema desarrollado cumplió el objetivo general: analiza JSON, deduce hechos, aplica reglas IF–THEN, "
        "selecciona un algoritmo y algoritmos de contraste, ejecuta los experimentos, registra trazas y emite una "
        "conclusión según el criterio declarado. La evidencia de ocho casos muestra que la recomendación cambia con "
        "las propiedades del problema: A* en C1 y C6, UCS en C2 y C3, BFS en C4 y C8, y HC en C7. Los seis módulos "
        "quedaron implementados y la interfaz gráfica hace reproducible el flujo."
    )
    p(
        "El aporte principal es que la selección deja de ser una lista de algoritmos ejecutados y pasa a ser una "
        "decisión explicable: cada recomendación se apoya en reglas con fundamento bibliográfico, cada omisión se "
        "justifica y cada conclusión distingue pasos de costo y esfuerzo de calidad. La validación de la heurística "
        "contra el costo real añade una comprobación que el marco teórico exige y que no estaba presente en la versión "
        "inicial (Hart et al., 1968; Russell & Norvig, 2021)."
    )
    p("Dos limitaciones del sistema son:")
    lista([
        "La heurística de grafos generales debe ser proporcionada por el usuario; el sistema la verifica, pero no la "
        "deriva automáticamente salvo en laberintos, donde usa Manhattan. Sin h(n), Greedy, A* y HC se omiten.",
        "Los resultados de HC y GA dependen de la semilla y del presupuesto de evaluaciones; una sola ejecución no "
        "permite estimar variabilidad, y los tiempos en grafos pequeños no son comparables entre máquinas.",
    ])
    p(
        "Como trabajo futuro se prevé: generar heurísticas automáticas para grafos mediante puntos de referencia; "
        "permitir editar h(n) desde la interfaz y recalcular la recomendación; ejecutar múltiples semillas con "
        "intervalos de confianza en optimización; y exportar el reporte desde la propia aplicación. Estas mejoras "
        "mantienen el diseño modular actual y no requieren cambiar la base de conocimientos."
    )

    # ------------------------------------------------------------ Referencias
    h1("8. Referencias")
    referencias = [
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
    ]
    for referencia in referencias:
        p(referencia)

    # -------------------------------------------------------------- Anexos
    salto()
    h1("Anexos")
    h2("A. Instrucciones de ejecución")
    lista([
        "Requisitos: Python 3.10 o superior; dependencias en requirements.txt (streamlit, matplotlib).",
        "Instalación: python -m pip install -r requirements.txt",
        "Interfaz: streamlit run app.py y abrir la URL que muestra la terminal.",
        "Reproducción de evidencias: python scripts/ejecutar_experimentos.py",
        "Pruebas automáticas: python -m unittest discover -s tests -v",
    ])
    p(
        "La carpeta casos/ contiene los ocho JSON analizados. Cada caso puede cargarse desde el selector de la interfaz "
        "o mediante el botón de subida de archivos; el sistema muestra el JSON normalizado y las decisiones tomadas."
    )

    h2("B. JSON completo del caso C1")
    p(
        "El siguiente objeto describe el grafo ponderado con heurística admisible usado en la sección 6.1. "
        "El campo criterio declara que se desea minimizar el costo acumulado."
    )
    bloques.append({"tipo": "codigo", "texto": __import__("json").dumps(c1["json"], ensure_ascii=False, indent=2)})

    h2("C. Tabla ampliada de iteraciones de A* en C1")
    n = tabla("Traza completa de A* en C1", ["Paso", "Nodo", "Frontera", "g(n)", "h(n)", "f(n)"], [
        [t["paso"], t["actual"], ", ".join(t["frontera"][:10]), t["g"], t["h"], t["f"]]
        for t in next(r for r in c1["experimentos"][0]["resultados"] if r["algoritmo"] == "A*")["traza"]
    ])
    p(
        f"La Tabla {n} complementa la Tabla 7 con el estado de la frontera en cada expansión. Las entradas obsoletas "
        "se descartan al extraerlas comparando su g con el mejor registrado, de acuerdo con la implementación descrita "
        "en la sección 4.4 (Russell & Norvig, 2021)."
    )

    h2("D. Evidencia de la interfaz gráfica")
    n = figura("Componentes de la interfaz Streamlit: carga, validación, inferencia y resultados",
               "figura7_interfaz.jpg", 15.0)
    p(
        f"La Figura {n} muestra la aplicación en ejecución. La barra lateral contiene el selector de casos y el "
        "componente visible de carga de archivos; las pestañas organizan los seis módulos y permiten descargar tablas "
        "y evidencia. Las capturas de las rutas se presentan en las figuras 2, 5 y 6."
    )

    return bloques
