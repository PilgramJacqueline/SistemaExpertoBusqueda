"""Pruebas de aceptación de la sección 10 del manual, una por cada archivo de ejemplos_json/.

Ejecutar desde la carpeta del proyecto:
    python -m unittest discover -s tests -v
"""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from sistema_experto import carga, servicio  # noqa: E402

EJEMPLOS = RAIZ / "ejemplos_json"


def leer(nombre: str) -> dict:
    return json.loads((EJEMPLOS / nombre).read_text(encoding="utf-8"))


def ejecutar(nombre: str, respuestas: dict, experimento: str) -> dict:
    salida = servicio.ejecutar(leer(nombre), respuestas, experimento)
    assert "error" not in salida, salida.get("error")
    return {r["algoritmo"]: r for r in salida["resultados"]} | {"_comparacion": salida["comparacion"]}


class PruebasFormatos(unittest.TestCase):
    """Módulos 1 y 2: formatos del manual y archivos defectuosos."""

    def test_formatos_del_manual(self):
        esperados = {
            "01_grafo_sin_costos_no_dirigido.json": "4.1",
            "03_grafo_ponderado_no_dirigido.json": "4.2",
            "06_laberinto_con_salida.json": "4.3",
            "08_grafo_con_heuristica.json": "4.4",
            "12_optimizacion_paisaje.json": "4.5",
        }
        for archivo, seccion in esperados.items():
            with self.subTest(archivo=archivo):
                validacion = servicio.procesar(leer(archivo))["validacion"]
                self.assertTrue(validacion["valido"])
                self.assertIn(seccion, validacion["formato"])

    def test_json_mal_formado_explica_linea(self):
        archivo = "14_invalido_json_mal_formado.json"
        resultado = carga.cargar_json(archivo, (EJEMPLOS / archivo).read_bytes())
        self.assertIsNotNone(resultado.error)
        self.assertIn("línea", resultado.error)

    def test_nodo_inexistente_y_tipo_incorrecto(self):
        validacion = servicio.procesar(leer("15_invalido_nodo_inexistente.json"))["validacion"]
        self.assertFalse(validacion["valido"])
        texto = " ".join(validacion["errores"])
        self.assertIn("'Z'", texto)
        self.assertIn("número", texto)

    def test_laberinto_irregular(self):
        validacion = servicio.procesar(leer("16_invalido_laberinto_irregular.json"))["validacion"]
        self.assertFalse(validacion["valido"])
        self.assertTrue(any("irregular" in e for e in validacion["errores"]))

    def test_direccion_ambigua_se_pregunta(self):
        salida = servicio.procesar(leer("01_grafo_sin_costos_no_dirigido.json"), {"meta": "pocos_pasos"})
        self.assertIn("dirigido", [p["id"] for p in salida["preguntas"]])
        salida = servicio.procesar(leer("02_grafo_sin_costos_dirigido.json"), {"meta": "pocos_pasos"})
        self.assertNotIn("dirigido", [p["id"] for p in salida["preguntas"]])


class PruebasPreguntas(unittest.TestCase):
    """Módulo 3: solo se pregunta lo pertinente."""

    def test_primero_se_pregunta_el_objetivo(self):
        salida = servicio.procesar(leer("08_grafo_con_heuristica.json"))
        self.assertEqual(["meta"], [p["id"] for p in salida["preguntas"]])

    def test_no_pide_heuristica_ni_modo_en_busqueda_simple(self):
        salida = servicio.procesar(leer("03_grafo_ponderado_no_dirigido.json"), {"meta": "pocos_pasos"})
        ids = {p["id"] for p in salida["preguntas"]}
        self.assertNotIn("usar_heuristica", ids)
        self.assertNotIn("modo", ids)

    def test_pide_heuristica_si_objetivo_es_costo(self):
        salida = servicio.procesar(leer("03_grafo_ponderado_no_dirigido.json"),
                                   {"meta": "menor_costo", "inicio": "A", "objetivo": "D"})
        self.assertIn("usar_heuristica", {p["id"] for p in salida["preguntas"]})

    def test_hill_climbing_pregunta_modo_laterales_reinicios(self):
        salida = servicio.procesar(leer("10_arbol_no_dirigido_hill_climbing.json"), {"meta": "optimizar"})
        ids = {p["id"] for p in salida["preguntas"]}
        self.assertTrue({"modo", "max_laterales", "reinicios", "max_iteraciones"} <= ids)

    def test_laberinto_pide_inicio_objetivo_y_movimientos(self):
        salida = servicio.procesar(leer("06_laberinto_con_salida.json"), {"meta": "pocos_pasos"})
        ids = {p["id"] for p in salida["preguntas"]}
        self.assertTrue({"inicio", "objetivo", "movimientos", "costo_movimiento"} <= ids)

    def test_celda_pared_se_rechaza(self):
        salida = servicio.procesar(leer("06_laberinto_con_salida.json"),
                                   {"meta": "pocos_pasos", "inicio": [0, 2], "objetivo": [3, 3]})
        self.assertTrue(any("pared" in e for e in salida["errores_respuestas"]))


class PruebasInferencia(unittest.TestCase):
    """Módulo 4: reglas y recomendaciones."""

    def plan(self, archivo, respuestas):
        return servicio.procesar(leer(archivo), respuestas)["plan"]

    def test_bfs_para_pocos_pasos_con_costos_unitarios(self):
        plan = self.plan("01_grafo_sin_costos_no_dirigido.json", {"meta": "pocos_pasos", "inicio": "A", "objetivo": "G"})
        self.assertEqual(plan["recomendados"], ["BFS"])
        self.assertIn("P1", plan["orden_activacion"])

    def test_a_estrella_con_heuristica_admisible(self):
        plan = self.plan("08_grafo_con_heuristica.json", {"meta": "menor_costo"})
        self.assertEqual(plan["recomendados"], ["A*"])
        self.assertIn("P4", plan["orden_activacion"])

    def test_ucs_si_la_heuristica_no_es_admisible(self):
        plan = self.plan("09_grafo_heuristica_no_admisible.json", {"meta": "menor_costo"})
        self.assertEqual(plan["recomendados"], ["UCS"])
        self.assertIn("P5", plan["orden_activacion"])

    def test_costos_negativos_descartan_ucs_y_a_estrella(self):
        plan = self.plan("13_grafo_costo_negativo.json", {"meta": "menor_costo"})
        self.assertIn("UCS", plan["incompatibles"])
        self.assertIn("C4", plan["orden_activacion"])

    def test_sin_heuristica_descarta_greedy_y_a_estrella(self):
        plan = self.plan("04_grafo_ponderado_dirigido.json", {"meta": "menor_costo", "inicio": "S", "objetivo": "G"})
        self.assertIn("A*", plan["incompatibles"])
        self.assertEqual(plan["recomendados"], ["UCS"])

    def test_experimentos_tienen_los_seis_elementos(self):
        plan = self.plan("08_grafo_con_heuristica.json", {"meta": "menor_costo"})
        self.assertGreaterEqual(len(plan["experimentos"]), 3)
        for experimento in plan["experimentos"]:
            for campo in ("pregunta", "hipotesis", "algoritmos", "metricas", "condiciones", "reglas", "descartados"):
                self.assertIn(campo, experimento)


class PruebasAlgoritmos(unittest.TestCase):
    """Módulos 5 y 6: casos de aceptación de la sección 10."""

    def test_grafo_sin_costos_bfs_y_ucs_unitario(self):
        r = ejecutar("02_grafo_sin_costos_dirigido.json", {"meta": "pocos_pasos", "inicio": "A", "objetivo": "F"}, "EXP2")
        self.assertEqual(r["BFS"]["longitud"], 3)
        self.assertEqual(r["UCS"]["costo_total"], 3)
        self.assertTrue(any("unitario" in n for n in r["UCS"]["notas"]))

    def test_ponderado_distingue_costo_y_pasos(self):
        r = ejecutar("04_grafo_ponderado_dirigido.json", {"meta": "menor_costo", "inicio": "S", "objetivo": "G"}, "EXP2")
        self.assertEqual(r["UCS"]["costo_total"], 6)
        self.assertEqual(r["BFS"]["longitud"], 2)
        self.assertGreater(r["BFS"]["costo_total"], r["UCS"]["costo_total"])

    def test_dirigido_con_ciclo_termina(self):
        r = ejecutar("05_grafo_dirigido_con_ciclo.json", {"meta": "explorar"}, "EXP1")
        self.assertEqual(r["DFS"]["ruta"], ["A", "B", "D", "E"])
        self.assertTrue(r["BFS"]["exito"])

    def test_laberinto_con_salida(self):
        r = ejecutar("06_laberinto_con_salida.json", {"meta": "pocos_pasos", "inicio": [0, 0], "objetivo": [3, 3]}, "EXP1")
        self.assertEqual(r["BFS"]["longitud"], 6)

    def test_laberinto_sin_salida(self):
        r = ejecutar("07_laberinto_sin_salida.json", {"meta": "pocos_pasos"}, "EXP1")
        self.assertFalse(r["BFS"]["exito"])
        self.assertIn("Sin camino", r["BFS"]["condicion_terminacion"])
        self.assertEqual(r["_comparacion"]["favorecidos"], [])

    def test_a_estrella_optimo_y_greedy_mas_caro(self):
        r = ejecutar("08_grafo_con_heuristica.json", {"meta": "menor_costo"}, "EXP3")
        self.assertEqual(r["A*"]["costo_total"], 9)
        self.assertEqual(r["UCS"]["costo_total"], 9)
        self.assertLessEqual(r["A*"]["nodos_expandidos"], r["UCS"]["nodos_expandidos"])
        self.assertGreater(r["Greedy Best-First"]["costo_total"], 9)
        self.assertTrue(r["_comparacion"]["hipotesis_cumplida"])
        self.assertIn("Empate", r["_comparacion"]["conclusion"]["Algoritmo favorecido"])

    def test_hill_climbing_arbol_no_dirigido(self):
        r = ejecutar("10_arbol_no_dirigido_hill_climbing.json",
                     {"meta": "optimizar", "modo": "maximizar", "reinicios": 3}, "EXP5")
        self.assertEqual(r["Hill Climbing simple"]["mejor_valor"], 6)
        self.assertGreaterEqual(r["Hill Climbing con reinicios"]["mejor_valor"], 6)
        self.assertEqual(r["Hill Climbing con reinicios"]["reinicios"], 3)

    def test_hill_climbing_arbol_dirigido_meseta(self):
        r = ejecutar("11_arbol_dirigido_hill_climbing.json", {"meta": "optimizar", "modo": "maximizar"}, "EXP5")
        self.assertIn("Meseta", r["Hill Climbing simple"]["condicion_terminacion"])
        self.assertEqual(r["Hill Climbing con laterales"]["recorrido"], ["A", "C", "G", "I"])

    def test_hill_climbing_minimizar(self):
        r = ejecutar("10_arbol_no_dirigido_hill_climbing.json", {"meta": "optimizar", "modo": "minimizar"}, "EXP5")
        self.assertEqual(r["Hill Climbing simple"]["mejor_valor"], 3)

    def test_genetico_reproducible(self):
        a = ejecutar("12_optimizacion_paisaje.json", {"semilla": 7}, "EXP6")["Algoritmo genético"]
        b = ejecutar("12_optimizacion_paisaje.json", {"semilla": 7}, "EXP6")["Algoritmo genético"]
        self.assertEqual(a["convergencia"], b["convergencia"])
        self.assertEqual(a["traza"][0]["Tamaño de población"], 10)

    def test_trazas_tienen_columnas_del_manual(self):
        r = ejecutar("08_grafo_con_heuristica.json", {"meta": "menor_costo"}, "EXP3")
        self.assertTrue({"g(n)", "h(n)", "f(n)"} <= set(r["A*"]["columnas_traza"]))
        self.assertIn("Padre", ejecutar("05_grafo_dirigido_con_ciclo.json", {"meta": "explorar"}, "EXP1")["BFS"]["columnas_traza"])


class PruebasAuditoria(unittest.TestCase):
    """Justificación de reglas y verificación explícita por algoritmo."""

    def test_todas_las_reglas_tienen_fundamento_y_referencia(self):
        from sistema_experto import inferencia
        reglas = inferencia.base_de_conocimientos()
        self.assertEqual(len(reglas), 23)
        for regla in reglas:
            with self.subTest(regla=regla.id):
                self.assertTrue(regla.fundamento.strip())
                self.assertTrue(regla.referencia.strip())
        plan = servicio.procesar(leer("08_grafo_con_heuristica.json"), {"meta": "menor_costo"})["plan"]
        self.assertTrue(all(r["fundamento"] and r["referencia"] for r in plan["reglas"]))

    def test_verificacion_por_algoritmo(self):
        salida = servicio.ejecutar(leer("08_grafo_con_heuristica.json"), {"meta": "menor_costo"}, "EXP3")
        for r in salida["resultados"]:
            with self.subTest(algoritmo=r["algoritmo"]):
                self.assertIn("verificacion", r)
                self.assertIn("comprobaciones", r["verificacion"])
                self.assertTrue(r["verificacion"]["verificado"])


if __name__ == "__main__":
    unittest.main()
