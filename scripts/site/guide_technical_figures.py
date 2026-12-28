"""Desenha as figuras técnicas dos guias de 22/12/2026 (SVG → JPG 1200 × 630).

Desenhos próprios, sem escala, com rótulos legíveis a 330 px de largura.

    python3 scripts/site/guide_technical_figures.py [slug ...]

Requer Google Chrome e Pillow. As imagens ficam em assets/guias/.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "guias"
CHROME = os.environ.get("CHROME_PATH", "/usr/bin/google-chrome")
INK, LIME, CONC, DARK, RED, SOIL, SOFT, BLUE = (
    "#071a31", "#ced62a", "#c3cad2", "#8d99a6", "#c2410c", "#d9cdb8", "#f3f4f5", "#1d6fb8")


def r(x, y, w, h, fill=CONC, stroke=INK, sw=4, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def l(x1, y1, x2, y2, c=INK, w=6, extra=""):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" {extra}/>'


def t(x, y, s, size=44, c=INK, anchor="middle", weight=700):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" text-anchor="{anchor}" font-weight="{weight}">{s}</text>'


def p(d, fill="none", stroke=INK, w=6, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'


def c(x, y, rad, fill=INK, stroke="none", w=0, extra=""):
    return f'<circle cx="{x}" cy="{y}" r="{rad}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" {extra}/>'


def seta(x1, y1, x2, y2, cor=INK, w=6, dupla=False):
    ini = f'marker-start="url(#a{cor[1:]})"' if dupla else ""
    return l(x1, y1, x2, y2, cor, w, f'marker-end="url(#a{cor[1:]})" {ini}')


def cota(x1, x2, y, s, cor=INK, dy=-18):
    return l(x1, y - 16, x1, y + 16, cor, 4) + l(x2, y - 16, x2, y + 16, cor, 4) + l(x1, y, x2, y, cor, 4) + t((x1 + x2) / 2, y + dy, s, c=cor)


def ltcat():
    b = r(50, 110, 300, 330, "#fff") + c(200, 215, 52, CONC, INK, 5) + r(120, 280, 160, 110, CONC, extra='rx="26"')
    b += p("M148 212a52 52 0 0 1 104 0z", LIME, INK, 5) + l(138, 212, 262, 212)
    b += "".join(p(f"M{290+i*0} {190-i*0}m0 {-20-i*12}q{18+i*10} {20+i*12} 0 {40+i*24}", stroke=RED, w=5) for i in range(3))
    b += seta(370, 275, 440, 275) + seta(780, 275, 850, 275)
    for x, top in ((460, LIME), (870, CONC)):
        b += r(x, 110, 300, 330, "#fff") + r(x, 110, 300, 66, top)
        b += "".join(l(x + 40, 220 + i * 46, x + (260 if i % 2 == 0 else 200), 220 + i * 46, DARK, 8) for i in range(5))
    b += t(200, 520, "Exposição", 50) + t(610, 520, "LTCAT", 50) + t(1020, 520, "PPP", 50)
    return b


def periculosidade():
    b = r(0, 470, 1200, 160, CONC, "none", 0) + p("M90 470A510 335 0 0 1 1110 470z", "#fbe3d6", RED, 6, 'stroke-dasharray="22 16"')
    b += r(545, 235, 110, 235, "#fff") + r(565, 262, 70, 55, LIME) + p("M655 300q60 0 60 60v60q0 26 24 26t24-26v-70", w=9)
    b += r(520, 452, 160, 24, DARK) + c(600, 470, 9, RED)
    b += p("M820 470v-70l55-62h170l45 62v70z", DARK) + c(880, 470, 30, INK) + c(1040, 470, 30, INK)
    b += c(325, 300, 26, INK) + p("M325 330v80M325 410l-26 60M325 410l26 60M285 372l40-26l40 26", w=13) + p("M298 294a27 27 0 0 1 54 0z", LIME, INK, 4)
    return b + cota(90, 600, 540, "raio de 7,5 m", RED, 62) + t(600, 85, "Área de risco no abastecimento", 50) + t(890, 602, "bomba de inflamável", 42)


def avcb():
    b = r(0, 540, 1200, 90, SOIL, "none", 0) + r(90, 60, 600, 480, "#fff", sw=7)
    for y in (220, 380):
        b += r(90, y - 8, 600, 16, INK)
    b += r(90, 60, 130, 480, "#eef2d0", sw=5)
    for k in range(3):
        y = 540 - 160 * k
        b += p(f"M100 {y-10}l28-36h20l28-36h20l16-26", w=6) if k < 2 else ""
        b += r(222, y - 100, 44, 92, LIME, sw=4)
        b += r(610, y - 92, 48, 66, "#fff", RED, 6) + c(634, y - 59, 14, "none", RED, 6)
        b += p(f"M520 {y-34}v-34q0-10 12-10t12 10v34z", RED, RED, 3)
        b += c(400, y - 134, 11, INK) + p(f"M376 {y-108}q24 14 48 0", stroke=BLUE, w=5)
        b += seta(480, y - 24, 300, y - 24, "#166534", 7)
    b += r(780, 90, 350, 400, "#fff", sw=5) + r(780, 90, 350, 80, LIME, sw=5) + t(955, 147, "AVCB", 54)
    for i, s in enumerate(("Saídas", "Hidrantes", "Extintores", "Alarme")):
        b += p(f"M815 {228+i*68}l14 16l28-34", stroke="#166534", w=8) + t(880, 243 + i * 68, s, 42, anchor="start", weight=600)
    return b


def hidrante():
    b = r(0, 540, 1200, 90, SOIL, "none", 0) + r(330, 130, 470, 410, "#fff", sw=7)
    b += r(400, 30, 200, 100, "#d8ebfa", sw=6) + r(403, 70, 194, 57, BLUE, "none", 0)
    for y in (267, 403):
        b += r(330, y - 7, 470, 14, INK)
    b += p("M560 130V510H1010V480", stroke=RED, w=12) + r(528, 136, 64, 28, LIME, sw=4)
    for i, y in enumerate((180, 316, 452)):
        cor = LIME if i == 0 else "#fff"
        b += l(560, y, 660, y, RED, 9) + r(660, y - 34, 74, 68, cor, RED, 7) + c(697, y, 16, "none", RED, 7)
    b += r(975, 440, 70, 46, "#fff", RED, 7) + c(1010, 463, 11, RED)
    b += t(300, 85, "Reserva", anchor="end") + l(312, 72, 396, 72, w=4)
    b += t(830, 170, "Hidrante mais", anchor="start") + t(830, 218, "desfavorável", anchor="start")
    return b + t(1010, 420, "Recalque") + t(300, 330, "Pressão e", anchor="end") + t(300, 380, "vazão na", anchor="end") + t(300, 430, "ponta", anchor="end")


def nbr9050():
    x0, x1, y0, y1 = 150, 870, 470, 350
    b = r(0, 470, 1200, 160, SOIL, "none", 0) + p(f"M{x0} {y0}L{x1} {y1}H1130V{y0}z", CONC, INK, 6)
    b += p(f"M{x0-40} {y0-150}H{x0}L{x1} {y1-150}H1100", stroke=INK, w=9) + p(f"M{x0-40} {y0-115}H{x0}L{x1} {y1-115}H1100", stroke=DARK, w=7)
    for x in (150, 390, 630, 870, 1100):
        y = y0 - (min(x, x1) - x0) * (y0 - y1) / (x1 - x0)
        b += l(x, y, x, y - 150, w=7)
    b += '<g transform="translate(500 402) rotate(-9.5)">' + c(0, -46, 46, "#fff", INK, 8) + c(66, -14, 14, "#fff", INK, 6)
    b += c(-4, -168, 24, INK) + p("M-8 -140l6 66h52l24 56", w=16) + p("M-8 -112l40 24", w=11) + p("M-32 -130v80", stroke=INK, w=8) + "</g>"
    b += cota(150, 870, 535, "6,00 m", dy=58) + l(930, 356, 930, 464, RED, 5) + t(946, 425, "0,50 m", 42, RED, "start")
    return b + t(510, 110, "i = 0,50 ÷ 6,00 = 8,33%", 56)


def spda():
    b = r(0, 400, 1200, 230, SOIL, "none", 0)
    b += p("M300 230L520 130H980L760 230z", "#e6eaee", INK, 5) + r(300, 230, 460, 270, "#fff", sw=5) + p("M760 230L980 130V400L760 500z", CONC, INK, 5)
    for i in range(5):
        x = 300 + 115 * i
        b += l(x, 230, x + 220, 130, RED, 7)
    for i in range(3):
        b += l(300 + 110 * i, 230 - 50 * i, 760 + 110 * i, 230 - 50 * i, RED, 7)
    for x in (300, 530, 760):
        b += l(x, 230, x, 555, RED, 8)
    b += l(980, 130, 980, 455, RED, 8) + p("M300 555H760L980 455", stroke=RED, w=8, extra='stroke-dasharray="20 14"')
    b += p("M640 10l-46 58h34l-22 50l72-70h-38l30-38z", LIME, INK, 5)
    b += t(270, 170, "Captação", anchor="end") + t(270, 375, "Descidas", anchor="end") + t(270, 570, "Aterramento", anchor="end")
    b += l(282, 157, 330, 215, w=4) + l(280, 362, 296, 362, w=4) + l(280, 557, 294, 557, w=4)
    return b


def _trelica(x, y, s=1.0):
    return p(f"M{x-30*s} {y}L{x} {y-58*s}L{x+30*s} {y}z", w=4) + c(x, y - 58 * s, 7) + c(x - 30 * s, y, 7) + c(x + 30 * s, y, 7)


def tipos_laje():
    b = ""
    def nome(x, y, s): return t(x, y, s, 46)
    b += r(60, 90, 500, 110) + "".join(c(95 + i * 48, 178, 7) for i in range(10)) + nome(310, 270, "Maciça")
    b += r(640, 90, 500, 45, sw=4)
    for i in range(3):
        x = 700 + i * 190
        if i < 2:
            b += r(x + 42, 135, 106, 65, "#f1e3c4", sw=4)
        b += r(x - 42, 135, 84, 65, CONC, "none", 0) + r(x - 55, 176, 110, 26, DARK, sw=4) + _trelica(x, 184)
    b += nome(890, 270, "Treliçada")
    b += p("M60 370H560V420H525L510 520H465L450 420H350L335 520H290L275 420H175L160 520H110L95 420H60z", CONC, INK, 4)
    b += "".join(c(x, 500, 8) for x in (122, 148, 300, 325, 476, 500)) + nome(310, 590, "Nervurada")
    b += r(640, 370, 500, 135) + "".join(f'<ellipse cx="{697+i*77}" cy="440" rx="27" ry="42" fill="{SOFT}" stroke="{INK}" stroke-width="4"/>' for i in range(6))
    b += "".join(c(658 + i * 77.3, 488, 6) for i in range(7)) + nome(890, 590, "Alveolar")
    return b


def laje_nervurada():
    d, x = "M60 170H1140V250H1100", 1100
    b = p("M60 170H1140V250H1035L1005 450H915L885 250H675L645 450H555L525 250H315L285 450H195L165 250H60z", CONC, INK, 6)
    b += "".join(c(k + dx, 420, 12) for k in (240, 600, 960) for dx in (-24, 24))
    b += "".join(c(k, 200, 6) for k in range(90, 1130, 60))
    b += cota(240, 600, 520, "entre eixos", dy=58) + cota(915, 1005, 520, "b<tspan font-size='30' dy='8'>w</tspan>", dy=58)
    b += l(760, 170, 760, 250, RED, 6) + t(900, 120, "mesa: h<tspan font-size='30' dy='8'>f</tspan>", c=RED) + l(760, 132, 760, 170, RED, 4)
    return b + t(240, 120, "Nervura + mesa = seção T", 46, anchor="start").replace('x="240"', 'x="60"')


def sapata():
    b = r(0, 200, 1200, 430, SOIL, "none", 0) + l(0, 200, 1200, 200, w=5)
    b += p("M330 440V380L540 310V90H660V310L870 380V440z", CONC, INK, 7) + r(310, 440, 580, 18, DARK, sw=4)
    b += p("M365 395V422H835V395", w=8) + "".join(c(385 + i * 48, 409, 7) for i in range(10))
    b += p("M568 98V412M632 98V412", w=6) + seta(600, 16, 600, 80, RED, 12)
    b += "".join(seta(350 + i * 83, 550, 350 + i * 83, 480, BLUE, 8) for i in range(7))
    b += t(690, 110, "Carga do pilar", c=RED, anchor="start") + t(600, 607, "Tensão no solo", c=BLUE)
    return b + t(290, 380, "Sapata", anchor="end")


def junta():
    b = r(0, 540, 1200, 90, SOIL, "none", 0)
    for x in (90, 624):
        b += r(x, 110, 486, 430, "#fff", sw=6)
        for y in (110, 253, 396):
            b += r(x, y, 486, 26, CONC, sw=4)
        for k in (x, x + 230, x + 456):
            b += r(k, 110, 30, 430, CONC, sw=4)
    b += r(579, 110, 42, 430, LIME, "none", 0) + p("M579 110V540M621 110V540", w=6)
    b += seta(420, 60, 560, 60, RED, 10) + seta(780, 60, 640, 60, RED, 10)
    b += t(240, 75, "dilatação", c=RED) + t(960, 75, "dilatação", c=RED) + t(600, 600, "Junta: abertura livre até a estrutura", 46)
    return b


def as_built():
    b = "".join(l(0, y, 1200, y, "#e3e7ea", 2) for y in range(0, 630, 45)) + "".join(l(x, 0, x, 630, "#e3e7ea", 2) for x in range(0, 1200, 45))
    b += p("M110 90H1090V450H110z", stroke=INK, w=20)
    b += l(560, 90, 560, 450, DARK, 10, 'stroke-dasharray="26 20"') + l(660, 90, 660, 330, INK, 20)
    b += p("M110 270H470", stroke=INK, w=20) + p("M470 270a90 90 0 0 1 90 90", stroke=INK, w=4)
    b += p("M820 90v150h270", stroke=DARK, w=9, extra='stroke-dasharray="26 20"') + p("M900 90v210h190", stroke=BLUE, w=11)
    b += seta(566, 400, 652, 400, RED, 8) + t(610, 530, "0,35 m", 52, RED)
    b += l(130, 575, 210, 575, DARK, 10, 'stroke-dasharray="26 20"') + t(230, 590, "projeto", anchor="start")
    return b + l(800, 575, 880, 575, INK, 18) + t(900, 590, "executado", anchor="start")


FIGURAS = {
    "ltcat-o-que-e": ltcat, "nr-16-periculosidade": periculosidade, "avcb-clcb-o-que-e": avcb,
    "hidrante-de-incendio": hidrante, "nbr-9050-acessibilidade": nbr9050, "laudo-spda": spda,
    "tipos-de-laje": tipos_laje, "laje-nervurada": laje_nervurada, "sapata-de-fundacao": sapata,
    "junta-de-dilatacao": junta, "projeto-as-built": as_built,
}


def svg(desenho) -> str:
    marks = "".join(
        f'<marker id="a{k[1:]}" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4" markerHeight="4" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{k}"/></marker>'
        for k in (INK, RED, BLUE, "#166534"))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630" font-family="Archivo, Arial, sans-serif">'
            f"<defs>{marks}</defs><rect width='1200' height='630' fill='{SOFT}'/>{desenho()}</svg>")


def figuras() -> dict:
    """Todas as figuras. Importação tardia: os guias do lote usam os traços deste módulo."""
    from search_gap_demanda_ubersuggest import FIGURAS as UBERSUGGEST

    return {**FIGURAS, **UBERSUGGEST}


def main(args: list[str]) -> int:
    from PIL import Image

    todas = figuras()

    OUT.mkdir(parents=True, exist_ok=True)
    for slug in args or todas:
        with tempfile.TemporaryDirectory() as tmp:
            page, png = Path(tmp) / "f.html", Path(tmp) / "f.png"
            page.write_text(f"<!doctype html><meta charset=utf-8><style>body{{margin:0}}svg{{display:block}}</style>{svg(todas[slug])}", encoding="utf-8")
            subprocess.run([CHROME, "--headless=new", "--hide-scrollbars", "--force-device-scale-factor=1",
                            f"--user-data-dir={tmp}/p", "--window-size=1200,630", f"--screenshot={png}", page.as_uri()],
                           check=True, capture_output=True, timeout=90)
            Image.open(png).convert("RGB").crop((0, 0, 1200, 630)).save(OUT / f"{slug}.jpg", quality=84, optimize=True, progressive=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
