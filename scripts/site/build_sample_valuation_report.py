"""Fictitious valuation report: one data file, one calculation, page and PDF.

  python3 scripts/site/build_sample_valuation_report.py            # rebuild the PDF
  python3 scripts/site/build_sample_valuation_report.py --check    # PDF matches the data

The guide imports report_html(), so page and PDF cannot disagree.
"""
from __future__ import annotations

import argparse
import base64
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
from valuation_report_analysis import analyse, correlation, leverages  # noqa: E402
from valuation_report_body import ANNEXES, SECTIONS, brl, num, probability, report_html as render  # noqa: E402
from valuation_statistics import fit, mean_interval, t_quantile  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "data/services/sample-valuation-report.v1.json"
PDF = ROOT / "assets/avaliacao-imobiliaria/laudo-de-avaliacao-exemplo-ficticio.pdf"
CHECKOUT = ROOT / "data/commercial/urban-property-valuation-checkout.v1.json"
BUILD = ROOT / "data/services/sample-valuation-report.build.json"
PREVIEW = PDF.with_name("laudo-exemplo-ficticio-pagina-1.jpg")
PAGES = json.loads(BUILD.read_text(encoding="utf-8")).get("pages")


def row_of(item):
    return [math.log(item["area_m2"]), item["finish_high"], item["distance_km"], item["offer"]]


def grade_items(model, extrapolates):
    """Table 1 of NBR 14653-2:2011."""
    k, n = model["k"], model["n"]
    worst, pf = max(model["p"][1:]), model["pf"]
    pick = lambda tests: next((g for g, ok in zip((3, 2, 1), tests) if ok), 0)
    return [
        ("Imóvel avaliado", 3, "Todas as características analisadas foram descritas, inclusive as deixadas fora do modelo."),
        ("Quantidade de dados", pick([n >= 6 * (k + 1), n >= 4 * (k + 1), n >= 3 * (k + 1)]),
         f"{n} dados para {k} variáveis. O grau II pede {4 * (k + 1)}; o grau III, {6 * (k + 1)}."),
        ("Identificação da amostra", 2, "Todas as características analisadas estão nas fichas. O grau III pede também foto e vistoria do autor em cada dado."),
        ("Extrapolação", 0 if extrapolates else 3, "O imóvel está dentro dos limites da amostra em todas as variáveis."),
        ("Significância de cada variável", pick([worst <= .10, worst <= .20, worst <= .30]), f"Pior caso: {num(worst * 100, 2)}%. O grau III admite até 10%."),
        ("Significância do modelo", pick([pf <= .01, pf <= .02, pf <= .05]), f"Resultado {probability(pf)}. O grau III admite até 1%."),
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
    target_leverage = leverages(model, [target])[0]
    reach = t_quantile(1 - data["confidence"], model["df"]) * model["s"] * math.sqrt(1 + target_leverage)
    hats = leverages(model, xs); size = model["k"] + 1
    cook = [(e / model["s"]) ** 2 * h / (size * (1 - h) ** 2) for e, h in zip(model["residuals"], hats)]
    pairs = [(abs(correlation(columns[i], columns[j])), i, j) for i in range(4) for j in range(i)]
    r = dict(data=data, model=model, shown=shown, log_value=log_value, centre=centre, low=low, high=high, amplitude=amplitude, total=total,
                low_total=low * prop["area_m2"], high_total=high * prop["area_m2"],
                value=round(total / data["rounding"]) * data["rounding"], items=items, grade=grade, points=points,
                precision=3 if amplitude <= .30 else 2 if amplitude <= .40 else 1 if amplitude <= .50 else 0,
                std=std, within=[sum(abs(s) <= z for s in std) / len(std) for z in (1, 1.64, 1.96)],
                max_correlation=max(pairs), bp=bp, bp_p=bp_p, dw=durbin_watson(model), estimates=[math.exp(v) for v in model["fitted"]],
                observed=[math.exp(v) for v in ys], xs=xs, target=target, cook=cook, columns=columns,
                interval=lambda x: mean_interval(model, x, data["confidence"]),
                single=(math.exp(log_value - reach) * prop["area_m2"], math.exp(log_value + reach) * prop["area_m2"]), t_critical=t_quantile(1 - data["confidence"], model["df"]))
    r["analysis"] = analyse(r)
    return r


def report_html(r=None, level=3, image=str, full=False):
    return render(r or compute(), level, image, full)


STYLE = """@page{size:A4;margin:24mm 17mm 20mm}*{box-sizing:border-box}body{font:10.5pt/1.45 Arial,Helvetica,sans-serif;color:#1c1c1c;margin:0}
h1{font-size:20pt;line-height:1.15;margin:0 0 3mm}h2{font-size:13pt;color:#224663;margin:7mm 0 2mm;break-after:avoid}h3{font-size:10.5pt;margin:4mm 0 2mm;break-after:avoid}p{margin:0 0 3mm}li{margin-bottom:1mm}
table{border-collapse:collapse;width:calc(100% - .4mm);margin:2mm 0 4mm;font-size:8.8pt}caption{text-align:left;font-weight:bold;margin-bottom:1mm}th,td{border:.3mm solid #b8c1c9;padding:1.2mm 1.6mm;text-align:left;vertical-align:top}thead th{background:#e9eef2}tr{break-inside:avoid}thead{display:table-header-group}.table-scroll,ol{break-inside:avoid}
figure{margin:3mm 0 5mm;break-inside:avoid}svg{width:112mm;height:auto;display:block}figcaption{font-size:9pt}.laudo-par{break-inside:avoid}.laudo-par figure{min-width:0}.laudo-par svg{width:100%}.laudo-par text{font-size:16px}.long{font-size:7.8pt}.long :is(td,thead th){white-space:nowrap}.long :is(th,td){padding-block:.85mm}.laudo-par,.laudo-fotos{display:grid;grid-template-columns:1fr 1fr;gap:0 5mm}.laudo-fotos img{width:100%;height:auto;display:block}.laudo-formula{background:#f3f5f7;padding:3mm;font-weight:bold}.fichas{display:grid;grid-template-columns:1fr 1fr;gap:0 5mm}.ficha{font-size:7.8pt}.ficha :is(th,td){padding-block:.45mm}.compra{border-left:1mm solid #1d6fb8;padding:2mm 3mm;background:#f3f6f9;break-inside:avoid}.compra a{color:#14588f;font-weight:bold}.nova-folha{break-after:page}.laudo-fotos figcaption{margin-top:1mm}.ficha thead{display:none}.ficha caption{color:#224663;font-size:9.5pt}.ficha th{width:32%}.sumario{break-inside:avoid;margin-top:6mm}.sumario ol{columns:2;column-gap:8mm;padding-left:6mm;margin:0 0 3mm}.sumario ul{columns:2;column-gap:8mm;padding-left:6mm;margin:0}.aviso{border:.6mm solid #9a4a1c;padding:3mm;margin:0 0 5mm}"""


def embedded(path):
    return "data:image/jpeg;base64," + base64.b64encode((ROOT / path.lstrip("/")).read_bytes()).decode()


def purchase(sentence):
    """Same price the server charges."""
    option = json.loads(CHECKOUT.read_text(encoding="utf-8"))["options"][0]
    return (f'<p class="compra">{sentence} <a href="https://confenge.com.br/avaliacao-imoveis-urbanos/#comprar">Compre o laudo do seu imóvel</a>, '
            f'com ART, em {option["label"]}, por {brl(option["amountCents"] / 100)}.</p>')


def document(r):
    d = r["data"]
    listed = lambda items, tag: f"<{tag}>" + "".join(f"<li>{i}</li>" for i in items) + f"</{tag}>"
    contents = f'<section class="sumario"><h2>Sumário</h2>{listed(SECTIONS, "ol")}<h3>Anexos</h3>{listed(ANNEXES, "ul")}</section>'
    body = report_html(r, 2, embedded, full=True).replace("<h2>2. ", purchase("Precisa de um laudo assinado?") + contents + "<h2>2. ", 1)
    return (f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><title>{d["title"]}</title><style>{STYLE}</style></head><body><h1>{d["title"]}</h1>'
            f'<p class="aviso"><strong>{d["notice"]}.</strong> {d["about"]} Sem assinatura, registro ou ART. Não use como laudo.</p>{body}{purchase("Este foi um exemplo fictício.")}</body></html>')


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
    data = PDF.read_bytes()
    return {"content_sha256": digest(document(r).encode()), "pdf_sha256": digest(data), "pages": len(re.findall(rb"/Type\s*/Page\b", data))}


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
    body = re.sub(r"<svg.*?</svg>", "", report_html(r, 2, full=True), flags=re.S)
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
