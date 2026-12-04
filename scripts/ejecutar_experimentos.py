"""Ejecuta los ocho casos, genera evidencia real, tablas Markdown y figuras.

Uso:
    python scripts/ejecutar_experimentos.py
"""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from motor import experimentos as exp_mod  # noqa: E402
from motor import preguntas as preg_mod  # noqa: E402
from motor import validacion as val_mod  # noqa: E402
from motor import visualizacion as vis  # noqa: E402
from motor.base_conocimiento import inferir  # noqa: E402

CASOS = sorted((RAIZ / "casos").glob("*.json"))
FIGURAS = RAIZ / "reporte" / "figuras"
TABLAS = RAIZ / "reporte" / "tablas"


def preparar_caso(datos: dict):
    """Valida, responde automáticamente lo que falta (modo CLI) y vuelve a analizar."""
    validacion = val_mod.analizar(datos)
    criterio = datos.get("criterio") or (
        "optimizacion" if validacion.tipo_problema == "optimizacion" else None
    )
    preguntas = preg_mod.construir_preguntas(validacion, datos, criterio)
    respuestas = {p.id: preg_mod.respuesta_por_defecto(p) for p in preguntas}
    datos_resueltos = preg_mod.apply_respuestas(datos, respuestas)
    validacion = val_mod.analizar(datos_resueltos)
    hechos = dict(validacion.hechos)
    hechos["criterio_usuario"] = datos_resueltos.get("criterio") or criterio
    return datos_resueltos, validacion, hechos, preguntas, respuestas


def main() -> None:
    FIGURAS.mkdir(parents=True, exist_ok=True)
    TABLAS.mkdir(parents=True, exist_ok=True)
    vis.dibujar_arquitectura(str(FIGURAS / "figura1_arquitectura.png"))

    evidencia = {
        "fecha": date.today().isoformat(),
        "sistema": "Sistema experto para selección, ejecución y comparación de algoritmos de búsqueda y optimización",
        "casos": [],
        "figuras": [{"id": "figura1", "archivo": "figura1_arquitectura.png",
                     "titulo": "Arquitectura general del sistema experto (seis módulos)"}],
    }

    tabla_casos = []

    for archivo in CASOS:
        datos = json.loads(archivo.read_text(encoding="utf-8"))
        datos, validacion, hechos, preguntas, respuestas = preparar_caso(datos)
        recomendacion = inferir(hechos)

        registro = {
            "archivo": archivo.name,
            "nombre": datos.get("nombre", archivo.stem),
            "json": datos,
            "validacion": validacion.a_dict(),
            "preguntas": [
                {"id": p.id, "texto": p.texto, "recomendada": p.recomendada, "campo": p.campo}
                for p in preguntas
            ],
            "respuestas_cli": respuestas,
            "reglas_activadas": [r.id for r in recomendacion.reglas_activadas],
            "recomendacion": recomendacion.a_dict(),
        }

        if validacion.valido and not validacion.faltantes:
            corrida = exp_mod.correr_experimentos(recomendacion.experimentos, validacion.datos)
            registro["experimentos"] = corrida["experimentos"]
            registro["resumen"] = corrida["resumen"]
            principales = corrida["experimentos"][0]["comparacion"]["filas"]
            ganador = corrida["experimentos"][0]["comparacion"]["ganador"]
            tabla_casos.append([
                archivo.stem.split("_")[0].upper(),
                datos.get("nombre", "").split(". ")[-1],
                f"{datos.get('inicio')} -> {datos.get('objetivo')}",
                ", ".join(recomendacion.experimentos[0].algoritmos),
                f"{ganador or 'ninguno'}: {recomendacion.experimentos[0].hipotesis}",
            ])

            if archivo.name.startswith("caso1"):
                ruta = next((f["Ruta"].split(" -> ") for f in principales
                             if f["Algoritmo"] == (ganador or "A*") and f["Estado"] == "Éxito"), [])
                vis.dibujar_grafo(validacion.datos, ruta, str(FIGURAS / "figura2_grafo_c1.png"),
                                  "Ruta de menor costo en el caso C1")
                vis.dibujar_comparacion(principales, str(FIGURAS / "figura4_comparacion_c1.png"))
                evidencia["figuras"].append({"id": "figura2", "archivo": "figura2_grafo_c1.png",
                                             "titulo": "Ruta obtenida en C1 (A -> H)"})
                evidencia["figuras"].append({"id": "figura4", "archivo": "figura4_comparacion_c1.png",
                                             "titulo": "Comparación de expansiones y costo en C1"})
                traza = next((r for r in corrida["experimentos"][0]["resultados"]
                              if r["algoritmo"] == "A*"), None)
                if traza:
                    vis.dibujar_traza(traza, str(FIGURAS / "figura6_traza_astar.png"))
                    evidencia["figuras"].append({"id": "figura6", "archivo": "figura6_traza_astar.png",
                                                 "titulo": "Expansiones acumuladas de A* en C1"})

            if archivo.name.startswith("caso2"):
                ruta = next((f["Ruta"].split(" -> ") for f in principales
                             if f["Algoritmo"] == "UCS" and f["Estado"] == "Éxito"), [])
                vis.dibujar_grafo(validacion.datos, ruta, str(FIGURAS / "figura5_grafo_c2.png"),
                                  "Ruta de UCS frente a la heurística engañosa (C2)")
                evidencia["figuras"].append({"id": "figura5", "archivo": "figura5_grafo_c2.png",
                                             "titulo": "Ruta de UCS en C2 con heurística engañosa"})

            if archivo.name.startswith("caso6"):
                ruta = next((f["Ruta"].split(" -> ") for f in principales
                             if f["Estado"] == "Éxito"), [])
                vis.dibujar_laberinto(validacion.datos, ruta, str(FIGURAS / "figura3_laberinto_c6.png"),
                                      "Laberinto resuelto con A* (C6)")
                evidencia["figuras"].append({"id": "figura3", "archivo": "figura3_laberinto_c6.png",
                                             "titulo": "Laberinto C6 con la ruta obtenida"})
        else:
            registro["experimentos"] = []
            registro["resumen"] = {"total_algoritmos_ejecutados": 0, "total_omitidos": 0, "total_exitosos": 0}

        evidencia["casos"].append(registro)
        print(f"{archivo.name}: reglas {registro['reglas_activadas']} | "
              f"recomienda {recomendacion.principal} | "
              f"errores {len(validacion.errores)}")

    # Tablas reutilizables por el generador del reporte
    (TABLAS / "tabla_casos.md").write_text(
        "| Caso | Problema | Inicio/objetivo | Algoritmos | Hipótesis |\n"
        "|---|---|---|---|---|\n"
        + "\n".join("| " + " | ".join(celda.replace("|", "/") for celda in fila) + " |"
                    for fila in tabla_casos),
        encoding="utf-8",
    )

    (RAIZ / "reporte" / "evidencias.json").write_text(
        json.dumps(evidencia, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("\nEvidencia escrita en reporte/evidencias.json")


if __name__ == "__main__":
    main()
