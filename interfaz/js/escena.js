// Dibujo animado de grafos, laberintos y paisajes de optimización en SVG.
import { el, svg, numero } from "./util.js";

const RADIO = 20;

/**
 * Crea la escena de un problema.
 * Devuelve { nodo, svg, pintar(cuadro), mostrarRuta(ruta), mostrarSinCamino(), limpiarFinal() }.
 */
export function crearEscena(escena) {
  if (escena.tipo === "laberinto") return escenaLaberinto(escena);
  if (escena.tipo === "paisaje") return escenaPaisaje(escena);
  return escenaGrafo(escena);
}

function contenedor(lienzo) {
  const nodo = el("div", { class: "lienzo" }, lienzo);
  const sello = el("div", { class: "sin-camino", hidden: true }, el("span", {}, "Sin camino"));
  nodo.append(sello);
  return { nodo, sello };
}

function animarTrazo(elemento, duracion = 900) {
  const largo = elemento.getTotalLength ? elemento.getTotalLength() : 600;
  elemento.style.strokeDasharray = largo;
  elemento.style.strokeDashoffset = largo;
  elemento.animate([{ strokeDashoffset: largo }, { strokeDashoffset: 0 }], { duration: duracion, fill: "forwards", easing: "ease-out" });
}

// =========================================================================== grafo
function escenaGrafo(escena) {
  const ancho = 820, alto = Math.max(360, 110 * new Set(escena.nodos.map((n) => n.y)).size), margen = 50;
  const posicion = {};
  for (const n of escena.nodos) {
    posicion[n.id] = { x: margen + n.x * (ancho - 2 * margen), y: margen / 2 + n.y * (alto - margen) };
  }
  const raiz = svg("svg", { viewBox: `0 0 ${ancho} ${alto}`, role: "img", "aria-label": "Grafo del problema" });
  raiz.append(svg("defs", {},
    ["normal", "arbol", "ruta"].map((tipo) => svg("marker", {
      id: `flecha-${tipo}`, viewBox: "0 0 10 10", refX: 9, refY: 5, markerWidth: 7, markerHeight: 7, orient: "auto-start-reverse",
    }, svg("path", { d: "M0,0 L10,5 L0,10 z", fill: tipo === "ruta" ? "#e11d48" : tipo === "arbol" ? "#a5b4fc" : "#c3c8d8" })))));

  const capaAristas = svg("g");
  const capaNodos = svg("g");
  raiz.append(capaAristas, capaNodos);

  const pares = new Set(escena.aristas.filter((a) => a.dirigida).map((a) => `${a.origen}|${a.destino}`));
  const aristas = {};
  for (const a of escena.aristas) {
    const p1 = posicion[a.origen], p2 = posicion[a.destino];
    if (!p1 || !p2) continue;
    const curva = a.dirigida && pares.has(`${a.destino}|${a.origen}`);
    const dx = p2.x - p1.x, dy = p2.y - p1.y, largo = Math.hypot(dx, dy) || 1;
    const ux = dx / largo, uy = dy / largo;
    const inicio = { x: p1.x + ux * RADIO, y: p1.y + uy * RADIO };
    const fin = { x: p2.x - ux * (RADIO + (a.dirigida ? 3 : 0)), y: p2.y - uy * (RADIO + (a.dirigida ? 3 : 0)) };
    const desvio = curva ? 22 : 0;
    const control = { x: (inicio.x + fin.x) / 2 - uy * desvio, y: (inicio.y + fin.y) / 2 + ux * desvio };
    const camino = svg("path", {
      d: `M${inicio.x},${inicio.y} Q${control.x},${control.y} ${fin.x},${fin.y}`,
      class: "arista", "marker-end": a.dirigida ? "url(#flecha-normal)" : null,
    });
    capaAristas.append(camino);
    if (escena.mostrar_costos) {
      capaAristas.append(svg("text", { x: control.x, y: control.y - 4, class: "costo", "text-anchor": "middle" }, numero(a.costo)));
    }
    const registro = { camino, dirigida: a.dirigida };
    aristas[`${a.origen}|${a.destino}`] = registro;
    if (!a.dirigida) aristas[`${a.destino}|${a.origen}`] = registro;
  }

  const nodos = {};
  for (const n of escena.nodos) {
    const p = posicion[n.id];
    const datos = [];
    if (n.h !== null && n.h !== undefined) datos.push(`h=${numero(n.h)}`);
    if (n.f !== null && n.f !== undefined) datos.push(`f=${numero(n.f)}`);
    const orden = svg("g", { visibility: "hidden" },
      svg("circle", { cx: p.x + 16, cy: p.y - 16, r: 9, class: "orden-fondo" }),
      svg("text", { x: p.x + 16, y: p.y - 16, class: "orden" }, ""));
    const grupo = svg("g", { class: "nodo" },
      svg("circle", { cx: p.x, cy: p.y, r: RADIO, class: "halo" }),
      svg("circle", { cx: p.x, cy: p.y, r: RADIO }),
      svg("text", { x: p.x, y: p.y }, n.id),
      datos.length ? svg("text", { x: p.x, y: p.y + RADIO + 12, class: "dato" }, datos.join(" · ")) : null,
      orden);
    if (n.id === escena.inicio) grupo.classList.add("inicio");
    if (n.id === escena.objetivo) grupo.classList.add("objetivo");
    capaNodos.append(grupo);
    nodos[n.id] = { grupo, orden };
  }

  const { nodo, sello } = contenedor(raiz);

  function limpiar() {
    for (const { grupo, orden } of Object.values(nodos)) {
      grupo.classList.remove("frontera", "expandido", "actual", "en-ruta");
      orden.setAttribute("visibility", "hidden");
    }
    for (const { camino, dirigida } of Object.values(aristas)) {
      camino.classList.remove("arbol", "ruta");
      camino.style.strokeDasharray = "";
      camino.style.strokeDashoffset = "";
      camino.getAnimations().forEach((a) => a.cancel());
      if (dirigida) camino.setAttribute("marker-end", "url(#flecha-normal)");
    }
    sello.hidden = true;
  }

  function marcarArista(origen, destino, clase) {
    const registro = aristas[`${origen}|${destino}`] || aristas[`${destino}|${origen}`];
    if (!registro) return null;
    registro.camino.classList.add(clase);
    if (registro.dirigida) registro.camino.setAttribute("marker-end", `url(#flecha-${clase})`);
    return registro.camino;
  }

  return {
    nodo, svg: raiz,
    pintar(cuadro) {
      limpiar();
      if (!cuadro) return;
      (cuadro.frontera || []).forEach((id) => nodos[id]?.grupo.classList.add("frontera"));
      (cuadro.expandidos || []).forEach((id, i) => {
        if (!nodos[id]) return;
        nodos[id].grupo.classList.remove("frontera");
        nodos[id].grupo.classList.add("expandido");
        if (!("corrida" in cuadro)) {
          nodos[id].orden.setAttribute("visibility", "visible");
          nodos[id].orden.lastChild.textContent = i + 1;
        }
      });
      if (cuadro.padres) {
        for (const [hijo, padre] of Object.entries(cuadro.padres)) marcarArista(padre, hijo, "arbol");
      } else if ("corrida" in cuadro) {
        const r = cuadro.expandidos || [];
        for (let i = 1; i < r.length; i++) marcarArista(r[i - 1], r[i], "arbol");
      }
      if (cuadro.actual && nodos[cuadro.actual]) nodos[cuadro.actual].grupo.classList.add("actual");
    },
    mostrarRuta(ruta) {
      ruta.forEach((id) => nodos[id]?.grupo.classList.add("en-ruta"));
      for (let i = 1; i < ruta.length; i++) {
        const camino = marcarArista(ruta[i - 1], ruta[i], "ruta");
        if (camino) setTimeout(() => animarTrazo(camino, 500), i * 180);
      }
    },
    mostrarSinCamino() { sello.hidden = false; },
  };
}

// =========================================================================== laberinto
function escenaLaberinto(escena) {
  const filas = escena.matriz.length, columnas = escena.matriz[0].length;
  const lado = Math.min(64, Math.floor(760 / columnas), Math.floor(480 / filas));
  const ancho = columnas * lado + 20, alto = filas * lado + 20;
  const raiz = svg("svg", { viewBox: `0 0 ${ancho} ${alto}`, role: "img", "aria-label": "Laberinto" });
  const celdas = {};
  const centro = (f, c) => ({ x: 10 + c * lado + lado / 2, y: 10 + f * lado + lado / 2 });
  for (let f = 0; f < filas; f++) {
    for (let c = 0; c < columnas; c++) {
      const id = `(${f},${c})`;
      const rect = svg("rect", { x: 10 + c * lado, y: 10 + f * lado, width: lado, height: lado,
        class: "celda" + (escena.matriz[f][c] === 1 ? " pared" : "") });
      const texto = svg("text", { x: centro(f, c).x, y: centro(f, c).y + lado * 0.22, class: "texto-celda" }, "");
      raiz.append(rect, texto);
      celdas[id] = { rect, texto };
    }
  }
  const marcas = [];
  const marcar = (coordenada, letra, color) => {
    if (!coordenada) return;
    const p = centro(coordenada[0], coordenada[1]);
    marcas.push(svg("text", { x: p.x, y: p.y - lado * 0.12, class: "marca-celda", fill: color }, letra));
  };
  marcar(escena.inicio, "I", "#059669");
  marcar(escena.objetivo, "M", "#e11d48");
  const capaRuta = svg("g");
  raiz.append(capaRuta, ...marcas);
  const { nodo, sello } = contenedor(raiz);

  function limpiar() {
    for (const { rect, texto } of Object.values(celdas)) {
      rect.classList.remove("frontera", "expandido", "actual", "en-ruta");
      texto.textContent = "";
    }
    capaRuta.replaceChildren();
    sello.hidden = true;
  }

  return {
    nodo, svg: raiz,
    pintar(cuadro) {
      limpiar();
      if (!cuadro) return;
      (cuadro.frontera || []).forEach((id) => celdas[id]?.rect.classList.add("frontera"));
      (cuadro.expandidos || []).forEach((id, i) => {
        if (!celdas[id]) return;
        celdas[id].rect.classList.remove("frontera");
        celdas[id].rect.classList.add("expandido");
        celdas[id].texto.textContent = i + 1;
      });
      if (cuadro.actual && celdas[cuadro.actual]) celdas[cuadro.actual].rect.classList.add("actual");
    },
    mostrarRuta(ruta) {
      ruta.forEach((id) => celdas[id]?.rect.classList.add("en-ruta"));
      const puntos = ruta.map((id) => {
        const [f, c] = id.replace(/[()]/g, "").split(",").map(Number);
        const p = centro(f, c);
        return `${p.x},${p.y}`;
      }).join(" ");
      const linea = svg("polyline", { points: puntos, class: "linea-ruta" });
      capaRuta.append(linea);
      requestAnimationFrame(() => animarTrazo(linea, 300 + ruta.length * 90));
    },
    mostrarSinCamino() { sello.hidden = false; },
  };
}

// =========================================================================== paisaje
function escenaPaisaje(escena) {
  const puntos = escena.puntos;
  const ancho = 820, alto = 360, margen = 40;
  const maximo = Math.max(...puntos.map((p) => p.valor), 1);
  const minimo = Math.min(0, ...puntos.map((p) => p.valor));
  const paso = (ancho - 2 * margen) / puntos.length;
  const escalaY = (v) => alto - margen - ((v - minimo) / (maximo - minimo || 1)) * (alto - 2 * margen - 20);
  const raiz = svg("svg", { viewBox: `0 0 ${ancho} ${alto}`, role: "img", "aria-label": "Paisaje de optimización" });
  raiz.append(svg("line", { x1: margen, y1: alto - margen, x2: ancho - margen, y2: alto - margen, class: "eje" }));
  const barras = {};
  puntos.forEach((p, i) => {
    const x = margen + i * paso + paso * 0.15;
    const y = escalaY(p.valor);
    const barra = svg("rect", { x, y, width: paso * 0.7, height: alto - margen - y, rx: 4, class: "barra" });
    raiz.append(barra,
      svg("text", { x: x + paso * 0.35, y: y - 6, class: "eje-texto" }, numero(p.valor)),
      svg("text", { x: x + paso * 0.35, y: alto - margen + 16, class: "eje-texto" }, p.id));
    barras[p.id] = { barra, x: x + paso * 0.35, y };
  });
  const capaPoblacion = svg("g");
  raiz.append(capaPoblacion);
  const { nodo, sello } = contenedor(raiz);

  function limpiar() {
    Object.values(barras).forEach(({ barra }) => barra.classList.remove("evaluado", "recorrido", "actual", "mejor"));
    capaPoblacion.replaceChildren();
    sello.hidden = true;
  }

  return {
    nodo, svg: raiz,
    pintar(cuadro) {
      limpiar();
      if (!cuadro) return;
      if (cuadro.poblacion) {
        const conteo = {};
        cuadro.poblacion.forEach((id) => {
          const b = barras[id];
          if (!b) return;
          conteo[id] = (conteo[id] || 0) + 1;
          capaPoblacion.append(svg("circle", { cx: b.x, cy: b.y - 18 - conteo[id] * 9, r: 4, class: "individuo" }));
        });
        if (barras[cuadro.mejor]) barras[cuadro.mejor].barra.classList.add("mejor");
        if (barras[cuadro.actual]) barras[cuadro.actual].barra.classList.add("actual");
        return;
      }
      (cuadro.frontera || []).forEach((id) => barras[id]?.barra.classList.add("evaluado"));
      (cuadro.expandidos || []).forEach((id) => barras[id]?.barra.classList.add("recorrido"));
      if (barras[cuadro.actual]) barras[cuadro.actual].barra.classList.add("actual");
    },
    mostrarRuta(ruta) {
      const ultimo = ruta[ruta.length - 1];
      if (barras[ultimo]) barras[ultimo].barra.classList.add("mejor");
    },
    mostrarSinCamino() { sello.hidden = false; },
  };
}

/** Leyenda de colores según el tipo de algoritmo. */
export function leyenda(optimizacion) {
  const items = optimizacion
    ? [["#fde68a", "Vecinos evaluados"], ["#6366f1", "Recorrido"], ["#f59e0b", "Estado actual"], ["#e11d48", "Mejor solución"]]
    : [["#fef3c7", "Frontera"], ["#6366f1", "Expandido (con orden)"], ["#f59e0b", "Actual"], ["#e11d48", "Ruta solución"],
       ["#10b981", "Inicio"]];
  return el("div", { class: "leyenda" }, items.map(([color, texto]) => el("span", {}, el("i", { style: `background:${color}` }), texto)));
}
