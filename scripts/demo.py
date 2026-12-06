"""Demostración reproducible: ejecuta un caso nuevo y explica cada decisión del motor.

Uso:
    python scripts/demo.py

Imprime el recorrido de los seis módulos sobre documentacion/demo/caso_demo.json.
Sirve como guion para la demostración y defensa individual del proyecto.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from sistema_experto import servicio  # noqa: E402

CASO = RAIZ / "documentacion" / "demo" / "caso_demo.json"
RESPUESTAS = {"meta": "menor_costo", "inicio": "S", "objetivo": "C"}


def titulo(texto: str) -> None:
    print(f"\n{'=' * 72}\n{texto}\n{'=' * 72}")


def main() -> None:
    contenido = json.loads(CASO.read_text(encoding="utf-8"))
    titulo("MÓDULO 1 · CARGA")
    print(f"Archivo: {CASO.name}")

    proceso = servicio.procesar(contenido, RESPUESTAS)
    validacion = proceso["validacion"]
    titulo("MÓDULO 2 · VALIDACIÓN Y HECHOS")
    print(f"Válido: {validacion['valido']} · Formato: {validacion.get('formato')} · Tipo: {validacion.get('tipo')}")
    for hecho in validacion.get("hechos", [])[:10]:
        print(f"  {hecho['hecho']}: {hecho['valor']} ({hecho['origen']})")
    for error in validacion.get("errores", []):
        print(f"  Error: {error}")

    titulo("MÓDULO 3 · PREGUNTAS DINÁMICAS")
    print(f"Respondidas en la demostración: {RESPUESTAS}")
    print(f"Pendientes: {proceso.get('pendientes', [])}")

    plan = proceso["plan"]
    titulo("MÓDULO 4 · INFERENCIA Y DISEÑO EXPERIMENTAL")
    print(f"Recomendados: {', '.join(plan['recomendados'])}")
    print(f"Contrastes: {', '.join(plan['contrastes'])}")
    print(f"Experimento sugerido: {plan['experimento_sugerido']}")
    for regla in [r for r in plan["reglas"] if r["activada"]]:
        print(f"  {regla['id']} [{regla['tipo']}] SI {regla['si']}")
        print(f"      ENTONCES {regla['entonces']}")
        print(f"      Fundamento: {regla['fundamento']} ({regla['referencia']})")
    for algoritmo, motivo in plan["incompatibles"].items():
        print(f"  Descartado {algoritmo}: {motivo}")

    experimento = next(e for e in plan["experimentos"] if e["id"] == plan["experimento_sugerido"])
    print(f"Hipótesis: {experimento['hipotesis']}")

    salida = servicio.ejecutar(contenido, RESPUESTAS, experimento["id"])
    titulo("MÓDULO 5 · EJECUCIÓN Y TRAZAS")
    for r in salida["resultados"]:
        verificacion = r.get("verificacion", {})
        print(f"{r['algoritmo']}: éxito={r['exito']} costo={r.get('costo_total')} "
              f"pasos={r.get('longitud')} expandidos={r.get('nodos_expandidos')} "
              f"verificado={verificacion.get('verificado')}")
        print(f"  Terminación: {r['condicion_terminacion']}")

    titulo("MÓDULO 6 · COMPARACIÓN Y CONCLUSIÓN")
    conclusion = salida["comparacion"]["conclusion"]
    for clave, valor in conclusion.items():
        print(f"{clave}: {valor}")


if __name__ == "__main__":
    main()
