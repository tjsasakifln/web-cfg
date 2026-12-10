"""Generate the editable Word and printable tagged PDF of the public roteiro.

Requires python-docx and soffice on PATH. To replace the published files:
  python3 scripts/site/build_valuation_model_assets.py assets/avaliacao-imobiliaria
"""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.shared import Cm, Pt, RGBColor

NAME = "roteiro-para-laudo-avaliacao-imovel"
TITLE = "Roteiro para laudo de avaliação de imóvel"
GUIDE_URL = "https://confenge.com.br/conteudos/modelo-laudo-avaliacao-imovel/"
FIELDS = (
    ("1. Solicitante e destinatário", "Registre quem pediu a avaliação e quem precisa receber o laudo."),
    ("2. Finalidade e data de referência", "Indique a decisão a apoiar e a data à qual o valor deve se referir."),
    ("3. Imóvel e características", "Anote tipo, município/UF, identificação registral, áreas e demais características."),
    ("4. Documentos e vistoria", "Liste o que foi conferido. Registre a vistoria ou as limitações de acesso."),
    ("5. Fontes e dados de mercado", "Registre as fontes e datas. Distinga preços anunciados de negócios concluídos."),
    ("6. Método e fundamentação", "Confira justificativa, memória de cálculo e, quando aplicáveis, os graus alcançados."),
    ("7. Resultado e condições de uso", "Campo do avaliador. Identifique bem, finalidade, data de referência e ressalvas."),
    ("8. Responsável, ART e anexos", "Confira a identificação do responsável, a ART do serviço de engenharia e os anexos."),
)

def item(name: str, **attributes):
    element = OxmlElement("w:" + name)
    for key, value in attributes.items():
        element.set(qn("w:" + key), str(value))
    return element

def format_style(style, size, *, bold=False, color="181818", before=0, after=0,
                 line=1.08, keep=False):
    style.font.name = "Times New Roman"
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.italic = False
    style.font.color.rgb = RGBColor.from_string(color)
    fmt = style.paragraph_format
    fmt.space_before, fmt.space_after = Pt(before), Pt(after)
    fmt.line_spacing = line
    fmt.keep_with_next = keep
    fmt.keep_together = True
    rpr = style.element.get_or_add_rPr()
    fonts = rpr.rFonts
    if fonts is not None:
        for theme in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme", "csTheme"):
            fonts.attrib.pop(qn("w:" + theme), None)
        for channel in ("ascii", "hAnsi", "eastAsia", "cs"):
            fonts.set(qn("w:" + channel), "Times New Roman")
    if not rpr.xpath("./w:lang"):
        rpr.append(item("lang", val="pt-BR"))

def hyperlink(p, text, url):
    h = item("hyperlink")
    h.set(qn("r:id"), p.part.relate_to(url, RT.HYPERLINK, is_external=True))
    run = item("r")
    rp = item("rPr")
    rp.append(item("color", val="224663"))
    rp.append(item("u", val="single"))
    run.append(rp)
    value = item("t")
    value.text = text
    run.append(value)
    h.append(run)
    p._p.append(h)

def create_docx(path: Path):
    doc = Document()
    props = doc.core_properties
    props.title = TITLE
    props.subject = "Roteiro demonstrativo para organizar e conferir dados de avaliação"
    props.author = "CONFENGE"
    props.last_modified_by = "CONFENGE"
    props.comments = ""
    props.language = "pt-BR"
    props.created = datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc)
    props.modified = props.created

    defaults = doc.styles.element.xpath("./w:docDefaults/w:rPrDefault/w:rPr")
    if defaults:
        lang = defaults[0].xpath("./w:lang")
        if lang:
            lang[0].set(qn("w:val"), "pt-BR")
        else:
            defaults[0].append(item("lang", val="pt-BR"))

    section = doc.sections[0]
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.top_margin, section.bottom_margin = Cm(1.85), Cm(1.8)
    section.left_margin = section.right_margin = Cm(1.9)
    section.footer_distance = Cm(0.85)

    styles = doc.styles
    format_style(styles["Normal"], 11.5, after=5)
    format_style(styles["Title"], 19, bold=True, after=4, keep=True, line=1.06)
    for border in styles["Title"].element.xpath("./w:pPr/w:pBdr/w:bottom"):
        border.set(qn("w:val"), "nil")
    format_style(styles["Subtitle"], 11.5, bold=True, color="244A67", after=7, keep=True)
    format_style(styles["Heading 1"], 13, bold=True, before=7, after=3, keep=True)
    format_style(styles["Heading 2"], 11.5, bold=True, before=3, after=0, keep=True)
    format_style(styles["Footer"], 9.5)
    note = styles.add_style("Orientação do campo", WD_STYLE_TYPE.PARAGRAPH)
    note.base_style = styles["Normal"]
    format_style(note, 10.5, color="343434", after=1, keep=True)
    answer = styles.add_style("Campo para preencher", WD_STYLE_TYPE.PARAGRAPH)
    answer.base_style = styles["Normal"]
    format_style(answer, 11, after=3, line=1.2)

    doc.add_paragraph(TITLE, "Title")
    doc.add_paragraph("Modelo demonstrativo para imóvel urbano", "Subtitle")
    p = doc.add_paragraph()
    p.add_run("Este roteiro não é um laudo. ").bold = True
    p.add_run("Use-o para preparar as informações ou conferir uma avaliação recebida. "
              "O modelo não atribui valor ao imóvel e não é assinado.")
    doc.add_heading("Exemplo fictício", 1)
    doc.add_paragraph(
        "Loja térrea de 68 m² de área privativa informada, sem vaga identificada. "
        "A pessoa proprietária quer orientar uma negociação de venda com referência em 15/11/2026. "
        "Área e instalações ainda precisam ser conferidas. Endereço, documentos e valor não são preenchidos no exemplo."
    )
    doc.add_heading("Campos para registrar ou conferir", 1)
    for index, (label, helper) in enumerate(FIELDS, start=1):
        doc.add_heading(label, 2)
        doc.add_paragraph(helper, "Orientação do campo")
        p = doc.add_paragraph(style="Campo para preencher")
        ppr = p._p.get_or_add_pPr()
        borders = item("pBdr")
        borders.append(item("bottom", val="single", sz=4, space=2, color="707070"))
        ppr.append(borders)
        # A blank, editable Word content control with a spoken label. The PDF export is for print.
        control = item("sdt")
        settings = item("sdtPr")
        settings.append(item("alias", val=label))
        settings.append(item("tag", val=f"roteiro-campo-{index}"))
        settings.append(item("id", val=1000+index))
        settings.append(item("text"))
        control.append(settings)
        contents = item("sdtContent")
        r = item("r")
        t = item("t")
        t.text = "\u00a0"
        r.append(t)
        contents.append(r)
        control.append(contents)
        p._p.append(control)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.LEFT
    footer.add_run("CONFENGE  ").bold = True
    hyperlink(footer, "Guia do modelo de avaliação", GUIDE_URL)
    footer.add_run("\n" + GUIDE_URL)
    doc.save(path)

def export_pdf(docx: Path, out: Path):
    soffice = shutil.which("soffice")
    if not soffice:
        raise RuntimeError("Bundled soffice not found on PATH.")
    opts = {
        "UseTaggedPDF": {"type": "boolean", "value": "true"},
        "ExportBookmarks": {"type": "boolean", "value": "true"},
        "DisplayPDFDocumentTitle": {"type": "boolean", "value": "true"},
        "ExportFormFields": {"type": "boolean", "value": "false"},
    }
    with tempfile.TemporaryDirectory(prefix="cfg-roteiro-lo-") as profile:
        subprocess.run([
            soffice, f"-env:UserInstallation={Path(profile).as_uri()}", "--headless",
            "--convert-to", "pdf:writer_pdf_Export:" + json.dumps(opts, separators=(",", ":")),
            "--outdir", str(out), str(docx),
        ], check=True)
    pdf = out / (NAME + ".pdf")
    assert pdf.is_file() and pdf.stat().st_size > 0
    return pdf

if __name__ == "__main__":
    out = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path("assets/avaliacao-imobiliaria").resolve()
    out.mkdir(parents=True, exist_ok=True)
    docx = out / (NAME + ".docx")
    create_docx(docx)
    export_pdf(docx, out)
