"""Sistema experto para selección, ejecución y comparación de algoritmos.

Interfaz gráfica (Streamlit) con los seis módulos obligatorios:
1. Carga de JSON  2. Análisis y validación  3. Preguntas dinámicas
4. Inferencia simbólica  5. Ejecución y trazas  6. Comparación y explicación

Ejecutar:
    streamlit run app.py
"""

from __future__ import annotations

import csv
import io
import json
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List

import streamlit as st

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))

from motor import experimentos as exp_mod  # noqa: E402
from motor import preguntas as preg_mod  # noqa: E402
from motor import validacion as val_mod  # noqa: E402
from motor import visualizacion as vis  # noqa: E402
from motor.base_conocimiento import inferir, todas_las_reglas  # noqa: E402

CASOS = sorted((RAIZ / "casos").glob("*.json"))
TEMP_DIR = Path(tempfile.gettempdir()) / "sistema_experto_ui"
TEMP_DIR.mkdir(exist_ok=True)

ETIQUETAS_CRITERIO = preg_mod.ETIQUETAS_CRITERIO
CLAVE_A_CRITERIO = {v: k for k, v in ETIQUETAS_CRITERIO.items()}


@st.cache_data(show_spinner=False)
def cargar_ejemplo(ruta: str) -> str:
    return Path(ruta).read_text(encoding="utf-8")


def filas_tabla(valores: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return valores


def descargar_csv(filas: List[Dict[str, Any]]) -> bytes:
    if not filas:
        return b""
    salida = io.StringIO()
    escritor = csv.DictWriter(salida, fieldnames=list(filas[0].keys()))
    escritor.writeheader()
    escritor.writerows(filas)
    return salida.getvalue().encode("utf-8-sig")


st.set_page_config(page_title="Sistema experto de búsqueda", page_icon="🧠", layout="wide")
st.title("🧠 Sistema experto para selección, ejecución y comparación de algoritmos")
st.caption("Fundamentos de Inteligencia Artificial · Proyecto integrador · Seis módulos: carga, validación, preguntas, inferencia, trazas y comparación")

# ---------------------------------------------------------------- Módulo 1
with st.sidebar:
    st.header("1. Carga de datos")
    opciones = [c.name for c in CASOS] + ["Escribir/pegar JSON"]
    seleccion = st.selectbox("Caso de ejemplo", opciones, index=0)
    archivo = st.file_uploader("O sube tu archivo .json", type=["json"])

    if archivo is not None:
        texto = archivo.getvalue().decode("utf-8")
        origen = archivo.name
    elif seleccion != opciones[-1]:
        ruta = next(str(c) for c in CASOS if c.name == seleccion)
        texto = cargar_ejemplo(ruta)
        origen = seleccion
    else:
        texto = st.text_area(
            "Pega aquí el JSON",
            height=220,
            value=st.session_state.get("texto_previo", ""),
            placeholder='{"inicio": "A", "objetivo": "H", "grafo": {...}}',
        )
        origen = "texto introducido"

    st.header("Criterio de selección")
    criterio_ui = st.selectbox(
        "Criterio declarado por la persona usuaria",
        ["Automático (inferido por el sistema)"] + list(ETIQUETAS_CRITERIO.values()),
    )
    st.markdown("---")
    st.markdown(
        "**Modo de uso**\n\n"
        "1. Elige o sube un JSON.\n"
        "2. Revisa la validación y responde las preguntas dinámicas.\n"
        "3. Consulta la recomendación y sus reglas.\n"
        "4. Ejecuta los experimentos y descarga la evidencia."
    )

try:
    datos_crudos = json.loads(texto)
except (json.JSONDecodeError, TypeError):
    datos_crudos = None

if datos_crudos is None or not isinstance(datos_crudos, dict):
    st.error("El contenido no es un JSON válido. Corrígelo en el panel lateral para continuar.")
    st.stop()

validacion_inicial = val_mod.analizar(datos_crudos)
criterio_explicito = None if criterio_ui.startswith("Automático") else CLAVE_A_CRITERIO[criterio_ui]
preguntas = preg_mod.construir_preguntas(validacion_inicial, datos_crudos, criterio_explicito)

respuestas: Dict[str, str] = {}
with st.expander("3. Preguntas dinámicas (solo los datos que faltan)", expanded=bool(preguntas)):
    if not preguntas:
        st.info("No se requieren preguntas: el JSON ya contiene la información necesaria.")
    for pregunta in preguntas:
        st.markdown(f"**{pregunta.texto}**")
        indice = pregunta.opciones.index(pregunta.recomendada) if pregunta.recomendada in pregunta.opciones else 0
        respuesta = st.radio(
            pregunta.id,
            options=pregunta.opciones,
            index=indice,
            key=f"respuesta_{pregunta.id}_{origen}",
            help=pregunta.explicacion,
        )
        respuestas[pregunta.id] = respuesta

datos_resueltos = preg_mod.apply_respuestas(datos_crudos, respuestas)
validacion = val_mod.analizar(datos_resueltos)
hechos = dict(validacion.hechos)
hechos["criterio_usuario"] = datos_resueltos.get("criterio") or criterio_explicito
recomendacion = inferir(hechos)

tabs = st.tabs([
    "1. Datos cargados",
    "2. Validación y hechos",
    "4. Inferencia y experimentos",
    "5. Ejecución y trazas",
    "6. Comparación",
])

with tabs[0]:
    st.subheader("Módulo 1 · Carga del archivo JSON")
    st.write(f"**Origen:** {origen} · **Tamaño:** {len(texto)} caracteres")
    st.json(datos_resueltos)
    st.caption("El componente de carga es visible en la barra lateral; no se escriben rutas a mano.")

with tabs[1]:
    st.subheader("Módulo 2 · Análisis y validación")
    if validacion.valido:
        st.success("Estructura válida: el sistema puede continuar con la inferencia y la ejecución.")
    else:
        st.error("La entrada contiene errores. El motor de inferencia no ejecutará algoritmos (regla R2).")
    for error in validacion.errores:
        st.error(error)
    for aviso in validacion.advertencias:
        st.warning(aviso)
    for falta in validacion.faltantes:
        st.info(f"Dato faltante: {falta} (formulado como pregunta dinámica).")
    st.markdown("**Hechos detectados**")
    st.dataframe(
        [{"Hecho": k, "Valor": ", ".join(map(str, v)) if isinstance(v, list) else str(v)}
         for k, v in validacion.hechos.items()],
        hide_index=True,
        width="stretch",
    )

with tabs[2]:
    st.subheader("Módulo 4 · Inferencia simbólica y diseño experimental")
    st.markdown(
        "El motor aplica encadenamiento hacia adelante: contrasta los hechos del módulo 2 con las reglas "
        "IF–THEN de la base de conocimientos y deduce la recomendación, los algoritmos de contraste y el experimento."
    )
    st.markdown("**Base de conocimientos (reglas activadas en verde)**")
    activadas = {r.id for r in recomendacion.reglas_activadas}
    st.dataframe(
        [{
            "Regla": r.id,
            "Condición IF": r.condicion,
            "Acción THEN": r.accion,
            "Fundamento": r.fundamento,
            "Referencia": r.referencia,
            "Estado": "✔ Activada" if r.id in activadas else "—",
        } for r in todas_las_reglas()],
        hide_index=True,
        width="stretch",
    )
    col1, col2, col3 = st.columns(3)
    col1.metric("Recomendado", recomendacion.principal)
    col2.metric("Contraste", ", ".join(recomendacion.contrastes) or "—")
    col3.metric("Criterio", ETIQUETAS_CRITERIO.get(recomendacion.criterio, recomendacion.criterio))
    st.info(f"**Hipótesis:** {recomendacion.hipotesis}")
    st.caption(f"**Justificación:** {recomendacion.justificacion}")
    st.markdown("**Experimentos diseñados**")
    st.dataframe(
        [{
            "ID": e.id, "Experimento": e.nombre, "Objetivo": e.objetivo,
            "Algoritmos": ", ".join(e.algoritmos) or "Ninguno (validación)",
            "Criterio": ETIQUETAS_CRITERIO.get(e.criterio, e.criterio),
            "Hipótesis": e.hipotesis,
        } for e in recomendacion.experimentos],
        hide_index=True,
        width="stretch",
    )

    puede_ejecutar = validacion.valido and not validacion.faltantes
    if st.button("Ejecutar los experimentos", type="primary", disabled=not puede_ejecutar):
        with st.spinner("Ejecutando algoritmos y registrando trazas..."):
            st.session_state["corrida"] = exp_mod.correr_experimentos(
                recomendacion.experimentos, validacion.datos, con_trazas=True
            )
            st.session_state["corrida_origen"] = origen
        st.success("Experimentos ejecutados. Revisa las pestañas 5 y 6.")

corrida = st.session_state.get("corrida")

with tabs[3]:
    st.subheader("Módulo 5 · Ejecución, trazas y soluciones visuales")
    if not corrida:
        st.info("Pulsa **Ejecutar los experimentos** en la pestaña 4 para generar las trazas.")
    else:
        for experimento in corrida["experimentos"]:
            with st.expander(f"{experimento['id']} · {experimento['nombre']}", expanded=experimento["id"] == "E1"):
                st.caption(f"**Objetivo:** {experimento['objetivo']} · **Hipótesis:** {experimento['hipotesis']}")
                tablas = experimento["comparacion"]["filas"]
                st.dataframe(filas_tabla(tablas), hide_index=True, width="stretch")
                for resultado in experimento["resultados"]:
                    seguro = (resultado["algoritmo"].replace("*", "Estrella")
                              .replace("/", "_").replace("\\", "_"))
                    with st.expander(f"Traza de {resultado['algoritmo']} — {resultado['estado_tabla']}"):
                        if resultado["omitido"]:
                            st.warning(resultado["motivo_omision"])
                            continue
                        st.dataframe(filas_tabla(
                            [{"Paso": t["paso"], "Nodo/estado": t["actual"],
                              "Frontera": ", ".join(t["frontera"][:12]),
                              "g(n)": t["g"], "h(n)": t["h"], "f(n)": t["f"],
                              "Eval. local": t["evaluacion"], "Acción": t["accion"]}
                             for t in resultado["traza"]]
                        ), hide_index=True, width="stretch")
                        st.download_button(
                            f"Descargar traza {resultado['algoritmo']} (CSV)",
                            data=descargar_csv([{"Paso": t["paso"], "Nodo": t["actual"],
                                                 "Frontera": ", ".join(t["frontera"]),
                                                 "g": t["g"], "h": t["h"], "f": t["f"],
                                                 "Evaluacion": t["evaluacion"], "Accion": t["accion"]}
                                                for t in resultado["traza"]]),
                            file_name=f"traza_{seguro}_{experimento['id']}.csv",
                        )
                        if resultado["ruta"]:
                            nombre_archivo = f"ruta_{seguro}_{experimento['id']}.png"
                            destino = TEMP_DIR / nombre_archivo
                            if validacion.tipo_problema == "laberinto":
                                vis.dibujar_laberinto(validacion.datos, resultado["ruta"], str(destino),
                                                      f"{resultado['algoritmo']}: camino obtenido")
                            else:
                                vis.dibujar_grafo(validacion.datos, resultado["ruta"], str(destino),
                                                  f"{resultado['algoritmo']}: ruta obtenida",
                                                  dirigido=bool(validacion.hechos.get("dirigido", True)))
                            st.image(str(destino), caption=f"Ruta de {resultado['algoritmo']}")

with tabs[4]:
    st.subheader("Módulo 6 · Comparación y explicación razonada")
    if not corrida:
        st.info("Aún no hay resultados para comparar.")
    else:
        principal = corrida["experimentos"][0]
        comparacion = principal["comparacion"]
        st.dataframe(filas_tabla(comparacion["filas"]), hide_index=True, width="stretch")
        destino = TEMP_DIR / "comparacion_ui.png"
        vis.dibujar_comparacion(comparacion["filas"], str(destino))
        st.image(str(destino), caption="Esfuerzo de búsqueda y calidad de la solución")
        st.success(f"**Conclusión automática:** {comparacion['conclusion']}")
        col1, col2 = st.columns(2)
        col1.metric("Ganador según el criterio", comparacion["ganador"] or "Ninguno")
        col2.metric("Razón", comparacion["razon"] or "Sin solución")
        st.download_button(
            "Descargar evidencia completa (JSON)",
            data=json.dumps(corrida, ensure_ascii=False, indent=2).encode("utf-8"),
            file_name="evidencia_ejecucion.json",
            mime="application/json",
        )
