// Utilidades de la interfaz: creación de elementos, formato y descargas.

/** Crea un elemento HTML: el("div", {class: "x"}, hijo1, "texto"). */
export function el(etiqueta, atributos = {}, ...hijos) {
  const nodo = document.createElement(etiqueta);
  for (const [clave, valor] of Object.entries(atributos || {})) {
    if (valor === null || valor === undefined || valor === false) continue;
    if (clave.startsWith("on")) nodo.addEventListener(clave.slice(2), valor);
    else if (clave === "html") nodo.innerHTML = valor;
    else nodo.setAttribute(clave, valor === true ? "" : valor);
  }
  for (const hijo of hijos.flat()) {
    if (hijo === null || hijo === undefined || hijo === false) continue;
    nodo.append(hijo instanceof Node ? hijo : document.createTextNode(String(hijo)));
  }
  return nodo;
}

/** Crea un elemento SVG con atributos. */
export function svg(etiqueta, atributos = {}, ...hijos) {
  const nodo = document.createElementNS("http://www.w3.org/2000/svg", etiqueta);
  for (const [clave, valor] of Object.entries(atributos)) {
    if (valor !== null && valor !== undefined) nodo.setAttribute(clave, valor);
  }
  for (const hijo of hijos.flat()) {
    if (hijo === null || hijo === undefined) continue;
    nodo.append(hijo instanceof Node ? hijo : document.createTextNode(String(hijo)));
  }
  return nodo;
}

export function numero(valor) {
  if (valor === null || valor === undefined || valor === "") return "—";
  if (typeof valor !== "number") return String(valor);
  return Number.isInteger(valor) ? String(valor) : valor.toFixed(2);
}

export function valorLegible(valor) {
  if (valor === null || valor === undefined) return "—";
  if (typeof valor === "boolean") return valor ? "Sí" : "No";
  if (Array.isArray(valor)) return valor.length ? valor.join(", ") : "—";
  return String(valor);
}

/** Muestra un aviso flotante breve. */
export function avisar(texto) {
  const caja = document.getElementById("aviso");
  caja.textContent = texto;
  caja.classList.add("mostrar");
  clearTimeout(avisar.temporizador);
  avisar.temporizador = setTimeout(() => caja.classList.remove("mostrar"), 2600);
}

/** Colorea un texto JSON para mostrarlo. */
export function jsonColoreado(texto) {
  const seguro = texto.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  return seguro.replace(
    /("(\\u[a-fA-F0-9]{4}|\\[^u]|[^\\"])*"(\s*:)?|\b(true|false|null)\b|-?\d+(\.\d+)?([eE][+-]?\d+)?)/g,
    (coincidencia) => {
      let clase = "n";
      if (/^"/.test(coincidencia)) clase = /:$/.test(coincidencia) ? "k" : "s";
      else if (/true|false|null/.test(coincidencia)) clase = "b";
      return `<span class="${clase}">${coincidencia}</span>`;
    },
  );
}

export function descargar(nombre, contenido, tipo = "text/plain") {
  const enlace = el("a", { href: URL.createObjectURL(new Blob([contenido], { type: tipo })), download: nombre });
  document.body.append(enlace);
  enlace.click();
  enlace.remove();
}

/** Convierte filas de objetos en CSV (con BOM para Excel). */
export function aCsv(filas, columnas) {
  const celda = (v) => `"${String(v ?? "").replace(/"/g, '""')}"`;
  const lineas = [columnas.map(celda).join(",")];
  for (const fila of filas) lineas.push(columnas.map((c) => celda(fila[c])).join(","));
  return "﻿" + lineas.join("\n");
}

/** Exporta un SVG como imagen PNG. */
export function descargarSvgComoPng(nodoSvg, nombre) {
  const copia = nodoSvg.cloneNode(true);
  const estilos = [...document.styleSheets].flatMap((hoja) => {
    try { return [...hoja.cssRules].map((r) => r.cssText); } catch { return []; }
  }).join("\n");
  copia.insertBefore(svg("style", {}, estilos.replace(/animation[^;]*;/g, "")), copia.firstChild);
  copia.querySelectorAll(".arista.ruta, .linea-ruta").forEach((n) => n.setAttribute("style", "stroke-dashoffset:0"));
  const [, , ancho, alto] = nodoSvg.getAttribute("viewBox").split(" ").map(Number);
  copia.setAttribute("width", ancho * 2);
  copia.setAttribute("height", alto * 2);
  const imagen = new Image();
  imagen.onload = () => {
    const lienzo = el("canvas", { width: ancho * 2, height: alto * 2 });
    const contexto = lienzo.getContext("2d");
    contexto.fillStyle = "#ffffff";
    contexto.fillRect(0, 0, lienzo.width, lienzo.height);
    contexto.drawImage(imagen, 0, 0);
    lienzo.toBlob((blob) => {
      const enlace = el("a", { href: URL.createObjectURL(blob), download: nombre });
      document.body.append(enlace);
      enlace.click();
      enlace.remove();
    });
  };
  imagen.src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(new XMLSerializer().serializeToString(copia));
}
