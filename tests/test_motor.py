"""Pruebas automáticas del motor del sistema experto."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from motor import algoritmos, experimentos  # noqa: E402
from motor.base_conocimiento import inferir  # noqa: E402
from motor.validacion import analizar  # noqa: E402


def caso(nombre: str) -> dict:
    return json.loads((RAIZ / "casos" / nombre).read_text(encoding="utf-8"))


def preparar(nombre: str, criterio: str | None = None):
    datos = caso(nombre)
    validacion = analizar(datos)
    hechos = dict(validacion.hechos)
    hechos["criterio_usuario"] = criterio or datos.get("criterio")
    return datos, validacion, inferir(hechos)


class PruebasMotor(unittest.TestCase):
    def test_c1_astar_y_ucs_son_optimos(self):
        _, validacion, _ = preparar("caso1_grafo_ponderado_heuristica.json")
        a = algoritmos.ejecutar("A*", validacion.datos)
        u = algoritmos.ejecutar("UCS", validacion.datos)
        self.assertTrue(a.exito and u.exito)
        self.assertEqual(a.costo, 9.0)
        self.assertEqual(u.costo, 9.0)
        self.assertLessEqual(a.expandidos, u.expandidos)

    def test_c2_heuristica_engannosa(self):
        _, validacion, recomendacion = preparar("caso2_heuristica_engannosa.json")
        self.assertFalse(validacion.hechos["heuristica_admisible"])
        self.assertEqual(recomendacion.principal, "UCS")
        ucs = algoritmos.ejecutar("UCS", validacion.datos)
        greedy = algoritmos.ejecutar("Greedy", validacion.datos)
        self.assertEqual(ucs.costo, 4.0)
        self.assertGreater(greedy.costo, ucs.costo)

    def test_c3_omite_algoritmos_informados(self):
        _, validacion, recomendacion = preparar("caso3_sin_heuristica.json")
        self.assertEqual(recomendacion.principal, "UCS")
        resultados = experimentos.ejecutar_plan(["UCS", "Greedy", "A*", "HC"], validacion.datos)
        self.assertEqual([r.algoritmo for r in resultados if r.omitido], ["Greedy", "A*", "HC"])

    def test_c4_objetivo_inalcanzable(self):
        _, validacion, recomendacion = preparar("caso4_inalcanzable.json")
        self.assertTrue(validacion.hechos["objetivo_inalcanzable"])
        self.assertEqual(recomendacion.principal, "BFS")
        for nombre in ("BFS", "DFS", "UCS"):
            self.assertFalse(algoritmos.ejecutar(nombre, validacion.datos).exito)

    def test_c5_validacion_rechaza_costo_negativo(self):
        validacion = analizar(caso("caso5_error.json"))
        self.assertFalse(validacion.valido)
        self.assertTrue(any("negativo" in e for e in validacion.errores))
        self.assertIn("objetivo", validacion.faltantes)

    def test_c6_laberinto_manhattan(self):
        _, validacion, recomendacion = preparar("caso6_laberinto.json")
        self.assertTrue(validacion.hechos["heuristica_admisible"])
        self.assertTrue(validacion.hechos["heuristica_consistente"])
        self.assertEqual(recomendacion.principal, "A*")
        self.assertTrue(algoritmos.ejecutar("A*", validacion.datos).exito)

    def test_c7_genetico_reproducible(self):
        _, validacion, recomendacion = preparar("caso7_optimizacion.json")
        self.assertEqual(recomendacion.principal, "HC")
        opciones = dict(validacion.datos["genetico"])
        a = algoritmos.ejecutar("GA", validacion.datos, **opciones)
        b = algoritmos.ejecutar("GA", validacion.datos, **opciones)
        self.assertEqual(a.ruta, b.ruta)
        self.assertEqual(a.costo, b.costo)

    def test_c8_arbol_clasificado(self):
        _, validacion, _ = preparar("caso8_arbol.json")
        self.assertEqual(validacion.tipo_problema, "árbol")

    def test_regla_r6_activada(self):
        _, _, recomendacion = preparar("caso1_grafo_ponderado_heuristica.json")
        self.assertIn("R6", [r.id for r in recomendacion.reglas_activadas])

    def test_comparacion_devuelve_ganador(self):
        _, validacion, _ = preparar("caso1_grafo_ponderado_heuristica.json")
        resultados = experimentos.ejecutar_plan(["BFS", "UCS", "A*"], validacion.datos)
        comparacion = experimentos.comparar(resultados, "menor_costo")
        self.assertEqual(comparacion["ganador"], "A*")
        self.assertIn("no lo declara ganador universal", comparacion["conclusion"])


if __name__ == "__main__":
    unittest.main()
