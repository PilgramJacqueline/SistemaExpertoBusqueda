"""Sistema experto para selección, ejecución y comparación de algoritmos.

Interfaz gráfica (Streamlit) con los seis módulos obligatorios:
1. Carga de JSON  2. Análisis y validación  3. Preguntas dinámicas
4. Inferencia simbólica  5. Ejecución y trazas  6. Comparación y explicación

Ejecutar:
    streamlit run app.py
"""

from __future__ import annotations

import csv
import html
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

CSS = """
<style>
.block-container {padding-top: 1.1rem; max-width: 1480px;}
.hero {
  background: linear-gradient(120deg,#0f172a 0%,#312e81 52%,#4f46e5 100%);
  color: #fff; padding: 26px 30px; border-radius: 18px; margin-bottom: 14px;
  box-shadow: 0 12px 30px rgba(15,23,42,.18);
}
.hero h1 {margin: 4px 0 6px; font-size: 1.75rem; letter-spacing: -.02em; color:#fff;}
.hero p {margin: 0 0 14px; color:#dbeafe; font-size:.95rem;}
.hero-eyebrow {font-size:.72rem; letter-spacing:.14em; font-weight:700; color:#a5b4fc;}
.pill {display:inline-block; background:rgba(255,255,255,.14); border:1px solid rgba(255,255,255,.22);
  color:#fff; padding:4px 12px; border-radius:999px; font-size:.75rem; margin-right:8px;}
.flow {display:flex; gap:4px; margin: 0 0 14px; flex-wrap:nowrap;}
.flow-step {flex:1 1 0; min-width:0; background:#fff; border:1px solid #e2e8f0; border-radius:11px;
  padding:7px 6px; display:flex; align-items:center; gap:5px; font-size:.68rem; color:#475569;
  white-space:nowrap; overflow:hidden;}
.flow-step b {background:#eef2ff; color:#4f46e5; border-radius:8px; width:24px; height:24px;
  display:inline-flex; align-items:center; justify-content:center; font-size:.75rem;}
.flow-step.done {border-color:#a7f3d0; background:#f0fdf4;} .flow-step.done b {background:#dcfce7;color:#15803d;}
.side-brand {background:linear-gradient(135deg,#312e81,#4f46e5); color:#fff; padding:14px 16px;
  border-radius:12px; margin-bottom:10px;} .side-brand h3 {color:#fff;margin:0;font-size:1rem;}
.side-brand p {color:#c7d2fe;margin:3px 0 0;font-size:.74rem;}
.card {background:#fff;border:1px solid #e2e8f0;border-radius:14px;padding:16px 18px;
  box-shadow:0 2px 10px rgba(15,23,42,.04); margin-bottom:12px;}
.card-title {font-size:.78rem;text-transform:uppercase;letter-spacing:.1em;color:#64748b;font-weight:700;margin-bottom:6px;}
.badge {display:inline-block;padding:3px 10px;border-radius:999px;font-size:.72rem;font-weight:700;}
.badge-green {background:#dcfce7;color:#15803d;} .badge-amber {background:#fef3c7;color:#b45309;}
.badge-red {background:#fee2e2;color:#b91c1c;} .badge-indigo {background:#e0e7ff;color:#4338ca;}
.status {border-radius:12px;padding:12px 16px;font-size:.9rem;margin-bottom:10px;}
.status-ok {background:#f0fdf4;border:1px solid #bbf7d0;color:#166534;}
.status-bad {background:#fef2f2;border:1px solid #fecaca;color:#991b1b;}
.hint {color:#64748b;font-size:.82rem;}
.steps li {margin-bottom:7px;} .steps {font-size:.85rem;color:#334155;}
div[data-testid="stExpander"] {border:1px solid #e2e8f0;border-radius:12px;overflow:hidden;margin-bottom:8px;}
div[data-testid="stExpander"] > div:first-child {background:#f8fafc;}
.stButton > button {border-radius:10px;font-weight:600;}
.stDownloadButton > button {border-radius:9px;}
.stTabs [data-baseweb="tab-list"] {gap:6px;}
.stTabs [data-baseweb="tab"] {border-radius:10px 10px 0 0;padding:9px 14px;}
table.rules {width:100%;border-collapse:collapse;font-size:.73rem;table-layout:fixed;}
table.rules th:nth-child(1){width:6%} table.rules th:nth-child(2){width:26%}
table.rules th:nth-child(3){width:25%} table.rules th:nth-child(4){width:24%}
table.rules th:nth-child(5){width:11%} table.rules th:nth-child(6){width:8%}
table.rules th {background:#eef2ff;color:#3730a3;text-align:left;padding:8px;border-bottom:2px solid #c7d2fe;}
table.rules td {padding:7px 8px;border-bottom:1px solid #e2e8f0;vertical-align:top;}
table.rules tr.active td {background:#f0fdf4;}
table.rules tr.active td:last-child {color:#15803d;font-weight:700;}
.kpi {background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:12px 14px;}
.kpi .label {font-size:.72rem;text-transform:uppercase;letter-spacing:.08em;color:#64748b;}
.kpi .value {font-size:1.35rem;font-weight:700;color:#312e81;word-break:break-word;}
.hyp {border-left:4px solid #6366f1;background:#eef2ff;border-radius:0 10px 10px 0;padding:12px 14px;font-size:.9rem;}
.concl {border-left:4px solid #16a34a;background:#f0fdf4;border-radius:0 10px 10px 0;padding:14px 16px;font-size:.92rem;}
hr {border-color:#e2e8f0;}
</style>
"""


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


def esc(valor: Any) -> str:
    return html.escape(str(valor))


def badge(estado: str) -> str:
    if estado == "Éxito":
        return f'<span class="badge badge-green">{esc(estado)}</span>'
    if estado == "OMITIDO":
        return f'<span class="badge badge-amber">{esc(estado)}</span>'
    return f'<span class="badge badge-red">{esc(estado)}</span>'


st.set_page_config(page_title="Sistema experto de búsqueda", page_icon="🧠", layout="wide")
st.markdown(CSS, unsafe_allow_html=True)

st.markdown(
    """
    <div class="hero">
      <div class="hero-eyebrow">FUNDAMENTOS DE INTELIGENCIA ARTIFICIAL · PROYECTO INTEGRADOR</div>
      <h1>🧠 Sistema experto de búsqueda y optimización</h1>
      <p>De un archivo JSON a una recomendación explicable: valida, infiere, ejecuta y compara.</p>
      <span class="pill">6 módulos</span><span class="pill">7 algoritmos</span>
      <span class="pill">10 reglas IF–THEN</span><span class="pill">8 casos de prueba</span>
    </div>
    <div class="flow">
      <div class="flow-step"><b>1</b> Cargar</div>
      <div class="flow-step"><b>2</b> Validar</div>
      <div class="flow-step"><b>3</b> Preguntar</div>
      <div class="flow-step"><b>4</b> Inferir</div>
      <div class="flow-step"><b>5</b> Ejecutar</div>
      <div class="flow-step"><b>6</b> Comparar</div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------- Módulo 1
with st.sidebar:
    st.markdown(
        '<div class="side-brand"><h3>🎛️ Panel de control</h3>'
        '<p>Elige una entrada y ajusta el criterio de selección.</p></div>',
        unsafe_allow_html=True,
    )
    st.markdown("**① Entrada de datos**")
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

    st.markdown("**② Criterio de selección**")
    criterio_ui = st.selectbox(
        "¿Qué significa 'mejor' para ti?",
        ["Automático (inferido por el sistema)"] + list(ETIQUETAS_CRITERIO.values()),
    )
    st.markdown("---")
    st.markdown(
        '<div class="card"><div class="card-title">Cómo usar la app</div>'
        '<ol class="steps">'
        '<li>Elige un caso o sube tu JSON.</li>'
        '<li>Revisa la validación y responde lo que falte.</li>'
        '<li>Consulta la recomendación y sus reglas.</li>'
        '<li>Ejecuta y descarga la evidencia.</li>'
        '</ol></div>',
        unsafe_allow_html=True,
    )

try:
    datos_crudos = json.loads(texto)
except (json.JSONDecodeError, TypeError):
    datos_crudos = None

if datos_crudos is None or not isinstance(datos_crudos, dict):
    st.markdown(
        '<div class="status status-bad"><b>JSON no válido.</b> '
        'Corrígelo en el panel lateral para continuar.</div>',
        unsafe_allow_html=True,
    )
    st.stop()

validacion_inicial = val_mod.analizar(datos_crudos)
criterio_explicito = None if criterio_ui.startswith("Automático") else CLAVE_A_CRITERIO[criterio_ui]
preguntas = preg_mod.construir_preguntas(validacion_inicial, datos_crudos, criterio_explicito)

respuestas: Dict[str, str] = {}
with st.expander("③ Preguntas dinámicas · solo los datos que faltan", expanded=bool(preguntas)):
    if not preguntas:
        st.markdown('<div class="status status-ok">El JSON está completo: no hay preguntas pendientes.</div>',
                    unsafe_allow_html=True)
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
    "📥 1. Datos",
    "🔎 2. Validación",
    "🧩 4. Inferencia",
    "🧪 5. Trazas",
    "📊 6. Comparación",
])

with tabs[0]:
    st.markdown('<div class="card"><div class="card-title">Módulo 1 · Entrada cargada</div></div>',
                unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.metric("Origen", origen if len(origen) < 34 else origen[:31] + "...")
    c2.metric("Tamaño", f"{len(texto)} caracteres")
    c3.metric("Estructura", validacion.hechos.get("estructura", "—"))
    with st.expander("Ver JSON normalizado", expanded=True):
        st.json(datos_resueltos)
    st.caption("La carga se hace desde un componente visible; no se escriben rutas a mano.")

with tabs[1]:
    st.markdown('<div class="card"><div class="card-title">Módulo 2 · Análisis y validación</div></div>',
                unsafe_allow_html=True)
    if validacion.valido:
        st.markdown('<div class="status status-ok"><b>Estructura válida.</b> '
                    'El sistema puede continuar con la inferencia y la ejecución.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="status status-bad"><b>Entrada con errores.</b> '
                    'No se ejecutarán algoritmos (regla R2).</div>', unsafe_allow_html=True)
    for error in validacion.errores:
        st.error(error)
    for aviso in validacion.advertencias:
        st.warning(aviso)
    for falta in validacion.faltantes:
        st.info(f"Dato faltante: {falta} (se formuló como pregunta dinámica).")

    h = validacion.hechos
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Nodos", h.get("num_nodos", 0))
    c2.metric("Aristas", h.get("num_aristas", 0))
    c3.metric("Heurística", "Sí" if h.get("heuristica_disponible") else "No")
    c4.metric("Costos unitarios", "Sí" if h.get("costos_unitarios") else "No")
    st.markdown("**Hechos detectados**")
    st.dataframe(
        [{"Hecho": k, "Valor": ", ".join(map(str, v)) if isinstance(v, list) else str(v)}
         for k, v in validacion.hechos.items()],
        hide_index=True,
        width="stretch",
    )

with tabs[2]:
    st.markdown('<div class="card"><div class="card-title">Módulo 4 · Inferencia simbólica</div>'
                'Encadenamiento hacia adelante: los hechos activan reglas IF–THEN que producen la recomendación, '
                'los contrastes y el diseño experimental.</div>', unsafe_allow_html=True)

    activadas = {r.id for r in recomendacion.reglas_activadas}
    reglas = todas_las_reglas()
    filas_reglas = "".join(
        f"<tr class='{'active' if r.id in activadas else ''}'>"
        f"<td><b>{esc(r.id)}</b></td><td>{esc(r.condicion)}</td><td>{esc(r.accion)}</td>"
        f"<td>{esc(r.fundamento)}</td><td>{esc(r.referencia)}</td>"
        f"<td>{'✔ Activada' if r.id in activadas else '—'}</td></tr>"
        for r in reglas
    )
    st.markdown(
        '<div class="card"><div class="card-title">Base de conocimientos · reglas activadas en verde</div>'
        '<table class="rules"><thead><tr><th>ID</th><th>Condición IF</th><th>Acción THEN</th>'
        '<th>Fundamento</th><th>Referencia</th><th>Estado</th></tr></thead><tbody>'
        + filas_reglas + "</tbody></table></div>",
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns(3)
    c1.markdown(f'<div class="kpi"><div class="label">Algoritmo recomendado</div>'
                f'<div class="value">{esc(recomendacion.principal)}</div></div>', unsafe_allow_html=True)
    c2.markdown(f'<div class="kpi"><div class="label">Algoritmos de contraste</div>'
                f'<div class="value">{esc(", ".join(recomendacion.contrastes) or "—")}</div></div>',
                unsafe_allow_html=True)
    c3.markdown(f'<div class="kpi"><div class="label">Criterio</div><div class="value">'
                f'{esc(ETIQUETAS_CRITERIO.get(recomendacion.criterio, recomendacion.criterio))}</div></div>',
                unsafe_allow_html=True)
    st.markdown(f'<div class="hyp"><b>Hipótesis.</b> {esc(recomendacion.hipotesis)}</div>', unsafe_allow_html=True)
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
    if st.button("▶ Ejecutar experimentos", type="primary", disabled=not puede_ejecutar):
        with st.spinner("Ejecutando algoritmos y registrando trazas..."):
            st.session_state["corrida"] = exp_mod.correr_experimentos(
                recomendacion.experimentos, validacion.datos, con_trazas=True
            )
            st.session_state["corrida_origen"] = origen
        st.markdown('<div class="status status-ok"><b>Listo.</b> Revisa las pestañas '
                    '<b>5. Trazas</b> y <b>6. Comparación</b>.</div>', unsafe_allow_html=True)

corrida = st.session_state.get("corrida")

with tabs[3]:
    st.markdown('<div class="card"><div class="card-title">Módulo 5 · Ejecución, trazas y rutas</div></div>',
                unsafe_allow_html=True)
    if not corrida:
        st.info("Pulsa **Ejecutar experimentos** en la pestaña 4 para generar las trazas.")
    else:
        for experimento in corrida["experimentos"]:
            with st.expander(f"{experimento['id']} · {experimento['nombre']}", expanded=experimento["id"] == "E1"):
                st.caption(f"**Objetivo:** {experimento['objetivo']} · **Hipótesis:** {experimento['hipotesis']}")
                st.dataframe(filas_tabla(experimento["comparacion"]["filas"]), hide_index=True, width="stretch")
                for resultado in experimento["resultados"]:
                    seguro = (resultado["algoritmo"].replace("*", "Estrella")
                              .replace("/", "_").replace("\\", "_"))
                    icono = {"Éxito": "✅", "OMITIDO": "⏭️"}.get(resultado["estado_tabla"], "⚠️")
                    titulo = f"{icono} Traza de {resultado['algoritmo']} — {resultado['estado_tabla']}"
                    with st.expander(titulo):
                        if resultado["omitido"]:
                            st.warning(resultado["motivo_omision"])
                            continue
                        st.dataframe(filas_tabla(
                            [{"Paso": t["paso"], "Nodo/estado": t["actual"],
                              "Frontera": ", ".join(t["frontera"][:12]),
                              "g(n)": t["g"], "h(n)": t["h"], "f(n)": t["f"],
                              "Eval. local": t["evaluacion"], "Acción": t["accion"]}
                             for t in resultado["traza"]],
                        ), hide_index=True, width="stretch")
                        st.download_button(
                            f"↓ Traza {resultado['algoritmo']} (CSV)",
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
    st.markdown('<div class="card"><div class="card-title">Módulo 6 · Comparación y explicación razonada</div></div>',
                unsafe_allow_html=True)
    if not corrida:
        st.info("Aún no hay resultados para comparar.")
    else:
        principal = corrida["experimentos"][0]
        comparacion = principal["comparacion"]
        st.dataframe(filas_tabla(comparacion["filas"]), hide_index=True, width="stretch")
        destino = TEMP_DIR / "comparacion_ui.png"
        vis.dibujar_comparacion(comparacion["filas"], str(destino))
        st.image(str(destino), caption="Esfuerzo de búsqueda y calidad de la solución")
        st.markdown(f'<div class="concl"><b>Conclusión automática.</b> '
                    f'{esc(comparacion["conclusion"])}</div>', unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        c1.markdown(f'<div class="kpi"><div class="label">Ganador según el criterio</div>'
                    f'<div class="value">{esc(comparacion["ganador"] or "Ninguno")}</div></div>',
                    unsafe_allow_html=True)
        c2.markdown(f'<div class="kpi"><div class="label">Razón</div>'
                    f'<div class="value">{esc(comparacion["razon"] or "Sin solución")}</div></div>',
                    unsafe_allow_html=True)
        st.download_button(
            "↓ Descargar evidencia completa (JSON)",
            data=json.dumps(corrida, ensure_ascii=False, indent=2).encode("utf-8"),
            file_name="evidencia_ejecucion.json",
            mime="application/json",
        )
