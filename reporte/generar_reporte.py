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

from reporte.contenido import construir  # noqa: E402

EVIDENCIA = RAIZ / "reporte" / "evidencias.json"
FIGURAS = RAIZ / "reporte" / "figuras"
SALIDA = RAIZ / "reporte"

FUENTE = "Times New Roman"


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
    normal.paragraph_format.line_spacing = 1.2
    normal.paragraph_format.space_after = Pt(6)
    for nombre, tamano in (("Heading 1", 14), ("Heading 2", 12), ("Title", 18)):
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

    # Portada
    for _ in range(4):
        documento.add_paragraph("")
    for texto, tamano, negrita in [
        ("UNIVERSIDAD TECNOLÓGICA EMILIANO ZAPATA DEL ESTADO DE MORELOS", 12, True),
        ("DIVISIÓN ACADÉMICA DE TECNOLOGÍAS DE LA INFORMACIÓN Y DISEÑO", 11, True),
        ("FUNDAMENTOS DE INTELIGENCIA ARTIFICIAL", 12, True),
    ]:
        parrafo = documento.add_paragraph()
        parrafo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = parrafo.add_run(texto)
        run.font.size = Pt(tamano)
        run.bold = negrita
    documento.add_paragraph("")
    parrafo = documento.add_paragraph()
    parrafo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = parrafo.add_run("REPORTE TÉCNICO")
    run.font.size = Pt(16)
    run.bold = True
    parrafo = documento.add_paragraph()
    parrafo.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = parrafo.add_run("Sistema experto para selección, ejecución y comparación\nde algoritmos de búsqueda y optimización")
    run.font.size = Pt(14)
    run.bold = True
    for _ in range(3):
        documento.add_paragraph("")
    for texto in [
        "Integrantes: Jacqueline Pilgram Montes de Oca, Maximiliano Baranda Carvajal, Getsai Angulo Rojas",
        "Docente: (nombre del docente)",
        "Grupo: (indicar grupo)",
        f"Emiliano Zapata, Mor., {evidencia.get('fecha', '')}",
    ]:
        parrafo = documento.add_paragraph()
        parrafo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        parrafo.add_run(texto).font.size = Pt(11)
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

    for bloque in bloques:
        tipo = bloque["tipo"]
        if tipo == "h1":
            documento.add_heading(bloque["texto"], level=1)
        elif tipo == "h2":
            documento.add_heading(bloque["texto"], level=2)
        elif tipo == "p":
            parrafo = documento.add_paragraph(bloque["texto"])
            parrafo.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        elif tipo == "nota":
            parrafo = documento.add_paragraph(bloque["texto"])
            parrafo.runs[0].italic = True
            parrafo.runs[0].font.size = Pt(9)
        elif tipo == "lista":
            for elemento in bloque["elementos"]:
                documento.add_paragraph(elemento, style="List Bullet")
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
                    celda_obj.text = str(celda)
                    for parrafo in celda_obj.paragraphs:
                        for run in parrafo.runs:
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
    return escape(texto)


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
    cuerpo = ParagraphStyle(
        "Cuerpo", parent=estilos["Normal"], fontName=base, fontSize=10.5,
        leading=15, alignment=4, spaceAfter=6,
    )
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

    # Portada PDF
    for _ in range(4):
        historia.append(Spacer(1, 18))
    for texto, tamano in [
        ("UNIVERSIDAD TECNOLÓGICA EMILIANO ZAPATA DEL ESTADO DE MORELOS", 11),
        ("DIVISIÓN ACADÉMICA DE TECNOLOGÍAS DE LA INFORMACIÓN Y DISEÑO", 10),
        ("FUNDAMENTOS DE INTELIGENCIA ARTIFICIAL", 11),
    ]:
        historia.append(Paragraph(f'<b>{_limpiar(texto)}</b>', ParagraphStyle(
            "Portada1", fontName=negrita, fontSize=tamano, leading=15, alignment=1)))
    historia.append(Spacer(1, 26))
    historia.append(Paragraph("<b>REPORTE TÉCNICO</b>", ParagraphStyle(
        "Portada2", fontName=negrita, fontSize=16, leading=20, alignment=1)))
    historia.append(Paragraph(
        "<b>Sistema experto para selección, ejecución y comparación<br/>de algoritmos de búsqueda y optimización</b>",
        ParagraphStyle("Portada3", fontName=negrita, fontSize=13, leading=18, alignment=1)))
    historia.append(Spacer(1, 34))
    for texto in [
        "Integrantes: Jacqueline Pilgram Montes de Oca, Maximiliano Baranda Carvajal, Getsai Angulo Rojas",
        "Docente: (nombre del docente)",
        "Grupo: (indicar grupo)",
        f"Emiliano Zapata, Mor., {evidencia.get('fecha', '')}",
    ]:
        historia.append(Paragraph(_limpiar(texto), ParagraphStyle(
            "Portada4", fontName=base, fontSize=10, leading=14, alignment=1)))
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
    for bloque in bloques:
        tipo = bloque["tipo"]
        if tipo == "h1":
            historia.append(Paragraph(_limpiar(bloque["texto"]), estilos["Titulo1"]))
        elif tipo == "h2":
            historia.append(Paragraph(_limpiar(bloque["texto"]), estilos["Titulo2"]))
        elif tipo == "p":
            historia.append(Paragraph(_limpiar(bloque["texto"]), cuerpo))
        elif tipo == "nota":
            historia.append(Paragraph(_limpiar(bloque["texto"]), nota))
        elif tipo == "lista":
            for elemento in bloque["elementos"]:
                historia.append(Paragraph(f"• {_limpiar(elemento)}", ParagraphStyle(
                    "Viñeta", parent=cuerpo, leftIndent=14, firstLineIndent=-10)))
        elif tipo == "tabla":
            cabeceras = [Paragraph(_limpiar(c), cabecera) for c in bloque["cabeceras"]]
            filas = [[Paragraph(_limpiar(c), celda) for c in fila] for fila in bloque["filas"]]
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
                if alto > 8 * cm:
                    alto = 8 * cm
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
    paginas = len(PdfReader(str(pdf)).pages)
    print(f"Generado: {docx.name} ({docx.stat().st_size} bytes)")
    print(f"Generado: {pdf.name} ({pdf.stat().st_size} bytes, {paginas} páginas)")
    print(f"Bloques: {len(bloques)} · Figuras: {len(indice_figuras)} · Tablas: {len(indice_tablas)}")


if __name__ == "__main__":
    main()
