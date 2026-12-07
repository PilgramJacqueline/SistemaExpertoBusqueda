// Interfaz del sistema experto: controla los seis módulos y sus animaciones.
import { api } from "./api.js";
import { crearEscena, leyenda } from "./escena.js";
import { graficaBarras, graficaConvergencia } from "./graficas.js";
import { aCsv, avisar, descargar, descargarSvgComoPng, el, jsonColoreado, numero, valorLegible } from "./util.js";

const estado = {
  archivo: null,          // {nombre, texto, contenido, error}
  respuestas: {},
  proceso: null,          // respuesta de /api/procesar
  experimento: null,      // id elegido
  algoritmos: new Set(),  // claves elegidas
  ejecuciones: [],        // salida conjunta de los experimentos ejecutados
  activa: -1,
  pasoMaximo: 1,
  pasoActual: 1,
  consulta: 0,
};

const $ = (id) => document.getElementById(id);

// =========================================================================== navegación
function irA(paso) {
  if (paso > estado.pasoMaximo) return;
  estado.pasoActual = paso;
  document.querySelectorAll(".panel").forEach((p) => p.classList.toggle("visible", p.id === `panel-${paso}`));
  actualizarPasos();
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function habilitarHasta(paso) {
  estado.pasoMaximo = paso;
  actualizarPasos();
}

function actualizarPasos() {
  const botones = document.querySelectorAll(".paso");
  botones.forEach((b) => {
    const n = Number(b.dataset.paso);
    b.disabled = n > estado.pasoMaximo;
    b.classList.toggle("activo", n === estado.pasoActual);
    b.classList.toggle("hecho", n < estado.pasoMaximo);
  });
  const nav = $("pasos");
  const ancho = (nav.clientWidth - 12) * ((estado.pasoMaximo - 1) / 5);
  $("paso-progreso").style.width = `${ancho}px`;
}

document.querySelectorAll(".paso").forEach((b) => b.addEventListener("click", () => irA(Number(b.dataset.paso))));
window.addEventListener("resize", actualizarPasos);

function reiniciar() {
  Object.assign(estado, {
    archivo: null, respuestas: {}, proceso: null, experimento: null, algoritmos: new Set(),
    ejecuciones: [], activa: -1, pasoMaximo: 1, consulta: estado.consulta + 1,
  });
  $("entrada-archivo").value = "";
  $("vista-archivo").replaceChildren(el("p", { class: "vacio" }, "Aún no hay archivo cargado."));
  ["contenido-validacion", "contenido-preguntas", "contenido-inferencia", "contenido-ejecucion", "contenido-comparacion"]
    .forEach((id) => $(id).replaceChildren());
  document.querySelectorAll(".chip").forEach((c) => c.classList.remove("seleccionado"));
  irA(1);
  avisar("Proceso reiniciado: puedes cargar otro archivo.");
}
$("btn-reiniciar").addEventListener("click", reiniciar);

// =========================================================================== módulo 1
async function iniciarCarga() {
  const zona = $("zona-carga");
  const entrada = $("entrada-archivo");
  entrada.addEventListener("change", () => entrada.files[0] && subir(entrada.files[0]));
  ["dragenter", "dragover"].forEach((t) => zona.addEventListener(t, (e) => { e.preventDefault(); zona.classList.add("arrastrando"); }));
  ["dragleave", "drop"].forEach((t) => zona.addEventListener(t, (e) => { e.preventDefault(); zona.classList.remove("arrastrando"); }));
  zona.addEventListener("drop", (e) => e.dataTransfer.files[0] && subir(e.dataTransfer.files[0]));
  try {
    const ejemplos = await api.listarEjemplos();
    $("lista-ejemplos").replaceChildren(...ejemplos.map((nombre) => el("button", {
      class: "chip", type: "button", onclick: async (e) => {
        document.querySelectorAll(".chip").forEach((c) => c.classList.remove("seleccionado"));
        e.currentTarget.classList.add("seleccionado");
        recibirArchivo(await api.leerEjemplo(nombre));
      },
    }, nombre.replace(".json", "").replace(/_/g, " "))));
  } catch {
    $("lista-ejemplos").append(el("p", { class: "etiqueta" }, "No se pudieron leer los ejemplos."));
  }
}

async function subir(archivo) {
  try {
    recibirArchivo(await api.cargarArchivo(archivo));
  } catch (error) {
    avisar(`No se pudo subir el archivo: ${error.message}`);
  }
}

function recibirArchivo(archivo) {
  Object.assign(estado, { archivo, respuestas: {}, proceso: null, experimento: null, ejecuciones: [], activa: -1,
    algoritmos: new Set(), analisis: null });
  ["contenido-inferencia", "contenido-ejecucion", "contenido-comparacion", "contenido-preguntas"].forEach((id) => $(id).replaceChildren());
  const vista = $("vista-archivo");
  const bytes = new Blob([archivo.texto || ""]).size;
  vista.replaceChildren(
    el("div", { class: "meta-archivo" },
      el("span", { class: "insignia primaria" }, archivo.nombre),
      el("span", { class: "insignia" }, `${bytes} bytes`),
      archivo.error ? el("span", { class: "insignia roja" }, "No se pudo leer") : el("span", { class: "insignia verde" }, "Archivo recibido")),
    archivo.error ? el("div", { class: "estado estado-error" }, el("span", { class: "icono" }, "✕"), archivo.error) : "",
    el("pre", { class: "json", html: jsonColoreado(archivo.texto || "") }),
    el("div", { class: "acciones" },
      el("button", { class: "boton boton-primario", type: "button", onclick: continuarAValidacion },
        "Continuar a la validación →")),
  );
  if (archivo.error) {
    habilitarHasta(2);
    $("contenido-validacion").replaceChildren(
      el("div", { class: "estado estado-error" }, el("span", { class: "icono" }, "✕"),
        el("div", {}, el("b", {}, "El archivo no es un JSON válido. "), archivo.error)),
      el("p", { class: "etiqueta" }, "Corrige el archivo y vuelve a cargarlo; la aplicación sigue funcionando."));
    avisar("El archivo tiene errores: revisa el módulo 2.");
    return;
  }
  // Se analiza en segundo plano, pero no se cambia de módulo hasta que el usuario pulse "Continuar".
  estado.analisis = consultar();
}

async function continuarAValidacion() {
  await estado.analisis;
  irA(2);
}

// =========================================================================== módulos 2-4 (consulta al servidor)
async function consultar(irAValidacion = false) {
  const numeroConsulta = ++estado.consulta;
  try {
    const proceso = await api.procesar(estado.archivo.contenido, estado.respuestas);
    if (numeroConsulta !== estado.consulta) return;
    estado.proceso = proceso;
    pintarValidacion();
    if (!proceso.validacion.valido) {
      habilitarHasta(2);
      if (irAValidacion) irA(2);
      return;
    }
    pintarPreguntas();
    const listo = Boolean(proceso.plan);
    habilitarHasta(listo ? Math.max(4, Math.min(estado.pasoMaximo, 6)) : 3);
    if (listo) pintarInferencia();
    if (irAValidacion) irA(2);
  } catch (error) {
    avisar(`Error de comunicación con el servidor: ${error.message}`);
  }
}

// =========================================================================== módulo 2
function pintarValidacion() {
  const v = estado.proceso.validacion;
  const contenedor = $("contenido-validacion");
  const bloques = [];
  if (v.valido) {
    bloques.push(el("div", { class: "estado estado-ok" }, el("span", { class: "icono" }, "✓"),
      el("div", {}, el("b", {}, "Estructura válida. "), `Formato detectado: ${v.formato}.`)));
  } else {
    bloques.push(el("div", { class: "estado estado-error" }, el("span", { class: "icono" }, "✕"),
      el("div", {}, el("b", {}, "La entrada tiene errores y no se ejecutará ningún algoritmo. "),
        "Corrige estos datos y vuelve a cargar el archivo:")));
  }
  const lista = el("div", { class: "escalonado" },
    v.errores.map((e) => el("div", { class: "estado estado-error" }, el("span", { class: "icono" }, "✕"), e)),
    v.advertencias.map((a) => el("div", { class: "estado estado-aviso" }, el("span", { class: "icono" }, "!"), a)));
  bloques.push(lista);

  if (v.valido) {
    const p = estado.proceso;
    const escena = crearEscena(p.escena);
    escena.pintar(null);
    const tablaHechos = el("div", { class: "tabla-contenedor" }, el("table", {},
      el("thead", {}, el("tr", {}, el("th", {}, "Hecho"), el("th", {}, "Valor"), el("th", {}, "Origen"))),
      el("tbody", {}, v.hechos.map((h) => el("tr", {}, el("td", { class: "mono" }, h.hecho), el("td", {}, valorLegible(h.valor)),
        el("td", {}, el("span", { class: "insignia" }, h.origen)))))));
    bloques.push(el("div", { class: "rejilla-2" },
      el("div", { class: "tarjeta" }, el("h3", {}, "Resumen"),
        el("div", { class: "chips" },
          el("span", { class: "insignia primaria" }, v.tipo),
          v.estructura ? el("span", { class: "insignia" }, v.estructura) : null,
          el("span", { class: "insignia" }, v.formato)),
        el("h4", {}, "Hechos detectados"), tablaHechos),
      el("div", { class: "tarjeta" }, el("h3", {}, "Vista previa"), escena.nodo)));
    bloques.push(el("div", { class: "acciones" },
      el("button", { class: "boton boton-primario", onclick: () => irA(3) }, "Continuar a las preguntas →")));
  }
  contenedor.replaceChildren(...bloques);
}

// =========================================================================== módulo 3
const NOMBRES_ETAPA = { 1: "Tu objetivo", 2: "Datos del problema", 3: "Parámetros de las técnicas" };

function pintarPreguntas() {
  const p = estado.proceso;
  const contenedor = $("contenido-preguntas");
  const etapas = {};
  for (const pregunta of p.preguntas) (etapas[pregunta.etapa] ||= []).push(pregunta);
  const bloques = [];
  if (!p.preguntas.length) {
    bloques.push(el("div", { class: "estado estado-ok" }, "El archivo trae todo lo necesario: no hay preguntas."));
  }
  for (const [etapa, preguntas] of Object.entries(etapas)) {
    bloques.push(el("div", { class: "etapa" },
      el("div", { class: "etapa-titulo" }, el("b", {}, etapa), NOMBRES_ETAPA[etapa]),
      preguntas.map((pregunta) => tarjetaPregunta(pregunta, p.pendientes.includes(pregunta.id)))));
  }
  (p.errores_respuestas || []).forEach((e) =>
    bloques.push(el("div", { class: "estado estado-error" }, el("span", { class: "icono" }, "✕"), e)));
  (p.avisos || []).forEach((a) => bloques.push(el("div", { class: "estado estado-info" }, el("span", { class: "icono" }, "i"), a)));
  const listo = Boolean(p.plan);
  bloques.push(el("div", { class: "acciones" },
    el("button", { class: "boton boton-primario", disabled: !listo, onclick: () => { irA(4); animarReglas(); } },
      listo ? "Ver la inferencia →" : `Faltan ${p.pendientes.length || "datos"} respuesta(s)`)));
  contenedor.replaceChildren(...bloques);
}

function tarjetaPregunta(pregunta, pendiente) {
  const respondida = estado.respuestas[pregunta.id] !== undefined;
  const actual = respondida ? estado.respuestas[pregunta.id] : pregunta.valor_sugerido;
  const responder = (valor) => { estado.respuestas[pregunta.id] = valor; consultar(); };
  let control;
  if (pregunta.control === "opcion") {
    control = el("div", { class: "opciones" }, pregunta.opciones.map((o) => el("button", {
      type: "button", class: "opcion" + (String(actual) === String(o) ? " elegida" : ""), onclick: () => responder(o),
    }, pregunta.etiquetas[o] || o)));
  } else if (pregunta.control === "coordenada") {
    const valor = Array.isArray(actual) ? actual : ["", ""];
    const fila = el("input", { type: "number", min: 0, value: valor[0], placeholder: "fila" });
    const columna = el("input", { type: "number", min: 0, value: valor[1], placeholder: "columna" });
    const enviar = () => fila.value !== "" && columna.value !== "" && responder([Number(fila.value), Number(columna.value)]);
    fila.addEventListener("change", enviar);
    columna.addEventListener("change", enviar);
    control = el("div", { class: "coordenada" }, "Fila", fila, "Columna", columna);
  } else if (pregunta.control === "json") {
    const area = el("textarea", {}, typeof actual === "string" ? actual : JSON.stringify(actual));
    control = el("div", {}, area, el("div", { class: "acciones" },
      el("button", { class: "boton boton-fantasma boton-chico", onclick: () => responder(area.value) }, "Aplicar heurística")));
  } else {
    const entrada = el("input", {
      type: "number", value: actual ?? "", min: pregunta.minimo, max: pregunta.maximo,
      step: pregunta.control === "decimal" ? "0.05" : "1",
    });
    entrada.addEventListener("change", () => entrada.value !== "" && responder(Number(entrada.value)));
    control = entrada;
  }
  return el("div", { class: "pregunta" + (pendiente ? " pendiente" : respondida ? " respondida" : "") },
    el("div", { class: "pregunta-cabeza" },
      el("div", { class: "pregunta-texto" }, pregunta.texto),
      el("span", { class: "insignia " + (pregunta.categoria.startsWith("Objetivo") ? "primaria" : pregunta.categoria.startsWith("Dato") ? "ambar" : "") },
        pregunta.categoria)),
    el("p", { class: "pregunta-motivo" }, pregunta.motivo,
      !pregunta.requerida && !respondida ? " · Valor sugerido ya aplicado; puedes cambiarlo." : ""),
    control);
}

// =========================================================================== módulo 4
function pintarInferencia() {
  const plan = estado.proceso.plan;
  const contenedor = $("contenido-inferencia");
  if (!estado.experimento || !plan.experimentos.some((e) => e.id === estado.experimento)) {
    estado.experimento = plan.experimento_sugerido;
    const elegido = plan.experimentos.find((e) => e.id === estado.experimento);
    estado.algoritmos = new Set(elegido ? elegido.algoritmos.map((a) => a.clave) : []);
  }
  const reglas = el("div", { class: "tarjeta", id: "tarjeta-reglas" },
    el("h3", {}, `Base de conocimientos (${plan.reglas.length} reglas) · activadas en verde, en orden de disparo`),
    plan.reglas.map((r) => el("div", { class: "regla" + (r.activada ? " activada" : ""), "data-regla": r.id },
      el("span", { class: "id" }, r.id),
      el("span", { class: "insignia" }, r.tipo),
      el("span", {}, el("b", {}, "SI "), r.si),
      el("span", {}, el("b", {}, "ENTONCES "), r.entonces),
      el("span", { class: "fundamento-regla" }, `Fundamento: ${r.fundamento} (${r.referencia})`),
      el("span", { class: "estado-regla" }, r.activada ? `Activada (#${plan.orden_activacion.indexOf(r.id) + 1})` : "—"))));

  const resumen = el("div", { class: "recomendacion escalonado" },
    el("div", { class: "kpi destacado" }, el("div", { class: "titulo" }, "Recomendación"),
      el("div", { class: "valor" }, plan.recomendados.join(", ") || "Ninguna")),
    el("div", { class: "kpi" }, el("div", { class: "titulo" }, "Contrastes"), el("div", { class: "valor" }, plan.contrastes.join(", ") || "—")),
    el("div", { class: "kpi" }, el("div", { class: "titulo" }, "Experimento sugerido"), el("div", { class: "valor" }, plan.experimento_sugerido || "—")));

  const justificacion = el("div", { class: "rejilla-2" },
    el("div", { class: "tarjeta" }, el("h3", {}, "Justificación"),
      el("ul", { class: "lista-simple" }, plan.justificaciones.map((j) => el("li", {}, j))),
      plan.solicitudes.length ? el("div", {}, el("h4", {}, "Datos adicionales requeridos"),
        el("ul", { class: "lista-simple" }, plan.solicitudes.map((s) => el("li", {}, s)))) : null),
    el("div", { class: "tarjeta" }, el("h3", {}, "Compatibilidad técnica"),
      el("h4", {}, "Compatibles"),
      el("ul", { class: "lista-simple" }, Object.entries(plan.compatibles).map(([a, m]) => el("li", {}, el("b", {}, a), ": ", m))),
      el("h4", {}, "Descartadas"),
      el("ul", { class: "lista-simple" }, Object.entries(plan.incompatibles).map(([a, m]) => el("li", {}, el("b", {}, a), ": ", m)))));

  const experimentos = el("div", { class: "experimentos" }, plan.experimentos.map((e) => tarjetaExperimento(e, plan)));
  const boton = el("button", { class: "boton boton-primario", id: "btn-ejecutar", onclick: ejecutarExperimento },
    "▶ Ejecutar experimento");

  contenedor.replaceChildren(resumen, justificacion, reglas,
    el("div", { class: "panel-titulo" }, el("h2", {}, "Experimentos aplicables"),
      el("p", {}, "Elige uno, ajusta los algoritmos y ejecútalo. Puedes ejecutar varios: todos quedan en la salida conjunta.")),
    plan.experimentos.length ? experimentos : el("div", { class: "estado estado-aviso" }, "Con estos datos no hay experimentos aplicables."),
    el("div", { class: "acciones" }, boton));
}

function tarjetaExperimento(e, plan) {
  const elegido = e.id === estado.experimento;
  const casillas = [...e.algoritmos, ...e.alternativas].map((a) => {
    const casilla = el("input", { type: "checkbox", checked: elegido && estado.algoritmos.has(a.clave) });
    casilla.addEventListener("click", (evento) => evento.stopPropagation());
    casilla.addEventListener("change", () => {
      if (!elegido) return;
      casilla.checked ? estado.algoritmos.add(a.clave) : estado.algoritmos.delete(a.clave);
    });
    return el("label", { onclick: (evento) => evento.stopPropagation() }, casilla, a.nombre,
      e.alternativas.includes(a) ? el("span", { class: "insignia" }, "alternativa") : null);
  });
  return el("div", {
    class: "experimento" + (elegido ? " elegido" : ""),
    onclick: () => {
      estado.experimento = e.id;
      estado.algoritmos = new Set(e.algoritmos.map((a) => a.clave));
      pintarInferencia();
    },
  },
  e.id === plan.experimento_sugerido ? el("span", { class: "insignia verde sugerido" }, "Sugerido por las reglas") : null,
  el("h3", {}, `${e.id} · ${e.nombre}`),
  el("dl", {},
    el("dt", {}, "Pregunta experimental"), el("dd", {}, e.pregunta),
    el("dt", {}, "Hipótesis (antes de ejecutar)"), el("dd", {}, e.hipotesis),
    el("dt", {}, "Algoritmos"), el("dd", {}, el("div", { class: "selector-algoritmos" }, casillas)),
    el("dt", {}, "Criterio y métricas"), el("dd", {}, `${e.texto_criterio} · ${e.metricas.join(", ")}`),
    el("dt", {}, "Condiciones comunes"), el("dd", {}, e.condiciones),
    el("dt", {}, "Reglas activadas"), el("dd", {}, e.reglas.join(", ") || "—"),
    el("dt", {}, "Justificación"), el("dd", {}, e.justificacion),
    Object.keys(e.descartados).length ? [el("dt", {}, "Técnicas descartadas"),
      el("dd", {}, Object.entries(e.descartados).map(([a, m]) => el("div", {}, el("b", {}, a), ": ", m)))] : null,
    e.datos_requeridos.length ? [el("dt", {}, "Datos adicionales"), el("dd", {}, e.datos_requeridos.join(" "))] : null));
}

function animarReglas() {
  const orden = estado.proceso?.plan?.orden_activacion || [];
  document.querySelectorAll(".regla.activada").forEach((r) => r.classList.remove("activada"));
  orden.forEach((id, i) => setTimeout(() => {
    const fila = document.querySelector(`[data-regla="${id}"]`);
    if (!fila) return;
    fila.classList.add("activada", "disparando");
    setTimeout(() => fila.classList.remove("disparando"), 900);
  }, 250 + i * 320));
}

async function ejecutarExperimento() {
  const boton = $("btn-ejecutar");
  if (!estado.algoritmos.size) { avisar("Selecciona al menos un algoritmo."); return; }
  boton.disabled = true;
  boton.replaceChildren(el("span", { class: "girando" }), "Ejecutando…");
  try {
    const salida = await api.ejecutar(estado.archivo.contenido, estado.respuestas, estado.experimento, [...estado.algoritmos]);
    if (salida.error) { avisar(salida.error); return; }
    salida.hora = new Date().toLocaleTimeString();
    estado.ejecuciones.push(salida);
    estado.activa = estado.ejecuciones.length - 1;
    habilitarHasta(6);
    pintarEjecucion();
    pintarComparacion();
    irA(5);
  } catch (error) {
    avisar(`No se pudo ejecutar: ${error.message}`);
  } finally {
    boton.disabled = false;
    boton.replaceChildren("▶ Ejecutar experimento");
  }
}

// =========================================================================== módulo 5
let detenerAnimacion = () => {};

function historial() {
  return el("div", { class: "historial" }, el("span", { class: "etiqueta" }, "Experimentos ejecutados:"),
    estado.ejecuciones.map((e, i) => el("button", {
      class: "chip" + (i === estado.activa ? " seleccionado" : ""),
      onclick: () => { estado.activa = i; pintarEjecucion(); pintarComparacion(); },
    }, `${e.experimento.id} · ${e.hora}`)));
}

function pintarEjecucion() {
  const salida = estado.ejecuciones[estado.activa];
  const contenedor = $("contenido-ejecucion");
  const zona = el("div");
  const pestanas = el("div", { class: "pestanas" });
  salida.resultados.forEach((r, i) => {
    pestanas.append(el("button", {
      class: "pestana" + (i === 0 ? " activa" : ""),
      onclick: (e) => {
        pestanas.querySelectorAll(".pestana").forEach((p) => p.classList.remove("activa"));
        e.currentTarget.classList.add("activa");
        mostrarAlgoritmo(zona, r, salida);
      },
    }, el("span", { class: "punto " + (r.exito ? "ok" : "mal") }), r.algoritmo));
  });
  contenedor.replaceChildren(historial(),
    el("div", { class: "tarjeta" }, el("h3", {}, `${salida.experimento.id} · ${salida.experimento.nombre}`),
      el("p", {}, el("b", {}, "Hipótesis: "), salida.experimento.hipotesis)),
    pestanas, zona,
    el("div", { class: "acciones" },
      el("button", { class: "boton boton-fantasma", onclick: () => descargar(`evidencia_${salida.experimento.id}.json`,
        JSON.stringify(salida, null, 2), "application/json") }, "⇩ Evidencia completa (JSON)"),
      el("button", { class: "boton boton-primario", onclick: () => irA(6) }, "Ver la comparación →")));
  mostrarAlgoritmo(zona, salida.resultados[0], salida);
}

function mostrarAlgoritmo(zona, r, salida) {
  detenerAnimacion();
  const optimizacion = r.familia === "optimizacion";
  const escena = crearEscena(salida.escena);
  const cuadros = r.animacion || [];

  // Tabla de iteraciones sincronizada con la animación.
  const cuerpo = el("tbody", {}, r.traza.map((fila, i) => el("tr", { class: "fila-click", onclick: () => reproductor.ir(i) },
    r.columnas_traza.map((c) => el("td", { class: /Frontera|Vecinos|Visitados|Actualiz|Mejor individuo/.test(c) ? "mono" : "" },
      valorLegible(fila[c]))))));
  const tabla = el("div", { class: "tabla-contenedor" }, el("table", {},
    el("thead", {}, el("tr", {}, r.columnas_traza.map((c) => el("th", {}, c)))), cuerpo));

  const pintarFinal = () => {
    if (optimizacion) {
      escena.mostrarRuta(r.mejor_solucion && !r.recorrido.includes(r.mejor_solucion) ? [r.mejor_solucion] : r.recorrido);
    } else if (r.exito) {
      escena.mostrarRuta(r.ruta);
    } else {
      escena.mostrarSinCamino();
    }
  };
  const reproductor = crearReproductor(cuadros.length, (i) => {
    escena.pintar(cuadros[i]);
    cuerpo.querySelectorAll("tr").forEach((tr, j) => tr.classList.toggle("fila-actual", j === i));
    const fila = cuerpo.children[i];
    if (fila) tabla.scrollTo({ top: fila.offsetTop - tabla.clientHeight / 2, behavior: "smooth" });
    if (i === cuadros.length - 1) pintarFinal();
  });
  detenerAnimacion = reproductor.detener;

  const metricas = optimizacion ? [
    ["Mejor valor", numero(r.mejor_valor)], ["Mejor solución", r.mejor_solucion ?? "—"],
    ["Iteraciones", r.iteraciones], ["Evaluaciones", r.evaluaciones], ["Reinicios", r.reinicios],
    ["Óptimo global", numero(r.optimo_global)], ["Tiempo (ms)", r.tiempo_ms.toFixed(3)], ["Memoria (KB)", r.memoria_kb.toFixed(1)],
  ] : [
    ["Éxito", r.exito ? "Sí" : "No"], ["Costo total", r.exito ? numero(r.costo_total) : "—"],
    ["Longitud (pasos)", r.exito ? r.longitud : "—"], ["Nodos expandidos", r.nodos_expandidos],
    ["Iteraciones", r.iteraciones], ["Tiempo (ms)", r.tiempo_ms.toFixed(3)], ["Memoria (KB)", r.memoria_kb.toFixed(1)],
  ];
  const secuencia = optimizacion ? r.estados_evaluados : r.orden_busqueda;
  const ruta = optimizacion ? r.recorrido : r.ruta;

  zona.replaceChildren(
    el("div", { class: "rejilla-2" },
      el("div", { class: "tarjeta" },
        el("h3", {}, optimizacion ? "Evolución de la búsqueda" : "Representación gráfica de la búsqueda"),
        escena.nodo, reproductor.nodo, leyenda(optimizacion),
        el("div", { class: "acciones" },
          el("button", { class: "boton boton-fantasma boton-chico", onclick: () => {
            reproductor.ir(cuadros.length - 1);
            setTimeout(() => descargarSvgComoPng(escena.svg, `figura_${r.algoritmo.replace(/\W+/g, "_")}.png`), 400);
          } }, "⇩ Imagen PNG"))),
      el("div", {},
        el("div", { class: "tarjeta" }, el("h3", {}, "Resumen de ejecución"),
          el("div", { class: "metricas escalonado" }, metricas.map(([t, v]) => el("div", { class: "metrica" },
            el("div", { class: "titulo" }, t), el("div", { class: "valor" }, v)))),
          el("h4", {}, "Condición de terminación"),
          el("div", { class: "estado " + (r.exito ? "estado-ok" : "estado-aviso") }, r.condicion_terminacion),
          !optimizacion ? el("p", { class: "etiqueta" }, `Garantía: ${r.garantia}`) : null,
          r.verificacion ? [el("h4", {}, "Verificación del algoritmo"),
            el("ul", { class: "lista-simple" }, Object.entries(r.verificacion.comprobaciones).map(([k, v]) =>
              el("li", {}, k, ": ", v === true ? "Correcto" : v === false ? "Sin verificar" : v)))] : null,
          r.notas.length ? el("ul", { class: "lista-simple" }, r.notas.map((n) => el("li", {}, n))) : null),
        el("div", { class: "tarjeta" },
          el("h3", {}, optimizacion ? "Mejor solución" : "Ruta objetivo"),
          ruta.length && (r.exito || optimizacion)
            ? el("div", { class: "secuencia ruta" }, ruta.flatMap((n, i) => [i ? el("span", { class: "flecha" }, "→") : null, el("span", {}, n)]))
            : el("div", { class: "estado estado-error" }, el("b", {}, "Sin camino. "), "No existe ruta del inicio al objetivo con estos datos."),
          el("h4", {}, optimizacion ? "Secuencia de estados evaluados" : "Orden de búsqueda (nodos expandidos, en orden de extracción)"),
          el("div", { class: "secuencia" }, secuencia.slice(0, 80).map((n, i) => el("span", { style: `animation-delay:${Math.min(i, 30) * 25}ms` },
            optimizacion ? n : `${i + 1}. ${n}`)), secuencia.length > 80 ? el("span", {}, `… (${secuencia.length})`) : null),
          Object.keys(r.parametros).length > 1 ? el("h4", {}, "Parámetros") : null,
          el("div", { class: "chips" }, Object.entries(r.parametros).filter(([k]) => k !== "algoritmo")
            .map(([k, v]) => el("span", { class: "insignia" }, `${k}: ${v}`)))))),
    el("div", { class: "tarjeta" },
      el("h3", {}, `Tabla de iteraciones (${r.traza.length} filas) · haz clic en una fila para ver ese paso`),
      tabla,
      el("div", { class: "acciones" }, el("button", { class: "boton boton-fantasma boton-chico", onclick: () =>
        descargar(`traza_${r.algoritmo.replace(/\W+/g, "_")}.csv`, aCsv(r.traza, r.columnas_traza), "text/csv") }, "⇩ Tabla CSV"))));
  reproductor.ir(0);
  setTimeout(() => reproductor.reproducir(), 500);
}

function crearReproductor(total, alCambiar) {
  let indice = 0, temporizador = null, velocidad = 700;
  const contador = el("span", { class: "contador" });
  const barra = el("input", { type: "range", min: 0, max: Math.max(0, total - 1), value: 0, "aria-label": "Paso" });
  const botonPlay = el("button", { class: "play", title: "Reproducir / pausar" }, "▶");
  const rapidez = el("select", { "aria-label": "Velocidad" },
    [["1400", "0.5×"], ["700", "1×"], ["350", "2×"], ["150", "4×"]].map(([v, t]) => el("option", { value: v, selected: v === "700" }, t)));

  function ir(i) {
    indice = Math.max(0, Math.min(total - 1, i));
    barra.value = indice;
    contador.textContent = `Paso ${indice} de ${total - 1}`;
    alCambiar(indice);
  }
  function detener() { clearInterval(temporizador); temporizador = null; botonPlay.textContent = "▶"; }
  function reproducir() {
    if (total <= 1) return;
    if (indice >= total - 1) ir(0);
    botonPlay.textContent = "⏸";
    temporizador = setInterval(() => (indice >= total - 1 ? detener() : ir(indice + 1)), velocidad);
  }
  botonPlay.addEventListener("click", () => (temporizador ? detener() : reproducir()));
  barra.addEventListener("input", () => { detener(); ir(Number(barra.value)); });
  rapidez.addEventListener("change", () => { velocidad = Number(rapidez.value); if (temporizador) { detener(); reproducir(); } });
  const nodo = el("div", { class: "reproductor" },
    el("button", { title: "Inicio", onclick: () => { detener(); ir(0); } }, "⏮"),
    el("button", { title: "Paso anterior", onclick: () => { detener(); ir(indice - 1); } }, "◀"),
    botonPlay,
    el("button", { title: "Paso siguiente", onclick: () => { detener(); ir(indice + 1); } }, "▶|"),
    el("button", { title: "Final", onclick: () => { detener(); ir(total - 1); } }, "⏭"),
    barra, rapidez, contador);
  return { nodo, ir, reproducir, detener };
}

// =========================================================================== módulo 6
function pintarComparacion() {
  const salida = estado.ejecuciones[estado.activa];
  const c = salida.comparacion;
  const contenedor = $("contenido-comparacion");
  const columnas = c.filas.length ? Object.keys(c.filas[0]) : [];
  const busqueda = c.familia === "busqueda";
  const modo = salida.resultados[0]?.parametros?.modo;
  const graficas = el("div", { class: "graficas" });
  for (const [titulo, datos] of Object.entries(c.graficas)) {
    if (titulo === "Convergencia") graficas.append(graficaConvergencia("Convergencia (mejor valor conocido)", datos));
    else graficas.append(graficaBarras(titulo, datos, !(titulo === "Mejor valor" && modo === "maximizar")));
  }
  const sello = c.hipotesis_cumplida === true ? ["si", "✓", "Hipótesis confirmada"]
    : c.hipotesis_cumplida === false ? ["no", "✕", "Hipótesis refutada"] : ["nd", "?", "Hipótesis no comprobable"];

  contenedor.replaceChildren(...[historial(),
    c.comparable ? null : el("div", { class: "estado estado-aviso" }, "Estas ejecuciones no cumplen las condiciones para compararse directamente."),
    el("div", { class: "tarjeta" }, el("h3", {}, `Tabla comparativa · ${busqueda ? "búsqueda de caminos" : "optimización"}`),
      el("div", { class: "tabla-contenedor" }, el("table", {},
        el("thead", {}, el("tr", {}, columnas.map((k) => el("th", {}, k)))),
        el("tbody", {}, c.filas.map((f) => el("tr", { class: c.favorecidos.includes(f.Algoritmo) ? "fila-actual" : "" },
          columnas.map((k) => el("td", {}, valorLegible(f[k]))))))))),
    graficas,
    el("div", { class: "rejilla-2" },
      el("div", { class: "tarjeta" }, el("h3", {}, "Verificación de la hipótesis"),
        el("div", { class: "veredicto" }, el("div", { class: `sello ${sello[0]}` }, sello[1]),
          el("div", {}, el("b", {}, sello[2]), el("p", { class: "pregunta-motivo" }, c.hipotesis),
            el("p", {}, c.verificacion_hipotesis)))),
      el("div", { class: "tarjeta" }, el("h3", {}, "Condiciones de la comparación"),
        el("ul", { class: "condiciones lista-simple" }, c.condiciones.map((t) => el("li", { class: t.startsWith("No comparable") ? "falla" : "" }, t))))),
    el("div", { class: "tarjeta" }, el("h3", {}, "Conclusión automática"),
      el("div", { class: "conclusion" }, Object.entries(c.conclusion).map(([k, v], i) =>
        el("div", { class: "eslabon", style: `animation-delay:${i * 140}ms` }, el("b", {}, k), el("span", {}, v))))),
    el("div", { class: "acciones" },
      el("button", { class: "boton boton-fantasma", onclick: () => descargar(`reporte_${salida.experimento.id}.md`,
        reporteMarkdown(salida), "text/markdown") }, "⇩ Reporte comparativo (Markdown)"))].filter(Boolean));
}

function reporteMarkdown(salida) {
  const c = salida.comparacion;
  const columnas = Object.keys(c.filas[0] || {});
  const tabla = [`| ${columnas.join(" | ")} |`, `|${columnas.map(() => "---").join("|")}|`,
    ...c.filas.map((f) => `| ${columnas.map((k) => valorLegible(f[k])).join(" | ")} |`)].join("\n");
  const e = salida.experimento;
  return [
    `# ${e.id}. ${e.nombre}`, "", `**Pregunta:** ${e.pregunta}`, "", `**Hipótesis:** ${e.hipotesis}`, "",
    `**Condiciones:** ${e.condiciones}`, "", "## Resultados", "", tabla, "",
    "## Condiciones de la comparación", "", ...c.condiciones.map((t) => `- ${t}`), "",
    "## Verificación de la hipótesis", "", `${c.hipotesis_cumplida === true ? "Confirmada" : c.hipotesis_cumplida === false ? "Refutada" : "No comprobable"}. ${c.verificacion_hipotesis}`, "",
    "## Conclusión automática", "", ...Object.entries(c.conclusion).map(([k, v]) => `- **${k}:** ${v}`), "",
  ].join("\n");
}

iniciarCarga();
actualizarPasos();
