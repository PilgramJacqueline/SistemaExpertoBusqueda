"""Ejecuta los experimentos sugeridos para cada ejemplo y guarda la evidencia en evidencias/.

Uso (desde la carpeta del proyecto):
    python scripts/ejecutar_experimentos.py

Genera, por cada caso y algoritmo, la tabla de iteraciones en CSV y un JSON
con resultados, comparación y conclusión. Sirve para reproducir las
evidencias del reporte sin abrir la interfaz.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from sistema_experto import servicio  # noqa: E402

# Respuestas usadas para cada ejemplo (las mismas que se darían en la interfaz).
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


def main() -> None:
    salida = RAIZ / "documentacion" / "evidencias"
    salida.mkdir(exist_ok=True)
    for archivo, respuestas in RESPUESTAS.items():
        contenido = json.loads((RAIZ / "ejemplos_json" / archivo).read_text(encoding="utf-8"))
        proceso = servicio.procesar(contenido, respuestas)
        plan = proceso.get("plan")
        if not plan or not plan["experimento_sugerido"]:
            print(f"{archivo}: sin experimento aplicable")
            continue
        resultado = servicio.ejecutar(contenido, respuestas, plan["experimento_sugerido"])
        caso = archivo.removesuffix(".json")
        carpeta = salida / caso
        carpeta.mkdir(exist_ok=True)
        (carpeta / "resultado.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=2), encoding="utf-8")
        for r in resultado["resultados"]:
            nombre = r["algoritmo"].replace("*", "_estrella").replace(" ", "_").lower()
            with open(carpeta / f"traza_{nombre}.csv", "w", newline="", encoding="utf-8-sig") as f:
                escritor = csv.DictWriter(f, fieldnames=r["columnas_traza"])
                escritor.writeheader()
                escritor.writerows(r["traza"])
        favorecido = resultado["comparacion"]["conclusion"]["Algoritmo favorecido"]
        print(f"{archivo}: {plan['experimento_sugerido']} -> {favorecido}")
    print(f"Evidencias guardadas en {salida}")


if __name__ == "__main__":
    main()
