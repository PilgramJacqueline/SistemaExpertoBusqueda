| Caso | Problema | Inicio/objetivo | Algoritmos | Hipótesis |
|---|---|---|---|---|
| CASO1 | Grafo ponderado con heurística admisible | A -> H | A*, UCS, Greedy | A*: A* y UCS obtendrán el mismo costo mínimo, pero A* expandirá igual o menos nodos. |
| CASO2 | Grafo ponderado con heurística engañosa | A -> H | UCS, BFS, Greedy, A* | UCS: UCS obtendrá el menor costo; Greedy y HC seguirán la heurística engañosa hacia rutas caras. |
| CASO3 | Grafo ponderado sin heurística | A -> H | UCS, BFS, DFS | UCS: UCS obtendrá el menor costo; BFS el menor número de pasos y Greedy/A*/HC se omitirán. |
| CASO4 | Objetivo inalcanzable | A -> Z | BFS, DFS, UCS | ninguno: BFS, DFS y UCS terminarán sin ruta y HC reportará el nodo de atasco. |
| CASO6 | Laberinto con heurística Manhattan | None -> None | A*, BFS, Greedy, UCS | A*: A* obtendrá el mismo costo óptimo que UCS pero expandirá menos nodos; BFS dará menos pasos. |
| CASO7 | Optimización local: HC frente al algoritmo genético | A -> H | HC, GA | HC: GA obtendrá un valor objetivo igual o mejor que HC con el mismo presupuesto de evaluaciones, aunque ninguno garantiza el óptimo global. |
| CASO8 | Árbol sin costos (formato de listas del manual) | A -> D | BFS, DFS | DFS: BFS obtendrá la ruta con menos aristas; DFS podrá devolver una ruta más larga. |