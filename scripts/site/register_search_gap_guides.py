"""Registra nos inventários do site os guias de lacunas de busca ainda não registrados.

Idempotente. Para cada guia do gerador `publish_search_gap_guides.py` que ainda
não está no sitemap: sitemap.xml/.txt (ordem alfabética entre os /conteudos/),
inventário de disposição, baseline de fontes de performance, contagem do teste
de metadados de busca e contadores do contrato de logo.

Depois rode `python3 -m scripts.organic sitemap-audit` para a higiene do sitemap.

Uso: python3 scripts/site/register_search_gap_guides.py
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from publish_search_gap_guides import GUIDES, published  # noqa: E402

SITE = "https://confenge.com.br"


def insert_sorted_lines(lines: list[str], new: str, prefix: str) -> list[str]:
    idx = [i for i, line in enumerate(lines) if line.startswith(prefix) and line != prefix]
    pos = next((i for i in idx if lines[i] > new), idx[-1] + 1)
    return lines[:pos] + [new] + lines[pos:]


def main() -> int:
    txt_path = ROOT / "sitemap.txt"
    txt = txt_path.read_text(encoding="utf-8").splitlines()
    pending = [g for g in GUIDES if f"{SITE}/conteudos/{g['slug']}/" not in txt]
    if not pending:
        print(json.dumps({"ok": True, "registered": []}))
        return 0
    n = len(pending)

    for g in pending:
        txt = insert_sorted_lines(txt, f"{SITE}/conteudos/{g['slug']}/", f"{SITE}/conteudos/")
    txt_path.write_text("\n".join(txt) + "\n", encoding="utf-8")

    xml_path = ROOT / "sitemap.xml"
    xml = xml_path.read_text(encoding="utf-8")
    for g in pending:
        loc = f"{SITE}/conteudos/{g['slug']}/"
        locs = re.findall(r" <url>\n <loc>(" + re.escape(SITE) + r"/conteudos/[^<]+)</loc>", xml)
        after = next((x for x in locs if x > loc), None)
        block = f" <url>\n <loc>{loc}</loc>\n <lastmod>{published(g)[0]}</lastmod>\n </url>\n"
        if after:
            anchor = f" <url>\n <loc>{after}</loc>"
            xml = xml.replace(anchor, block + anchor, 1)
        else:
            last = locs[-1]
            m = re.search(r" <url>\n <loc>" + re.escape(last) + r"</loc>.*?</url>\n", xml, re.S)
            xml = xml[: m.end()] + block + xml[m.end():]
    xml_path.write_text(xml, encoding="utf-8")

    idx_path = ROOT / "sitemap-index.xml"
    idx = idx_path.read_text(encoding="utf-8")
    newest = max(re.findall(r"<lastmod>(\d{4}-\d{2}-\d{2})", xml))
    idx = re.sub(r"(<loc>https://confenge\.com\.br/sitemap\.xml</loc>\n <lastmod>)[^<]*", rf"\g<1>{newest}", idx, count=1)
    idx_path.write_text(idx, encoding="utf-8")

    disp_path = ROOT / "seo" / "content-disposition-2026-08-02.json"
    disp = disp_path.read_text(encoding="utf-8")
    m = re.search(r'"manter": (\d+)', disp)
    disp = disp[: m.start()] + f'"manter": {int(m.group(1)) + n}' + disp[m.end():]
    entries = "".join(
        ",\n    {\n"
        f'      "slug": "{g["slug"]}",\n'
        f'      "path": "/conteudos/{g["slug"]}/",\n'
        f"      \"title\": {json.dumps(g['title'], ensure_ascii=False)},\n"
        '      "classification": "guia_pratico",\n'
        '      "disposition": "manter",\n'
        f"      \"reason\": {json.dumps(g.get('reason', 'Demanda de busca mapeada no autocomplete do Google sem página própria; liga a consulta à ferramenta ou ao serviço do tema.'), ensure_ascii=False)}\n"
        "    }"
        for g in pending
    )
    anchor = disp.rindex("\n    }\n  ],\n  \"notes\"")
    disp = disp[: anchor + len("\n    }")] + entries + disp[anchor + len("\n    }"):]
    json.loads(disp)
    disp_path.write_text(disp, encoding="utf-8")

    perf_path = ROOT / "docs" / "performance" / "PERFORMANCE-BUDGET-BASELINE.json"
    perf = json.loads(perf_path.read_text(encoding="utf-8"))
    for key in ("routes_with_font_face_rules", "routes_with_font_files"):
        routes = perf["fonts"][key]
        for g in pending:
            route = f"/conteudos/{g['slug']}/"
            if route not in routes:
                routes.append(route)
        routes.sort()
    perf_path.write_text(json.dumps(perf, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    test_path = ROOT / "scripts" / "site" / "test_search_metadata.py"
    test = test_path.read_text(encoding="utf-8")
    test = re.sub(r'"audited_indexable": (\d+), "changed"', lambda mm: f'"audited_indexable": {int(mm.group(1)) + n}, "changed"', test, count=1)
    test_path.write_text(test, encoding="utf-8")

    logo_path = ROOT / "data" / "brand" / "logo-contract.v1.json"
    logo = logo_path.read_text(encoding="utf-8")
    bumps = {
        '"source_html_files_scanned": ': n,
        '"logo_image_occurrences": ': 2 * n,
        '"header_lockup_occurrences": ': n,
        '"footer_lockup_occurrences": ': n,
        '"/assets/logo-confenge-500-f8a83f6d.png": ': n,
        '"/assets/logo-confenge-white-500-1677038e.png": ': n,
    }
    for key, inc in bumps.items():
        logo = re.sub(re.escape(key) + r"(\d+)(?=,?\n)", lambda mm, k=key, i=inc: f"{k}{int(mm.group(1)) + i}", logo)
    logo_path.write_text(logo, encoding="utf-8")

    print(json.dumps({"ok": True, "registered": [g["slug"] for g in pending]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
