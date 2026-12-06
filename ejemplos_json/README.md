# Ejemplos JSON

Cubren todos los casos de prueba obligatorios de la sección 10 del manual. Un mismo archivo puede servir para varias pruebas.

| Archivo | Formato | Propósito (prueba de la sección 10) |
|---|---|---|
| `01_grafo_sin_costos_no_dirigido.json` | 4.1 | Grafo sin costos **no dirigido**: todas las conexiones son recíprocas, así que el sistema pregunta la dirección. Permite BFS/DFS y UCS con costo unitario informado. |
| `02_grafo_sin_costos_dirigido.json` | 4.1 | Grafo sin costos **dirigido** (conexiones sin inversa). BFS, DFS y UCS con costo unitario. |
| `03_grafo_ponderado_no_dirigido.json` | 4.2 | Grafo ponderado **no dirigido** (ejemplo exacto del manual). Distingue costo acumulado de longitud del camino. |
| `04_grafo_ponderado_dirigido.json` | 4.2 | Grafo ponderado **dirigido**: la ruta con menos pasos (S→A→G, costo 11) no es la más barata (costo 6). |
| `05_grafo_dirigido_con_ciclo.json` | 4.1 + metadatos | **Grafo dirigido con ciclo** A→B→C→A: los algoritmos respetan la dirección y no entran en ciclos infinitos. |
| `06_laberinto_con_salida.json` | 4.3 | **Laberinto con salida** (matriz exacta del manual). Inicio, meta, movimientos y costo se piden en la interfaz. |
| `07_laberinto_sin_salida.json` | 4.3 + metadatos | **Laberinto sin salida**: la meta está encerrada; todos los algoritmos reportan "Sin camino". |
| `08_grafo_con_heuristica.json` | 4.4 | **Grafo con heurística para un destino** (ejemplo del manual). Greedy y A* usan h(n) compatible con el objetivo H. |
| `09_grafo_heuristica_no_admisible.json` | 4.4 | Heurística que sobreestima: A* pierde la garantía y el sistema recomienda UCS. |
| `10_arbol_no_dirigido_hill_climbing.json` | 4.1 + `evaluacion` | **Árbol no dirigido** para Hill Climbing con f(x) por nodo: maximizar/minimizar, laterales, reinicios y criterio de detención. |
| `11_arbol_dirigido_hill_climbing.json` | 4.2 | **Árbol dirigido** para Hill Climbing: los números son evaluaciones locales del movimiento f(A,B). Muestra una meseta. |
| `12_optimizacion_paisaje.json` | 4.5 | Esquema de optimización para comparar Hill Climbing con el algoritmo genético (opcional). |
| `13_grafo_costo_negativo.json` | 4.2 + metadatos | Costo negativo: el sistema explica por qué UCS y A* no pueden ejecutarse y propone una alternativa. |
| `14_invalido_json_mal_formado.json` | — | **Archivo defectuoso**: falta una coma; el sistema indica línea y columna. |
| `15_invalido_nodo_inexistente.json` | — | **Archivo defectuoso**: vecino no declarado y costo de tipo texto. |
| `16_invalido_laberinto_irregular.json` | — | **Archivo defectuoso**: filas de distinto tamaño y un valor que no es 0 ni 1. |

## Campos opcionales

Las listas 4.1, 4.2 y 4.4 pueden ir dentro de `"grafo"` junto con estos campos:

- `inicio`, `objetivo`: nodos de la búsqueda (si faltan, se preguntan).
- `dirigido`: `true` o `false` (si falta y el formato es ambiguo, se pregunta).
- `heuristica`: `{"nodo": h(n)}` respecto del objetivo.
- `evaluacion`: `{"nodo": f(x)}` para Hill Climbing.
- `nombre`, `descripcion`: texto libre.

El laberinto acepta `inicio` y `objetivo` como `[fila, columna]`, `movimientos` (4 u 8) y `costo_movimiento`.
