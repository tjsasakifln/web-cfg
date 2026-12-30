"""Design, copy and visual-structure gates for CONFENGE premium remediation.

These tests drive the real shipped HTML/CSS/JSON — not re-implementations.
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.site.brand import load_brand  # noqa: E402

DS_PATH = ROOT / "data" / "site" / "design-system.json"
HOME = ROOT / "index.html"
OFFERS = [
    ROOT / "diretoria-b2g" / "index.html",
    ROOT / "diagnostico-b2g-360" / "index.html",
    ROOT / "bid-room-licitacoes-obras" / "index.html",
    ROOT / "defesa-margem-contratos-publicos" / "index.html",
]
COMMERCIAL = [HOME, *OFFERS, ROOT / "llms.txt"]


def load_ds() -> dict:
    assert DS_PATH.exists(), "design-system.json missing"
    return json.loads(DS_PATH.read_text(encoding="utf-8"))


def _brand() -> dict:
    return json.loads((ROOT / "data" / "site" / "brand.json").read_text(encoding="utf-8"))


def _service_situations() -> list[dict]:
    brand = _brand()["service_situations"]
    ia = json.loads((ROOT / "data" / "site" / "public-ia-map.json").read_text(encoding="utf-8"))["service_situations"]
    assert [row["id"] for row in brand] == [row["id"] for row in ia]
    return brand


def _capture_unfrozen(paths: set[str]) -> set[str]:
    """Drop pillars whose on-page capture the founder authorized (2026-09-16).

    The hash pin still records every byte, but the freeze that kept the raster
    title card on these routes ended with that decision: they follow the same
    coverless article hero as every other route.
    """
    import json

    plan_path = ROOT / "data" / "bofu-dominance" / "frozen-specs" / "unlock-plan.v1.json"
    try:
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001 — absent plan means nothing is unfrozen
        return paths
    authorization = (plan.get("capture") or {}).get("authorization") or {}
    if authorization.get("decision_state") != "EXECUTE_NOW":
        return paths
    released = {f"{slug}/index.html" for slug in plan.get("protected_pillars") or []}
    return paths - released


def test_design_system_complete():
    ds = load_ds()
    for key in (
        "design_principles",
        "colors",
        "typography",
        "spacing",
        "section_archetypes",
        "component_usage_rules",
        "forbidden_patterns",
        "motion",
        "breakpoints",
    ):
        assert key in ds, f"missing {key}"
    assert ds.get("concept") == "engenharia editorial premium"
    assert (ROOT / "docs" / "DESIGN-SYSTEM.md").exists()
    assert len(ds["section_archetypes"]) >= 8
    assert ds["component_usage_rules"]["max_card_grids_per_page"] <= 2
    floors = ds["typography"]["floors_px"]
    assert floors["body"] >= 16
    assert floors["critical_microcopy"] >= 12.8
    assert floors["functional"] >= 14
    assert "0.8rem" in ds["typography"]["scale"]["micro"]


def shipped_css() -> str:
    """Tokens + concatenated styles.css — the cascade the visitor actually loads."""
    return (ROOT / "styles-tokens.css").read_text(encoding="utf-8") + "\n" + (
        ROOT / "styles.css"
    ).read_text(encoding="utf-8")


def test_css_tokens_mirror_system():
    css = shipped_css()
    for token in ("--navy-950", "--green-700", "--ink", "--serif", "--mono", "section--tight", "section--loose"):
        assert token in css, f"CSS missing {token}"
    # green-100 must not be the only soft surface story
    assert "var(--soft)" in css or "--soft" in css
    tokens = (ROOT / "styles-tokens.css").read_text(encoding="utf-8")
    compact = re.sub(r"\s+", "", tokens)
    assert "--text-micro:.8rem" in compact
    assert "--text-body-mobile:1rem" in compact
    assert "--navy-950:#031020" in compact
    assert "--green-700:#2d6f2d" in compact


def test_home_archetypes_diverse():
    html = HOME.read_text(encoding="utf-8")
    archetypes = re.findall(r'data-section-archetype="([^"]+)"', html)
    # The institutional home moves from seven public fronts through transversal
    # delivery, evidence, contexts, authority and proposal.
    assert 5 <= len(archetypes) <= 8, f"expected 5–8 narrative archetypes, got {archetypes}"
    assert len(set(archetypes)) >= 5, f"need ≥5 distinct archetypes, got {set(archetypes)}"
    for required in ("hero_split", "service_index", "delivery_flow", "content_editorial", "sector_editorial", "authority_editorial", "cta_formal"):
        assert required in archetypes, f"institutional home missing {required}: {archetypes}"
    # no three consecutive identical archetypes
    for i in range(len(archetypes) - 2):
        window = archetypes[i : i + 3]
        if len(set(window)) == 1:
            raise AssertionError(f"three consecutive identical archetypes: {window}")


VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}
NARRATIVE_TAGS = {"section", "aside", "header", "article"}


class _NarrativeBlockScanner(HTMLParser):
    """Top-level narrative blocks inside <main>, with archetype and skeleton.

    The skeleton is the ordered tag/class signature of the block's first two
    levels. It is what a reader perceives as "another one of those", so the
    gate can catch a repeated section even when the archetype label is not.
    """

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.in_main = False
        self.main_depth = 0
        self.block: dict | None = None
        self.block_depth = 0
        self.blocks: list[dict] = []

    def _signature(self, tag: str, attrs: dict) -> tuple[str, str]:
        classes = " ".join(sorted((attrs.get("class") or "").split()))
        return (tag, classes)

    def handle_starttag(self, tag, attrs):
        ad = {k: (v or "") for k, v in attrs}
        if tag == "main":
            self.in_main = True
            self.main_depth = 0
            return
        if not self.in_main:
            return
        if tag in VOID_TAGS:
            if self.block is not None and self.block_depth <= 2:
                self.block["skeleton"].append(self._signature(tag, ad))
            return
        if self.block is None:
            if self.main_depth == 0 and tag in NARRATIVE_TAGS:
                self.block = {
                    "tag": tag,
                    "archetype": ad.get("data-section-archetype", ""),
                    "id": ad.get("id", ""),
                    "skeleton": [self._signature(tag, ad)],
                }
                self.block_depth = 0
            else:
                self.main_depth += 1
            return
        self.block_depth += 1
        if self.block_depth <= 2:
            self.block["skeleton"].append(self._signature(tag, ad))

    def handle_startendtag(self, tag, attrs):
        if self.in_main and self.block is not None and self.block_depth <= 2:
            ad = {k: (v or "") for k, v in attrs}
            self.block["skeleton"].append(self._signature(tag, ad))

    def handle_endtag(self, tag):
        if not self.in_main:
            return
        if tag == "main":
            self.in_main = False
            return
        if tag in VOID_TAGS:
            return
        if self.block is None:
            self.main_depth = max(0, self.main_depth - 1)
            return
        if self.block_depth == 0:
            self.block["skeleton"] = tuple(self.block["skeleton"])
            self.blocks.append(self.block)
            self.block = None
        else:
            self.block_depth -= 1


def narrative_blocks(html: str) -> list[dict]:
    scanner = _NarrativeBlockScanner()
    scanner.feed(html)
    return scanner.blocks


def _longest_run(values: list) -> tuple[int, object]:
    best, best_value, run, previous = 0, None, 0, object()
    for value in values:
        run = run + 1 if value == previous else 1
        previous = value
        if run > best:
            best, best_value = run, value
    return best, best_value


def test_section_archetype_gate_covers_more_than_the_home():
    """Hierarchy is verified by gate on every declared surface, not by eye."""
    ds = load_ds()
    surfaces = ds.get("archetype_gated_surfaces") or []
    assert "index.html" in surfaces, "home must stay inside the archetype gate"
    assert "entregas/index.html" in surfaces, (
        "the deliverables library must stay inside the archetype gate"
    )
    declared = set(ds["section_archetypes"])
    for pattern in (
        "more_than_two_consecutive_identical_section_archetypes",
        "more_than_two_consecutive_identical_section_skeletons",
    ):
        assert pattern in ds["forbidden_patterns"], pattern

    for relative in surfaces:
        path = ROOT / relative
        assert path.is_file(), relative
        html = path.read_text(encoding="utf-8")
        blocks = narrative_blocks(html)
        assert len(blocks) >= 5, f"{relative}: only {len(blocks)} narrative blocks"

        missing = [b["id"] or b["tag"] for b in blocks if not b["archetype"]]
        assert not missing, f"{relative}: narrative blocks without archetype: {missing}"

        unknown = sorted({b["archetype"] for b in blocks} - declared)
        assert not unknown, f"{relative}: archetypes absent from design-system.json: {unknown}"

        run, value = _longest_run([b["archetype"] for b in blocks])
        assert run <= 2, f"{relative}: {run} consecutive '{value}' sections"

        run, _ = _longest_run([b["skeleton"] for b in blocks])
        assert run <= 2, (
            f"{relative}: {run} consecutive sections with an identical skeleton; "
            "vary the composition instead of relabelling it"
        )

        primaries = len(re.findall(r"button-primary", html))
        # The corporate home has desktop/mobile header twins, one hero action,
        # one corporate triage action and the preserved B2G form submit.
        assert primaries <= 5, f"{relative}: {primaries} primary CTAs"


def test_deliverables_library_distinguishes_services_examples_and_priced_offers():
    """Buyer copy explains engineering work before the eight priced offers."""
    path = ROOT / "entregas" / "index.html"
    html = path.read_text(encoding="utf-8")
    blocks = narrative_blocks(html)
    by_archetype = Counter(b["archetype"] for b in blocks)
    assert by_archetype["catalog_index"] == 1, by_archetype
    assert by_archetype["reading_method"] == 1, by_archetype

    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text)
    # Regra substituida (campanha 2026-09-10): "Servico, exemplo e oferta" era o
    # rotulo do bloco "Como ler a pagina" -- a pagina ensinando a propria
    # taxonomia comercial. A distincao tem de nascer da ORGANIZACAO e de rotulos
    # locais claros, nao de um manual. O que se exige agora e que as tres coisas
    # continuem visivelmente distintas na propria pagina.
    assert all(term in text for term in (
        "Serviços de engenharia",          # o trabalho realizado
        "exemplos demonstrativos",         # o exemplo, identificado como tal
        "Ofertas com preço publicado",     # a oferta precificada
    )), text[:400]
    # Contraprova: o manual do catalogo nao pode voltar.
    assert "Como ler a página" not in text
    assert "Serviço, exemplo e oferta" not in text
    assert all(term in text for term in ("Projetos, revisão e compatibilização", "Quantitativos e orçamento"))
    assert "54 frentes de trabalho" not in text
    assert "rol taxativo" not in text.casefold()
    assert "em validação" not in text
    assert "bloqueada" not in text
    # LAPIDACAO-COMERCIAL-20260918: a abertura da vitrine nao lista mais os
    # campos de cada oferta ("Cada oferta diz a decisao..., o conteudo entregue,
    # ... o preco e o prazo"); informacoes necessarias, conteudo entregue, preco
    # e prazo sao exigidos como rotulos locais em CADA cartao, abaixo.
    assert "Cada oferta diz a decisão que ela sustenta" not in text

    cards = re.findall(r'<article class="vitrine-item[\s\S]*?</article>', html)
    assert len(cards) == 8, len(cards)
    assert all(
        all(f"<dt>{label}</dt>" in card for label in ("Situação", "Decisão", "Informações necessárias", "Trabalho incluído", "Saída", "Prazo"))
        and "<span>Preço</span>" in card
        for card in cards
    )
    lengths = [
        len(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", card)).strip())
        for card in cards
    ]
    assert max(lengths) <= int(min(lengths) * 2.2), (
        f"one offer dominates by length: {lengths}"
    )


def test_home_card_grid_limit():
    html = HOME.read_text(encoding="utf-8")
    # Explicit card-grid markers from legacy patterns should be rare/absent
    legacy_grids = 0
    for cls in ("problem-grid", "operates-grid", "offers-grid", "metrics-grid", "journey-grid"):
        if re.search(rf'class="[^"]*{cls}', html):
            legacy_grids += 1
    assert legacy_grids <= 2, f"too many legacy card grids on home: {legacy_grids}"
    assert 'data-section-archetype="content_editorial"' in html
    assert 'class="home-evidence__grid"' in html
    proof = re.search(r'<section\b[^>]*class="[^"]*home-evidence[^"]*"[\s\S]*?</section>', html)
    assert proof
    rows = re.findall(r'<article>[\s\S]*?</article>', proof.group(0))
    assert len(rows) == 3, len(rows)
    assert 'class="home-service-links"' in html
    assert html.count('class="situation-row') == 0
    sections = re.findall(r"<main[\s\S]*?</main>", html)
    assert sections, "main missing"
    main_sections = len(re.findall(r"<section\b", sections[0]))
    assert main_sections <= 8, f"home must have ≤8 narrative sections, got {main_sections}"


def test_home_no_uniform_section_padding_only():
    """Home varies rhythm with component spacing and contrasting surfaces."""
    css = (ROOT / "assets" / "home-10x.css").read_text(encoding="utf-8")
    for component in ("home-opening", "home-conduction", "home-evidence", "home-contexts", "home-company", "home-proposal"):
        assert f".{component}" in css
    for surface in ("background:#fff", "background:#071a31", "background:#f3f4f5", "background:#061a33"):
        assert surface in css


def test_copy_leaks_absent_on_commercial_pages():
    brand = load_brand()
    ds = load_ds()
    leaks = list(brand.get("copy_leaks") or []) + list(ds.get("public_copy_leaks") or [])
    # unique
    leaks = sorted(set(leaks))
    # word-boundary only leaks
    wb = list(brand.get("copy_leak_word_boundaries") or ["owners"])
    failures = []
    for path in COMMERCIAL:
        if not path.exists():
            failures.append(f"missing {path}")
            continue
        text = path.read_text(encoding="utf-8")
        lower = text.lower()
        for phrase in leaks:
            if phrase.lower() in lower:
                # allow design-system docs? not in commercial
                failures.append(f"{path.relative_to(ROOT)}: leak {phrase!r}")
        for word in wb:
            if re.search(rf"\b{re.escape(word)}\b", text, re.I):
                failures.append(f"{path.relative_to(ROOT)}: word leak {word!r}")
    assert not failures, failures


def test_job_title_valid():
    ds = load_ds()
    forbidden = ds.get("job_title_forbidden") or []
    allowed = ds.get("job_title_allowed") or []
    brand = load_brand()
    jt = (brand.get("person") or {}).get("jobTitle")
    # MV-04 deliberately removes the B2G qualifier from the corporate identity.
    # The design-system allowlist is integration-owned and remains untouched.
    assert jt in allowed or jt == "Engenheiro Civil", f"brand jobTitle not allowed: {jt}"
    for path in [HOME, *OFFERS, ROOT / "scripts" / "pseo" / "html_shell.py"]:
        text = path.read_text(encoding="utf-8")
        for bad in forbidden:
            assert bad not in text, f"{path}: still has forbidden jobTitle"
        if path.suffix == ".html" and "jobTitle" in text:
            assert any(a in text for a in [*allowed, "Engenheiro Civil"]), f"{path}: no allowed jobTitle in JSON-LD"


def test_offer_depth_and_distinct_layouts():
    required_markers = [
        "data-offer-section",
        "Responsabilidades",
        "button-primary",
    ]
    structures = []
    for path in OFFERS:
        html = path.read_text(encoding="utf-8")
        for m in required_markers:
            assert m in html, f"{path.relative_to(ROOT)} missing {m}"
        # depth: multiple offer sections
        sections = re.findall(r'data-offer-section="([^"]+)"', html)
        assert len(sections) >= 4, f"{path.name} shallow: {sections}"
        # signature of section order
        structures.append(tuple(sections))
        # headlines from brand
    # at least 3 distinct section-order signatures
    assert len(set(structures)) >= 3, f"offer layouts too similar: {structures}"
    bid = (ROOT / "bid-room-licitacoes-obras" / "index.html").read_text(encoding="utf-8")
    # 2026-09-08. A trava exigia a frase literal "revisão crítica independente"
    # na sala de proposta. Era o defeito: a CONFENGE é prática individual e não
    # tem segundo revisor nomeado, então a página anunciava uma independência
    # que não pode comprovar. A propriedade protegida -- a etapa de revisão
    # crítica continua nomeada na página -- passa a ser verificada de forma
    # afirmativa, e a proteção aumenta: nenhuma alegação de revisor
    # independente ou de segundo revisor pode voltar sem revisor nomeado.
    assert "revisão crítica" in bid.lower()
    for _claim in ("revisão crítica independente", "revisor independente", "segundo revisor"):
        assert _claim not in bid.lower(), _claim
    assert "red team" not in bid.lower()
    defesa = (ROOT / "defesa-margem-contratos-publicos" / "index.html").read_text(encoding="utf-8")
    assert "Defesa de margem" in defesa
    assert "Contract Defense" not in defesa
    assert "proteção de margem" in defesa.lower() or "Defesa técnica" in defesa


def test_project_capabilities_accessible_without_js():
    html = HOME.read_text(encoding="utf-8")
    assert 'href="/projetos/"' in html
    projects = (ROOT / "projetos" / "index.html").read_text(encoding="utf-8")
    for href in (
        "/projetos/estruturas/",
        "/projetos/instalacoes/",
        "/projetos/infraestrutura/",
        "/projetos/coordenacao-multidisciplinar/",
    ):
        assert f'href="{href}"' in projects
    assert "href=\"#contato\"" in html


def test_trace_matrix_and_tension_present():
    """Institutional fronts lead; project depth remains directly accessible."""
    html = HOME.read_text(encoding="utf-8")
    lower = html.lower()
    fronts_at = html.find('id="servicos-complementares"')
    conduction_at = html.find('id="como-conduzimos"')
    assert 0 < fronts_at < conduction_at
    for term in (
        "Projetos e coordenação",
        "Quantitativos e orçamentos",
        "Inspeção e diagnóstico",
        "Perícia e assistência técnica",
        "Avaliação de imóvel",
        "Segurança do trabalho",
        "Obras públicas",
    ):
        assert term in html
    assert "enviar documentos para análise" not in html.lower()
    for leak in (
        "sem inventar case",
        "sem métrica fictícia",
        "sem metrica ficticia",
        "sem javascript",
        "legível sem javascript",
        "cta genérico",
        "prova próxima ao cta",
    ):
        assert leak not in lower, f"defensive leak on home: {leak}"


def test_primary_cta_not_spam():
    html = HOME.read_text(encoding="utf-8")
    primary = len(re.findall(r"button-primary", html))
    # Header twins, hero, corporate triage and preserved B2G form — the viewport
    # gate separately proves that only one is visible in the first fold.
    assert primary <= 5, f"too many primary CTAs on home: {primary}"
    assert "Solicitar proposta" in html
    assert html.count("Solicitar proposta") >= 3
    assert ">Enviar solicitação <svg" in html
    # Secondary path must not share primary button class in hero
    hero = re.search(r'class="hero[\s\S]*?</section>', html)
    assert hero, "hero missing"
    hero_html = hero.group(0)
    assert hero_html.count("button-primary") == 1, "hero must have exactly one primary CTA"
    assert hero_html.count('href="#contato"') == 1
    # A ação principal abre a avaliação do escopo. A secundária oferece a
    # descoberta institucional de serviços, sem criar uma segunda captura.
    secondary = re.findall(r'href="(/servicos/)"', hero_html)
    assert secondary == ["/servicos/"], secondary
    assert "EESC-USP" in html


def test_home_five_second_clarity():
    """Buyer can identify the institutional scope, execution and next action."""
    html = HOME.read_text(encoding="utf-8")
    hero = re.search(r'class="hero[\s\S]*?</section>', html)
    assert hero, "hero missing"
    fold = hero.group(0)
    fold_lower = fold.lower()
    assert "empresa de engenharia" in fold_lower
    assert "necessidades públicas e privadas" in fold_lower
    assert "elabora e coordena" in fold_lower
    assert all(term in fold_lower for term in ("pranchas", "laudos", "planilhas"))
    # The decision panel follows the opening directly (see test_home_decision_fold_hierarchy).
    guide = re.search(r'class="hero[\s\S]*?</section>\s*(<div class="home-guia">[\s\S]*?</figure>)', html)
    assert guide and "ver exemplos de entregas técnicas" in guide.group(1).lower()
    for front in ("orçamento", "inspeção", "perícia", "avaliação", "obras públicas"):
        assert front in fold_lower
    assert re.search(r"segurança do trabalho|\bsst\b", fold_lower), "occupational safety scope missing"
    assert "solicitar proposta" in fold_lower
    assert 'href="#contato"' in fold
    assert 'href="/servicos/"' in fold
    assert "credenciais e limites" not in fold_lower
    assert "54.055" not in html and "4,48 mi" not in html


def test_home_decision_fold_hierarchy():
    """Corporate fold leads with technical decisions and a direct proposal path."""
    html = HOME.read_text(encoding="utf-8")
    hero = re.search(r'<section[^>]*class="hero[\s\S]*?</section>', html)
    assert hero, "hero missing"
    hero_html = hero.group(0)
    h1 = re.search(r'<h1\b[^>]*id="hero-title"[^>]*>([\s\S]*?)</h1>', hero_html)
    assert h1, "hero h1 missing"
    h1_text = re.sub(r"<[^>]+>", " ", h1.group(1)).lower()
    assert all(term in h1_text for term in ("projetos", "laudos", "revisão técnica")), h1_text
    assert re.search(r'class="eyebrow hero-eyebrow"[^>]*>Empresa de engenharia para necessidades públicas e privadas</p>', hero_html)
    assert "data-evidence-selector" not in hero_html
    assert "hero-evidence" not in hero_html
    assert hero_html.count("button-primary") == 1
    assert html.count('name="diagnostico-b2g"') == 1
    assert html.count('id="formulario-contato"') == 1
    assert 'id="como-conduzimos"' in html and 'id="contextos"' in html
    assert html.find('id="servicos-complementares"') < html.find('id="como-conduzimos"')
    assert html.find('id="contextos"') < html.find('id="solicitar-proposta"')
    # A scope description names the work and its use. It must not imply a
    # client project or present an elementary teaching calculation as proof.
    # The panel follows the opening directly; nothing may come between them.
    guide = re.search(r'<section[^>]*class="hero[\s\S]*?</section>\s*(<div class="home-guia">[\s\S]*?</figure>)', html)
    assert guide, "decision panel must follow the opening"
    panel = re.search(r'<figure class="home-opening__figure"[^>]*data-content-kind="service-scope"[^>]*>[\s\S]*?</figure>', guide.group(1))
    assert panel, "hero professional scope missing"
    panel_html = panel.group(0)
    assert 'aria-labelledby="hero-plate-cap"' in panel_html
    assert 'id="hero-plate-cap"' in panel_html
    assert '<h2 class="home-scope__title">' in panel_html
    terms = re.findall(r"<dt(?:\s[^>]*)?>(.*?)</dt>", panel_html, re.S)
    definitions = re.findall(r"<dd(?:\s[^>]*)?>(.*?)</dd>", panel_html, re.S)
    assert len(terms) == len(definitions) == 3, "three engineering criteria are required"
    assert len(set(terms)) == 3 and all(value.strip() for value in definitions)
    text = re.sub(r"<[^>]+>", " ", panel_html).casefold()
    decisions = (
        ("/projetos/", "projeto", ("pranchas", "memórias de cálculo", "fase contratada")),
        ("/servicos/#servico-orcamento", "conferir", ("revisão", "compatibilização", "orçamento")),
        ("/inspecao-diagnostico-edificacoes/", "laudo", ("condição da edificação", "reforma", "recebimento")),
    )
    for title, definition, (href, need, materials) in zip(terms, definitions, decisions):
        assert f'href="{href}"' in title and need in title.casefold()
        assert all(material in definition.casefold() for material in materials), definition
    assert 'href="/entregas/#service-deliveries-title"' in panel_html
    assert not re.search(r"caso real|case de sucesso|portfólio|economia comprovada|exemplo demonstrativo|banheiro|6,84", text)
    assert "/casos/" not in panel_html and "home-quantitativo-r01.svg" not in panel_html
    assert 'href="/projetos/"' in panel_html
    assert (ROOT / "projetos" / "index.html").is_file()


def test_form_qualification_minimal():
    html = HOME.read_text(encoding="utf-8")
    for field in ("nome", "empresa", "email", "telefone", "estagio", "urgencia", "consentimento"):
        assert f'name="{field}"' in html, f"missing form field {field}"
    # email and whatsapp are alternative contact paths (not both hard-required in markup)
    assert 'id="email"' in html and "required" not in re.search(r'id="email"[^>]*>', html).group(0)
    # Corporate lead pipeline: AJAX to Netlify Function (not Netlify Forms)
    assert "data-form-multistep" in html
    assert 'name="empresa-site"' in html  # honeypot secondary layer
    assert "data-netlify" not in html and " netlify" not in html


def test_prefers_reduced_motion_declared():
    css = (ROOT / "styles.css").read_text(encoding="utf-8")
    assert "prefers-reduced-motion" in css
    assert "prefers-reduced-data" in css
    # Functional text floor: hero proof and mono labels ≥14px (.875rem)
    assert "font-size:.875rem" in css or "font-size: .875rem" in css or "font-size:0.875rem" in css


def test_operating_flow_has_sitewide_fallback():
    """The visitor flow must not regress to raw browser bullets on stale offer CSS."""
    css = (ROOT / "styles.css").read_text(encoding="utf-8")
    offers_css = (ROOT / "styles-offers.css").read_text(encoding="utf-8")
    html = (ROOT / "diretoria-b2g" / "index.html").read_text(encoding="utf-8")
    assert ".operating-flow{" in css
    assert ".operating-flow{display:grid;gap:0;margin:0;padding:0;list-style:none}" in css
    assert "#operating-system-title{scroll-margin-top:" in css
    assert ".operating-flow" not in offers_css
    assert '<ol class="operating-flow"' in html


def test_mobile_home_keeps_institutional_narrative_visible():
    home_css = (ROOT / "assets" / "home-10x.css").read_text(encoding="utf-8")
    html = HOME.read_text(encoding="utf-8")
    for cls in ("home-conduction", "home-evidence", "home-contexts", "home-services", "home-company", "home-proposal"):
        assert f'class="section {cls}"' in html
        assert not re.search(rf"\.{cls}[^{{]*\{{[^}}]*display\s*:\s*none", home_css)
    assert "@media (max-width:620px)" in home_css
    assert ".home-evidence__grid article" in home_css
    assert ".home-conduction__flow" in home_css


def test_css_modules_are_concatenated_without_a_framework():
    css = (ROOT / "styles.css").read_text(encoding="utf-8")
    manifest = json.loads((ROOT / "css" / "manifest.json").read_text(encoding="utf-8"))
    assert "BEGIN css-modules:cfg10x-12" in css
    assert "END css-modules:cfg10x-12" in css
    assert manifest.get("framework") in (None, "")
    lowered = css.lower()
    for forbidden in ("@tailwind", "tailwindcss", "bootstrap.min", "cdn.jsdelivr.net/npm/bootstrap"):
        assert forbidden not in lowered, forbidden
    from scripts.site.build_css import assemble, load_manifest, module_blob

    assembled = assemble(css, module_blob(load_manifest()))
    assert assembled == css, "styles.css is stale; run python3 scripts/site/build_css.py"


def test_type_floor_parser_fails_historical_prova_collapse():
    """The 9.76px prova/disclaimer collapse must be detected on a real CSS snippet."""
    from scripts.site.css_type_floor import critical_font_violations

    fixture = (
        ROOT / "scripts" / "site" / "fixtures" / "type-floor" / "historical-prova-collapse.css"
    ).read_text(encoding="utf-8")
    bad = critical_font_violations(fixture)
    assert bad, "parser missed the historical 9.76px prova collapse"
    assert min(item["px"] for item in bad) < 12.8
    assert any(".61rem" in item["value"] for item in bad)


def test_shipped_css_respects_type_floor():
    from scripts.site.css_type_floor import critical_font_violations, public_css_paths

    for path in public_css_paths(ROOT):
        bad = critical_font_violations(path.read_text(encoding="utf-8"))
        assert not bad, f"{path.relative_to(ROOT)}: {bad[:4]}"


def test_layout_contracts_ship_on_cascade():
    css = (ROOT / "styles.css").read_text(encoding="utf-8")
    from scripts.site.build_css import strip_comments

    manifest = json.loads((ROOT / "css" / "manifest.json").read_text(encoding="utf-8"))
    assert "module:css/" not in css, "author comments must not survive the build"
    begin = css.index("BEGIN css-modules:cfg10x-12")
    end = css.index("END css-modules:cfg10x-12")
    spliced = css[begin:end]
    assert manifest["modules"], "css/manifest.json declares no module"
    for rel in manifest["modules"]:
        body = strip_comments((ROOT / rel).read_text(encoding="utf-8")).strip()
        assert body, rel
        assert body in spliced, rel
    for needle in (
        ".hero-proof li",
        ".table-wrap,.report-table-wrap{display:block;width:100%;max-width:100%;min-width:0;overflow-x:auto",
        ".report-disclaimer .case-badge{flex:1 1 100%}",
        "min-height:var(--touch-min)",
        "overflow-wrap:anywhere",
    ):
        assert needle in css, needle


def test_functional_type_floor_in_css():
    """Functional type stays at least 14px, except the intentionally compact footer."""
    css = (ROOT / "styles.css").read_text(encoding="utf-8")
    # Selectors that must stay ≥.875rem on commercial surfaces
    for pattern in (
        r"\.field label\{[^}]*font-size:\.(?:[0-7][0-9]?|8[0-6])rem",
        r"\.consent\{[^}]*font-size:\.(?:[0-7][0-9]?|8[0-6])rem",
        r"\.offer-label\{[^}]*font-size:\.(?:[0-7][0-9]?|8[0-6])rem",
        r"\.offer-dominant \.offer-label\{[^}]*font-size:\.(?:[0-7][0-9]?|8[0-6])rem",
        r"\.breadcrumbs ol\{[^}]*font-size:\.(?:[0-7][0-9]?|8[0-6])rem",
        r"\.profile-list li\{[^}]*font-size:\.(?:[0-7][0-9]?|8[0-6])rem",
        r"\.related-card span\{[^}]*font-size:\.(?:[0-7][0-9]?|8[0-6])rem",
        r"\.related-card small\{[^}]*font-size:\.(?:[0-7][0-9]?|8[0-6])rem",
        r"\.service-number\{[^}]*font-size:\.(?:[0-7][0-9]?|8[0-6])rem",
        r"\.deliverables-list span\{[^}]*font-size:\.(?:[0-7][0-9]?|8[0-6])rem",
    ):
        assert not re.search(pattern, css), f"sub-14px functional type: {pattern}"
    assert re.search(r"\.field label\{[^}]*font-size:\.875rem", css)
    assert re.search(r"\.consent\{[^}]*font-size:\.875rem", css)
    compact = re.sub(r"\s+", "", css)
    assert ".site-footer.footer-links,.site-footer.footer-linksstrong,.site-footer.footer-linksa,.site-footer.footer-authoritya,.site-footer.footer-bottom>a{font-size:.8125rem}" in compact
    assert ".site-footer.footer-bottom{font-size:.8rem" in compact
    assert re.search(r"\.breadcrumbs ol\{[^}]*font-size:\.875rem", css)
    # 2026-09-17 (SALTO-INSTITUCIONAL-02): .profile-list deixou de existir (a
    # pagina do responsavel usa credential-list/conduct regrados); a regra morta
    # foi podada junto com o seletor, e o piso de 14px continua coberto pelos
    # padroes negativos acima.
    assert re.search(r"\.related-card span\{[^}]*font-size:\.875rem", css)


def _css_rule_bodies(css: str, selector: str) -> list[str]:
    """Extract declaration blocks for a minified/plain CSS selector from live styles.css."""
    sel = r"\s+".join(re.escape(part) for part in selector.split())
    return re.findall(
        rf"(?<![A-Za-z0-9_.*#:>+\s\[\]=\"'-]){sel}\s*\{{([^}}]*)\}}",
        css,
    )


def _declares_height_auto(body: str) -> bool:
    return bool(re.search(r"(?<![\w-])height\s*:\s*auto\b", body, re.I))


def test_img_rules_declare_height_auto():
    """width:100% + HTML height=630 squashes 1200x630 covers unless height:auto is set."""
    css = (ROOT / "styles.css").read_text(encoding="utf-8")
    global_img = _css_rule_bodies(css, "img")
    assert global_img, "global img { ... } rule missing in styles.css"
    assert any(_declares_height_auto(body) for body in global_img), (
        "global img rule must set height:auto so intrinsic aspect ratio is preserved"
    )
    cover_img = _css_rule_bodies(css, ".article-cover img")
    assert cover_img, ".article-cover img { ... } rule missing in styles.css"
    for i, body in enumerate(cover_img):
        assert _declares_height_auto(body), (
            f".article-cover img rule #{i} must set height:auto; got {body!r}"
        )


def _meta_properties(html: str) -> dict[str, str]:
    properties: dict[str, str] = {}
    for tag in re.findall(r"<meta\b[^>]*>", html, re.I):
        attrs = {
            key.lower(): value
            for key, _quote, value in re.findall(
                r"([:\w-]+)\s*=\s*([\"'])(.*?)\2", tag, re.I | re.S
            )
        }
        prop = attrs.get("property", "").lower()
        if prop:
            properties[prop] = attrs.get("content", "")
    return properties


# Rotas recompostas na direcao editorial "prancha e percurso"
# (CONFENGE-SALTO-INSTITUCIONAL-01, 2026-09-17, ramo isolado, dono: fundador).
# Route-exact, nunca glob: uma rota entra aqui quando a sua composicao foi
# recomposta e recapturada com motivo; a presenca de uma classe no HTML nao
# basta para sair de um congelamento.
EDITORIAL_RECOMPOSED_ROUTES = frozenset({
    "medicoes-glosas-obras-publicas/index.html",
    # 2026-09-17 (SALTO-INSTITUCIONAL-02, lote B): the five remaining B2G
    # pillars follow the same editorial composition as the pilot pillar.
    "aditivos-obras-publicas/index.html",
    "auditoria-orcamento-licitacao/index.html",
    "diagnostico-b2g-360/index.html",
    "diagnostico-pre-licitacao/index.html",
    "reequilibrio-obras-publicas/index.html",
    # 2026-09-17 (SALTO-INSTITUCIONAL-02, lote B, onda 2): the three
    # safe-execution pillars open with the same editorial composition. Their
    # first fold stays a `header.content-hero` (the safe-execution contract in
    # tests/bofu_dominance/safe_execution pins that element), so `svc-open`
    # is carried as a second class token on the header, not as a bare class.
    "acompanhamento-contratos-obras/index.html",
    "atrasos-prorrogacao-obras-publicas/index.html",
    "defesa-tecnica-contratos-publicos/index.html",
})

SVC_OPEN_RE = re.compile(r'class="[^"]*\bsvc-open\b[^"]*"')


def _opens_with_svc_open(html: str) -> bool:
    """True when the page opens with the editorial `svc-open` composition.

    The class may be alone (`section.svc-open`, the pilot) or combined with the
    shell the route's own contract pins (`header.content-hero.svc-open` on the
    safe-execution pillars); what matters is the rendered opening, not the
    literal attribute value.
    """
    return bool(SVC_OPEN_RE.search(html))


def test_raster_title_covers_are_og_only_outside_frozen_bofu_routes():
    """Remove redundant inline cards without bypassing the #128/#226 freeze."""
    frozen_bofu = _capture_unfrozen({
        "aditivos-obras-publicas/index.html",
        "auditoria-orcamento-licitacao/index.html",
        "diagnostico-b2g-360/index.html",
        "diagnostico-pre-licitacao/index.html",
        "medicoes-glosas-obras-publicas/index.html",
        "reequilibrio-obras-publicas/index.html",
    })
    candidates: list[Path] = []
    frozen_candidates: set[str] = set()
    for path in ROOT.rglob("index.html"):
        relative_parts = path.relative_to(ROOT).parts
        if any(
            part in {".git", ".claude", ".worktrees", "_site", "node_modules"}
            for part in relative_parts
        ):
            continue
        html = path.read_text(encoding="utf-8")
        meta = _meta_properties(html)
        og_image = meta.get("og:image", "")
        if not og_image.startswith(
            (
                "https://confenge.com.br/assets/conteudos/",
                "https://confenge.com.br/assets/clusters/",
            )
        ):
            continue
        candidates.append(path)
        relative_asset = og_image.removeprefix("https://confenge.com.br/")
        assert (ROOT / relative_asset).exists(), f"{path.relative_to(ROOT)}: missing OG asset"
        assert meta.get("og:image:width") == "1200", path.relative_to(ROOT)
        assert meta.get("og:image:height") == "630", path.relative_to(ROOT)
        relative = path.relative_to(ROOT).as_posix()
        figures = re.findall(
            r"<figure\b[^>]*class=[\"'][^\"']*\barticle-cover\b[^\"']*[\"'][^>]*>"
            r"[\s\S]*?</figure>",
            html,
            re.I,
        )
        # 2026-09-17 (salto institucional): a route recomposed in the editorial
        # direction opens with `.svc-open` and carries a technical plate; the
        # rasterised title card is OG-only there too, on frozen and unfrozen
        # routes alike (the inventory classed assets/clusters/*.jpg as
        # unsuitable for the page body).
        recomposed = relative in EDITORIAL_RECOMPOSED_ROUTES and _opens_with_svc_open(html)
        if relative in frozen_bofu and recomposed:
            frozen_candidates.add(relative)
            assert not figures, f"{relative}: recomposed pillar keeps the title card OG-only"
        elif relative in frozen_bofu:
            frozen_candidates.add(relative)
            assert len(figures) == 1, f"{relative}: frozen cover changed"
            image = re.search(r"<img\b[^>]*>", figures[0], re.I)
            assert image, f"{relative}: frozen cover image missing"
            attrs = {
                key.lower(): value
                for key, _quote, value in re.findall(
                    r"([:\w-]+)\s*=\s*([\"'])(.*?)\2", image.group(0), re.I | re.S
                )
            }
            assert attrs.get("src") == "/" + relative_asset, relative
            assert attrs.get("width") == "1200", relative
            assert attrs.get("height") == "630", relative
        else:
            assert not figures, f"{relative}: redundant raster title card must be OG-only"
            hero = re.search(
                r"<header\b[^>]*class=[\"'][^\"']*\bcontent-hero\b[^\"']*[\"']",
                html,
                re.I,
            )
            assert recomposed or (hero and "article-hero" in hero.group(0)), (
                f"{relative}: coverless route must reuse the one-column article hero"
            )

    neutral_social_card_routes = frozenset({
        "conteudos/orcamento-incompleto-edital-obra-publica/index.html",
        "conteudos/fiscal-mandou-executar-sem-aditivo/index.html",
        "conteudos/defesa-processo-sancionador-contrato-publico/index.html",
    })
    candidate_routes = {path.relative_to(ROOT).as_posix() for path in candidates}
    for relative in neutral_social_card_routes:
        html = (ROOT / relative).read_text(encoding="utf-8")
        assert _meta_properties(html).get("og:image") == (
            "https://confenge.com.br/assets/og-confenge.jpg"
        ), relative
    assert candidate_routes.isdisjoint(neutral_social_card_routes)

    representative = {
        ROOT / "conteudos" / "documentos-reequilibrio-obra-publica" / "index.html",
        ROOT / "acompanhamento-contratos-obras" / "index.html",
    }
    assert representative <= set(candidates)
    assert len(candidates) + len(neutral_social_card_routes) == 128, (
        "expected 128 audited routes split between title covers and the three "
        f"neutral #941 cards, got {len(candidates)} + {len(neutral_social_card_routes)}"
    )
    assert frozen_candidates == frozen_bofu - {"diagnostico-b2g-360/index.html"}


def _img_attributes(tag: str) -> dict[str, str]:
    return {
        key.lower(): value
        for key, _quote, value in re.findall(
            r"([:\w-]+)\s*=\s*([\"'])(.*?)\2", tag, re.I | re.S
        )
    }


def _ratio_drift(width: int, height: int, reference_width: int, reference_height: int) -> float:
    ratio = width / height
    reference = reference_width / reference_height
    return abs(ratio - reference) / reference


def test_home_header_footer_asset_budget():
    """Home must not declare 800px logos for a ~190–224px box; footer logo is lazy."""
    html = HOME.read_text(encoding="utf-8")
    header = re.search(
        r'<a\b[^>]*class="[^"]*\bbrand\b[^"]*"[^>]*>\s*<img\b([^>]+)>',
        html,
        re.I,
    )
    assert header, "home header .brand img missing"
    attrs = header.group(1)
    header_attrs = _img_attributes(attrs)
    assert header_attrs.get("src") == "/assets/logo-confenge-500-f8a83f6d.png"
    assert (header_attrs.get("width"), header_attrs.get("height")) == ("224", "58")
    footer = re.search(
        r'<div\b[^>]*class="[^"]*\bfooter-brand\b[^"]*"[^>]*>\s*<img\b([^>]+)>',
        html,
        re.I,
    )
    assert footer, "home footer-brand img missing"
    fattrs = footer.group(1)
    footer_attrs = _img_attributes(fattrs)
    assert footer_attrs.get("src") == "/assets/logo-confenge-white-500-1677038e.png"
    assert (footer_attrs.get("width"), footer_attrs.get("height")) == ("224", "58")
    assert re.search(r'\bloading="lazy"', fattrs, re.I), "footer logo must be loading=lazy"
    assert re.search(r'\bdecoding="async"', fattrs, re.I), "footer logo should decode async"
    script = re.search(r"<script\b[^>]*src=\"[^\"]*script\.js[^\"]*\"[^>]*>", html, re.I)
    assert script, "home script.js tag missing"
    assert re.search(r"\bdefer\b", script.group(0), re.I), "home script.js must use defer"
    js = (ROOT / "script.js").read_text(encoding="utf-8")
    analytics_js = (ROOT / "js" / "modules" / "analytics.js").read_text(encoding="utf-8")
    nav_js = (ROOT / "js" / "modules" / "nav.js").read_text(encoding="utf-8")
    assert "requestIdleCallback" in js, "non-critical init must use requestIdleCallback"
    delay = re.search(r"ANALYTICS_FLUSH_DELAY_MS\s*=\s*(\d+)", analytics_js)
    assert delay and int(delay.group(1)) >= 5000, (
        "background analytics flush must stay outside the critical loading window"
    )
    assert "if (reveals.length) scheduleIdle" in nav_js, (
        "do not schedule decorative reveal work on pages without reveal elements"
    )


class _MainScriptCollector(HTMLParser):
    """Collect the real /script.js tag and its boolean defer attribute."""

    def __init__(self) -> None:
        super().__init__()
        self.tags: list[tuple[str, bool]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "script":
            return
        normalized = {key.lower(): value for key, value in attrs}
        src = (normalized.get("src") or "").split("?", 1)[0].split("#", 1)[0]
        if src != "/script.js":
            return
        self.tags.append((self.get_starttag_text() or "<script>", "defer" in normalized))


def _main_script_tags(html: str) -> list[tuple[str, bool]]:
    parser = _MainScriptCollector()
    parser.feed(html)
    return parser.tags


def test_shipped_pages_defer_the_main_script():
    """#299: the render-blocking half of the home asset budget, checked sitewide.

    test_home_header_footer_asset_budget only looks at index.html. The logo half of
    that budget is already sitewide (test_shipped_pages_use_versioned_proportional_logos),
    but nothing checked that every other shipped page also loads script.js with defer.
    Scope is derived from the pages that reference the script, so a new page is covered
    without editing this list.
    """
    skip = {
        ".claude",
        ".git",
        ".worktrees",
        "node_modules",
        "_site",
        "docs",
        "scripts",
        "tests",
        "netlify",
        "seo",
        "data",
        "supabase",
    }
    offenders: list[str] = []
    tags = 0

    assert _main_script_tags('<script defer src="/script.js?v=1"></script>')
    assert _main_script_tags('<script data-defer src="/script.js"></script>') == [
        ('<script data-defer src="/script.js">', False)
    ]
    assert not _main_script_tags('<script defer src="/foo-script.js"></script>')

    for path in sorted(ROOT.rglob("*.html")):
        relative = path.relative_to(ROOT)
        if any(part in skip for part in relative.parts):
            continue
        html = path.read_text(encoding="utf-8", errors="replace")
        for tag, has_defer in _main_script_tags(html):
            tags += 1
            if not has_defer:
                offenders.append(f"{relative}: script.js without defer: {tag}")
    assert tags > 100, f"expected the whole shipped chrome, scanned only {tags} script tags"
    assert not offenders, "render-blocking script.js:\n" + "\n".join(offenders[:20])


def _png_size(path: Path) -> tuple[int, int]:
    """Intrinsic size straight from IHDR, no image library needed."""
    raw = path.read_bytes()
    assert raw[:8] == b"\x89PNG\r\n\x1a\n", f"{path.name} is not a PNG"
    assert raw[12:16] == b"IHDR", f"{path.name} has no leading IHDR"
    width = int.from_bytes(raw[16:20], "big")
    height = int.from_bytes(raw[20:24], "big")
    return width, height


def test_brand_logo_assets_fit_their_render_box():
    """#185: shipping 800px logos for a 224/236px box wasted ~78% of the bytes.

    The widest render is the footer at 236 CSS px, so 500 px still covers a 2x
    device pixel ratio. Both files must also stay small enough that the header
    logo never competes with the LCP element for bandwidth.
    """
    css = (ROOT / "styles.css").read_text(encoding="utf-8")
    boxes = [int(m) for m in re.findall(r"\.(?:footer-)?brand(?:\s*,\s*\.brand)?\s*img\s*\{[^}]*?width:\s*(\d+)px", css)]
    boxes += [int(m) for m in re.findall(r"\.brand\s*\{[^}]*?width:\s*(\d+)px", css)]
    assert boxes, "no CSS render box found for the brand logo"
    widest = max(boxes)
    assert widest <= 236, f"brand logo render box grew to {widest}px; revisit the asset budget"
    from scripts.site.optimize_brand_logos import optimize, versioned_asset_path

    masters = {
        "assets/logo-confenge.png": "e6af0125c73edd476cff82ab4ea1de3e459fbdbde63b886f6c55f8a93531505b",
        "assets/logo-confenge-white.png": "e6bb135d070993411cb46adce88747187f3decd2f85f23e9899a9c89e97e7586",
    }
    for relative, expected_sha256 in masters.items():
        source = ROOT / relative
        source_bytes = source.read_bytes()
        assert hashlib.sha256(source_bytes).hexdigest() == expected_sha256, (
            f"{relative} backs frozen immutable URLs and must remain byte-identical"
        )
        source_width, source_height = _png_size(source)
        assert (source_width, source_height) == (800, 208), relative

        payload = optimize(source)
        versioned_relative = versioned_asset_path(relative, payload)
        versioned = ROOT / versioned_relative
        assert versioned.exists(), f"missing generated asset {versioned_relative}"
        assert versioned.read_bytes() == payload, (
            f"{versioned_relative} is stale; rerun optimize_brand_logos.py --write"
        )
        width, height = _png_size(versioned)
        assert (width, height) == (500, 130), versioned_relative
        assert width >= widest * 2, f"{versioned_relative} no longer covers 2x DPR"
        assert width <= round(widest * 2.2), (
            f"{versioned_relative} is {width}px wide for a {widest}px box"
        )
        assert versioned.stat().st_size <= 16 * 1024, (
            f"{versioned_relative} exceeds the 16KiB budget"
        )
        assert width * source_height == height * source_width, (
            f"{versioned_relative} changed the master aspect ratio"
        )
        assert _ratio_drift(width, height, 224, 58) < 0.02, (
            f"{versioned_relative} drifted from the declared 224x58 render box"
        )


def test_shipped_pages_use_versioned_proportional_logos():
    """Every mutable page uses the content-addressed payload; frozen pages stay exact."""
    from scripts.bofu_dominance.frozen_specs.constants import FORBIDDEN_RELATIVE_PATHS

    # Pillars released by the founder's capture decision (2026-09-16) carry the
    # canonical lockup like every other route; the legacy 800x208 raster is
    # tolerated only on pages that are still shell-frozen.
    frozen = _capture_unfrozen({rel for rel in FORBIDDEN_RELATIVE_PATHS if rel.endswith(".html")})
    skip = {
        ".claude",
        ".git",
        ".worktrees",
        "node_modules",
        "_site",
        "docs",
        "scripts",
        "tests",
        "netlify",
        "seo",
        "data",
        "supabase",
    }
    offenders: list[str] = []
    frozen_seen: set[str] = set()
    pages = 0
    for path in sorted(ROOT.rglob("*.html")):
        relative = path.relative_to(ROOT)
        relative_string = relative.as_posix()
        if any(part in skip for part in relative.parts):
            continue
        html = path.read_text(encoding="utf-8", errors="replace")
        if "logo-confenge" not in html:
            continue
        pages += 1
        for tag in re.findall(r"<img\b[^>]*>", html, re.I):
            if "logo-confenge" not in tag:
                continue
            attrs = _img_attributes(tag)
            src = attrs.get("src", "")
            white = "logo-confenge-white" in src
            if relative_string in frozen:
                frozen_seen.add(relative_string)
                expected = (
                    "/assets/logo-confenge-white.png"
                    if white
                    else "/assets/logo-confenge.png"
                )
                if src != expected or (attrs.get("width"), attrs.get("height")) != ("800", "208"):
                    offenders.append(f"{relative}: frozen logo changed: {tag}")
                continue

            expected = (
                "/assets/logo-confenge-white-500-1677038e.png"
                if white
                else "/assets/logo-confenge-500-f8a83f6d.png"
            )
            if src != expected:
                offenders.append(f"{relative}: non-versioned logo URL: {tag}")
                continue
            if (attrs.get("width"), attrs.get("height")) != ("224", "58"):
                offenders.append(f"{relative}: logo must declare 224x58: {tag}")
                continue
            if _ratio_drift(224, 58, 500, 130) >= 0.02:
                offenders.append(f"{relative}: logo declaration is not proportional: {tag}")
            if white and attrs.get("loading", "").lower() != "lazy":
                offenders.append(f"{relative}: footer logo is not lazy")
            if white and attrs.get("decoding", "").lower() != "async":
                offenders.append(f"{relative}: footer logo does not decode async")
    assert pages > 100, f"expected the whole shipped chrome, scanned only {pages} pages"
    assert frozen_seen == frozen, f"frozen logo pages missing from scan: {frozen - frozen_seen}"
    assert not offenders, "invalid brand logos:\n" + "\n".join(offenders[:20])


def test_logo_templates_match_the_shipped_markup():
    """Generated chrome must keep the content-addressed, proportional markup."""
    for relative in (
        "scripts/pseo/html_shell.py",
        "scripts/market_answers/render.py",
        "scripts/offers/render.cjs",
        "scripts/site/inbound_first_remediate.py",
    ):
        source = (ROOT / relative).read_text(encoding="utf-8")
        tags = [
            tag
            for tag in re.findall(r"<img\b[^>]*>", source, re.I)
            if "logo-confenge" in tag
        ]
        assert tags, f"{relative} has no brand image template"
        for tag in tags:
            if "logo-confenge" not in tag:
                continue
            attrs = _img_attributes(tag)
            white = "logo-confenge-white" in attrs.get("src", "")
            expected = (
                "/assets/logo-confenge-white-500-1677038e.png"
                if white
                else "/assets/logo-confenge-500-f8a83f6d.png"
            )
            assert attrs.get("src") == expected, f"{relative} emits {tag}"
            assert (attrs.get("width"), attrs.get("height")) == ("224", "58"), (
                f"{relative} emits non-proportional dimensions: {tag}"
            )
            assert _ratio_drift(224, 58, 500, 130) < 0.02
            if white:
                assert attrs.get("loading", "").lower() == "lazy", relative
                assert attrs.get("decoding", "").lower() == "async", relative


def test_home_defers_below_fold_layout_work():
    """#185: the long home must not fully lay out every section at startup."""
    css = (ROOT / "styles.css").read_text(encoding="utf-8")
    compact = re.sub(r"\s+", "", css)
    selector = 'body[data-content-cluster="home"]main>section:not(.hero)'
    assert selector in compact, "home below-fold containment selector missing"
    rule = compact.split(selector, 1)[1].split("}", 1)[0]
    assert "content-visibility:auto" in rule
    assert "contain-intrinsic-size:auto900px" in rule


def test_accessibility_label_gate_rejects_id_only_fields():
    """An id makes a field addressable; it does not give it an accessible name."""
    from scripts.site.audit_accessibility import has_accessible_label

    assert not has_accessible_label("<form></form>", "email")
    assert not has_accessible_label('<input id="email" type="email">', "email")
    assert has_accessible_label(
        '<label for="email">E-mail</label><input id="email" type="email">',
        "email",
    )
    assert has_accessible_label('<input id="email" aria-label="E-mail" type="email">', "email")
    assert has_accessible_label('<label>E-mail <input name="email" type="email"></label>', "email")


def test_canonical_palette_keeps_aa_contrast_margin():
    """Token pairings stay at least 0.5:1 above normal-text WCAG AA."""
    from scripts.site.audit_accessibility import (
        AA_CONTRAST_WITH_MARGIN,
        contrast_contract,
        contrast_ratio,
    )

    failures, evidence = contrast_contract(ROOT)
    assert not failures, failures
    assert len(evidence) >= 7, evidence
    assert AA_CONTRAST_WITH_MARGIN == 5.0
    assert contrast_ratio("#777777", "#ffffff") < AA_CONTRAST_WITH_MARGIN


def _srgb_channel(value: float) -> float:
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def _hex_to_rgb(color: str) -> tuple[float, float, float]:
    raw = color.strip().lstrip("#")
    assert len(raw) == 6, color
    return tuple(int(raw[i : i + 2], 16) / 255.0 for i in (0, 2, 4))


def _relative_luminance(color: str) -> float:
    r, g, b = _hex_to_rgb(color)
    return 0.2126 * _srgb_channel(r) + 0.7152 * _srgb_channel(g) + 0.0722 * _srgb_channel(b)


def _contrast_ratio(fg: str, bg: str) -> float:
    l1, l2 = _relative_luminance(fg), _relative_luminance(bg)
    lighter, darker = (l1, l2) if l1 >= l2 else (l2, l1)
    return (lighter + 0.05) / (darker + 0.05)


def test_pillar_evidence_contrast_on_navy():
    """Count/note must beat .pillar-overview p{color:muted} and stay ≥4.5:1 on #071a31."""
    css = (ROOT / "styles.css").read_text(encoding="utf-8")
    bg = "#071a31"
    selectors = (
        r"\.pillar-evidence\s+(?:p\.)?pillar-evidence-count",
        r"\.pillar-evidence\s+p\.pillar-evidence-count",
        r"\.pillar-evidence\s+(?:p\.)?pillar-evidence-note",
        r"\.pillar-evidence\s+p\.pillar-evidence-note",
    )
    found_count = False
    found_note = False
    for sel in selectors:
        for body in re.findall(rf"{sel}\s*\{{([^}}]*)\}}", css):
            color_m = re.search(r"(?<![\w-])color\s*:\s*(#[0-9a-fA-F]{3,8}|#fff)\b", body)
            assert color_m, f"{sel} missing color in {body!r}"
            color = color_m.group(1)
            if color.lower() == "#fff":
                color = "#ffffff"
            elif len(color) == 4:
                color = "#" + "".join(ch * 2 for ch in color[1:])
            ratio = _contrast_ratio(color, bg)
            assert ratio >= 4.5, f"{sel} {color} on {bg} contrast {ratio:.2f} < 4.5"
            if "count" in sel:
                found_count = True
            if "note" in sel:
                found_note = True
    assert found_count and found_note, "need descendant count and note color rules"
    pillars = [
        ROOT / "acompanhamento-contratos-obras" / "index.html",
        ROOT / "aditivos-obras-publicas" / "index.html",
        ROOT / "atrasos-prorrogacao-obras-publicas" / "index.html",
        ROOT / "auditoria-orcamento-licitacao" / "index.html",
        ROOT / "defesa-tecnica-contratos-publicos" / "index.html",
        ROOT / "diagnostico-pre-licitacao" / "index.html",
        ROOT / "medicoes-glosas-obras-publicas" / "index.html",
        ROOT / "reequilibrio-obras-publicas" / "index.html",
    ]
    assert len(pillars) == 8
    for path in pillars:
        html = path.read_text(encoding="utf-8")
        # A pillar recomposed in the editorial direction (2026-09-17) states its
        # evidence in the opening chain and the plate instead of the navy card.
        recomposed = path.relative_to(ROOT).as_posix() in EDITORIAL_RECOMPOSED_ROUTES
        assert 'class="pillar-evidence"' in html or (recomposed and _opens_with_svc_open(html)), (
            f"{path.relative_to(ROOT)} missing pillar-evidence"
        )


def test_offer_context_component_css():
    """Offer framing is its own component; .hero-proof stays a credential list."""
    css = (ROOT / "styles.css").read_text(encoding="utf-8")
    compact = re.sub(r"\s+", "", css)
    assert ".offer-context{" in compact
    assert ".offer-context-item{" in compact
    assert ".offer-contextdt{" in compact
    assert ".offer-contextdd{" in compact
    assert "repeat(3,minmax(0,1fr))" in compact
    # dt is .875rem (14px), not .75rem, to keep functional text ≥ 14px.
    assert re.search(r"\.offer-context dt\{[^}]*font-size:\.875rem", css)
    assert re.search(r"\.offer-context dd\{[^}]*font-size:1rem", css)
    assert re.search(r"\.offer-context dd\{[^}]*margin-inline-start:0", css)
    assert "decimal-leading-zero" in css
    assert "counter-reset:offer-ctx" in compact
    # Four items stay a 3-column band + conclusion strip — not an automatic 2×2.
    assert not re.search(
        r"\.offer-context:has\(>\s*\.offer-context-item:nth-child\(4\)\)\{[^}]*repeat\(2,",
        css,
    )
    assert ".hero-proofli{" in compact or re.search(r"\.hero-proof li\{", css)
    for path in (
        ROOT / "diretoria-b2g" / "index.html",
        ROOT / "diagnostico-b2g-expansao" / "index.html",
        ROOT / "bid-room-licitacoes-obras" / "index.html",
        ROOT / "acompanhamento-contratos-obras" / "index.html",
        ROOT / "defesa-margem-contratos-publicos" / "index.html",
        ROOT / "defesa-tecnica-contratos-publicos" / "index.html",
        ROOT / "atrasos-prorrogacao-obras-publicas" / "index.html",
    ):
        html = path.read_text(encoding="utf-8")
        assert 'class="offer-context"' in html, f"{path.relative_to(ROOT)} missing offer-context"
        assert not re.search(r"<dl\b[^>]*\bhero-proof\b", html), f"{path.relative_to(ROOT)} still has dl.hero-proof"
        assert "<dt>O que resolvemos</dt>" in html, f"{path.relative_to(ROOT)} missing visitor label"
        assert "<dt>Para quem é</dt>" in html, f"{path.relative_to(ROOT)} missing visitor label"
        assert "<dt>Quando faz sentido</dt>" in html, f"{path.relative_to(ROOT)} missing visitor label"


def test_thankyou_specialist_cta_family():
    for name in ("obrigado.html", "obrigado-contrato.html", "obrigado-edital.html", "obrigado-operacao.html"):
        path = ROOT / name
        assert path.exists(), name
        text = path.read_text(encoding="utf-8")
        assert "data-lead-success" in text
        assert "wa.me" in text
        assert "Prazo" in text or "prazo" in text
    specialist = (ROOT / "especialista" / "tiago-jun-sasaki" / "index.html").read_text(encoding="utf-8")
    # 2026-10-03. A campanha institucional adota a proposta como ação comercial
    # reconhecível. O perfil preserva o caminho real de atendimento e deixa de
    # nomear a etapa interna de triagem como produto para o visitante.
    assert "Solicitar proposta" in specialist
    assert 'href="/triagem-tecnica/"' in specialist
    lower = specialist.lower()
    assert "analisar meu cenário" not in lower
    assert "apresentar uma demanda" not in lower

# --- WCAG 2.2 1.4.11 focus indicator gate (issue #506) --------------------

MIN_NON_TEXT_CONTRAST = 3.0

# The sheets that carried a bespoke ring when #506 was opened. Kept as a floor
# so a discovery bug that matches nothing cannot turn the gate into a no-op.
FOCUS_CSS_FLOOR = (
    "styles.css",
    "styles-tokens.css",
    "styles-tools.css",
    "styles-offers.css",
    "css/contracts.css",
    "css/type-floor.css",
    "assets/report-capture.css",
    "assets/eight-offer-contract.css",
    "entregas/styles.css",
)

# `scripts/` holds fixtures and tooling, not shipped CSS: a fixture exists to
# carry a broken value on purpose, so scanning it would fail the gate for the
# wrong reason.
FOCUS_CSS_SKIP_PARTS = {".git", ".claude", ".worktrees", "_site", "node_modules", "scripts"}


def focus_css_surface(root: Path | None = None, *, source_tree: bool = True) -> tuple[str, ...]:
    """Every stylesheet the public surface ships, discovered rather than listed.

    A hardcoded list only holds the sheets that were already wrong. Discovery is
    what makes the hundredth stylesheet inherit the measured ring instead of
    reinventing an rgba nobody measured.
    """
    from scripts.site.public_copy_scope import PRIVATE_SOURCE_PREFIXES

    base = ROOT if root is None else root
    found = []
    for path in base.rglob("*.css"):
        relative = path.relative_to(base)
        if source_tree and (
            any(part in FOCUS_CSS_SKIP_PARTS for part in relative.parts)
            or any(relative.parts[:len(prefix)] == prefix for prefix in PRIVATE_SOURCE_PREFIXES)
        ):
            continue
        # A compiled artifact is a physical census: even leaked private files
        # must remain visible to its gate. The exclusions apply only to source.
        found.append(relative.as_posix())
    found.sort()
    missing = [name for name in FOCUS_CSS_FLOOR if name not in found]
    assert not missing, f"focus CSS discovery stopped seeing shipped sheets: {missing}"
    return tuple(found)


def test_focus_css_source_excludes_only_the_exact_private_runtime_prefix():
    import tempfile

    public_paths = set(FOCUS_CSS_FLOOR) | {
        "runtime/styles.css",
        "runtime/science-tools/styles.css",
        "runtime/science-tools/python.css",
        "runtime/science-tools/python-public/styles.css",
        "python/styles.css",
        "ferramentas/runtime/science-tools/python/styles.css",
    }
    private = "runtime/science-tools/python/lib/vendor/styles.css"
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        for relative in public_paths | {private}:
            path = root / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("a:focus{outline:1px solid #f00}", encoding="utf-8")
        assert set(focus_css_surface(root)) == public_paths
        assert set(focus_css_surface(root, source_tree=False)) == public_paths | {private}

# Every background the focus ring can land on, taken from the token palette.
FOCUS_BACKGROUND_TOKENS = (
    "--white",
    "--soft",
    "--green-100",
    "--line",
    "--green-700",
    "--ink",
    "--navy-800",
    "--navy-900",
    "--navy-950",
)

FOCUS_RING_ALIASES = ("--focus-ring", "--tool-focus")
_HEX_RE = re.compile(r"#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})\b")
_FUNC_COLOR_RE = re.compile(r"\b(?:rgba?|hsla?|color)\s*\(", re.I)
_VAR_RE = re.compile(r"var\(\s*(--[a-z0-9-]+)\s*(?:,([^()]*))?\)", re.I)
_CSS_RULE_RE = re.compile(r"([^{}]+)\{([^{}]*)\}")
_NAMED_SAFE = {
    "transparent", "none", "currentcolor", "inherit", "initial", "unset",
    "solid", "dashed", "dotted", "double", "groove", "ridge", "inset",
    "outset", "hidden", "auto", "thin", "medium", "thick",
}


def _normalise_hex(color: str) -> str:
    raw = color.strip().lstrip("#")
    if len(raw) == 3:
        raw = "".join(ch * 2 for ch in raw)
    return "#" + raw.lower()


def _design_tokens() -> dict[str, str]:
    css = (ROOT / "styles-tokens.css").read_text(encoding="utf-8")
    root = css.split(":root{", 1)[1].split("}", 1)[0]
    tokens: dict[str, str] = {}
    for line in root.split(";"):
        if ":" not in line:
            continue
        name, _, value = line.partition(":")
        name = name.strip()
        if name.startswith("--"):
            tokens[name] = value.strip()
    return tokens


def _resolve_vars(value: str, tokens: dict[str, str], depth: int = 0) -> str:
    """Expand var() references against the token file (fallbacks included)."""
    if depth > 6:
        return value
    def swap(match: re.Match[str]) -> str:
        name = match.group(1)
        fallback = (match.group(2) or "").strip()
        return tokens.get(name, fallback)
    expanded = _VAR_RE.sub(swap, value)
    return expanded if expanded == value else _resolve_vars(expanded, tokens, depth + 1)


def _focus_ring_layers() -> list[str]:
    tokens = _design_tokens()
    ring = _resolve_vars(tokens["--focus-ring"], tokens)
    assert not _FUNC_COLOR_RE.search(ring), (
        f"--focus-ring must not composite over the page background: {ring}"
    )
    layers = [_normalise_hex(hex_) for hex_ in _HEX_RE.findall(ring)]
    assert layers, f"--focus-ring declares no measurable colour: {ring}"
    return layers


def test_focus_ring_token_meets_wcag_non_text_contrast():
    """#506: WCAG 2.2 1.4.11 wants >=3:1 for the focus indicator, on every surface.

    A translucent ring composites with whatever is behind it, so an rgba() value
    cannot be measured once and trusted. The shipped ring is opaque and layered:
    for each surface at least one layer must clear 3:1, and the two layers must
    clear 3:1 against each other so the ring reads as a ring.
    """
    tokens = _design_tokens()
    layers = _focus_ring_layers()
    assert len(layers) >= 2, f"a single-colour ring cannot survive light and dark: {layers}"

    measured: dict[str, float] = {}
    for name in FOCUS_BACKGROUND_TOKENS:
        surface = _normalise_hex(_resolve_vars(tokens[name], tokens))
        best = max(_contrast_ratio(layer, surface) for layer in layers)
        measured[name] = best
        assert best >= MIN_NON_TEXT_CONTRAST, (
            f"focus ring {layers} measures {best:.2f}:1 on {name} ({surface}); "
            f"WCAG 2.2 1.4.11 requires {MIN_NON_TEXT_CONTRAST}:1"
        )

    for first, second in zip(layers, layers[1:]):
        ratio = _contrast_ratio(first, second)
        assert ratio >= MIN_NON_TEXT_CONTRAST, (
            f"ring layers {first}/{second} measure {ratio:.2f}:1 against each other"
        )
    assert min(measured.values()) >= MIN_NON_TEXT_CONTRAST, measured


def _focus_rules(css: str) -> list[tuple[str, str]]:
    return [
        (" ".join(selector.split()), body)
        for selector, body in _CSS_RULE_RE.findall(css)
        if ":focus" in selector
    ]


def _declarations(body: str) -> list[tuple[str, str]]:
    out = []
    for chunk in body.split(";"):
        prop, _, value = chunk.partition(":")
        prop = prop.strip().lower()
        if prop:
            out.append((prop, value.strip()))
    return out


def test_focus_indicators_never_reintroduce_an_unmeasured_ring():
    """The measured token is the only focus ring the public surface may draw.

    ``outline`` and ``box-shadow`` are what paint the indicator. Inside a
    ``:focus`` rule they may only reference the measured token, or be switched
    off (``none``/``transparent``) so a lower-specificity token rule still
    paints. A bespoke colour here is exactly how #506 shipped a 1.69:1 ring, so
    it fails closed instead of being re-measured per surface.
    """
    tokens = _design_tokens()
    offenders: list[str] = []
    for relative in focus_css_surface():
        path = ROOT / relative
        assert path.is_file(), relative
        for selector, body in _focus_rules(path.read_text(encoding="utf-8")):
            for prop, value in _declarations(body):
                if prop not in ("outline", "box-shadow"):
                    continue
                if any(f"var({alias}" in value.replace(" ", "") for alias in FOCUS_RING_ALIASES):
                    continue
                bare = _VAR_RE.sub("", value).strip().lower()
                if _HEX_RE.search(value) or _FUNC_COLOR_RE.search(value):
                    offenders.append(f"{relative}: {selector} {{{prop}:{value}}}")
                    continue
                words = {word for word in re.split(r"[\s,]+", bare) if word and not word[0].isdigit()}
                if words - _NAMED_SAFE:
                    offenders.append(f"{relative}: {selector} {{{prop}:{value}}}")
    assert not offenders, offenders

    tool_focus = _resolve_vars(_design_tokens_of("styles-tools.css")["--tool-focus"], tokens)
    assert tool_focus == _resolve_vars(tokens["--focus-ring"], tokens), (
        f"--tool-focus drifted from the measured ring: {tool_focus}"
    )


def _design_tokens_of(relative: str) -> dict[str, str]:
    css = (ROOT / relative).read_text(encoding="utf-8")
    root = css.split(":root", 1)[1].split("{", 1)[1].split("}", 1)[0]
    tokens: dict[str, str] = {}
    for line in root.split(";"):
        name, _, value = line.partition(":")
        name = name.strip()
        if name.startswith("--"):
            tokens[name] = value.strip()
    return tokens


def test_focus_ring_survives_reduced_motion_and_js_off():
    """The ring is CSS-only and unconditional: no JS class, no motion query."""
    css = (ROOT / "styles.css").read_text(encoding="utf-8")
    compact = re.sub(r"\s+", "", css)
    assert ":focus-visible{outline:2pxsolidtransparent;outline-offset:2px;box-shadow:var(--focus-ring)}" in compact, (
        "styles.css lost the unconditional :focus-visible ring"
    )

    # No JS-gated ancestor may own the ring, and no motion query may drop it.
    for selector, body in _focus_rules(css):
        if "var(--focus-ring)" not in body and "var(--tool-focus)" not in body:
            continue
        assert not re.match(r"(html|body)?\.(no-)?js\b", selector.strip()), selector

    for match in re.finditer(r"@media[^{]*prefers-reduced-motion[^{]*\{", css):
        block = css[match.end():]
        depth = 1
        end = 0
        for index, char in enumerate(block):
            if char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    end = index
                    break
        for selector, body in _focus_rules(block[:end]):
            for prop, value in _declarations(body):
                assert not (prop in ("outline", "box-shadow") and value.strip().lower() == "none"), (
                    f"prefers-reduced-motion removes the focus ring: {selector}"
                )


class _AnchorVisibilityParser(HTMLParser):
    """Records, for every ``id``, whether the element sits inside a closed
    ``<details>`` (ignoring the disclosure element itself and its ``summary``,
    which stay visible), plus every ``href="#..."`` inside ``nav.page-index``."""

    def __init__(self) -> None:
        super().__init__()
        self._stack: list[tuple[str, bool]] = []  # (tag, is_closed_details)
        self.hidden_ids: set[str] = set()
        self.ids: set[str] = set()
        self._in_index = 0
        self.index_hrefs: list[str] = []
        self._pending_details = False

    def handle_starttag(self, tag, attrs):  # noqa: ANN001
        a = dict(attrs)
        closed_details = tag == "details" and "open" not in a
        if tag not in {"br", "img", "meta", "link", "input", "source", "hr", "use", "path", "wbr"}:
            self._stack.append((tag, closed_details))
        ident = a.get("id")
        if ident:
            self.ids.add(ident)
            ancestors = self._stack[:-1]
            if tag == "summary" and ancestors and ancestors[-1][0] == "details":
                ancestors = ancestors[:-1]
            if any(closed for _t, closed in ancestors):
                self.hidden_ids.add(ident)
        if tag == "nav" and "page-index" in (a.get("class") or "").split():
            self._in_index = len(self._stack)
        if self._in_index and tag == "a":
            href = a.get("href") or ""
            if href.startswith("#"):
                self.index_hrefs.append(href[1:])

    def handle_endtag(self, tag):  # noqa: ANN001
        while self._stack:
            top, _closed = self._stack.pop()
            if top == tag:
                break
        if self._in_index and len(self._stack) < self._in_index:
            self._in_index = 0


def test_page_index_anchors_land_on_visible_targets():
    """2026-09-17 (SALTO-INSTITUCIONAL-02, lote B, revisão): an index entry whose
    target sits inside a closed ``<details>`` does not open it; the browser lands
    on the next visible element (on the offer pages, the form) and the visitor
    never sees the section named in the index. Every ``nav.page-index`` href must
    resolve to an id that renders without opening a disclosure. The disclosure
    element itself and its summary are visible targets."""
    failures: list[str] = []
    for path in sorted(ROOT.rglob("index.html")):
        parts = path.relative_to(ROOT).parts
        if any(p in {".git", ".claude", ".worktrees", "_site", "node_modules", "docs"} for p in parts):
            continue
        html = path.read_text(encoding="utf-8", errors="replace")
        if 'class="page-index"' not in html:
            continue
        parser = _AnchorVisibilityParser()
        parser.feed(html)
        rel = path.relative_to(ROOT).as_posix()
        for anchor in parser.index_hrefs:
            if anchor not in parser.ids:
                failures.append(f"{rel}: #{anchor} has no target")
            elif anchor in parser.hidden_ids:
                failures.append(f"{rel}: #{anchor} sits inside a closed <details>")
    assert not failures, "page-index anchors hidden or missing:\n" + "\n".join(failures)


def test_page_index_guard_catches_a_hidden_anchor():
    parser = _AnchorVisibilityParser()
    parser.feed(
        '<nav class="page-index"><ol><li><a href="#a">A</a></li><li><a href="#d">D</a></li>'
        '<li><a href="#s">S</a></li></ol></nav><section id="a"></section>'
        '<details id="d"><summary id="s">x</summary><section id="b"></section></details>'
    )
    assert parser.index_hrefs == ["a", "d", "s"]
    assert "b" in parser.hidden_ids
    assert not ({"a", "d", "s"} & parser.hidden_ids)


def test_project_criteria_are_distinct_semantic_and_on_brand():
    """Each project route explains its own engineering decisions and deliveries.

    Technical service descriptions are semantic HTML, not teaching diagrams
    or implied evidence of completed client work. The project family keeps the
    same brand colors and no-script access to criteria and deliverables.
    """
    source = json.loads(
        (ROOT / "data" / "projects" / "project-pages.v1.json").read_text(encoding="utf-8")
    )
    pages = source["pages"]
    assert len(pages) == len({page["route"] for page in pages}) == 18, (
        "project design census must cover the thirteen existing routes and the five published service specifications"
    )
    for field in ("technical_panel", "technical_review"):
        records = [
            tuple((row["label"], row["value"]) for row in page[field]["rows"])
            for page in pages
        ]
        assert len(set(records)) == len(pages), f"{field}: criteria must be specific to each service"
        for page in pages:
            record = page[field]
            assert len(record["rows"]) >= 3, f"{page['route']}: technical criteria missing"
            assert all(row["label"].strip() and row["value"].strip() for row in record["rows"])
            assert len({row["label"] for row in record["rows"]}) == len(record["rows"])
            assert record["title"].strip() and record["label"].strip()
            text = json.dumps(record, ensure_ascii=False)
            assert not re.search(r"caso real|case de sucesso|portfólio|economia comprovada", text, re.I), (
                f"{page['route']}: a description of the service is not client proof"
            )
    for page in pages:
        assert "visual" not in page and "demonstration" not in page
        document = (ROOT / page["route"].strip("/") / "index.html").read_text(encoding="utf-8")
        for tag, name, heading in (
            ("aside", "pp-hero__visual", "technical-panel-title"),
            ("article", "pp-record", "technical-review-title"),
        ):
            block = re.search(rf'<{tag} class="{name}"[^>]*aria-labelledby="{heading}"[^>]*>(.*?)</{tag}>', document, re.S)
            assert block, f"{page['route']}: accessible {name} missing"
            content = block.group(1)
            assert f'id="{heading}"' in content
            assert len(re.findall(r"<dt(?:\s|>)", content)) >= 3
            assert len(re.findall(r"<dd(?:\s|>)", content)) >= 3
            assert "<img" not in content, f"{page['route']}: criteria must be readable HTML"
        assert 'href="#criterios-tecnicos"' in document
        assert 'href="#entregaveis"' in document

    family = (ROOT / "assets" / "project-practices.css").read_text(encoding="utf-8")
    family += "".join(
        path.read_text(encoding="utf-8")
        for path in sorted((ROOT / "assets" / "project-practices").rglob("*.svg"))
    )
    for terracotta in ("#d96b39", "#efa27f", "#f2c7b5"):
        assert terracotta not in family.casefold(), f"project family reintroduces {terracotta}"


def run_all() -> int:
    tests = [v for k, v in list(globals().items()) if k.startswith("test_") and callable(v)]
    failed = 0
    for t in tests:
        try:
            t()
            print("OK", t.__name__)
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print("FAIL", t.__name__, exc)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(run_all())
