"""The fictitious report: one source for page and PDF, honest and reachable from the purchase."""
import json
import math
import hashlib
import re
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/site"))
from build_sample_valuation_report import BUILD, PDF, PREVIEW, compute, overall_grade, report_html  # noqa: E402
from valuation_statistics import f_upper, t_quantile  # noqa: E402

GUIDE = (ROOT / "conteudos/modelo-laudo-avaliacao-imovel/index.html").read_text(encoding="utf-8")
OFFER = (ROOT / "avaliacao-imoveis-urbanos/index.html").read_text(encoding="utf-8")
PDF_HREF = "/" + PDF.relative_to(ROOT).as_posix()
TEXT = lambda markup: re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", markup))


def test_statistics_match_published_critical_values():
    assert abs(t_quantile(0.20, 19) - 1.328) < 0.001
    assert abs(t_quantile(0.05, 10) - 2.228) < 0.001
    assert abs(f_upper(4.50, 4, 19) - 0.01) < 0.0002


def test_result_is_reproducible_from_the_printed_figures():
    r = compute()
    p = r["data"]["property"]
    b = r["shown"]
    log_value = b[0] + b[1] * round(math.log(p["area_m2"]), 6) + b[2] * p["finish_high"] + b[3] * p["distance_km"]
    assert abs(log_value - r["log_value"]) < 2e-6
    assert abs(math.exp(log_value) * p["area_m2"] - r["total"]) < 2
    assert abs(r["value"] / r["total"] - 1) < 0.01


def test_only_the_grade_the_calculation_supports_is_declared():
    r = compute()
    assert r["grade"] == 2 and overall_grade(r["items"]) == (2, 16) and r["precision"] == 3
    assert "grau II de fundamentação" in TEXT(report_html(r))


def test_page_shows_the_generated_report_first_and_names_it_fictitious():
    article = GUIDE.split('<article class="article-main">', 1)[1]
    assert article.index('id="laudo-completo"') < article.index('id="modelo"')
    section = article.split('id="laudo-completo"', 1)[1].split("</section>", 1)[0]
    assert section.index("EXEMPLO FICTÍCIO") < section.index("1. Resumo")
    flat = TEXT(section)
    for value in re.findall(r"R\$\u00a0[\d.,]*\d", report_html()):
        assert value.replace("\u00a0", " ") in flat, value
    version = hashlib.sha256((ROOT / PDF_HREF[1:]).read_bytes()).hexdigest()[:8]
    assert f'href="{PDF_HREF}?v={version}" download' in section and "#comprar" in section
    assert PDF.read_bytes().startswith(b"%PDF-") and PREVIEW.is_file()


def test_purchase_shows_preview_signer_documents_next_step_and_cancellation():
    buy = OFFER.split('id="comprar"', 1)[1].split("</form>", 1)[0]
    assert "/conteudos/modelo-laudo-avaliacao-imovel/#laudo-completo" in buy and PDF_HREF in buy
    checkout = json.loads((ROOT / "data/commercial/urban-property-valuation-checkout.v1.json").read_text(encoding="utf-8"))
    after = TEXT(buy.split('id="vc-pay"', 1)[1])
    for phrase in ("Quem assina", "Tiago Jun Sasaki", "Depois de pagar", "Se desistir", "sete dias", *checkout["documents"]):
        assert phrase in after, phrase


def test_llms_txt_matches_the_authorized_prices():
    text = (ROOT / "llms.txt").read_text(encoding="utf-8")
    brl = lambda cents: "R$ " + f"{cents / 100:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".").removesuffix(",00")
    checkout = json.loads((ROOT / "data/commercial/urban-property-valuation-checkout.v1.json").read_text(encoding="utf-8"))
    pricing = json.loads((ROOT / "data/projects-ready/service-offer.v1.json").read_text(encoding="utf-8"))["pricing"]
    for option in checkout["options"]:
        assert f'{brl(option["amountCents"])} em {option["label"]}' in text
    for d in pricing["disciplines"]:
        assert f'{brl(d["rateCents"])} (mínimo de {brl(d["minCents"])})' in text
    assert "de 5 a 90 dias" in text and (pricing["deadlineMin"], pricing["deadlineMax"]) == (5, 90)
    assert "50 a 1.000 m²" in text and (pricing["areaMin"], pricing["areaMax"]) == (50, 1000)


def test_report_covers_the_standard_and_its_annexes():
    r = compute(); full = TEXT(report_html(r, full=True)); d = r["data"]
    for letter in "ABCDEFG":
        assert f"Anexo {letter}." in full
    assert full.count("Dado ") >= len(d["sample"]) and "Dado 24" in full
    # NBR 14653-1 item 9 and NBR 14653-2 item 10.1: every listed requirement points somewhere.
    rows = report_html(r, full=True).split("Conteúdo do laudo completo", 1)[1].split("</table>", 1)[0].split("<tr>")[2:]
    cells = [re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row) for row in rows]
    assert {c[1] for c in cells} >= set("abcdefghijklm") and {c[2] for c in cells} >= set("abcdefghijklm")
    assert all(re.search(r"Ite(m|ns) \d", c[3]) for c in cells)


def test_plan_adds_up_and_photos_are_named_illustrative():
    r = compute(); p = r["data"]["property"]
    assert abs(sum(q["box"][2] * q["box"][3] for q in p["rooms"]) - p["area_m2"]) < 1e-9
    assert "Imagens ilustrativas criadas para este exemplo" in TEXT(report_html(r))


def test_page_count_is_the_one_in_the_file():
    pages = json.loads(BUILD.read_text(encoding="utf-8"))["pages"]
    assert pages == len(re.findall(rb"/Type\s*/Page\b", PDF.read_bytes()))
    assert f"O PDF tem {pages} páginas" in TEXT(GUIDE) and f"em {pages} páginas" in TEXT(OFFER)
    assert f"laudo fictício de {pages} páginas" in TEXT(OFFER)
    assert b"/avaliacao-imoveis-urbanos/#comprar" in PDF.read_bytes()
