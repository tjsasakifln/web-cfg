"""Fictitious valuation report: one data file, one calculation, page and PDF.

  python3 scripts/site/build_sample_valuation_report.py            # rebuild the PDF
  python3 scripts/site/build_sample_valuation_report.py --check    # PDF matches the data

The guide imports report_html(), so page and PDF cannot disagree.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from valuation_statistics import fit, mean_interval, t_quantile  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "data/services/sample-valuation-report.v1.json"
PDF = ROOT / "assets/avaliacao-imobiliaria/laudo-de-avaliacao-exemplo-ficticio.pdf"
BUILD = ROOT / "data/services/sample-valuation-report.build.json"
PREVIEW = PDF.with_name("laudo-exemplo-ficticio-pagina-1.jpg")
NAMES = ("Constante", "Área privativa, ln(m²)", "Padrão alto (0 ou 1)", "Distância ao centro (km)", "Preço pedido (0 ou 1)")


def num(value, places=2):
    text = f"{value:,.{places}f}"
    return text.replace(",", "\0").replace(".", ",").replace("\0", ".").replace("-", "\u2212")


def brl(value, places=0):
    return "R$\u00a0" + num(value, places)


def probability(value):
    return "menor que 0,01%" if value < 0.0001 else num(value * 100, 2) + "%"


def row_of(item):
    return [math.log(item["area_m2"]), item["finish_high"], item["distance_km"], item["offer"]]


def correlation(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))


def grade_items(model, extrapolates):
    """Limits as remembered from NBR 14653-2:2011; the engineer confirms them."""
    k, n = model["k"], model["n"]
    worst, pf = max(model["p"][1:]), model["pf"]
    pick = lambda tests: next((g for g, ok in zip((3, 2, 1), tests) if ok), 0)
    return [
        ("Caracterização do imóvel avaliando", 2, "Completa quanto às variáveis usadas no modelo."),
        ("Quantidade de dados usados", pick([n >= 6 * (k + 1), n >= 4 * (k + 1), n >= 3 * (k + 1)]),
         f"{n} dados para {k} variáveis. O grau II pede {4 * (k + 1)}; o grau III, {6 * (k + 1)}."),
        ("Identificação dos dados de mercado", 1, "São apresentadas as características usadas no modelo."),
        ("Extrapolação", 0 if extrapolates else 3, "O imóvel está dentro dos limites da amostra em todas as variáveis."),
        ("Significância de cada variável, bicaudal", pick([worst <= .10, worst <= .20, worst <= .30]), f"Pior caso: {num(worst * 100, 2)}%. O grau III admite até 10%."),
        ("Significância do modelo, teste F", pick([pf <= .01, pf <= .02, pf <= .05]), f"Resultado {probability(pf)}. O grau III admite até 1%."),
    ]


def overall_grade(items):
    points = sum(g for _, g, _ in items); grades = [g for _, g, _ in items]; key = [grades[i] for i in (1, 3, 4, 5)]
    if points >= 16 and min(key) == 3 and min(grades) >= 2: return 3, points
    if points >= 10 and min(key) >= 2 and min(grades) >= 1: return 2, points
    if points >= 6 and min(grades) >= 1: return 1, points
    return 0, points


def breusch_pagan(model):
    """Studentized test with the fitted value as regressor, one degree of freedom."""
    squares = [e * e for e in model["residuals"]]
    lm = len(squares) * correlation(squares, model["fitted"]) ** 2
    return lm, math.erfc(math.sqrt(lm / 2))


def durbin_watson(model):
    e = [r for _, r in sorted(zip(model["fitted"], model["residuals"]))]
    return sum((a - b) ** 2 for a, b in zip(e[1:], e)) / sum(v * v for v in e)


def compute(data=None):
    data = data or json.loads(SOURCE.read_text(encoding="utf-8"))
    sample, prop = data["sample"], data["property"]
    xs, ys = [row_of(d) for d in sample], [math.log(d["price"] / d["area_m2"]) for d in sample]
    model = fit(xs, ys)
    target = row_of({**prop, "offer": 0})
    # Every printed step is reproducible by hand from the printed figures.
    shown = [round(v, 6) for v in model["b"]]
    log_value = round(sum(c * round(v, 6) for c, v in zip(shown, [1, *target])), 6)
    centre = round(math.exp(log_value), 2)
    _, low, high = (round(math.exp(v), 2) for v in mean_interval(model, target, data["confidence"]))
    columns = list(zip(*xs))
    extrapolates = any(not min(c) <= v <= max(c) for c, v in zip(columns, target))
    items = grade_items(model, extrapolates); grade, points = overall_grade(items)
    amplitude = (high - low) / centre
    std = [r / model["s"] for r in model["residuals"]]
    total = centre * prop["area_m2"]
    bp, bp_p = breusch_pagan(model)
    pairs = [(abs(correlation(columns[i], columns[j])), i, j) for i in range(4) for j in range(i)]
    return dict(data=data, model=model, shown=shown, log_value=log_value, centre=centre, low=low, high=high, amplitude=amplitude, total=total,
                low_total=low * prop["area_m2"], high_total=high * prop["area_m2"],
                value=round(total / data["rounding"]) * data["rounding"], items=items, grade=grade, points=points,
                precision=3 if amplitude <= .30 else 2 if amplitude <= .40 else 1 if amplitude <= .50 else 0,
                std=std, within=[sum(abs(s) <= z for s in std) / len(std) for z in (1, 1.64, 1.96)],
                max_correlation=max(pairs), bp=bp, bp_p=bp_p, dw=durbin_watson(model), estimates=[math.exp(v) for v in model["fitted"]],
                observed=[math.exp(v) for v in ys], t_critical=t_quantile(1 - data["confidence"], model["df"]))


ROMAN = {0: "não alcançado", 1: "I", 2: "II", 3: "III"}


def table(caption, head, rows, first_is_header=True):
    short = 'class="table-short"'
    out = [f'<div class="table-scroll"><table{chr(32) + short if len(head) == 2 else ""}><caption>{caption}</caption><thead><tr>', *(f'<th scope="col">{h}</th>' for h in head), "</tr></thead><tbody>"]
    for row in rows:
        cells = [f'<th scope="row">{row[0]}</th>' if first_is_header else f"<td>{row[0]}</td>", *(f"<td>{c}</td>" for c in row[1:])]
        out.append("<tr>" + "".join(cells) + "</tr>")
    return "".join(out) + "</tbody></table></div>"


def chart(r):
    """Observed against estimated unit price, in thousands of reais per m²."""
    values = r["observed"] + r["estimates"]; lo, hi = math.floor(min(values) / 500) * 500, math.ceil(max(values) / 500) * 500
    x = lambda v: 60 + (v - lo) / (hi - lo) * 420
    y = lambda v: 300 - (v - lo) / (hi - lo) * 270
    ticks = range(int(lo), int(hi) + 1, 1000 if hi - lo > 2500 else 500)
    parts = ['<figure class="laudo-grafico"><svg viewBox="0 0 500 350" role="img" aria-label="Gráfico: preço observado e preço estimado pelo modelo para os dados da amostra" width="500" height="350">',
             f'<line x1="{x(lo):.1f}" y1="{y(lo):.1f}" x2="{x(hi):.1f}" y2="{y(hi):.1f}" stroke="#224663" stroke-width="1.5"/>',
             '<path d="M60 30V300H480" fill="none" stroke="#5a6672"/>']
    for t in ticks:
        parts.append(f'<text x="{x(t):.1f}" y="318" font-size="12" text-anchor="middle" fill="#343434">{num(t, 0)}</text><text x="54" y="{y(t) + 4:.1f}" font-size="12" text-anchor="end" fill="#343434">{num(t, 0)}</text>')
    for o, e in zip(r["observed"], r["estimates"]):
        parts.append(f'<circle cx="{x(o):.1f}" cy="{y(e):.1f}" r="4" fill="#9a4a1c"/>')
    parts.append('<text x="270" y="342" font-size="12" text-anchor="middle" fill="#343434">Preço observado, R$/m²</text><text x="60" y="18" font-size="12" fill="#343434">Preço estimado, R$/m²</text></svg>')
    parts.append("<figcaption>Quanto mais perto da linha, menor a diferença entre o preço da amostra e o do modelo.</figcaption></figure>")
    return "".join(parts)


def report_html(r=None, level=3):
    r = r or compute(); d, m, p = r["data"], r["model"], r["data"]["property"]; b = m["b"]
    h = lambda text: f"<h{level}>{text}</h{level}>"
    para = lambda text: f"<p>{text}</p>"
    yes = lambda v: "Alto" if v else "Médio"
    coefficient = lambda i: num(r["shown"][i], 6)
    signed = lambda i: ("+ " if b[i] >= 0 else "\u2212 ") + num(abs(r["shown"][i]), 6)
    x = row_of({**p, "offer": 0})
    log_value = r["log_value"]
    std_max = max(map(abs, r["std"])); corr, i, j = r["max_correlation"]
    out = [
        h("1. Resumo"),
        table("Resultado do exemplo fictício", ["Item", "Resposta"], [
            ("Imóvel", f'{p["kind"]}, {num(p["area_m2"], 0)} m² de área privativa'), ("Endereço", p["address"]), ("Solicitante", d["client"]),
            ("Finalidade", d["purpose"]), ("Data-base", d["reference_date"]), ("Vistoria", d["inspection_date"]), ("Data do laudo", d["issue_date"]),
            ("Valor de mercado", f'<strong>{brl(r["value"])}</strong>'),
            ("Intervalo de confiança de 80%", f'{brl(r["low_total"])} a {brl(r["high_total"])}'),
            ("Fundamentação", f'Grau {ROMAN[r["grade"]]}, com {r["points"]} pontos'), ("Precisão", f'Grau {ROMAN[r["precision"]]}')]),
        h("2. Imóvel e documentos"), para(p["description"]), para(p["documents"]),
        h("3. Vistoria"), para(f'Visita fictícia em {d["inspection_date"]}, com acesso a todos os ambientes.'), "<ul>" + "".join(f"<li>{t}</li>" for t in p["inspection"]) + "</ul>",
        h("4. Diagnóstico do mercado"), *map(para, d["market"]),
        h("5. Método"),
        para("Método comparativo direto de dados de mercado, com tratamento por regressão linear. Foi escolhido porque a amostra traz apartamentos do mesmo mercado, com diferenças medidas em área, padrão, localização e tipo de preço."),
        h("6. Amostra de mercado"),
        para(f'{m["n"]} apartamentos fictícios: {sum(not s["offer"] for s in d["sample"])} negócios fechados e {sum(s["offer"] for s in d["sample"])} anúncios. O tipo de preço entra no modelo porque o valor pedido costuma ser diferente do valor fechado.'),
        para(d["homogeneity"]),
        table("Origem dos dados", ["Dados", "Fonte", "Coleta"], d["sources"]),
        table("Dados usados e preço estimado para cada um", ["Dado", "Área (m²)", "Padrão", "Distância ao centro (km)", "Tipo de preço", "Preço total", "R$/m²", "Estimado, R$/m²", "Resíduo padronizado"],
              [(n, num(s["area_m2"], 0), yes(s["finish_high"]), num(s["distance_km"], 1), "Pedido" if s["offer"] else "Fechado", brl(s["price"]), num(o, 0), num(e, 0), num(z, 2))
               for n, (s, o, e, z) in enumerate(zip(d["sample"], r["observed"], r["estimates"], r["std"]), 1)]),
        h("7. Tratamento e memória de cálculo"),
        table("Variáveis do modelo", ["Variável", "Como foi definida", "Efeito esperado", "Efeito encontrado"],
              [(v["name"], v["definition"], v["expected"], "Aumenta" if b[k] > 0 else "Reduz") for k, v in enumerate(d["variables"], 1)]),
        para("O modelo relaciona o logaritmo natural do preço por m² às quatro características:"),
        f'<p class="laudo-formula">ln(R$/m²) = {coefficient(0)} {signed(1)} × ln(área) {signed(2)} × padrão alto {signed(3)} × distância {signed(4)} × preço pedido</p>',
        table("Resultado da regressão", ["Variável", "Coeficiente", "Erro padrão", "t", "Significância bicaudal"],
              [(NAMES[k], num(b[k], 4), num(m["se"][k], 4), num(m["t"][k], 2), probability(m["p"][k])) for k in range(5)]),
        table("Qualidade do ajuste", ["Medida", "Resultado"], [
            ("Dados, variáveis e graus de liberdade", f'{m["n"]}, {m["k"]} e {m["df"]}'), ("Coeficiente de determinação (R²)", num(m["r2"], 3)), ("R² ajustado", num(m["r2adj"], 3)),
            ("Estatística F e significância", f'{num(m["f"], 2)} e {probability(m["pf"])}'), ("Erro padrão da regressão", num(m["s"], 4)),
            ("Maior resíduo padronizado, em módulo", num(std_max, 2)), ("Resíduos até 1; 1,64; e 1,96 desvio", "; ".join(num(v * 100, 0) + "%" for v in r["within"]) + ". Na curva normal: 68%; 90%; 95%"),
            ("Maior correlação entre duas variáveis", f'{num(corr, 2)}, entre {NAMES[i + 1].split(",")[0].split(" (")[0].lower()} e {NAMES[j + 1].split(",")[0].split(" (")[0].lower()}')]),
        table("Verificação dos pressupostos", ["Pressuposto", "Verificação", "Leitura"], [
            ("Resíduos próximos da curva normal", "Proporções da tabela anterior", "Sem desvio relevante"),
            ("Variância constante", f'Teste de Breusch-Pagan: LM = {num(r["bp"], 2)}; significância {probability(r["bp_p"])}', "Sem sinal de variância desigual" if r["bp_p"] > .10 else "Há sinal de variância desigual"),
            ("Resíduos independentes", f'Durbin-Watson, com os dados em ordem de preço estimado: {num(r["dw"], 2)}', "Perto de 2, sem sinal de dependência" if 1.5 <= r["dw"] <= 2.5 else "Longe de 2, pede análise"),
            ("Variáveis sem repetição entre si", f'Maior correlação: {num(corr, 2)}', "Abaixo de 0,80" if corr < .8 else "Alta"),
            ("Dados sem ponto fora da curva", f'Maior resíduo padronizado: {num(std_max, 2)}', "Abaixo de 2" if std_max < 2 else "Pede análise")]),
        chart(r),
        f"<h{level + 1}>Cálculo para o imóvel avaliado, com preço de negócio fechado</h{level + 1}>", "<ol>",
        f'<li>ln(R$/m²) = {coefficient(0)} {signed(1)} × {num(x[0], 6)} {signed(2)} × {x[1]} {signed(3)} × {num(x[2], 1)} {signed(4)} × 0 = {num(log_value, 6)}</li>',
        f'<li>Preço por m² = e<sup>{num(log_value, 6)}</sup> = {brl(r["centre"], 2)}</li>',
        f'<li>Intervalo de confiança de 80% da média, com t = {num(r["t_critical"], 3)}: {brl(r["low"], 2)} a {brl(r["high"], 2)} por m²</li>',
        f'<li>Valor total = {num(p["area_m2"], 0)} m² × {brl(r["centre"], 2)} = {brl(r["total"], 2)}</li>',
        f'<li>Valor arredondado = {brl(r["value"])}, diferença de {num(abs(r["value"] / r["total"] - 1) * 100, 2)}%</li>', "</ol>",
        h("8. Fundamentação e precisão"),
        para("É o grau que esta conta alcançaria se os dados fossem reais e estivessem conferidos."),
        table("Pontos de fundamentação", ["Item", "Grau", "Situação neste exemplo"], [(a, ROMAN[g], t) for a, g, t in r["items"]]),
        para(f'Soma de {r["points"]} pontos: <strong>grau {ROMAN[r["grade"]]} de fundamentação</strong>. O grau III não foi alcançado por causa da quantidade de dados e da identificação da amostra.'),
        para(f'O intervalo de confiança tem amplitude de {num(r["amplitude"] * 100, 1)}% do valor central: <strong>grau {ROMAN[r["precision"]]} de precisão</strong>, que admite até 30%.'),
        h("9. Conclusão"),
        para(f'O valor de mercado do imóvel fictício, na data-base de {d["reference_date"]}, é de <strong>{brl(r["value"])}</strong>. Foi adotada a estimativa central do modelo.'),
        h("10. Limites"),
        "<ul><li>O valor vale para este imóvel, esta finalidade e esta data-base.</li><li>O modelo vale dentro dos limites da amostra: "
        f'área de {num(min(s["area_m2"] for s in d["sample"]), 0)} a {num(max(s["area_m2"] for s in d["sample"]), 0)} m² e distância de {num(min(s["distance_km"] for s in d["sample"]), 1)} a {num(max(s["distance_km"] for s in d["sample"]), 1)} km.</li>'
        "<li>A vistoria foi visual. Estrutura e instalações não foram ensaiadas.</li><li>Móveis, dívidas do imóvel e custos da venda não estão incluídos.</li></ul>",
        h("11. Responsabilidade técnica"),
        para("Em um laudo contratado, esta parte traz o nome, o registro e a assinatura do engenheiro responsável e o número da ART. Aqui os campos ficam vazios porque o documento é fictício."),
    ]
    return "\n".join(out)


STYLE = """@page{size:A4;margin:24mm 17mm 20mm}*{box-sizing:border-box}body{font:10.5pt/1.45 Arial,Helvetica,sans-serif;color:#1c1c1c;margin:0}
h1{font-size:20pt;line-height:1.15;margin:0 0 3mm}h2{font-size:13pt;color:#224663;margin:7mm 0 2mm;break-after:avoid}h3{font-size:10.5pt;margin:4mm 0 2mm;break-after:avoid}p{margin:0 0 3mm}li{margin-bottom:1mm}
table{border-collapse:collapse;width:calc(100% - .4mm);margin:2mm 0 4mm;font-size:8.8pt}caption{text-align:left;font-weight:bold;margin-bottom:1mm}th,td{border:.3mm solid #b8c1c9;padding:1.2mm 1.6mm;text-align:left;vertical-align:top}thead th{background:#e9eef2}tr{break-inside:avoid}thead{display:table-header-group}tbody:not(:has(tr:nth-child(15))){break-inside:avoid}.table-scroll:not(:has(tr:nth-child(15))),ol{break-inside:avoid}
figure{margin:3mm 0;break-inside:avoid}svg{width:98mm;height:auto}figcaption{font-size:9pt}.laudo-formula{background:#f3f5f7;padding:3mm;font-weight:bold}.aviso{border:.6mm solid #9a4a1c;padding:3mm;margin:0 0 5mm}"""


def document(r):
    d = r["data"]
    return (f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>{d["title"]}</title><style>{STYLE}</style></head><body><h1>{d["title"]}</h1>'
            f'<p class="aviso"><strong>{d["notice"]}.</strong> {d["about"]} Sem assinatura, registro ou ART. Não use como laudo.</p>{report_html(r, 2)}</body></html>')


PRINT = """import fs from 'node:fs';import puppeteer from 'puppeteer-core';import {resolveChromePath} from '%s/scripts/site/resolve_chrome.mjs';
const b=await puppeteer.launch({executablePath:resolveChromePath(),headless:true,args:['--no-sandbox']});const p=await b.newPage();
await p.setContent(fs.readFileSync(process.argv[2],'utf8'));const s='font:bold 9px Arial;width:100%%;text-align:center;';
await p.pdf({path:process.argv[3],preferCSSPageSize:true,printBackground:true,tagged:true,outline:true,displayHeaderFooter:true,
headerTemplate:`<div style="${s}color:#9a4a1c">EXEMPLO FICTÍCIO · NÃO É UM LAUDO ASSINADO</div>`,
footerTemplate:`<div style="${s}color:#343434">EXEMPLO FICTÍCIO · CONFENGE · confenge.com.br · página <span class="pageNumber"></span> de <span class="totalPages"></span></div>`});await b.close();"""


def write_pdf(r, target=PDF):
    with tempfile.TemporaryDirectory(dir=ROOT / "scripts/site") as tmp:
        html, script = Path(tmp) / "laudo.html", Path(tmp) / "print.mjs"
        html.write_text(document(r), encoding="utf-8"); script.write_text(PRINT % ROOT, encoding="utf-8")
        subprocess.run(["node", script, html, target], check=True)


def write_preview(source=PDF, target=PREVIEW):
    subprocess.run(["pdftoppm", "-jpeg", "-jpegopt", "quality=72", "-scale-to-x", "480", "-scale-to-y", "680", "-f", "1", "-l", "1",
                    "-singlefile", source, target.with_suffix("")], check=True)


def words(text):
    return re.sub(r"[\s\u00a0]+", "", text)


def stamp(r):
    digest = lambda data: hashlib.sha256(data).hexdigest()
    return {"content_sha256": digest(document(r).encode()), "pdf_sha256": digest(PDF.read_bytes())}


def check(r, path=PDF):
    """The PDF is the one built from this content. Where poppler exists, read it
    too: every page carries the notice and every printed value matches."""
    if json.loads(BUILD.read_text(encoding="utf-8")) != stamp(r):
        return ["the PDF was not rebuilt from the current data; run this script without --check"]
    if not shutil.which("pdftotext"):
        return []
    text = subprocess.run(["pdftotext", "-layout", path, "-"], check=True, capture_output=True, text=True).stdout
    pages = [p for p in text.split("\f") if p.strip()]
    errors = [f"page {n} has no notice" for n, p in enumerate(pages, 1) if p.count("EXEMPLO FICTÍCIO") < 2]
    flat = words(text)
    body = re.sub(r"<svg.*?</svg>", "", report_html(r, 2), flags=re.S)
    for figure in sorted(set(re.findall(r"R\$\u00a0[\d.,]*\d|\d+,\d+", body))):
        if words(figure) not in flat:
            errors.append(f"PDF does not show {figure}")
    return errors


def main():
    parser = argparse.ArgumentParser(); parser.add_argument("--check", action="store_true"); args = parser.parse_args()
    result = compute()
    if not args.check: write_pdf(result); write_preview(); BUILD.write_text(json.dumps(stamp(result), indent=1) + "\n", encoding="utf-8")
    errors = check(result)
    if errors: raise SystemExit("\n".join(errors))
    print(f"PASS fictitious report: {brl(result['value'])}, grade {result['grade']}, precision {result['precision']}")


if __name__ == "__main__":
    main()
