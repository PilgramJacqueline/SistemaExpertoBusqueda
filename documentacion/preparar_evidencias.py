"""Prepara la evidencia del reporte a partir de la app FastAPI (rama feat/b-ui).

Uso:
    python reporte/preparar_evidencias.py [ruta_a_la_app]

Lee los JSON de ejemplos y los resultados generados por
scripts/ejecutar_experimentos.py, y escribe reporte/evidencias.json y las figuras.
"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path
from typing import Any, Dict, List

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

DOCS = Path(__file__).resolve().parent
FIGURAS = DOCS / "figuras"
APP = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
EVID = DOCS / "evidencias"

RESPUESTAS = {
    "01_grafo_sin_costos_no_dirigido.json": {"meta": "pocos_pasos", "inicio": "A", "objetivo": "G"},
    "02_grafo_sin_costos_dirigido.json": {"meta": "explorar", "inicio": "A", "objetivo": "F"},
    "03_grafo_ponderado_no_dirigido.json": {"meta": "menor_costo", "inicio": "A", "objetivo": "D"},
    "04_grafo_ponderado_dirigido.json": {"meta": "menor_costo", "inicio": "S", "objetivo": "G"},
    "05_grafo_dirigido_con_ciclo.json": {"meta": "explorar"},
    "06_laberinto_con_salida.json": {"meta": "menor_costo", "inicio": [0, 0], "objetivo": [3, 3]},
    "07_laberinto_sin_salida.json": {"meta": "pocos_pasos"},
    "08_grafo_con_heuristica.json": {"meta": "menor_costo"},
    "09_grafo_heuristica_no_admisible.json": {"meta": "menor_costo"},
    "10_arbol_no_dirigido_hill_climbing.json": {"meta": "optimizar", "modo": "maximizar", "max_laterales": 2, "reinicios": 3},
    "11_arbol_dirigido_hill_climbing.json": {"meta": "optimizar", "modo": "maximizar"},
    "12_optimizacion_paisaje.json": {"modo": "maximizar"},
    "13_grafo_costo_negativo.json": {"meta": "menor_costo"},
}


def guardar(fig, nombre: str) -> None:
    FIGURAS.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(FIGURAS / nombre, dpi=150, bbox_inches="tight")
    plt.close(fig)


def figura_arquitectura() -> None:
    modulos = [
        "Interfaz web\nHTML/CSS/JS", "API FastAPI\napp.py", "Carga\nMódulo 1",
        "Validación\nMódulo 2", "Preguntas\nMódulo 3", "Inferencia\nMódulo 4",
        "Ejecución\nMódulo 5", "Comparación\nMódulo 6",
    ]
    fig, ejes = plt.subplots(figsize=(14, 3))
    ejes.set_xlim(0, 24)
    ejes.set_ylim(0, 4)
    ejes.axis("off")
    colores = ["#e0e7ff", "#dbeafe", "#dcfce7", "#dcfce7", "#fef9c3", "#fae8ff", "#ffedd5", "#f1f5f9"]
    for i, (modulo, color) in enumerate(zip(modulos, colores)):
        x = 0.2 + i * 3
        ejes.add_patch(FancyBboxPatch((x, 1.3), 2.5, 1.4, boxstyle="round,pad=0.08",
                                      linewidth=1.1, edgecolor="#334155", facecolor=color))
        ejes.text(x + 1.25, 2.0, modulo, ha="center", va="center", fontsize=8.5)
        if i < len(modulos) - 1:
            ejes.add_patch(FancyArrowPatch((x + 2.55, 2.0), (x + 2.95, 2.0),
                                           arrowstyle="->", mutation_scale=12, color="#475569"))
    ejes.set_title("Arquitectura del sistema experto: interfaz, API y seis módulos", fontsize=10)
    guardar(fig, "figura1_arquitectura.png")


DIAGRAMAS = {
    "diagrama_bfs.png": ("BFS", ["Encolar inicio y marcar visitado", "Extraer el frente (FIFO)",
                                  "Encolar vecinos no visitados"], "¿Nodo extraído = objetivo?"),
    "diagrama_dfs.png": ("DFS", ["Apilar inicio", "Extraer el tope (LIFO)",
                                  "Apilar vecinos en orden inverso"], "¿Nodo extraído = objetivo?"),
    "diagrama_ucs.png": ("UCS", ["Insertar inicio con g = 0", "Extraer menor g(n)",
                                 "Actualizar mejores costos y padres"], "¿Nodo extraído = objetivo?"),
    "diagrama_greedy.png": ("Greedy", ["Insertar inicio ordenado por h(n)", "Extraer menor h(n)",
                                        "Descubrir vecinos con su h(n)"], "¿Nodo extraído = objetivo?"),
    "diagrama_astar.png": ("A*", ["Insertar inicio con f = g + h", "Extraer menor f(n)",
                                  "Reinsertar vecinos con mejor g"], "¿Nodo extraído = objetivo?"),
    "diagrama_hc.png": ("Hill Climbing", ["Partir del estado inicial", "Evaluar vecinos",
                                          "Aceptar mejora, lateral o reinicio"], "¿Mejoró o se agotó el presupuesto?"),
    "diagrama_ga.png": ("Algoritmo genético", ["Generar población binaria", "Evaluar aptitud y seleccionar",
                                               "Cruce, mutación y elitismo"], "¿Se agotaron las generaciones?"),
}


def figura_diagramas() -> None:
    for archivo, (titulo, pasos, decision) in DIAGRAMAS.items():
        fig, ejes = plt.subplots(figsize=(5.6, 0.72 * (len(pasos) + 2)))
        ejes.set_xlim(0, 10)
        ejes.set_ylim(0, len(pasos) * 1.5 + 2)
        ejes.axis("off")
        y = len(pasos) * 1.5 + 1.2
        for i, texto in enumerate(["Inicio: recibir JSON"] + pasos + [decision]):
            color = "#dbeafe" if i == 0 else ("#fef3c7" if i == len(pasos) + 1 else ("#dcfce7" if i % 2 else "#f1f5f9"))
            ejes.add_patch(FancyBboxPatch((1.0, y - i * 1.5), 8.0, 0.8, boxstyle="round,pad=0.08",
                                          linewidth=1, edgecolor="#334155", facecolor=color))
            ejes.text(5, y - i * 1.5 + 0.4, f"{i}. {texto}", ha="center", va="center", fontsize=8)
            if i:
                ejes.add_patch(FancyArrowPatch((5, y - i * 1.5 + 1.55), (5, y - i * 1.5 + 0.85),
                                               arrowstyle="->", mutation_scale=11, color="#475569"))
        ejes.set_title(f"Esquema de funcionamiento: {titulo}", fontsize=10)
        guardar(fig, archivo)


def figura_grafo(escena: Dict[str, Any], ruta: List[str], nombre: str, titulo: str) -> None:
    pos = {n["id"]: (n["x"], n["y"]) for n in escena["nodos"]}
    fig, ejes = plt.subplots(figsize=(7, 5))
    pares = {(a, b) for a, b in zip(ruta, ruta[1:])}
    for arista in escena["aristas"]:
        x1, y1 = pos[arista["origen"]]
        x2, y2 = pos[arista["destino"]]
        resaltada = (arista["origen"], arista["destino"]) in pares
        ejes.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="->" if arista["dirigida"] else "-",
                                       mutation_scale=10, linewidth=2.4 if resaltada else 1,
                                       color="#dc2626" if resaltada else "#94a3b8", shrinkA=14, shrinkB=14))
        if escena.get("mostrar_costos"):
            ejes.text((x1 + x2) / 2, (y1 + y2) / 2, str(arista["costo"]), fontsize=7,
                      bbox=dict(facecolor="white", edgecolor="none", alpha=0.8, pad=0.4))
    for nodo in escena["nodos"]:
        color = "#22c55e" if nodo["id"] == escena["inicio"] else (
            "#f59e0b" if nodo["id"] == escena["objetivo"] else ("#ef4444" if nodo["id"] in ruta else "#e2e8f0"))
        ejes.scatter([nodo["x"]], [nodo["y"]], s=520, color=color, edgecolors="#1e293b", zorder=3)
        ejes.text(nodo["x"], nodo["y"], nodo["id"], ha="center", va="center", fontsize=8, zorder=4)
    ejes.set_title(titulo, fontsize=10)
    ejes.axis("off")
    guardar(fig, nombre)


def figura_laberinto(escena: Dict[str, Any], ruta: List[str], nombre: str) -> None:
    matriz = escena["matriz"]
    filas, columnas = len(matriz), len(matriz[0])
    colores = []
    inicio, objetivo = escena["inicio"], escena["objetivo"]
    rejilla = [[[0.92, 0.95, 0.98] for _ in range(columnas)] for _ in range(filas)]
    for i, fila in enumerate(matriz):
        for j, celda in enumerate(fila):
            if celda in (1, "1") or celda == "#":
                rejilla[i][j] = [0.15, 0.18, 0.22]
            elif [i, j] == inicio:
                rejilla[i][j] = [0.13, 0.77, 0.37]
            elif [i, j] == objetivo:
                rejilla[i][j] = [0.96, 0.62, 0.04]
            elif [i, j] in [[int(c.strip("()").split(",")[0]), int(c.strip("()").split(",")[1])] for c in ruta]:
                rejilla[i][j] = [0.93, 0.25, 0.27]
    fig, ejes = plt.subplots(figsize=(6, 6))
    ejes.imshow(rejilla, interpolation="nearest")
    for i in range(filas + 1):
        ejes.axhline(i - 0.5, color="#cbd5e1", lw=0.6)
    for j in range(columnas + 1):
        ejes.axvline(j - 0.5, color="#cbd5e1", lw=0.6)
    ejes.set_xticks([])
    ejes.set_yticks([])
    ejes.set_title("Laberinto con salida: camino obtenido por A*", fontsize=10)
    guardar(fig, nombre)


def figura_comparacion(filas: List[Dict[str, Any]], nombre: str, valor: str, etiqueta: str) -> None:
    utiles = [f for f in filas if f.get("Éxito") == "Sí" or f.get("Mejor valor") is not None]
    if not utiles:
        return
    nombres = [f["Algoritmo"] for f in utiles]
    valores = [f[valor] if isinstance(f[valor], (int, float)) else 0 for f in utiles]
    fig, ejes = plt.subplots(figsize=(9, 4))
    ejes.bar(nombres, valores, color="#4f46e5")
    ejes.set_ylabel(etiqueta)
    ejes.set_title(f"Comparación: {etiqueta.lower()}")
    ejes.tick_params(axis="x", rotation=25)
    ejes.grid(axis="y", alpha=0.25)
    guardar(fig, nombre)


def figura_iteraciones(resultado: Dict[str, Any], nombre: str) -> None:
    traza = [t for t in resultado["traza"] if isinstance(t.get("Paso"), int)]
    if not traza:
        return
    pasos = [t["Paso"] for t in traza]
    frontera = []
    for fila in traza:
        texto = str(fila.get("Frontera (nodo:f)", "[]"))
        frontera.append(0 if texto in ("[]", "—") else texto.strip("[]").count(":"))
    fig, ejes = plt.subplots(figsize=(8, 3.4))
    ejes.plot(pasos, frontera, marker="o", color="#7c3aed", lw=1.6)
    ejes.set_xlabel("Paso registrado")
    ejes.set_ylabel("Nodos en la frontera")
    ejes.set_title("Traza de A*: tamaño de la frontera por paso")
    ejes.grid(alpha=0.25)
    guardar(fig, nombre)


def main() -> None:
    sys.path.insert(0, str(APP))
    from sistema_experto import servicio  # noqa: E402

    casos: List[Dict[str, Any]] = []
    for nombre, respuestas in RESPUESTAS.items():
        archivo = APP / "ejemplos_json" / nombre
        if not archivo.exists():
            continue
        contenido = json.loads(archivo.read_text(encoding="utf-8"))
        proceso = servicio.procesar(contenido, respuestas)
        ruta_resultado = EVID / archivo.stem / "resultado.json"
        if not ruta_resultado.exists():
            continue
        resultado = json.loads(ruta_resultado.read_text(encoding="utf-8"))
        casos.append({
            "archivo": nombre,
            "nombre": archivo.stem.replace("_", " "),
            "contenido": contenido,
            "respuestas": respuestas,
            "validacion": proceso.get("validacion", {}),
            "plan": proceso.get("plan", {}),
            "resultado": resultado,
        })

    evidencia = {"fecha": date.today().isoformat(), "app": "FastAPI + interfaz web (rama feat/b-ui)", "casos": casos}
    (DOCS / "evidencias.json").write_text(json.dumps(evidencia, ensure_ascii=False, indent=2), encoding="utf-8")

    figura_arquitectura()
    figura_diagramas()
    busqueda = next(c for c in casos if c["archivo"] == "08_grafo_con_heuristica.json")
    a_estrella = next(r for r in busqueda["resultado"]["resultados"] if r["algoritmo"] == "A*")
    figura_grafo(busqueda["resultado"]["escena"], a_estrella["ruta"], "figura2_grafo_c1.png",
                 "Ruta de A* en el grafo con heurística admisible")
    figura_comparacion(busqueda["resultado"]["comparacion"]["filas"], "figura4_comparacion_c1.png",
                       "Nodos expandidos", "Nodos expandidos")
    figura_iteraciones(a_estrella, "figura6_traza_astar.png")
    laberinto = next(c for c in casos if c["archivo"] == "06_laberinto_con_salida.json")
    camino = next((r["ruta"] for r in laberinto["resultado"]["resultados"] if r.get("ruta")), [])
    figura_laberinto(laberinto["resultado"]["escena"], camino, "figura3_laberinto_c6.png")
    optimizacion = next(c for c in casos if c["archivo"] == "12_optimizacion_paisaje.json")
    figura_comparacion(optimizacion["resultado"]["comparacion"]["filas"], "figura5_optimizacion.png",
                       "Evaluaciones", "Evaluaciones")
    print(f"Evidencia de {len(casos)} casos escrita en {DOCS / 'evidencias.json'}")


if __name__ == "__main__":
    main()
