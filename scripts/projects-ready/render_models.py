#!/usr/bin/env python3
"""Render the plan-model gallery of /projetos-prontos/ from its data contract.

The gallery lives between the BEGIN/END markers in projetos-prontos/index.html.
Only models whose two WebP files exist are published, so a missing image never
reaches the page. Run after adding or replacing images:

    python3 scripts/projects-ready/encode_plan_images.py <pasta-com-os-jpg>
    python3 scripts/projects-ready/render_models.py
"""
from __future__ import annotations

import html
import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/ready-projects/plan-models.v1.json"
PAGE = ROOT / "projetos-prontos/index.html"
OFFER = ROOT / "data/projects-ready/service-offer.v1.json"
BEGIN = "<!-- BEGIN PLAN MODELS -->"
END = "<!-- END PLAN MODELS -->"
ANCHOR = '<section class="rp-section" id="como-funciona">'

TYPOLOGY = {"terrea": "Casa térrea", "terrea-ampla": "Casa térrea ampla", "sobrado": "Sobrado"}
ROUTE_ATTRS = ('data-route-family="ready_projects" data-asset-id="ready-projects" data-journey="projeto" '
               'data-origem="/projetos-prontos/" data-origin-url="/projetos-prontos/"')


def webp_size(path: Path) -> tuple[int, int]:
    data = path.read_bytes()[:40]
    if data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        raise ValueError(f"{path} não é WebP")
    chunk = data[12:16]
    if chunk == b"VP8X":
        w = int.from_bytes(data[24:27], "little") + 1
        h = int.from_bytes(data[27:30], "little") + 1
        return w, h
    if chunk == b"VP8 ":
        w, h = struct.unpack("<HH", data[26:30])
        return w & 0x3FFF, h & 0x3FFF
    if chunk == b"VP8L":
        b = data[21:25]
        w = 1 + (((b[1] & 0x3F) << 8) | b[0])
        h = 1 + (((b[3] & 0x0F) << 10) | (b[2] << 2) | ((b[1] & 0xC0) >> 6))
        return w, h
    raise ValueError(f"{path}: formato WebP desconhecido")


def asset(url: str) -> Path:
    return ROOT / url.lstrip("/")


def published(models: list[dict]) -> list[dict]:
    return [m for m in models if asset(m["image"]).is_file() and asset(m["imageFull"]).is_file()]


def area_label(value: float) -> str:
    return f"{value:,.0f}".replace(",", ".") + " m²"


def card(m: dict, lot: dict, standard: str, discount: int) -> str:
    e = html.escape
    w, h = webp_size(asset(m["image"]))
    title = f'{TYPOLOGY[m["variant"]]} · {area_label(m["areaM2"])}'
    alt = (f'Planta humanizada ilustrativa: {TYPOLOGY[m["variant"]].lower()} de {area_label(m["areaM2"])} com '
           f'{m["program"]}, padrão {standard.lower()}, para terreno de {lot["widthM"]} x {lot["depthM"]} m')
    feats = "".join(f"<li>{e('piscina (projeto da piscina por proposta)' if f == 'piscina' else f)}</li>" for f in m["features"])
    label = f'{TYPOLOGY[m["variant"]]} de {area_label(m["areaM2"])} (terreno {lot["widthM"]} x {lot["depthM"]} m)'
    cta = (f'<a class="rp-model-cta" href="#monte-seu-projeto" data-select-model="{e(m["id"])}" '
           f'data-model-label="{e(label)}" data-area="{m["areaM2"]}" data-floors="{m["floors"]}" '
           f'data-event-name="project_cta_click" data-cta-id="ready-projects-model-{e(m["id"])}" '
           f'data-cta-position="plan-models" {ROUTE_ATTRS}>Contratar com {discount}% de desconto</a>')
    return (f'<li class="rp-model"><a class="rp-model-figure" href="{e(m["imageFull"])}" target="_blank" rel="noopener">'
            f'<img src="{e(m["image"])}" alt="{e(alt)}" width="{w}" height="{h}" loading="lazy" decoding="async"/>'
            f'<span class="rp-model-zoom">Ampliar planta</span></a>'
            f'<div class="rp-model-body"><h4>{e(title)}</h4><ul class="rp-model-features">{feats}</ul>{cta}</div></li>')


def section(doc: dict) -> str:
    models = published(doc["models"])
    if not models:
        return f"{BEGIN}\n{END}"
    standards = {s["id"]: s["label"] for s in doc["standards"]}
    offer = json.loads(OFFER.read_text(encoding="utf-8"))
    discount = offer["pricing"]["planModels"]["discountPercent"]
    lots = [l for l in doc["lots"] if any(m["lot"] == l["id"] for m in models)]
    groups = []
    for index, lot in enumerate(lots):
        lot_models = [m for m in models if m["lot"] == lot["id"]]
        columns = []
        for sid, label in standards.items():
            items = [m for m in lot_models if m["standard"] == sid]
            if not items:
                continue
            columns.append(f'<div class="rp-standard"><h3>{html.escape(label)}</h3><ul class="rp-model-grid">'
                           + "".join(card(m, lot, label, discount) for m in items) + "</ul></div>")
        open_attr = " open" if index == 0 else ""
        summary = (f'<summary><span class="rp-lot-size">Terreno {lot["widthM"]} x {lot["depthM"]} m</span>'
                   f'<span class="rp-lot-meta">{lot["widthM"] * lot["depthM"]} m² · {len(lot_models)} modelos</span></summary>')
        groups.append(f'<details class="rp-lot" name="rp-lot"{open_attr}>{summary}'
                      f'<div class="rp-standards">{"".join(columns)}</div></details>')
    a = doc["assumptions"]
    return (f'{BEGIN}\n<section class="rp-section rp-models" id="modelos-por-terreno" aria-labelledby="rp-models-title">'
            f'<div class="pp-container"><div class="rp-section-heading"><div><p class="pp-kicker">Modelos de planta por terreno</p>'
            f'<h2 id="rp-models-title">Comece por uma planta que cabe no seu lote.</h2></div>'
            f'<p class="rp-section-lead">Escolha a medida do terreno e compare casas térreas e sobrados nos padrões '
            f'popular, médio e luxo. Contrate agora o projeto arquitetônico, os complementares ou o conjunto completo '
            f'a partir de um modelo, com <strong>{discount}% de desconto</strong> em cada disciplina. Na primeira contratação '
            f'de complementares, vale o maior desconto em cada uma. O modelo é adaptado ao seu terreno e às regras do seu município.</p></div>'
            + "".join(groups)
            + f'<p class="rp-small">Plantas ilustrativas, desenhadas pela CONFENGE com recuo frontal de {a["frontSetbackM"]} m '
            f'e taxa de ocupação de até {round(a["maxOccupancy"] * 100)}%, e acabamento visual meramente ilustrativo, sem valor de projeto executivo. '
            f'Áreas aproximadas de construção. Recuos, afastamentos e índices do seu município podem exigir adaptação. '
            f'O desconto vale para a área e os pavimentos do modelo; o projeto da piscina não está incluído.</p></div></section>\n{END}')


def main() -> int:
    doc = json.loads(DATA.read_text(encoding="utf-8"))
    page = PAGE.read_text(encoding="utf-8")
    block = section(doc)
    if BEGIN in page:
        start, end = page.index(BEGIN), page.index(END) + len(END)
        page = page[:start] + block + page[end:]
    else:
        if ANCHOR not in page:
            print("âncora #como-funciona não encontrada", file=sys.stderr)
            return 1
        page = page.replace(ANCHOR, block + "\n" + ANCHOR, 1)
    hero_off = '<a class="pp-text-link" href="#como-funciona">Como funciona</a>'
    hero_on = '<a class="pp-text-link" href="#modelos-por-terreno">Ver modelos por terreno</a>'
    if published(doc["models"]):
        page = page.replace(hero_off, hero_on, 1)
    else:
        page = page.replace(hero_on, hero_off, 1)
    PAGE.write_text(page, encoding="utf-8")
    print(f"{len(published(doc['models']))}/{len(doc['models'])} modelos publicados")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
