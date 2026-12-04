"""Contenido del reporte técnico conforme a la guía de redacción y la actividad de marco teórico.

Cada algoritmo incluye: definición y fundamentos, funcionamiento con diagrama, requisitos e
información de entrada, propiedades, ventajas y limitaciones, aplicaciones y ejemplo.
El contenido se alimenta de los resultados reales de evidencias.json.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from motor import visualizacion as vis

Bloque = Dict[str, Any]
FIGURAS = Path(__file__).resolve().parent / "figuras"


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
        bloques.append({
            "tipo": "tabla", "numero": numero_tabla, "titulo": titulo,
            "cabeceras": cabeceras, "filas": [[str(c) for c in fila] for fila in filas],
        })
        return numero_tabla

    def figura(titulo: str, archivo: str, ancho_cm: float = 13.0) -> int:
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
        return registro.get("experimentos", [{}])[0].get("comparacion", {}).get("filas", [])

    c1, c2, c3 = caso("caso1"), caso("caso2"), caso("caso3")
    c4, c5, c6 = caso("caso4"), caso("caso5"), caso("caso6")
    c7, c8 = caso("caso7"), caso("caso8")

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
        vis.dibujar_diagrama(pasos, decision, str(FIGURAS / archivo_diagrama),
                             f"Esquema de funcionamiento: {titulo.split('. ')[-1]}")
        figura(f"Esquema de funcionamiento de {titulo.split('. ')[-1]}", archivo_diagrama, 9.0)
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
        p(f"La Tabla {n} muestra las iteraciones del ejemplo. {interpretacion}")
        nota(f"Referencias (fuentes indexadas en Google Scholar): {referencias}")

    # --------------------------------------------------------- 1 y 2
    h1("1. Introducción")
    p(
        "Seleccionar un algoritmo de búsqueda exige relacionar la estructura del problema con la información "
        "disponible y el criterio de calidad. Un mismo grafo puede tener una ruta con menos pasos, otra de menor "
        "costo y otra que se obtiene expandiendo menos nodos; por ello ejecutar todas las técnicas sin distinción "
        "entrega datos, pero no una recomendación."
    )
    p(
        "Este trabajo desarrolla un sistema experto basado en IA simbólica que analiza problemas descritos en JSON, "
        "aplica reglas IF–THEN, ejecuta los algoritmos pertinentes con trazas y explica la comparación. El reporte "
        "presenta primero los fundamentos de cada algoritmo, después el diseño del sistema y, por último, la "
        "experimentación real con ocho casos."
    )

    h1("2. Objetivos")
    p(
        "Desarrollar e implementar un sistema experto basado en reglas que analice problemas en JSON, infiera el "
        "algoritmo adecuado según un criterio declarado, ejecute los experimentos con trazas reproducibles y compare "
        "resultados para justificar recomendaciones con evidencia."
    )
    p(
        "Los objetivos específicos son: analizar estructura, dirección, costos y heurísticas; inferir algoritmos con "
        "reglas IF–THEN; registrar iteraciones; comparar métricas bajo condiciones iguales; y justificar por qué una "
        "técnica conviene más que otra en cada criterio."
    )

    # --------------------------------------------------------- 3 marco teórico
    h1("3. Marco teórico")
    p(
        "La actividad consistió en investigar los fundamentos, características, funcionamiento y aplicaciones de los "
        "algoritmos de búsqueda y optimización, para identificar los criterios que permiten seleccionar el más "
        "adecuado según las condiciones del problema. Cada algoritmo se presenta con la misma estructura y fuentes "
        "académicas verificables."
    )

    h2("3.1. Inteligencia artificial simbólica y sistemas expertos")
    p(
        "La inteligencia artificial simbólica sostiene que un sistema que manipula símbolos mediante reglas puede "
        "exhibir comportamiento inteligente y que resolver un problema equivale a buscar una secuencia de "
        "transformaciones desde el estado inicial hasta uno que cumpla la meta. El proyecto no aprende de ejemplos: "
        "representa el conocimiento de forma explícita y razona con él."
    )
    p(
        "Un sistema experto separa la base de conocimientos —hechos y reglas— del motor de inferencia. Las reglas de "
        "producción tienen la forma SI condición ENTONCES acción y se aplican por encadenamiento hacia adelante "
        "cuando los datos se conocen primero. En este sistema los hechos se obtienen al validar el JSON y las reglas "
        "conectan esos hechos con la recomendación y los algoritmos de contraste. Referencias: Newell & Simon (1976), "
        "Buchanan & Shortliffe (1984), Brachman & Levesque (2004) y Russell & Norvig (2021)."
    )

    h2("3.2. Representación de árboles, grafos y laberintos")
    p(
        "El espacio de estados se modela como un grafo G = (V, E), con vértices V, aristas E y costo no negativo por "
        "arista c: E → R≥0. Un árbol es un grafo conexo sin ciclos, mientras que en un grafo general un nodo puede "
        "alcanzarse por varios caminos y se requiere registrar visitados. La lista de adyacencia ocupa V + E y es "
        "adecuada para grafos dispersos; la matriz ocupa V² posiciones."
    )
    p(
        "Un laberinto se convierte en grafo tomando cada celda libre como vértice y conectándola con sus vecinas en "
        "cuatro direcciones con costo unitario. El sistema usa una sola representación interna para árboles, grafos y "
        "laberintos y admite los formatos JSON de la documentación y del manual, incluidas listas de vecinos con "
        "costo implícito. Referencias: Cormen et al. (2022), Lee (1961) y Russell & Norvig (2021)."
    )

    h2("3.3. Criterios y notación")
    p(
        "La completitud indica si existe garantía de hallar solución; la optimalidad, si la solución es la mejor según "
        "un criterio; la complejidad temporal y espacial mide cómo crecen el trabajo y la memoria. La notación emplea "
        "b como factor de ramificación, d como profundidad de la solución menos profunda, m como profundidad máxima, "
        "C* como costo óptimo y ε como costo mínimo positivo."
    )
    p(
        "El costo acumulado g(n) se actualiza como g(n′) = g(n) + c(n, n′); la función de evaluación es f(n) = g(n) + "
        "h(n). Para conservar la optimalidad, h(n) ≤ h*(n) debe ser admisible y, si cumple h(n) ≤ c(n, n′) + h(n′), "
        "también es consistente. En laberintos de costo unitario, la distancia Manhattan "
        "h(n) = |xn − xmeta| + |yn − ymeta| es admisible y consistente. Referencias: Hart et al. (1968), Pearl (1984) "
        "y Russell & Norvig (2021)."
    )

    # ---------------------------------------------------------- Algoritmos
    algoritmo(
        "3.4. Búsqueda en anchura (BFS)",
        "La búsqueda en anchura, Breadth-First Search en inglés, es una técnica no informada que explora todos los "
        "nodos de un nivel antes de pasar al siguiente. Su objetivo principal es devolver la ruta con menor número de "
        "aristas. Se distingue por usar una cola FIFO y por expandir por niveles, a diferencia de la pila LIFO de DFS.",
        "El proceso inicia colocando el nodo inicial en la cola y marcándolo como visitado. En cada iteración se extrae "
        "el frente, se cuentan los nodos expandidos y se encolan los vecinos aún no visitados, guardando el padre de "
        "cada uno. La búsqueda continúa mientras la cola no esté vacía. Se determina que encontró la solución cuando "
        "el nodo extraído es la meta; en ese momento se reconstruye la ruta con el diccionario de padres.",
        ["Insertar inicio en la cola y marcarlo visitado",
         "Extraer el frente y registrar la expansión",
         "Encolar vecinos no visitados y guardar sus padres"],
        "¿El nodo extraído es la meta?", "diagrama_bfs.png",
        "Requiere un JSON con inicio, objetivo y grafo; los costos son opcionales y se asumen unitarios, por lo que no "
        "necesita heurística. El espacio de búsqueda debe tener ramificación finita y ser finito para garantizar su "
        "terminación. En el proyecto se aplica sobre el formato de listas de vecinos del caso C8 y sobre laberintos, "
        "donde cada celda libre se trata como nodo con aristas de costo uno.",
        [
            ["Completitud", "Sí, si la ramificación b es finita y existe solución a profundidad finita; en grafos finitos termina al registrar visitados."],
            ["Optimalidad", "Solo garantiza menos aristas; Minimiza costo únicamente cuando todas las aristas tienen el mismo costo."],
            ["Complejidad temporal", "O(b^d) en árboles; O(V + E) en grafos finitos con lista de adyacencia."],
            ["Complejidad espacial", "O(b^d) porque conserva toda la frontera; O(V) en un grafo finito."],
        ],
        ["Garantiza la ruta con menos pasos, útil cuando cada transacción o conexión equivale a una unidad.",
         "Es completa bajo ramificación finita y su orden por niveles es predecible y fácil de trazar.",
         "La reconstrucción con padres entrega la ruta completa sin recalcular recorridos."],
        ["Consume mucha memoria al conservar la frontera completa, problema grave en búsquedas profundas.",
         "Ignora diferencias de costo: una ruta con menos transbordos puede ser más cara.",
         "Debe expandir muchos nodos antes de alcanzar una solución profunda."],
        [
            ["Red de estaciones", "Problema: mínimo número de transbordos. Datos: estaciones como nodos y enlaces unitarios.", "Ruta con menos conexiones.", "Conviene porque explora por niveles; limitación: no minimiza tarifa si varía."],
            ["Laberinto con salida cercana", "Problema: camino más corto en celdas. Datos: matriz y cuatro direcciones.", "Camino con menos movimientos.", "Conviene con costo unitario; limitación: alta memoria en laberintos extensos."],
        ],
        "En el caso C8 se usa el árbol A, B, C, D, E con inicio A y objetivo D. La representación son listas de "
        "vecinos y el criterio es menos pasos. El recorrido procesa A, B, C y D; la solución es A → B → D.",
        [["1", "A", "Encola B y C"], ["2", "B", "Encola D"], ["3", "C", "Encola E"], ["4", "D", "Meta: termina"]],
        "La ruta tiene dos aristas, el mínimo en el árbol. Esto confirma la propiedad de BFS, pero no implica que sea "
        "la de menor costo en un grafo con pesos distintos (Moore, 1959; Cormen et al., 2022).",
        "Moore (1959); Cormen et al. (2022); Russell & Norvig (2021).",
    )

    algoritmo(
        "3.5. Búsqueda en profundidad (DFS)",
        "La búsqueda en profundidad, Depth-First Search en inglés, es una técnica no informada que expande primero el "
        "nodo más profundo de la frontera. Su objetivo es alcanzar una meta avanzando por una rama hasta agotarla. Se "
        "distingue por la pila LIFO y por no emplear costos ni heurísticas.",
        "Inicia apilando el nodo inicial. En cada paso extrae el tope, lo marca como visitado y apila sus vecinos en "
        "orden inverso para conservar el orden natural de exploración. La búsqueda continúa mientras existan nodos en "
        "la pila; los nodos ya visitados que reaparecen se descartan. La meta se detecta al extraer el nodo y la ruta "
        "se reconstruye desde el diccionario de padres.",
        ["Apilar inicio y preparar el conjunto de visitados",
         "Extraer el tope de la pila y contar la expansión",
         "Apilar vecinos no visitados en orden inverso"],
        "¿El nodo extraído es la meta?", "diagrama_dfs.png",
        "Utiliza el mismo JSON que BFS: inicio, objetivo y grafo, sin exigir costos ni heurística. Requiere un control "
        "de visitados para terminar en grafos finitos, porque sin él puede ciclar; en espacios infinitos o con ramas "
        "infinitas no hay garantía de terminación. En C8 se aplica sobre el árbol de listas de vecinos.",
        [
            ["Completitud", "En grafos finitos, sí si se registran visitados; no en espacios infinitos ni con ramas infinitas."],
            ["Optimalidad", "No: la primera ruta encontrada puede no ser la más corta ni la de menor costo."],
            ["Complejidad temporal", "O(b^m) en árboles; O(V + E) en un grafo finito."],
            ["Complejidad espacial", "O(bm) en árboles, menor que BFS; O(V) en grafos finitos."],
        ],
        ["Su implementación es sencilla y requiere poca memoria en árboles.",
         "Puede encontrar rápidamente una solución profunda sin explorar niveles superficiales completos.",
         "El control de visitados permite detectar ciclos en recorridos de dependencias."],
        ["No garantiza la ruta más corta ni la de menor costo.",
         "Puede recorrer una rama extensa antes de considerar alternativas mejores.",
         "Sin visitados puede quedar atrapada en un ciclo infinito."],
        [
            ["Análisis de dependencias", "Problema: recorrer cadenas de tareas y detectar ciclos. Datos: tareas y dependencias dirigidas.", "Orden de dependencias y ciclos detectados.", "Conviene por su bajo consumo de memoria; limitación: no optimiza tiempo ni costo."],
            ["Laberinto con cualquier salida", "Problema: encontrar una salida, no necesariamente la mejor. Datos: matriz y movimientos permitidos.", "Cualquier camino hacia una celda de salida.", "Conviene porque avanza rápido en profundidad; limitación: camino puede ser muy largo."],
        ],
        "Con el árbol de C8, inicio A y objetivo D, la pila contiene A y después B; el orden procesado es A, B y D. "
        "La solución obtenida es A → B → D, de dos pasos.",
        [["1", "A", "Apila C y B"], ["2", "B", "Apila D"], ["3", "D", "Meta: termina"]],
        "En este árbol DFS coincide con BFS, pero en un grafo con varias ramas la primera ruta hallada no garantiza "
        "ser la mínima (Tarjan, 1972; Cormen et al., 2022).",
        "Tarjan (1972); Cormen et al. (2022); Russell & Norvig (2021).",
    )

    algoritmo(
        "3.6. Búsqueda de costo uniforme (UCS)",
        "La búsqueda de costo uniforme, Uniform Cost Search en inglés, es una técnica no informada que expande el nodo "
        "de menor costo acumulado g(n). Es una variante del algoritmo de Dijkstra que termina al extraer la meta. Su "
        "objetivo es minimizar el costo total, no el número de pasos.",
        "Inicia con el nodo inicial y g = 0 en una cola de prioridad. En cada iteración extrae el menor g, descarta "
        "entradas obsoletas y genera vecinos sumando el costo de la arista. Si encuentra un camino más barato a un nodo "
        "ya conocido, actualiza su costo y su padre. La condición de parada es la extracción de la meta, no su "
        "descubrimiento; la ruta se reconstruye con los padres.",
        ["Insertar inicio con g = 0 en la cola de prioridad",
         "Extraer el nodo de menor g y descartar entradas obsoletas",
         "Actualizar mejores costos, padres y reinsertar vecinos"],
        "¿El nodo extraído es la meta?", "diagrama_ucs.png",
        "Necesita un JSON con costos de arista no negativos; el sistema asume costo uno si no se declaran y lo informa. "
        "No requiere heurística. Para árboles infinitos se requiere además un costo mínimo positivo ε > 0. Los costos "
        "negativos invalidan su garantía y son rechazados por el módulo de validación.",
        [
            ["Completitud", "Sí si hay solución y los costos son no negativos; en árboles infinitos se requiere ε > 0."],
            ["Optimalidad", "Sí con costos no negativos y prueba de meta al extraer; con aristas negativas se pierde."],
            ["Complejidad temporal", "O(b^(1 + C*/ε)) en árboles; O((V + E) log V) con montículo en grafos finitos."],
            ["Complejidad espacial", "Igual orden que el tiempo, porque conserva la frontera y los mejores costos."],
        ],
        ["Encuentra la ruta de menor costo cuando los pesos varían.",
         "Corrige rutas previamente descubiertas al encontrar alternativas más baratas.",
         "No depende de estimaciones heurísticas, aplicable cuando solo se conocen costos reales."],
        ["Puede almacenar una frontera muy grande al explorar en todas direcciones.",
         "No usa información sobre la meta, por lo que expande nodos innecesarios.",
         "Las aristas negativas invalidan su optimalidad y obligan a rechazar la entrada."],
        [
            ["Navegación por tarifa", "Problema: ruta más barata entre dos puntos. Datos: nodos, enlaces y tarifas no negativas.", "Ruta de menor tarifa total.", "Conviene porque minimiza g(n); limitación: frontera grande en maps extensos."],
            ["Enrutamiento de redes", "Problema: camino de menor métrica de costo. Datos: routers, enlaces y pesos.", "Ruta óptima según la métrica.", "Conviene con pesos positivos; limitación: ignora la ubicación de la meta."],
        ],
        "En C1, inicio A y meta H, la tabla siguiente resume las extracciones de la ejecución real: UCS obtiene A → C → "
        "E → H con costo 5 + 1 + 3 = 9.",
        [["1", "A (g=0)", "Descubre B(2) y C(5)"], ["2", "C (g=5)", "Mejora E a 6 y descubre F(7)"],
         ["3", "E (g=6)", "Genera H(9)"], ["4", "H (g=9)", "Meta extraída: termina"]],
        "El resultado es óptimo porque los costos no negativos y la prueba de meta al extraer cumplen las condiciones "
        "de optimalidad (Dijkstra, 1959; Felner, 2011).",
        "Dijkstra (1959); Felner (2011); Russell & Norvig (2021).",
    )

    algoritmo(
        "3.7. Búsqueda voraz primero el mejor (Greedy)",
        "La búsqueda voraz primero el mejor, Greedy Best-First Search en inglés, es una técnica informada que expande "
        "el nodo con menor valor de h(n), es decir, el que parece más cercano a la meta. Ignora el costo recorrido y "
        "se distingue por usar solo la heurística para ordenar la frontera.",
        "Inicia insertando el nodo inicial con su h(n) en una cola de prioridad. En cada paso extrae el menor h, marca "
        "los vecinos como visitados al descubrirlos y los inserta con su estimación. La búsqueda continúa mientras la "
        "cola no esté vacía. La solución se reconoce al extraer la meta y se reconstruye con los padres; no se "
        "reinserta un nodo aunque aparezca una ruta más barata.",
        ["Insertar inicio ordenado por h(n) en la cola de prioridad",
         "Extraer el nodo de menor h y registrar la expansión",
         "Descubrir vecinos y asignarles prioridad según h(n)"],
        "¿El nodo extraído es la meta?", "diagrama_greedy.png",
        "Requiere que el JSON contenga heurística definida respecto del mismo objetivo; el sistema omite Greedy si el "
        "campo no existe. Conviene que h(n) sea admisible, aunque el algoritmo no lo exige para ejecutarse. Funciona "
        "sobre el mismo grafo o laberinto que las demás técnicas y debe registrar visitados para evitar ciclos.",
        [
            ["Completitud", "En grafos finitos con visitados, sí; no está garantizada en espacios infinitos o con ciclos."],
            ["Optimalidad", "No: una estimación atractiva puede llevar a una ruta de costo elevado."],
            ["Complejidad temporal", "O(b^m) en el peor caso en árboles; mejora quando la heurística es informativa."],
            ["Complejidad espacial", "O(b^m) en el peor caso, por la frontera y el registro de visitados."],
        ],
        ["Suele expandir pocos nodos cuando la heurística es informativa.",
         "Llega rápido a una solución en laberintos con Manhattan.",
         "Su implementación es simple porque solo ordena por h(n)."],
        ["No garantiza la ruta de menor costo al ignorar g(n).",
         "Depende por completo de la calidad de la heurística.",
         "Una heurística engañosa puede desviarlo hacia rutas caras."],
        [
            ["Laberintos con Manhattan", "Problema: acercarse rápido a la salida. Datos: matriz y distancia Manhattan.", "Camino encontrado con pocas expansiones.", "Conviene por su rapidez; limitación: no asegura el camino más corto."],
            ["Búsqueda de rutas exploratorias", "Problema: obtener una ruta plausible de inmediato. Datos: grafo y estimación de cercanía.", "Ruta rápida hacia la meta estimada.", "Conviene como primera aproximación; limitación: puede ser costosa."],
        ],
        "En C2 la heurística es engañosa: h(B) = 0 y h(C) = 10, aunque C es el camino barato. Desde A, Greedy elige B "
        "y obtiene la ruta A → B → H con costo 1 + 20 = 21.",
        [["1", "A (h=5)", "Descubre B(h=0) y C(h=10)"], ["2", "B (h=0)", "Descubre H(h=0)"],
         ["3", "H (h=0)", "Meta extraída: costo 21"]],
        "El resultado muestra que la rapidez no implica calidad: UCS logró costo 4 en el mismo caso. Por eso el sistema "
        "advierte cuando la heurística no es admisible (Doran & Michie, 1966; Pearl, 1984).",
        "Doran & Michie (1966); Pearl (1984); Russell & Norvig (2021).",
    )

    algoritmo(
        "3.8. Búsqueda A*",
        "A* es una técnica informada que ordena la frontera por f(n) = g(n) + h(n), combinando el costo acumulado y la "
        "estimación restante. Su objetivo es obtener la ruta de menor costo con menos expansiones que UCS. Si h(n) es "
        "cero se comporta como UCS y, si se ignora g(n), como Greedy.",
        "Inicia con el nodo inicial, g = 0 y f = h(inicio). En cada iteración extrae el menor f, descarta entradas "
        "obsoletas y genera vecinos con nuevo g. Conserva el mejor g conocido y reinserta nodos cuando aparece un "
        "camino mejor, lo que permite reabrirlos. La meta se detecta al extraerla y el costo devuelto es su g.",
        ["Insertar inicio con f = g + h en la cola de prioridad",
         "Extraer menor f y verificar si la entrada está obsoleta",
         "Actualizar mejores g y reinsertar vecinos con su f"],
        "¿El nodo extraído es la meta?", "diagrama_astar.png",
        "Requiere heurística admisible para garantizar optimalidad en árboles y consistente en grafos con visitados; "
        "además exige costos no negativos. El JSON debe incluir el campo heuristica referido al mismo objetivo, o una "
        "matriz de laberinto de la que el sistema derive Manhattan. La heurística debe recalcularse si cambia la meta.",
        [
            ["Completitud", "Sí en grafos finitos; en árboles infinitos depende de un costo mínimo positivo y de una heurística adecuada."],
            ["Optimalidad", "Sí con h admisible en búsqueda sobre árboles o consistente sobre grafos con visitados."],
            ["Complejidad temporal", "Exponencial en el peor caso, pero una heurística precisa reduce las expansiones."],
            ["Complejidad espacial", "Conserva frontera y visitados, por lo que puede requerir mucha memoria."],
        ],
        ["Garantiza el menor costo bajo sus condiciones y suele expandir menos que UCS.",
         "Con heurística consistente, ningún algoritmo con la misma información expande menos nodos.",
         "Equilibra costo ya pagado y estimación futura, evitando el sesgo de Greedy."],
        ["Exige una heurística válida y actualizada respecto de la meta.",
         "Su consumo de memoria crece con la frontera y los visitados.",
         "Sin admisibilidad pierde la garantía de optimalidad."],
        [
            ["Planeación de rutas en mapas", "Problema: ruta mínima entre dos puntos. Datos: grafo vial, costos y distancia estimada.", "Ruta de menor costo.", "Conviene con Manhattan admisible; limitación: memoria en mapas grandes."],
            ["Resolución de laberintos", "Problema: salir con menos celdas exploradas. Datos: matriz y Manhattan.", "Camino mínimo en pasos.", "Conviene porque Manhattan es consistente; limitación: recalcular si cambia la meta."],
        ],
        "En C1, con inicio A y meta H, A* expande los nodos de menor f. La ejecución real obtiene A → C → E → H con "
        "costo 9 y menos expansiones que UCS.",
        [["1", "A: f=8", "Descubre B y C"], ["2", "C: f=9", "Descubre E y F"],
         ["3", "E: f=9", "Genera H con f=9"], ["4", "H: f=9", "Meta extraída: costo 9"]],
        "La heurística de C1 es admisible y consistente, por lo que el resultado es óptimo. En C2, en cambio, la "
        "heurística no es admisible y la garantía desaparece (Hart et al., 1968; Russell & Norvig, 2021).",
        "Hart et al. (1968); Pearl (1984); Russell & Norvig (2021).",
    )

    algoritmo(
        "3.9. Escalada de colinas (Hill Climbing)",
        "La escalada de colinas, Hill Climbing en inglés, es una búsqueda local heurística que se mueve de forma "
        "repetida al mejor vecino del estado actual. Su objetivo es mejorar una evaluación local hasta alcanzar un "
        "mínimo. Se distingue por no conservar un árbol de búsqueda y por poder detenerse en un mínimo local.",
        "Inicia en el estado inicial y evalúa sus vecinos inmediatos. Selecciona el de menor valor de h(n) o de la "
        "evaluación local de la transición. Acepta el movimiento si mejora el valor y, en la variante con movimientos "
        "laterales, también cuando empata hasta un límite. Continúa mientras haya vecinos no visitados y la mejora sea "
        "posible. Se detiene en mínimo local, meseta agotada o meta.",
        ["Partir del estado inicial y evaluar sus vecinos",
         "Elegir el vecino con menor evaluación local",
         "Aceptar mejora o movimiento lateral dentro del límite"],
        "¿Mejora el vecino o agotó los laterales?", "diagrama_hc.png",
        "Requiere h(n) o evaluaciones locales declaradas en las aristas mediante el campo evaluacion. Los números de "
        "las transiciones se interpretan como evaluaciones del movimiento y no como costo acumulado. No requiere "
        "frontera ni costos de ruta, y debe fijarse un límite de movimientos laterales para evitar ciclos en mesetas.",
        [
            ["Completitud", "No: puede detenerse en un mínimo local o agotar los movimientos laterales sin llegar a la meta."],
            ["Optimalidad", "No garantiza el óptimo global; solo informa sobre una solución local."],
            ["Complejidad temporal", "O(kb), con k movimientos y hasta b vecinos por estado."],
            ["Complejidad espacial", "O(k) adicional, porque conserva solo el camino recorrido."],
        ],
        ["Evalúa únicamente vecinos inmediatos, con bajo consumo de memoria.",
         "Los movimientos laterales permiten atravesar mesetas cortas.",
         "Es sencillo de implementar y rápido cuando la evaluación es informativa."],
        ["Puede quedarse en un mínimo local aunque exista una mejor solución.",
         "Depende del estado inicial y de la función de evaluación.",
         "El límite lateral puede detenerlo antes de salir de una meseta."],
        [
            ["Ajuste de parámetros", "Problema: mejorar configuraciones locales. Datos: parámetros y evaluación de cada cambio.", "Configuración con mejor valor local.", "Conviene por su rapidez; limitación: optimum local."],
            ["Elaboración de horarios", "Problema: reducir conflictos en un horario. Datos: cursos, restricciones y evaluación de cambios.", "Horario con menos conflictos.", "Conviene por evaluar cambios locales; limitación: no garantiza el mejor horario."],
        ],
        "En C2, desde A con h(A) = 5, el vecino B tiene h = 0 y es elegido; desde B, H empata en h = 0 y se acepta "
        "como movimiento lateral. La ruta es A → B → H con costo 21.",
        [["1", "A (h=5)", "Elige B(h=0) por mejora"], ["2", "B (h=0)", "Lateral hacia H(h=0)"],
         ["3", "H (h=0)", "Meta alcanzada"]],
        "El resultado es local y costoso: al no conservar alternativas, HC no puede corregir la decisión tomada. Por "
        "ello se contrasta con el algoritmo genético (Selman & Gomes, 2006; Russell & Norvig, 2021).",
        "Selman & Gomes (2006); Russell & Norvig (2021).",
    )

    algoritmo(
        "3.10. Algoritmo genético",
        "El algoritmo genético, Genetic Algorithm en inglés, es una metaheurística de optimización inspirada en la "
        "evolución natural. Mantiene una población de soluciones candidatas, las evalúa con una función de aptitud "
        "fitness y las mejora a lo largo de generaciones. Se distingue por explorar varios puntos a la vez.",
        "Inicia generando una población de caminos aleatorios desde el inicio. Evalúa la aptitud de cada individuo, "
        "selecciona padres por ruleta con probabilidad p_i = f_i / Σ_j f_j, aplica cruce y mutación y conserva a los "
        "mejores por elitismo. El proceso continúa hasta agotar el presupuesto de evaluaciones T_eval = P(G + 1) o las "
        "generaciones. La mejor solución encontrada se reporta con su semilla para hacerla reproducible.",
        ["Generar población inicial de candidatos",
         "Evaluar aptitud y seleccionar padres por ruleta",
         "Aplicar cruce, mutación y elitismo por generación"],
        "¿Se agotó el presupuesto de evaluaciones?", "diagrama_ga.png",
        "Necesita una función objetivo explícita, codificación de soluciones y parámetros de población, generaciones, "
        "probabilidades de cruce y mutación y semilla. En el proyecto los cromosomas son caminos y la aptitud es la "
        "suma de evaluaciones locales; el bloque genetico del JSON declara los parámetros y el presupuesto.",
        [
            ["Completitud", "No: es estocástico y no garantiza encontrar la meta dentro del presupuesto."],
            ["Optimalidad", "No garantiza el óptimo global; solo reporta la mejor solución muestreada."],
            ["Complejidad temporal", "O(P · G · L) evaluaciones, con P individuos, G generaciones y longitud L."],
            ["Complejidad espacial", "O(P · L), proporcional a la población y al tamaño de cada cromosoma."],
        ],
        ["Explora el espacio desde varios puntos y reduce el riesgo de óptimos locales frente a HC.",
         "El elitismo conserva las mejores soluciones entre generaciones.",
         "No exige heurística de grafo, solo una función de aptitud."],
        ["Sus resultados varían entre ejecuciones si no se fija la semilla.",
         "Requiere ajustar parámetros como población y probabilidades.",
         "No garantiza el óptimo global sin una verificación externa."],
        [
            ["Optimización de rutas", "Problema: minimizar evaluación acumulada. Datos: grafo, evaluaciones y presupuesto.", "Mejor camino muestreado.", "Conviene frente a HC por explorar varios caminos; limitación: estocasticidad."],
            ["Diseño de horarios", "Problema: combinar asignaciones con menos conflictos. Datos: cursos, restricciones y aptitud.", "Horario con alta aptitud.", "Conviene por su búsqueda poblacional; limitación: requiere Many evaluaciones."],
        ],
        "En C7, con semilla 7, población 12 y 240 evaluaciones, el mejor individuo fue A → B → D → H con valor 11, "
        "igual al obtenido por HC.",
        [["1", "Población inicial", "12 caminos aleatorios"], ["2", "Generación 5", "Mejor valor 11"],
         ["3", "Generación final", "Mejor ruta A -> B -> D -> H"]],
        "La igualdad con HC no demuestra superioridad: ambos alcanzaron una solución local con la misma función "
        "objetivo. La comparación es válida porque se igualó el presupuesto de evaluaciones (Mitchell, 1998; Goldberg, 1989).",
        "Holland (1992); Goldberg (1989); Mitchell (1998).",
    )

    salto()

    # ------------------------------------------------------- 4 metodología
    h1("4. Metodología y diseño del sistema")
    p(
        "El sistema se implementó en Python con una interfaz gráfica en Streamlit. Los algoritmos no leen el archivo: "
        "consultan los datos normalizados por el validador, de modo que todos reciben la misma entrada."
    )
    n = figura("Arquitectura general del sistema experto (seis módulos)", "figura1_arquitectura.png", 15.0)
    p(
        f"La Figura {n} muestra el flujo: carga, validación, preguntas, inferencia, ejecución con trazas y comparación. "
        "Los seis módulos quedaron implementados; el módulo 3 solo pregunta los datos ausentes y el módulo 6 emite una "
        "conclusión automática con cautelas sobre eficiencia y optimalidad."
    )
    n = tabla("Campos admitidos en el JSON y validación", ["Campo", "Uso", "Validación"], [
        ["inicio / objetivo", "Definen la búsqueda", "Deben existir en el grafo; si faltan se solicitan"],
        ["grafo", "Lista de adyacencia o listas de vecinos", "Se rechazan destinos inexistentes y costos negativos"],
        ["heuristica", "Requerida por Greedy, A* y HC", "Se comprueba admisibilidad y consistencia"],
        ["matriz", "Laberinto con S, M y obstáculos", "Genera grafo de 4 vecindades y Manhattan"],
        ["evaluacion / genetico", "Optimización local y GA", "Fijan función objetivo, semilla y presupuesto"],
    ])
    p(
        f"La Tabla {n} resume la interfaz de datos. La validación detecta estructuras, dirección, costos y heurísticas, "
        "calcula con Dijkstra sobre el grafo inverso el costo real hasta la meta y advierte si h(n) sobreestima o si la "
        "meta es inalcanzable."
    )
    n = tabla("Reglas IF–THEN del motor de inferencia", ["ID", "Condición", "Acción"], [
        ["R1", "Faltan datos obligatorios", "No ejecutar y solicitarlos"],
        ["R2", "Costos negativos o nodos inexistentes", "Rechazar la entrada"],
        ["R3", "Objetivo inalcanzable", "Reportar «Sin camino» y contrastar BFS/DFS/UCS"],
        ["R4", "Heurística no admisible", "Descartar Greedy/A* como garantes; recomendar UCS"],
        ["R5", "Menor costo sin heurística", "Recomendar UCS; contrastar BFS y DFS"],
        ["R6", "Menor costo con heurística admisible", "Recomendar A*; contrastar UCS y Greedy"],
        ["R7", "Menos pasos con costos unitarios", "Recomendar BFS; contrastar DFS"],
        ["R8", "Laberinto con Manhattan", "Recomendar A*; contrastar BFS y Greedy"],
        ["R9", "Optimización local", "Recomendar HC; contrastar con GA"],
        ["R10", "Heurística y prioridad de rapidez", "Recomendar Greedy; contrastar con A*"],
    ])
    p(
        f"La Tabla {n} muestra que compatibilidad y pertinencia son distintas: una técnica puede ser ejecutable pero no "
        "adecuada al criterio. Cada regla incluye su fundamento bibliográfico en el código y se muestra activada en la "
        "interfaz, de modo que la recomendación puede auditarse."
    )

    # ------------------------------------------------- 5 diseño experimental
    h1("5. Diseño experimental")
    p(
        "La pregunta guía fue bajo qué condiciones cada algoritmo obtiene el mejor resultado según el criterio "
        "evaluado. Se definieron ocho casos y todas las comparaciones pertinentes usan la misma entrada, inicio y "
        "objetivo; solo cambia la regla de selección."
    )
    n = tabla("Casos de prueba e hipótesis", ["Caso", "Propiedad evaluada", "Algoritmos", "Hipótesis"], [
        ["C1", "Heurística admisible", "A*, UCS, Greedy, HC, GA", "A* y UCS minimizan costo; A* expande menos"],
        ["C2", "Heurística engañosa", "UCS, BFS, Greedy, A*, HC", "UCS es óptimo; Greedy y HC siguen h"],
        ["C3", "Sin heurística", "UCS, BFS, DFS", "UCS minimiza costo; las informadas se omiten"],
        ["C4", "Meta inalcanzable", "BFS, DFS, UCS", "Todos terminan sin camino"],
        ["C5", "Entrada defectuosa", "Ninguno", "El sistema rechaza la entrada"],
        ["C6", "Laberinto", "A*, BFS, Greedy, UCS", "A* iguala costo de UCS con menos expansiones"],
        ["C7", "Optimización local", "HC, GA", "GA no será peor con igual presupuesto"],
        ["C8", "Árbol sin costos", "BFS, DFS", "Ambos hallan ruta; DFS expande menos"],
    ])
    p(
        f"La Tabla {n} cubre árbol, grafos ponderados, laberinto, optimización, meta inalcanzable y prueba de error, "
        "según lo solicitado. Las métricas son éxito, ruta, pasos, costo, nodos descubiertos, nodos expandidos, tiempo "
        "y evaluaciones en GA; se distingue entre descubiertos y expandidos porque miden generación y trabajo efectivo."
    )

    # ------------------------------------------- 6 experimentación
    h1("6. Experimentación y resultados")
    filas = filas_e1(c1)
    n = tabla("Resultados en C1 con heurística admisible", ["Algoritmo", "Estado", "Pasos", "Costo", "Expandidos"],
              [[f["Algoritmo"], f["Estado"], f["Pasos"], f["Costo"], f["Expandidos"]] for f in filas])
    n2 = figura("Ruta de menor costo obtenida en C1", "figura2_grafo_c1.png")
    p(
        f"La Tabla {n} y la Figura {n2} muestran que A* y UCS lograron costo 9; A* expandió "
        f"{next((f['Expandidos'] for f in filas if f['Algoritmo'] == 'A*'), '—')} nodos frente a "
        f"{next((f['Expandidos'] for f in filas if f['Algoritmo'] == 'UCS'), '—')} de UCS. La hipótesis R6 se cumplió "
        "en costo; la diferencia de expansiones es pequeña porque el grafo tiene ocho nodos y no debe generalizarse."
    )
    filas = filas_e1(c2)
    n = tabla("Resultados en C2 con heurística engañosa", ["Algoritmo", "Estado", "Costo", "Ruta"],
              [[f["Algoritmo"], f["Estado"], f["Costo"], f["Ruta"]] for f in filas])
    p(
        f"La Tabla {n} confirma que UCS obtuvo costo 4 con A → C → H, mientras Greedy y HC pagaron 21 al seguir h(B) = 0. "
        "El validador detectó la sobreestimación en C y activó R4 antes de ejecutar."
    )
    filas = filas_e1(c3)
    n = tabla("Resultados en C3 sin heurística", ["Algoritmo", "Estado", "Costo", "Ruta o motivo"],
              [[f["Algoritmo"], f["Estado"], f["Costo"], f["Ruta"] or f["Detalle"]] for f in filas])
    p(
        f"La Tabla {n} registra las omisiones de Greedy, A* y HC con su motivo. Esta decisión del sistema experto evita "
        "ejecutar búsquedas informadas sin información, distinguiendo compatibilidad de pertinencia."
    )
    filas = filas_e1(c4)
    n = tabla("Resultados en C4 y validación de C5", ["Caso / algoritmo", "Estado", "Evidencia"],
              [[f["Algoritmo"], f["Estado"], f["Ruta"]] for f in filas]
              + [["C5", "Rechazado", "Falta objetivo y costo negativo detectado"]])
    p(
        f"La Tabla {n} documenta la ausencia de camino y la validación fallida exigida. En C4, BFS, DFS y UCS agotaron "
        "los nodos alcanzables; en C5 el sistema bloqueó la ejecución conforme a R1 y R2."
    )
    filas = filas_e1(c6)
    n = tabla("Resultados en el laberinto C6", ["Algoritmo", "Estado", "Pasos", "Expandidos"],
              [[f["Algoritmo"], f["Estado"], f["Pasos"], f["Expandidos"]] for f in filas])
    n2 = figura("Laberinto C6 con la ruta obtenida", "figura3_laberinto_c6.png")
    p(
        f"La Tabla {n} y la Figura {n2} muestran caminos de 18 pasos. A* y Greedy expandieron menos nodos que BFS y UCS "
        "gracias a Manhattan. La regla R8 seleccionó A* y la hipótesis se cumplió en esfuerzo, no en costo, porque cada "
        "movimiento cuesta uno."
    )
    filas = filas_e1(c7)
    n = tabla("Resultados en C7: HC frente al genético", ["Algoritmo", "Estado", "Valor objetivo", "Ruta"],
              [[f["Algoritmo"], f["Estado"], f["Costo"], f["Ruta"]] for f in filas])
    p(
        f"La Tabla {n} indica que HC y GA obtuvieron el mismo valor 11 con la ruta A → B → D → H, usando 240 "
        "evaluaciones y semilla 7. Ninguno garantiza el óptimo global, por lo que el resultado se presenta como solución "
        "local comparable y no como superioridad general."
    )
    filas = filas_e1(c1)
    n = tabla("Comparación global sobre C1", ["Algoritmo", "Estado", "Costo", "Expandidos", "Tiempo (ms)"],
              [[f["Algoritmo"], f["Estado"], f["Costo"], f["Expandidos"], f["Tiempo (ms)"]] for f in filas])
    n2 = figura("Comparación de esfuerzo y calidad en C1", "figura4_comparacion_c1.png")
    p(
        f"La Tabla {n} y la Figura {n2} muestran que la elección depende del criterio: BFS para menos pasos, UCS y A* "
        "para menor costo, Greedy para rapidez con heurística informativa y HC o GA para optimización local. No existe "
        "un ganador universal y las diferencias de milisegundos en grafos pequeños no permiten generalizar eficiencia."
    )

    # ---------------------------------------------------- 7 conclusiones
    h1("7. Conclusiones y trabajo futuro")
    p(
        "Se cumplió el objetivo general: el sistema analiza JSON, deduce hechos, aplica reglas IF–THEN, selecciona un "
        "algoritmo y sus contrastes, ejecuta experimentos con trazas y emite una conclusión según el criterio "
        "declarado. La evidencia muestra recomendaciones distintas: A* en C1 y C6, UCS en C2 y C3, BFS en C4 y C8 y "
        "HC en C7."
    )
    p(
        "El aporte principal es que la selección se vuelve explicable: cada recomendación se apoya en reglas con "
        "fundamento, cada omisión se justifica y cada conclusión distingue pasos, costo y esfuerzo. Entre las "
        "limitaciones están que la heurística de grafos generales debe ser proporcionada por el usuario y que los "
        "resultados de HC y GA dependen de la semilla y del presupuesto de evaluaciones."
    )
    p(
        "Como trabajo futuro se prevé derivar heurísticas automáticas mediante puntos de referencia, permitir editar "
        "h(n) desde la interfaz, ejecutar múltiples semillas con intervalos de confianza y exportar el reporte desde "
        "la aplicación, preservando el diseño modular actual."
    )

    # ---------------------------------------------------- 8 referencias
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

    # ------------------------------------------------------------ Anexos
    salto()
    h1("Anexos")
    h2("A. Instrucciones de ejecución")
    lista([
        "Requisitos: Python 3.10 o superior; dependencias de requirements.txt.",
        "Instalación: python -m pip install -r requirements.txt",
        "Interfaz: streamlit run app.py y abrir la dirección que muestra la terminal.",
        "Evidencias: python scripts/ejecutar_experimentos.py",
        "Reporte: python reporte/generar_reporte.py",
        "Pruebas: python -m unittest discover -s tests -v",
    ])
    h2("B. JSON completo del caso C1")
    bloques.append({"tipo": "codigo", "texto": json.dumps(c1["json"], ensure_ascii=False, indent=2)})
    h2("C. Traza de A* en C1")
    n = tabla("Traza completa de A*", ["Paso", "Nodo", "Frontera", "g(n)", "h(n)", "f(n)"], [
        [t["paso"], t["actual"], ", ".join(t["frontera"][:10]), t["g"], t["h"], t["f"]]
        for t in next(r for r in c1["experimentos"][0]["resultados"] if r["algoritmo"] == "A*")["traza"]
    ])
    p(f"La Tabla {n} complementa el ejemplo de A* con la frontera real en cada expansión.")
    h2("D. Interfaz gráfica")
    n = figura("Módulo 6 de la interfaz Streamlit: comparación y explicación", "figura7_interfaz.jpg", 15.0)
    p(f"La Figura {n} muestra la tabla comparativa, la gráfica de métricas y la conclusión automática.")

    return bloques
