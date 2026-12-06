// Gráficas comparativas animadas (barras horizontales y líneas de convergencia).
import { el, svg, numero } from "./util.js";

const COLORES = ["#4f46e5", "#0ea5e9", "#f59e0b", "#10b981", "#e11d48", "#8b5cf6"];

/** Barras horizontales: una por algoritmo. */
export function graficaBarras(titulo, datos, menorEsMejor = true) {
  const entradas = Object.entries(datos).filter(([, v]) => v !== null && v !== undefined);
  const caja = el("div", { class: "tarjeta grafica" }, el("h4", {}, titulo));
  if (!entradas.length) {
    caja.append(el("p", { class: "vacio" }, "Sin datos (ningún algoritmo alcanzó una solución)."));
    return caja;
  }
  const ancho = 420, fila = 34, izquierda = 150, alto = entradas.length * fila + 10;
  const maximo = Math.max(...entradas.map(([, v]) => Math.abs(v)), 1e-9);
  const mejor = (menorEsMejor ? Math.min : Math.max)(...entradas.map(([, v]) => v));
  const raiz = svg("svg", { viewBox: `0 0 ${ancho} ${alto}`, role: "img", "aria-label": titulo });
  entradas.forEach(([nombre, valor], i) => {
    const y = 6 + i * fila;
    const largo = Math.max(2, (Math.abs(valor) / maximo) * (ancho - izquierda - 60));
    raiz.append(
      svg("text", { x: izquierda - 8, y: y + 15, "text-anchor": "end", "font-size": 12, fill: "#334155" }, nombre),
      svg("rect", {
        x: izquierda, y, width: largo, height: 22, rx: 6, class: "barra-grafica",
        fill: valor === mejor ? "#4f46e5" : "#c7d2fe", style: `animation-delay:${i * 90}ms`,
      }),
      svg("text", { x: izquierda + largo + 6, y: y + 15, "font-size": 12, "font-weight": 700, fill: "#172033" }, numero(valor)),
    );
  });
  caja.append(raiz, el("p", { class: "etiqueta" }, `Resaltado: mejor valor (${menorEsMejor ? "menor" : "mayor"} es mejor).`));
  return caja;
}

/** Líneas de convergencia: mejor valor conocido por iteración o generación. */
export function graficaConvergencia(titulo, series) {
  const caja = el("div", { class: "tarjeta grafica" }, el("h4", {}, titulo));
  const entradas = Object.entries(series).filter(([, v]) => v && v.length);
  if (!entradas.length) {
    caja.append(el("p", { class: "vacio" }, "Sin datos de convergencia."));
    return caja;
  }
  const ancho = 460, alto = 240, m = 36;
  const valores = entradas.flatMap(([, v]) => v).filter((v) => v !== null);
  const minimo = Math.min(...valores), maximo = Math.max(...valores);
  const largo = Math.max(...entradas.map(([, v]) => v.length));
  const x = (i) => m + (i / Math.max(1, largo - 1)) * (ancho - 2 * m);
  const y = (v) => alto - m - ((v - minimo) / (maximo - minimo || 1)) * (alto - 2 * m);
  const raiz = svg("svg", { viewBox: `0 0 ${ancho} ${alto}`, role: "img", "aria-label": titulo },
    svg("line", { x1: m, y1: alto - m, x2: ancho - m, y2: alto - m, class: "eje" }),
    svg("line", { x1: m, y1: m, x2: m, y2: alto - m, class: "eje" }),
    svg("text", { x: m - 6, y: y(maximo) + 4, "text-anchor": "end", class: "eje-texto" }, numero(maximo)),
    svg("text", { x: m - 6, y: y(minimo) + 4, "text-anchor": "end", class: "eje-texto" }, numero(minimo)),
    svg("text", { x: ancho / 2, y: alto - 8, class: "eje-texto" }, "Iteración / generación"));
  const leyenda = el("div", { class: "leyenda" });
  entradas.forEach(([nombre, serie], i) => {
    const puntos = serie.map((v, j) => (v === null ? null : `${x(j)},${y(v)}`)).filter(Boolean).join(" ");
    raiz.append(svg("polyline", { points: puntos, class: "linea-grafica", stroke: COLORES[i % COLORES.length],
      style: `animation-delay:${i * 200}ms` }));
    leyenda.append(el("span", {}, el("i", { style: `background:${COLORES[i % COLORES.length]}` }), nombre));
  });
  caja.append(raiz, leyenda);
  return caja;
}
