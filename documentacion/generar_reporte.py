"""Genera Reporte.docx y Reporte.pdf a partir de contenido.py y evidencias.json.

Uso:
    python reporte/generar_reporte.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
    XPreformatted,
)
from reportlab.platypus.tableofcontents import TableOfContents

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from documentacion.contenido import construir  # noqa: E402

EVIDENCIA = RAIZ / "documentacion" / "evidencias.json"
FIGURAS = RAIZ / "documentacion" / "figuras"
SALIDA = RAIZ / "documentacion"

FUENTE = "Times New Roman"

# Fórmulas y términos en inglés se marcan para renderizarse en cursiva.
FORMULAS_ITALICA = [
    "G = (V, E)", "c: E → R≥0", "g(n′) = g(n) + c(n, n′)", "f(n) = g(n) + h(n)",
    "h(n) ≤ h*(n)", "h(n) ≤ c(n, n′) + h(n′)",
    "h(n) = |xn − xmeta| + |yn − ymeta|", "p_i = f_i / Σ_j f_j",
    "T_eval = P(G + 1)", "O(b^d)", "O(b^m)", "O(bm)", "O(V + E)",
    "O((V + E) log V)", "O(kb)", "O(k)", "O(P · G · L)", "O(P · L)",
    "O(b^(1 + C*/ε))", "ε > 0", "IF–THEN",
]
INGLES_ITALICA = [
    "Breadth-First Search", "Depth-First Search", "Uniform Cost Search",
    "Greedy Best-First Search", "Hill Climbing", "Genetic Algorithm",
    "Artificial Intelligence", "fitness", "rule-based", "input", "output",
    "crossover", "mutation", "elitism", "frontier", "queue", "stack", "heap",
    "benchmark", "Best-First",
]


def enriquecer(texto: str) -> str:
    """Inserta marcadores de cursiva en fórmulas y palabras/frases en inglés."""
    for fragmento in FORMULAS_ITALICA + INGLES_ITALICA:
        if fragmento in texto:
            texto = texto.replace(fragmento, f"[[I]]{fragmento}[[/I]]")
    return texto


def agregar_texto(parrafo, texto: str, italic: bool = False) -> None:
    """Escribe en un párrafo de python-docx respetando los marcadores de cursiva."""
    for i, parte in enumerate(texto.split("[[I]]")):
        if i == 0:
            run = parrafo.add_run(parte)
            run.italic = italic
            continue
        if "[[/I]]" in parte:
            dentro, fuera = parte.split("[[/I]]", 1)
            run = parrafo.add_run(dentro)
            run.italic = True
            run = parrafo.add_run(fuera)
            run.italic = italic
        else:
            run = parrafo.add_run(parte)
            run.italic = italic


PORTADA = [
    "UNIVERSIDAD TECNOLÓGICA EMILIANO ZAPATA DEL ESTADO DE MORELOS",
    "DIVISIÓN ACADÉMICA DE TECNOLOGÍAS DE LA INFORMACIÓN Y DISEÑO",
    "CATEDRATICO: NOMBRE DEL MAESTRO",
    "REPORTE DE…",
    "NOMBRE DE LA MATERIA",
    "EMILIANO ZAPATA, MOR., MES DE AÑO",
    "ALUMNOS:",
    "JACQUELINE PILGRAM MONTES DE OCA",
    "MAXIMILIANO BARANDA CARVAJAL",
    "GETSAI ANGULO ROJAS",
]


# ----------------------------------------------------------------- DOCX
def _campo(paragraph, instruccion: str) -> None:
    run = paragraph.add_run()
    comienzo = OxmlElement("w:fldChar")
    comienzo.set(qn("w:fldCharType"), "begin")
    texto = OxmlElement("w:instrText")
    texto.set(qn("xml:space"), "preserve")
    texto.text = instruccion
    separador = OxmlElement("w:fldChar")
    separador.set(qn("w:fldCharType"), "separate")
    fin = OxmlElement("w:fldChar")
    fin.set(qn("w:fldCharType"), "end")
    run._r.append(comienzo)
    run._r.append(texto)
    run._r.append(separador)
    run._r.append(fin)


def _estilo_docx(documento: Document) -> None:
    normal = documento.styles["Normal"]
    normal.font.name = FUENTE
    normal.font.size = Pt(11)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), FUENTE)
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(4)
    for nombre, tamano in (("Heading 1", 14), ("Heading 2", 12), ("Heading 3", 11), ("Title", 18)):
        estilo = documento.styles[nombre]
        estilo.font.name = FUENTE
        estilo.font.size = Pt(tamano)
        estilo.font.bold = True
        estilo._element.rPr.rFonts.set(qn("w:eastAsia"), FUENTE)
    seccion = documento.sections[0]
    seccion.page_width = Cm(21.59)
    seccion.page_height = Cm(27.94)
    seccion.top_margin = Cm(2.5)
    seccion.bottom_margin = Cm(2.5)
    seccion.left_margin = Cm(2.5)
    seccion.right_margin = Cm(2.5)
    pie = seccion.footer.paragraphs[0]
    pie.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pie.add_run("Página ")
    _campo(pie, " PAGE ")
    for run in pie.runs:
        run.font.name = FUENTE
        run.font.size = Pt(9)


def generar_docx(bloques, indice_figuras, indice_tablas, evidencia) -> Path:
    documento = Document()
    _estilo_docx(documento)

    # Portada exacta proporcionada en la documentación
    for _ in range(4):
        documento.add_paragraph("")
    for linea in PORTADA:
        parrafo = documento.add_paragraph()
        parrafo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = parrafo.add_run(linea)
        run.font.size = Pt(12 if linea.startswith("UNIVERSIDAD") or linea == "REPORTE DE…" else 11)
        run.bold = linea in PORTADA[:2] or linea == "REPORTE DE…"
    documento.add_page_break()

    # Índice
    documento.add_heading("Índice general", level=1)
    indice = documento.add_paragraph()
    _campo(indice, ' TOC \\o "1-2" \\h \\z \\u ')
    nota = documento.add_paragraph("Índice automático: actualizar campos en Word con F9 si es necesario.")
    nota.runs[0].italic = True
    nota.runs[0].font.size = Pt(9)
    documento.add_heading("Índice de figuras", level=2)
    for numero, titulo in indice_figuras:
        documento.add_paragraph(f"Figura {numero}. {titulo}")
    documento.add_heading("Índice de tablas", level=2)
    for numero, titulo in indice_tablas:
        documento.add_paragraph(f"Tabla {numero}. {titulo}")
    documento.add_page_break()

    indice_parrafo = 0
    for bloque in bloques:
        tipo = bloque["tipo"]
        if tipo == "h1":
            documento.add_heading(bloque["texto"], level=1)
        elif tipo == "h2":
            documento.add_heading(bloque["texto"], level=2)
        elif tipo == "h3":
            documento.add_heading(bloque["texto"], level=3)
        elif tipo == "p":
            indice_parrafo += 1
            parrafo = documento.add_paragraph()
            parrafo.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            if indice_parrafo % 2 == 0:
                parrafo.paragraph_format.first_line_indent = Cm(0.6)
            agregar_texto(parrafo, enriquecer(bloque["texto"]))
        elif tipo == "nota":
            parrafo = documento.add_paragraph()
            agregar_texto(parrafo, enriquecer(bloque["texto"]), italic=True)
            for run in parrafo.runs:
                run.font.size = Pt(9)
        elif tipo == "lista":
            for elemento in bloque["elementos"]:
                parrafo = documento.add_paragraph(style="List Bullet")
                agregar_texto(parrafo, enriquecer(elemento))
        elif tipo == "tabla":
            titulo = documento.add_paragraph()
            titulo.add_run(f"Tabla {bloque['numero']}. {bloque['titulo']}").bold = True
            titulo.runs[0].font.size = Pt(9.5)
            datos = [bloque["cabeceras"]] + bloque["filas"]
            tabla = documento.add_table(rows=len(datos), cols=len(bloque["cabeceras"]))
            tabla.style = "Table Grid"
            for i, fila in enumerate(datos):
                for j, celda in enumerate(fila):
                    celda_obj = tabla.cell(i, j)
                    celda_obj.text = ""
                    agregar_texto(celda_obj.paragraphs[0], enriquecer(str(celda)))
                    for run in celda_obj.paragraphs[0].runs:
                        run.font.name = FUENTE
                        run.font.size = Pt(8)
                        if i == 0:
                            run.bold = True
        elif tipo == "figura":
            archivo = FIGURAS / bloque["archivo"]
            if archivo.exists():
                parrafo = documento.add_paragraph()
                parrafo.alignment = WD_ALIGN_PARAGRAPH.CENTER
                parrafo.add_run().add_picture(str(archivo), width=Cm(bloque.get("ancho_cm", 14)))
            captura = documento.add_paragraph()
            captura.alignment = WD_ALIGN_PARAGRAPH.CENTER
            texto = f"Figura {bloque['numero']}. {bloque['titulo']}"
            if not archivo.exists():
                texto += " (archivo no disponible)"
            run = captura.add_run(texto)
            run.italic = True
            run.font.size = Pt(9)
        elif tipo == "codigo":
            for linea in bloque["texto"].splitlines():
                parrafo = documento.add_paragraph()
                parrafo.paragraph_format.space_after = Pt(0)
                run = parrafo.add_run(linea)
                run.font.name = "Consolas"
                run.font.size = Pt(8)
        elif tipo == "salto":
            documento.add_page_break()

    destino = SALIDA / "Reporte.docx"
    documento.save(destino)
    return destino


# ------------------------------------------------------------------ PDF
SIMBOLOS = {
    "∧": " y ", "≤": "<=", "≥": ">=", "→": "->", "ℝ": "R", "Σ": "suma",
    "′": "'", "×": "x", "−": "-", "—": "-", "–": "-",
}


def _limpiar(texto: str) -> str:
    from xml.sax.saxutils import escape

    for clave, valor in SIMBOLOS.items():
        texto = texto.replace(clave, valor)
    resultado = []
    for i, parte in enumerate(texto.split("[[I]]")):
        if i == 0:
            resultado.append(escape(parte))
            continue
        if "[[/I]]" in parte:
            dentro, fuera = parte.split("[[/I]]", 1)
            resultado.append("<i>" + escape(dentro) + "</i>" + escape(fuera))
        else:
            resultado.append(escape(parte))
    return "".join(resultado)


class DocumentoConIndice(SimpleDocTemplate):
    def __init__(self, *args, indice=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.indice = indice

    def afterFlowable(self, flowable):
        if self.indice is None or not isinstance(flowable, Paragraph):
            return
        estilo = flowable.style.name
        if estilo == "Titulo1":
            self.notify("TOCEntry", (0, flowable.getPlainText(), self.page))
        elif estilo == "Titulo2":
            self.notify("TOCEntry", (1, flowable.getPlainText(), self.page))


def _numero_pagina(canvas, documento):
    canvas.saveState()
    canvas.setFont(FUENTE if FUENTE in ("Times-Roman", "Helvetica") else "Helvetica", 9)
    canvas.drawCentredString(letter[0] / 2, 1.2 * cm, f"Página {documento.page}")
    canvas.restoreState()


def generar_pdf(bloques, indice_figuras, indice_tablas, evidencia) -> Path:
    estilos = getSampleStyleSheet()
    base = "Times-Roman" if FUENTE == "Times New Roman" else FUENTE
    try:
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont

        pdfmetrics.registerFont(TTFont("TimesNR", r"C:\Windows\Fonts\times.ttf"))
        pdfmetrics.registerFont(TTFont("TimesNR-Bold", r"C:\Windows\Fonts\timesbd.ttf"))
        pdfmetrics.registerFont(TTFont("TimesNR-Italic", r"C:\Windows\Fonts\timesi.ttf"))
        pdfmetrics.registerFont(TTFont("TimesNR-BoldItalic", r"C:\Windows\Fonts\timesbi.ttf"))
        pdfmetrics.registerFontFamily("TimesNR", normal="TimesNR", bold="TimesNR-Bold",
                                      italic="TimesNR-Italic", boldItalic="TimesNR-BoldItalic")
        base, negrita = "TimesNR", "TimesNR-Bold"
    except Exception:
        negrita = "Times-Bold"

    estilos.add(ParagraphStyle(
        "Titulo1", parent=estilos["Heading1"], fontName=negrita, fontSize=14,
        leading=18, spaceBefore=14, spaceAfter=8, textColor=colors.black,
    ))
    estilos.add(ParagraphStyle(
        "Titulo2", parent=estilos["Heading2"], fontName=negrita, fontSize=12,
        leading=15, spaceBefore=10, spaceAfter=6, textColor=colors.black,
    ))
    estilos.add(ParagraphStyle(
        "Titulo3", parent=estilos["Heading3"], fontName=negrita, fontSize=10.5,
        leading=13, spaceBefore=7, spaceAfter=4, textColor=colors.black,
    ))
    cuerpo = ParagraphStyle(
        "Cuerpo", parent=estilos["Normal"], fontName=base, fontSize=11,
        leading=14, alignment=4, spaceAfter=4,
    )
    cuerpo_sangria = ParagraphStyle("CuerpoSangria", parent=cuerpo, firstLineIndent=0.6 * cm)
    nota = ParagraphStyle("NotaPDF", parent=cuerpo, fontSize=8.5, leading=11, textColor=colors.HexColor("#475569"))
    pie = ParagraphStyle("PiePDF", parent=cuerpo, fontSize=8, leading=10, alignment=1)
    titulo_tabla = ParagraphStyle("TitTabla", parent=cuerpo, fontName=negrita, fontSize=9, alignment=0, spaceAfter=3)
    celda = ParagraphStyle("CeldaPDF", parent=cuerpo, fontSize=7.5, leading=9, alignment=0)
    cabecera = ParagraphStyle("CabeceraPDF", parent=celda, fontName=negrita)

    indice = TableOfContents()
    indice.levelStyles = [
        ParagraphStyle("Indice1", fontName=base, fontSize=10, leading=16, leftIndent=8),
        ParagraphStyle("Indice2", fontName=base, fontSize=9, leading=14, leftIndent=22),
    ]
    historia = []

    # Portada PDF exacta proporcionada en la documentación
    for _ in range(4):
        historia.append(Spacer(1, 18))
    for texto in PORTADA:
        tamano = 11 if texto.startswith("UNIVERSIDAD") or texto == "REPORTE DE…" else 10
        historia.append(Paragraph(f"<b>{_limpiar(texto)}</b>" if texto in PORTADA[:2] or texto == "REPORTE DE…" else _limpiar(texto),
                                  ParagraphStyle("Portada1", fontName=negrita if texto in PORTADA[:2] or texto == "REPORTE DE…" else base,
                                                 fontSize=tamano, leading=15, alignment=1)))
    historia.append(PageBreak())

    historia.append(Paragraph("<b>Índice general</b>", estilos["Titulo1"]))
    historia.append(indice)
    historia.append(Spacer(1, 8))
    historia.append(Paragraph("<b>Índice de figuras</b>", estilos["Titulo2"]))
    for numero, titulo in indice_figuras:
        historia.append(Paragraph(f"Figura {numero}. {_limpiar(titulo)}", pie))
    historia.append(Spacer(1, 6))
    historia.append(Paragraph("<b>Índice de tablas</b>", estilos["Titulo2"]))
    for numero, titulo in indice_tablas:
        historia.append(Paragraph(f"Tabla {numero}. {_limpiar(titulo)}", pie))
    historia.append(PageBreak())

    ancho_util = letter[0] - 5 * cm
    indice_parrafo = 0
    for bloque in bloques:
        tipo = bloque["tipo"]
        if tipo == "h1":
            historia.append(Paragraph(_limpiar(enriquecer(bloque["texto"])), estilos["Titulo1"]))
        elif tipo == "h2":
            historia.append(Paragraph(_limpiar(enriquecer(bloque["texto"])), estilos["Titulo2"]))
        elif tipo == "h3":
            historia.append(Paragraph(_limpiar(enriquecer(bloque["texto"])), estilos["Titulo3"]))
        elif tipo == "p":
            indice_parrafo += 1
            estilo = cuerpo_sangria if indice_parrafo % 2 == 0 else cuerpo
            historia.append(Paragraph(_limpiar(enriquecer(bloque["texto"])), estilo))
        elif tipo == "nota":
            historia.append(Paragraph(_limpiar(enriquecer(bloque["texto"])), nota))
        elif tipo == "lista":
            for elemento in bloque["elementos"]:
                historia.append(Paragraph(f"• {_limpiar(enriquecer(elemento))}", ParagraphStyle(
                    "Viñeta", parent=cuerpo, leftIndent=14, firstLineIndent=-10)))
        elif tipo == "tabla":
            cabeceras = [Paragraph(_limpiar(enriquecer(c)), cabecera) for c in bloque["cabeceras"]]
            filas = [[Paragraph(_limpiar(enriquecer(c)), celda) for c in fila] for fila in bloque["filas"]]
            n = len(cabeceras)
            datos = [cabeceras] + filas
            tabla = Table(datos, colWidths=[ancho_util / n] * n, repeatRows=1, hAlign="LEFT")
            tabla.setStyle(TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#94a3b8")),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dbe4f0")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
            ]))
            historia.append(KeepTogether([
                Paragraph(f"<b>Tabla {bloque['numero']}. {_limpiar(bloque['titulo'])}</b>", titulo_tabla),
                tabla,
                Spacer(1, 7),
            ]))
        elif tipo == "figura":
            archivo = FIGURAS / bloque["archivo"]
            texto = f"Figura {bloque['numero']}. {_limpiar(bloque['titulo'])}"
            if archivo.exists():
                from reportlab.lib.utils import ImageReader
                ancho = min(ancho_util, bloque.get("ancho_cm", 14) * cm)
                lector = ImageReader(str(archivo))
                alto = ancho * lector.getSize()[1] / lector.getSize()[0]
                if alto > 5.5 * cm:
                    alto = 5.5 * cm
                    ancho = alto * lector.getSize()[0] / lector.getSize()[1]
                historia.append(KeepTogether([
                    Image(str(archivo), width=ancho, height=alto),
                    Paragraph(texto, ParagraphStyle("PieFig", parent=pie, alignment=1)),
                    Spacer(1, 8),
                ]))
            else:
                historia.append(Paragraph(texto + " (archivo no disponible)", pie))
        elif tipo == "codigo":
            codigo = XPreformatted(_limpiar(bloque["texto"]), ParagraphStyle(
                "CodigoPDF", fontName="Courier", fontSize=7, leading=8.5,
                backColor=colors.HexColor("#f1f5f9"), borderPadding=4))
            historia.append(codigo)
        elif tipo == "salto":
            historia.append(PageBreak())

    destino = SALIDA / "Reporte.pdf"
    documento = DocumentoConIndice(
        str(destino), pagesize=letter,
        leftMargin=2.5 * cm, rightMargin=2.5 * cm,
        topMargin=2.5 * cm, bottomMargin=2.5 * cm,
        title="Reporte técnico - Sistema experto de búsqueda",
        author="Jacqueline Pilgram, Maximiliano Baranda, Getsai Angulo",
        onFirstPage=_numero_pagina, onLaterPages=_numero_pagina,
        indice=indice,
    )
    documento.multiBuild(historia)
    return destino


def main() -> None:
    evidencia = json.loads(EVIDENCIA.read_text(encoding="utf-8"))
    bloques = construir(evidencia)
    indice_figuras = [(b["numero"], b["titulo"]) for b in bloques if b["tipo"] == "figura"]
    indice_tablas = [(b["numero"], b["titulo"]) for b in bloques if b["tipo"] == "tabla"]

    docx = generar_docx(bloques, indice_figuras, indice_tablas, evidencia)
    pdf = generar_pdf(bloques, indice_figuras, indice_tablas, evidencia)

    from pypdf import PdfReader
    lector = PdfReader(str(pdf))
    paginas = len(lector.pages)
    textos = [p.extract_text() or "" for p in lector.pages]
    inicio = next((i for i, t in enumerate(textos[3:], 3) if "1. Introducción" in t), None)
    referencias = next((i for i, t in enumerate(textos[3:], 3) if "8. Referencias" in t), None)
    contenido = (referencias - inicio) if inicio is not None and referencias is not None else None
    print(f"Generado: {docx.name} ({docx.stat().st_size} bytes)")
    print(f"Generado: {pdf.name} ({pdf.stat().st_size} bytes, {paginas} páginas)")
    print(f"Páginas de contenido: {contenido} (límite: 20)")
    print(f"Bloques: {len(bloques)} · Figuras: {len(indice_figuras)} · Tablas: {len(indice_tablas)}")


if __name__ == "__main__":
    main()
