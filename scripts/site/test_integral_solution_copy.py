#!/usr/bin/env python3
"""A comunicação pública apresenta uma solução técnica completa e sob medida.

Campanha SOLUCAO-INTEGRAL-20260913. O fundador decidiu em 2026-09-13 que a
superfície pública não sugere serviço pela metade, abandono depois do
diagnóstico, fragmentação obrigatória da contratação ("isso é outra compra")
nem incapacidade genérica de resolver a necessidade. Cada serviço conserva o
seu nome; a proposta compõe as etapas pertinentes.

O QUE ESTE GATE REPROVA:

1. FRAGMENTAÇÃO OU ABANDONO: a empresa termina prematuramente, apenas aponta,
   exige outra compra desconexa ou transfere ao cliente a coordenação do resto.
   "Isso é outra compra", "continuam compras diferentes", "entra só se for
   contratado à parte", "fica de fora desta unidade", "esta página vende X, não
   Y", "você recebe a indicação do que resolve".
2. BASTIDOR DE CAPACIDADE: inventário interno de ausências, maturidade ou
   autoridade apresentado como argumento comercial. "Não há landing própria",
   "quando ela já existe", "respondemos dizendo se podemos ajudar", "o que dá
   para fazer com o material disponível", identificadores operacionais como
   NEEDS_CONTEXT impressos para o visitante.
3. COMPLETUDE SEM TRABALHO: "solução completa", "solução personalizada",
   "personalizado" ou "sob medida" como slogan, sem que a mesma passagem enumere os trabalhos que compõem a
   solução. A regra e o vocabulário são os da exceção GX-06 do contrato de
   copy, lidos do JSON, para que fonte, scanner e auditoria concordem.

O QUE ESTE GATE NÃO TOCA -- e não deve passar a tocar:

* Informação material de uma oferta específica: preço, extensão contratada,
  obrigação, papel de terceiros, autoria de projeto alheio ("não assinamos
  projeto de terceiro"), condição de campo, ART, local.
* Limitação legítima de exemplo, dado, ferramenta gratuita ou fonte citada.
* Mensagem funcional de erro, privacidade, segurança ou consentimento.
* Distinção técnica útil entre modalidades quando explica a articulação e
  deixa a proposta compor as etapas.
* Proibição de prometer aprovação, êxito, prazo ou preço; isso continua nas
  proteções próprias (FL-08, success_boundary, política de preços).

COBERTURA: sobre a fonte, toda rota exata do registro público de famílias
precisa ter sido lida; sobre o artefato, todo HTML do inventário publicado
precisa ter sido lido. Um universo menor do que o declarado é falha, não PASS.
"""

from __future__ import annotations

import argparse
import json
import html as html_lib
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.site.public_copy_scope import (  # noqa: E402
    MANIFEST_ROUTE_EXEMPT,
    artifact_html_files,
    relpath,
    visitor_facing_html_files,
)
from scripts.site.test_self_deprecating_copy import (  # noqa: E402
    ARCHIVE_ROUTES,
    SENTENCE_SPLIT,
    human_surface,
)

COPY_CONTRACT = ROOT / "data/commercial/copy-contract.v1.json"
# Preservações por trecho: rota exata + texto exato + categoria + motivo. Se o
# texto mudar, a preservação caduca e o trecho volta a ser examinado.
EXCEPTIONS = ROOT / "data/site/integral-solution-exceptions.json"
FAMILY_REGISTRY = ROOT / "data/organic/public-family-registry.json"

# ---------------------------------------------------------------------------
# 1. Fragmentação ou abandono. O sujeito é a nossa entrega ou a nossa página.
# ---------------------------------------------------------------------------
FRAGMENTATION = re.compile(
    r"\b(?:e|é|sao|são|seria|seriam|continuam?|permanecem?|seguem?|ficam?|"
    r"vira|viram)\s+(?:uma\s+|duas\s+)?(?:outra|outras)\s+(?:compra|compras|conversa)\b"
    r"|\bisso\s+(?:e|é)\s+outra\s+compra\b"
    r"|\bcompras?\s+(?:distintas?|diferentes?|separadas?|desconexas?)\b"
    r"|\bcontratad[oa]s?\s+(?:a|à)\s+parte\b"
    r"|\bficam?\s+de\s+fora\s+(?:desta|dessa|deste|desse)\s+"
    r"(?:unidade|entrega|compra|pagina|página|servi[çc]o|proposta)\b"
    r"|\besta\s+p[aá]gina\s+(?:vende|n[aã]o\s+(?:vende|trata|cobre))\b"
    r"|\besta\s+n[aã]o\s+[eé]\s+a\s+p[aá]gina\s+de\b"
    r"|\bo\s+trabalho\s+(?:e|é|seria)\s+outro\b"
    r"|\bs[oó]\s+entra\s+(?:aqui\s+)?se\s+(?:a\s+proposta\s+(?:o|a|os|as)\s+nomear|estiver\s+contratad[oa])\b"
    r"|\bs[oó]\s+(?:ocorre|acontece)\s+em\s+proposta\s+posterior\b"
    r"|\b(?:recebe|receber|recebem|receba)\s+a\s+indica[çc][aã]o\b"
    r"|\bindica[çc][aã]o\s+do\s+que\s+resolve\b"
    r"|\bo\s+restante\s+(?:fica|e|é)\s+com\s+(?:voc[eê]|o\s+cliente)\b",
    re.I,
)

# ---------------------------------------------------------------------------
# 2. Bastidor de capacidade. Reprova sozinho: não existe frase comercial
# honesta que precise anunciar a inexistência de uma página ou a dúvida
# sobre a própria capacidade como argumento.
# ---------------------------------------------------------------------------
BACKSTAGE = re.compile(
    r"\bn[aã]o\s+h[aá]\s+(?:landing|p[aá]gina)\s+pr[oó]pria\b"
    r"|\b(?:quando|se)\s+ela\s+j[aá]\s+exist(?:e|ir)\b"
    r"|\b(?:dizendo|dizemos|dizer|avaliamos|avaliar|respondemos|responde)\s+se\s+"
    r"(?:podemos|pode|d[aá]\s+para|conseguimos)\s+ajudar\b"
    r"|\bse\s+(?:ela|a\s+situa[çc][aã]o|o\s+caso)\s+se\s+encaixa\s+na\s+atua[çc][aã]o\b"
    r"|\bo\s+que\s+d[aá]\s+para\s+fazer\s+com\s+o\s+material\b"
    r"|\bdepois\s+de\s+confirmarmos\s+que\s+podemos\s+assumir\b"
    r"|\bn[aã]o\s+estamos\s+prontos\b"
    r"|\bsem\s+capacidade\s+(?:para|de)\b"
    r"|\bpermanece\s+em\s+(?:aberto|contexto)\s+(?:at[eé]|,\s*n[aã]o\s+em\s+promessa)\b"
    r"|\bpermanece\s+em\s+contexto,\s+n[aã]o\s+em\s+promessa\b"
    r"|\bNEEDS_CONTEXT\b|\bSCOPE_REQUIRED\b|\bREQUEST_SCOPE_REVIEW\b",
    re.I,
)

# ---------------------------------------------------------------------------
# 3. Completude sem trabalho enumerado (GX-06, fonte única no contrato).
# ---------------------------------------------------------------------------
COMPLETENESS = re.compile(
    r"\bsolu[çc][aã]o\s+completa\b|\bsolu[çc][oõ]es\s+completas\b"
    r"|\bsolu[çc][aã]o\s+personalizada\b|\bsolu[çc][oõ]es\s+personalizadas\b"
    # bare adjectives released from brand.json and, outside the 23 B2G routes,
    # from FL-05: the campaign keeps them under the same enumeration rule
    r"|\bpersonalizad[oa]s?\b|\bsob[\s-]medida\b",
    re.I,
)

# A completeness claim next to a promise form is never rescued by enumeration:
# "solução completa garantida" / "garantimos aprovação" stay forbidden (FL-08).
PROMISE = re.compile(r"\bgarant(?:imos|ia de|ias de|id[oa]s?)\b|\baprova[çc][aã]o garantida\b|\b[eê]xito garantido\b", re.I)

RULES = ("fragmentacao_ou_abandono", "bastidor_de_capacidade", "completude_sem_trabalho", "completude_com_promessa")


SEARCH_INDEX = re.compile(r'\sdata-search="([^"]*)"', re.I)


def _strip(text: str) -> str:
    return "".join(
        ch for ch in unicodedata.normalize("NFD", text) if unicodedata.category(ch) != "Mn"
    ).lower()


def load_enumeration_rule() -> dict:
    contract = json.loads(COPY_CONTRACT.read_text(encoding="utf-8"))
    rule = next(item for item in contract["gate_exceptions"] if item["id"] == "GX-06")
    if rule.get("implemented_as") != "enumerated_scope_adjacency":
        raise ValueError("GX-06 is not the enumerated-scope exception any more")
    return rule


def enumerates_work(surface: str, index: int, matched_len: int, rule: dict) -> bool:
    """Same passage rule as scripts/commercial/copy_contract_audit.mjs."""
    window = int(rule.get("window_chars") or 420)
    minimum = int(rule.get("minimum_work_terms") or 3)
    text = _strip(surface)
    before = text[max(0, index - window) : index]
    start = max(before.rfind("."), before.rfind("!"), before.rfind("?"), before.rfind(":")) + 1
    # Forward: the sentence holding the term plus the next one, never further.
    # A navigation list three blocks later must not rescue a bare slogan.
    after = text[index + matched_len : index + matched_len + window]
    stops = [m.end() for m in re.finditer(r"[.!?]", after)]
    if len(stops) >= 2:
        after = after[: stops[1]]
    passage = before[start:] + text[index : index + matched_len] + after
    seen: set[str] = set()
    for term in rule.get("work_vocabulary", []):
        term_n = _strip(term)
        if re.search(r"\b" + re.escape(term_n).replace(r"\ ", r"\s+"), passage):
            seen.add(term_n.split()[0][:6])
    return len(seen) >= minimum


def load_exceptions() -> list[dict]:
    if not EXCEPTIONS.is_file():
        return []
    rows = json.loads(EXCEPTIONS.read_text(encoding="utf-8")).get("preserved", [])
    for row in rows:
        # Route-exact, dated, owned by an issue, with the legitimate category and
        # the specific reason (AGENTS.md: commercial exceptions are never anonymous).
        for key in ("route", "rule", "text", "category", "reason", "issue", "owner", "reviewed_at"):
            if not row.get(key):
                raise ValueError(f"integral-solution exception without {key}: {row}")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(row["reviewed_at"])):
            raise ValueError(f"integral-solution exception reviewed_at must be YYYY-MM-DD: {row}")
        if len(str(row["reason"])) < 40:
            raise ValueError(f"integral-solution exception reason too short to name offer, information and effect: {row}")
        if row["category"] not in ("C3", "C4", "C5", "C6", "C7"):
            raise ValueError(f"exception must name a legitimate category, got {row['category']}")
    return rows


def _preserved(rel: str, rule_id: str, sentence: str, exceptions: list[dict]) -> bool:
    route = "/" + rel.removesuffix("index.html")
    return any(
        row["route"] == route and row["rule"] == rule_id and row["text"] in sentence
        for row in exceptions
    )


def findings_for(html: str, rule: dict | None = None, rel: str = "", exceptions: list[dict] | None = None) -> dict[str, list[str]]:
    """{regra: [trechos]} numa página."""
    rule = rule or load_enumeration_rule()
    exceptions = exceptions or []
    found: dict[str, list[str]] = {}
    surface = human_surface(html)
    # the visitor searches the content directory through data-search; that index
    # is read like copy (found stale on /conteudos/ after the 2026-09-13 release)
    search_index = " ".join(html_lib.unescape(m.group(1)) for m in SEARCH_INDEX.finditer(html))
    if search_index:
        surface = surface + ". " + search_index

    for sentence in SENTENCE_SPLIT.split(surface):
        if FRAGMENTATION.search(sentence) and not _preserved(rel, "fragmentacao_ou_abandono", sentence, exceptions):
            found.setdefault("fragmentacao_ou_abandono", []).append(sentence.strip()[:160])
        if BACKSTAGE.search(sentence) and not _preserved(rel, "bastidor_de_capacidade", sentence, exceptions):
            found.setdefault("bastidor_de_capacidade", []).append(sentence.strip()[:160])

    stripped = _strip(surface)
    for match in COMPLETENESS.finditer(stripped):
        snippet = surface[max(0, match.start() - 40) : match.end() + 80].strip()[:160]
        if not enumerates_work(surface, match.start(), len(match.group(0)), rule):
            found.setdefault("completude_sem_trabalho", []).append(snippet)
        window = stripped[max(0, match.start() - 160) : match.end() + 160]
        if PROMISE.search(window):
            found.setdefault("completude_com_promessa", []).append(snippet)
    return found


def _scan_files(base: Path, *, require_artifact: bool) -> list[Path]:
    if require_artifact:
        files = artifact_html_files(base)
        if not files:
            raise ValueError(f"public artifact has no HTML: {base}")
        return files
    return visitor_facing_html_files(base)


def coverage_problems(
    base: Path, scanned: list[str], *, require_artifact: bool, manifest: Path | None = None
) -> list[str]:
    """The declared universe must be a subset of what was actually read."""
    problems: list[str] = []
    read = set(scanned)
    if require_artifact:
        # The manifest is written by scripts/pseo/public_artifact.py next to the
        # source tree (seo/), describing the assembled _site; it is the
        # independent inventory the scan is reconciled against.
        manifest = manifest or (ROOT / "seo" / "PUBLIC-ARTIFACT-MANIFEST.json")
        if not manifest.is_file():
            return [f"artifact manifest missing: {manifest}"]
        data = json.loads(manifest.read_text(encoding="utf-8"))
        expected = {
            route.lstrip("/") + ("index.html" if route.endswith("/") else "")
            for route in data.get("html_routes", [])
        }
        expected |= {name for name in data.get("root_files", []) if name.endswith(".html")}
        if data.get("html_route_count") != len(data.get("html_routes", [])):
            problems.append("manifest html_route_count disagrees with html_routes")
    else:
        registry = json.loads(FAMILY_REGISTRY.read_text(encoding="utf-8"))
        expected = set()
        for family in registry.get("families", []):
            for route in family.get("match", {}).get("routes", []):
                expected.add(route.strip("/") + "/index.html" if route != "/" else "index.html")
    missing = sorted(route for route in expected if route not in read and "/" + route.removesuffix("index.html") not in MANIFEST_ROUTE_EXEMPT)
    for route in missing:
        problems.append(f"declared public route not read by the gate: {route}")
    if not expected:
        problems.append("declared universe is empty")
    return problems


def scan(
    root: Path | None = None, *, require_artifact: bool = False, manifest: Path | None = None
) -> tuple[dict[str, dict[str, list[str]]], list[str], list[str]]:
    base = (root or ROOT).resolve()
    rule = load_enumeration_rule()
    exceptions = load_exceptions()
    found: dict[str, dict[str, list[str]]] = {}
    scanned: list[str] = []
    used: set[int] = set()
    for path in _scan_files(base, require_artifact=require_artifact):
        rel = relpath(path, base)
        scanned.append(rel)
        if rel in ARCHIVE_ROUTES:
            continue
        if require_artifact and "/" + rel.removesuffix("index.html") in MANIFEST_ROUTE_EXEMPT:
            continue
        html = path.read_text(encoding="utf-8", errors="replace")
        hits = findings_for(html, rule, rel, exceptions)
        if hits:
            found[rel] = hits
        surface = human_surface(html)
        route = "/" + rel.removesuffix("index.html")
        for i, row in enumerate(exceptions):
            if row["route"] == route and row["text"] in surface:
                used.add(i)
    coverage = coverage_problems(base, scanned, require_artifact=require_artifact, manifest=manifest)
    for i, row in enumerate(exceptions):
        if i not in used:
            coverage.append(f"stale preservation: {row['route']} no longer contains {row['text']!r}; re-examine or remove it")
    return found, scanned, coverage


def failures(root: Path | None = None, *, require_artifact: bool = False) -> list[str]:
    found, _scanned, coverage = scan(root, require_artifact=require_artifact)
    lines = [f"coverage: {problem}" for problem in coverage]
    for rel, hits in sorted(found.items()):
        for rule_id, snippets in sorted(hits.items()):
            for snippet in snippets:
                lines.append(f"{rel}: '{rule_id}' {snippet!r}")
    return lines


def test_public_surface_presents_an_integral_solution() -> None:
    bad = failures()
    assert not bad, "comunicação fragmentada ou de bastidor na superfície pública:\n  " + "\n  ".join(bad)


def test_detector_catches_fragmentation_backstage_and_empty_completeness() -> None:
    """Contra-prova: se um gerador reintroduzir a forma, isto reprova."""
    rule = load_enumeration_rule()
    swept = (
        ("<h1>Revisão</h1><p>Elaborar a disciplina que falta é outra compra.</p>", "fragmentacao_ou_abandono"),
        ("<h1>Revisão</h1><p>Revisão, elaboração e compatibilização continuam compras diferentes.</p>", "fragmentacao_ou_abandono"),
        ("<h1>Inspeção</h1><p>Projeto de reparo: não está nesta entrega; entra só se for contratado à parte.</p>", "fragmentacao_ou_abandono"),
        ("<h1>Inspeção</h1><p>Projeto de reparo e perícia ficam de fora desta unidade.</p>", "fragmentacao_ou_abandono"),
        ("<h1>Complementares</h1><p>Esta página vende elaboração, não revisão nem parceria.</p>", "fragmentacao_ou_abandono"),
        ("<h1>Home</h1><p>Você recebe a indicação do que resolve.</p>", "fragmentacao_ou_abandono"),
        # paráfrase representativa do mesmo abandono
        ("<h1>SST</h1><p>Produção do módulo só ocorre em proposta posterior.</p>", "fragmentacao_ou_abandono"),
        ("<h1>Hub</h1><p>Não há landing própria nesta publicação; o pedido entra aqui.</p>", "bastidor_de_capacidade"),
        ("<h1>Triagem</h1><p>A CONFENGE responde dizendo se pode ajudar e quais informações faltam.</p>", "bastidor_de_capacidade"),
        ("<h1>Home</h1><p>Depois: resposta sobre o que dá para fazer com o material disponível.</p>", "bastidor_de_capacidade"),
        ("<h1>Hub</h1><p>Cada situação nomeia a página própria, quando ela já existe.</p>", "bastidor_de_capacidade"),
        ('<h1>Página</h1><meta name="description" content="Não há landing própria para avaliação.">', "bastidor_de_capacidade"),
        ('<h1>Página</h1><script type="application/ld+json">{"@type":"Service","description":"Elaborar é outra compra."}</script>', "fragmentacao_ou_abandono"),
        ('<h1>Página</h1><script>status.textContent = "A resposta diz se ela se encaixa na atuação da CONFENGE.";</script>', "bastidor_de_capacidade"),
        ('<h1>Página</h1><p aria-hidden="true">Isso é outra compra.</p>', "fragmentacao_ou_abandono"),
        ('<h1>Biblioteca</h1><article data-search="revisão e compatibilização três compras distintas: conferir"><p>Três etapas com nome próprio.</p></article>', "fragmentacao_ou_abandono"),
        ('<h1>Página</h1><details><summary>Limites</summary><p>Compatibilizar é uma compra distinta de elaborar.</p></details>', "fragmentacao_ou_abandono"),
        ("<h1>Página</h1><p>Solução completa para a sua obra. Fale com a gente.</p>", "completude_sem_trabalho"),
        ('<h1>Página</h1><img alt="soluções personalizadas em engenharia">', "completude_sem_trabalho"),
        ("<h1>Página</h1><p>Atendimento personalizado para a sua obra. Fale com a gente.</p>", "completude_sem_trabalho"),
        ("<h1>Página</h1><p>Engenharia sob medida para o seu empreendimento.</p>", "completude_sem_trabalho"),
        # inputs the client already has are not work of ours
        ("<h1>Página</h1><p>Solução completa para quem já tem projeto, edital e planilha.</p>", "completude_sem_trabalho"),
        ("<h1>Página</h1><p>Solução completa garantida: elaboração, revisão e compatibilização com aprovação garantida.</p>", "completude_com_promessa"),
        ("<h1>Página</h1><p>Solução completa: projeto, cronograma e relatório.</p>", "completude_sem_trabalho"),
        # a service list two sentences later, in another block, does not rescue a bare slogan
        ("<h1>Erro</h1><p>Solução completa para a sua obra. Fale com a gente.</p><p>Confira o endereço.</p>"
         "<ul><li>Projeto, revisão, compatibilização, orçamento e perícia.</li></ul>", "completude_sem_trabalho"),
    )
    for html, expected in swept:
        got = findings_for(html, rule)
        assert expected in got, (html[:90], got)


def test_detector_leaves_material_truth_examples_and_enumerated_offers_alone() -> None:
    """A regra varre abandono e slogan, não verdade material nem exemplo."""
    rule = load_enumeration_rule()
    kept = (
        "<h1>Revisão</h1><p>Não substituímos o autor original nem assinamos projeto de terceiro; "
        "a devolutiva vai ao autor e os ajustes previstos seguem na mesma proposta.</p>",
        "<h1>Complementares</h1><p>A autoria arquitetônica permanece com o autor de origem.</p>",
        "<h1>Orçamento</h1><p>O serviço de R$ 5.900 e 7 dias úteis reconcilia cronograma, registros e comunicações.</p>",
        # Owner decision 2026-09-18 (CONFENGE-LAPIDACAO-COMERCIAL-20260918): the
        # label alone identifies the demonstrative; a material limit may follow.
        "<h1>Orçamento</h1><p>Exemplo demonstrativo com números hipotéticos. Quantidade não é preço.</p>",
        "<h1>Ferramenta</h1><p>A saída é uma triagem numérica, não uma conclusão jurídica.</p>",
        "<h1>Contato</h1><p>O formulário não está disponível agora. Use WhatsApp, e-mail ou telefone.</p>",
        "<h1>Inspeção</h1><p>A vistoria é indispensável e o deslocamento entra na proposta.</p>",
        "<h1>Serviços</h1><p>Proposta sob medida: elaboração, revisão e compatibilização das disciplinas, "
        "com quantitativos e orçamento no mesmo escopo.</p>",
        "<h1>Serviços</h1><p>Conduzimos uma solução completa e sob medida: elaboração das disciplinas que faltam, "
        "revisão do que já existe, compatibilização das interfaces, quantitativos e orçamento.</p>",
        "<h1>Serviços</h1><p>Revisão, compatibilização e quantitativos entram na mesma proposta quando a "
        "necessidade pede uma solução completa.</p>",
        "<h1>Perícia</h1><p>Nunca prometemos aprovação, deferimento ou êxito judicial.</p>",
        "<h1>Compatibilização</h1><p>Compatibilizar registra as interferências; elaborar produz a disciplina; "
        "a proposta combina as duas etapas quando o caso pede.</p>",
        '<h1>Página</h1><a data-terminal-action="NEEDS_CONTEXT" href="/triagem-tecnica/">Conte a necessidade</a>',
    )
    for html in kept:
        assert findings_for(html, rule) == {}, (html[:90], findings_for(html, rule))


def test_enumeration_rule_is_the_contract_rule() -> None:
    rule = load_enumeration_rule()
    assert rule["minimum_work_terms"] >= 3
    assert "revisao" in rule["work_vocabulary"] and "orcamento" in rule["work_vocabulary"]


def test_coverage_refuses_a_smaller_universe(tmp_path: Path | None = None) -> None:
    """Omitir uma rota declarada do universo lido é falha, não PASS."""
    base = ROOT
    registry = json.loads(FAMILY_REGISTRY.read_text(encoding="utf-8"))
    declared = [
        route for family in registry.get("families", []) for route in family.get("match", {}).get("routes", [])
    ]
    assert declared, "registry declares no exact routes"
    full = [relpath(path, base) for path in visitor_facing_html_files(base)]
    assert coverage_problems(base, full, require_artifact=False) == []
    victim = declared[0].strip("/") + "/index.html" if declared[0] != "/" else "index.html"
    smaller = [rel for rel in full if rel != victim]
    problems = coverage_problems(base, smaller, require_artifact=False)
    assert any(victim in problem for problem in problems), problems


# --- contact paths (campaign v2: transversal communication and contact) -----

B2G_ONLY_PREFILL = "demanda relacionada a licitação, contrato ou obra pública"
WA_LINK = re.compile(r'href="https://wa\.me/\d+\?text=([^"]+)"', re.I)


def _wa_texts(html: str) -> list[str]:
    from urllib.parse import unquote

    return [unquote(m.group(1)) for m in WA_LINK.finditer(html)]


def contact_path_problems(rel: str, html: str) -> list[str]:
    """Transversal contact surfaces must welcome public and private needs.

    /conteudos/ lists private paths (projeto, orçamento, inspeção, SST...); its
    general invitation and floating WhatsApp may not assume a public-works
    demand, may not ask for documents on first contact, and must keep an
    explicit public-works path. The 404 is reached from any URL. The triage
    item that names quantitativos/orçamento must let the visitor leave with an
    orçamento message, not only an inspection one.
    """
    problems: list[str] = []
    if rel in ("conteudos/index.html", "404.html"):
        for text in _wa_texts(html):
            if B2G_ONLY_PREFILL in text:
                problems.append(f"{rel}: WhatsApp pré-preenchido só de obra pública: {text!r}")
    if rel == "conteudos/index.html":
        start = html.find('<section class="content-cta">')
        cta = html[start : html.find("</section>", start)] if start >= 0 else ""
        if not cta:
            problems.append(f"{rel}: convite geral (content-cta) ausente")
        else:
            plain = _strip(re.sub(r"<[^>]+>", " ", cta))
            if re.search(r"\banexe\b[^.]{0,80}\bneste formul[áa]rio\b", plain, re.I):
                problems.append(f"{rel}: convite geral pede documentos no primeiro contato")
            if not re.search(r"projeto|revis[ãa]o|or[çc]amento|inspe[çc][ãa]o|seguran[çc]a do trabalho", plain, re.I):
                problems.append(f"{rel}: convite geral não acolhe necessidades privadas")
            if 'href="/servicos-obras-publicas/"' not in cta:
                problems.append(f"{rel}: convite geral perdeu o caminho próprio de obra pública")
    if rel == "triagem-tecnica/index.html":
        start = html.find('<li id="obra-imovel">')
        item = html[start : html.find("</li>", start)] if start >= 0 else ""
        texts = _wa_texts(item)
        plain = _strip(re.sub(r"<[^>]+>", " ", item))
        if re.search(r"quantitativos|or[çc]amento", plain, re.I):
            if not any(re.search(r"quantitativos|or[çc]amento", t, re.I) for t in texts):
                problems.append(f"{rel}#obra-imovel: nomeia orçamento mas só sai com mensagem de inspeção")
            if 'href="/quantitativos-orcamento-obras/"' not in item:
                problems.append(f"{rel}#obra-imovel: sem caminho para a página de quantitativos e orçamento")
        if not any(re.search(r"inspecionar|documentar", t, re.I) for t in texts) and 'href="/inspecao-diagnostico-edificacoes/"' not in item:
            problems.append(f"{rel}#obra-imovel: caminho de inspeção removido")
        # POS-REDESIGN-FECHAMENTO-20260918 (G02-07): quantitativos e orçamento
        # saíram de #obra-imovel para um item próprio. A triagem precisa ter esse
        # item, com prefill de WhatsApp que nomeie o pedido e o caminho para a
        # página do serviço; sem ele, o visitante que precisa orçar só encontra
        # inspeção. Aceita-se também a forma antiga (tudo em #obra-imovel), desde
        # que o guarda acima tenha cobrado o orçamento lá.
        qstart = html.find('<li id="quantitativos">')
        qitem = html[qstart : html.find("</li>", qstart)] if qstart >= 0 else ""
        if qstart < 0:
            if not re.search(r"quantitativos|or[çc]amento", plain, re.I):
                problems.append(f"{rel}: sem item de quantitativos e orçamento (#quantitativos ou dentro de #obra-imovel)")
        else:
            qtexts = _wa_texts(qitem)
            if not any(re.search(r"quantitativos|or[çc]amento", t, re.I) for t in qtexts) and 'href="/quantitativos-orcamento-obras/"' not in qitem:
                problems.append(f"{rel}#quantitativos: sem mensagem de WhatsApp que nomeie quantitativos ou orçamento")
            if 'href="/quantitativos-orcamento-obras/"' not in qitem:
                problems.append(f"{rel}#quantitativos: sem caminho para a página de quantitativos e orçamento")
    return problems


CONTACT_PATH_FILES = ("conteudos/index.html", "404.html", "triagem-tecnica/index.html")


def contact_path_findings(root: Path) -> list[str]:
    out: list[str] = []
    for rel in CONTACT_PATH_FILES:
        path = root / rel
        if not path.is_file():
            out.append(f"{rel}: ausente em {root}")
            continue
        out.extend(contact_path_problems(rel, path.read_text(encoding="utf-8", errors="replace")))
    return out


def test_contact_paths_reject_public_only_invitation_and_budget_as_inspection() -> None:
    """Contra-provas: as formas antigas reprovam; as atuais passam."""
    wa = "https://wa.me/5548988344559?text="
    old_hub = (
        '<section class="content-cta"><div><h2>Envie contrato, planilha e medições e receba a leitura técnica do seu caso.</h2>'
        f'<a href="{wa}Ol%C3%A1%2C%20Tiago.%20Gostaria%20de%20analisar%20uma%20demanda%20relacionada%20a%20licita%C3%A7%C3%A3o%2C%20contrato%20ou%20obra%20p%C3%BAblica.">Analisar</a></div></section>'
    )
    got = contact_path_problems("conteudos/index.html", old_hub)
    assert any("só de obra pública" in g for g in got) and any("obra pública" in g for g in got), got
    old_404 = f'<aside class="contact-float"><a href="{wa}Ol%C3%A1%2C%20Tiago.%20Gostaria%20de%20analisar%20uma%20demanda%20relacionada%20a%20licita%C3%A7%C3%A3o%2C%20contrato%20ou%20obra%20p%C3%BAblica.">W</a></aside>'
    assert contact_path_problems("404.html", old_404), "404 com prefill só de obra pública deveria reprovar"
    old_triage = (
        '<li id="obra-imovel"><strong>Obra ou imóvel para inspecionar.</strong> Infiltração, laudo de estado, quantitativos ou orçamento. '
        f'<a href="{wa}Ol%C3%A1%2C%20Tiago.%20Tenho%20uma%20obra%20ou%20im%C3%B3vel%20para%20inspecionar%20ou%20documentar.">Falar</a></li>'
    )
    got = contact_path_problems("triagem-tecnica/index.html", old_triage)
    assert any("só sai com mensagem de inspeção" in g for g in got) and any("sem caminho" in g for g in got), got
    new_triage = (
        '<li id="obra-imovel"><strong>Obra ou imóvel para inspecionar, documentar ou orçar.</strong> Laudo de estado: '
        f'<a href="{wa}Ol%C3%A1.%20Tenho%20uma%20obra%20para%20inspecionar%20ou%20documentar.">Falar</a>. Quantitativos ou orçamento: '
        f'<a href="{wa}Ol%C3%A1.%20Quero%20proposta%20de%20quantitativos%20ou%20or%C3%A7amento.">Falar</a> ou <a href="/quantitativos-orcamento-obras/">ver</a>.</li>'
    )
    assert contact_path_problems("triagem-tecnica/index.html", new_triage) == [], contact_path_problems("triagem-tecnica/index.html", new_triage)
    # G02-07: item próprio de quantitativos. Controle passa; sem prefill nomeado
    # ou sem o link do serviço reprova; triagem só com inspeção (sem item nenhum
    # de orçamento) reprova.
    split_triage = (
        '<li id="obra-imovel"><strong>Obra ou imóvel para inspecionar ou documentar.</strong> Laudo de estado: '
        f'<a href="{wa}Ol%C3%A1.%20Tenho%20uma%20obra%20para%20inspecionar%20ou%20documentar.">Falar</a></li>'
        '<li id="quantitativos"><strong>Quantitativos ou orçamento de obra.</strong> '
        f'<a href="{wa}Ol%C3%A1.%20Quero%20proposta%20de%20quantitativos%20ou%20or%C3%A7amento.">Falar</a> ou <a href="/quantitativos-orcamento-obras/">ver</a></li>'
    )
    assert contact_path_problems("triagem-tecnica/index.html", split_triage) == [], contact_path_problems("triagem-tecnica/index.html", split_triage)
    no_link = split_triage.replace(' ou <a href="/quantitativos-orcamento-obras/">ver</a>', "")
    got = contact_path_problems("triagem-tecnica/index.html", no_link)
    assert any("#quantitativos: sem caminho" in g for g in got), got
    inspection_prefill = split_triage.replace(
        "Quero%20proposta%20de%20quantitativos%20ou%20or%C3%A7amento", "Tenho%20uma%20obra%20para%20inspecionar"
    )
    got = contact_path_problems("triagem-tecnica/index.html", inspection_prefill)
    # A direct, named service route also provides a valid channel path; an
    # inspection-only prefill must not invalidate an independent budget route.
    assert got == [], got
    only_inspection = split_triage[: split_triage.find('<li id="quantitativos">')]
    got = contact_path_problems("triagem-tecnica/index.html", only_inspection)
    assert any("sem item de quantitativos" in g for g in got), got
    new_hub = (
        '<section class="content-cta"><div><h2>Descreva a necessidade; a resposta indica o trabalho de engenharia que a resolve.</h2>'
        '<p>Projeto, revisão, orçamento ou inspeção. Contrato ou planilha só entram depois, pelo canal seguro. <a href="/servicos-obras-publicas/">Obra pública</a>.</p>'
        f'<a href="{wa}Ol%C3%A1.%20Quero%20conversar%20sobre%20um%20projeto%20ou%20servi%C3%A7o%20de%20engenharia.">Analisar</a></div></section>'
    )
    assert contact_path_problems("conteudos/index.html", new_hub) == [], contact_path_problems("conteudos/index.html", new_hub)


# --- ressalvas: uma afirmação por contexto (CONFENGE-BOFU-FECHAMENTO-20260919, WS-E) --------
#
# Achados FAMILIAS-PRIVADAS-B-08/B-09/B-10, A-03(b) e RESSALVAS-01..07: a mesma
# ressalva, o mesmo rótulo demonstrativo e a mesma condição repetidos em várias
# seções da mesma rota. O limite material continua uma vez por contexto; o que
# reprova é a repetição. Escopo restrito às rotas manuais deste workstream:
# regra nova não pode ficar vermelha em arquivo de outro dono.

RESSALVA_ROUTES = (
    "projetos-complementares-engenharia/index.html",
    "revisao-tecnica-projetos-engenharia/index.html",
    "compatibilizacao-projetos-engenharia/index.html",
    "quantitativos-orcamento-obras/index.html",
    "inspecao-diagnostico-edificacoes/index.html",
    "seguranca-trabalho-apoio-tecnico/index.html",
    "assistencia-tecnica-pericial-engenharia/index.html",
    "avaliacao-imoveis-urbanos/index.html",
    "casos/index.html",
    "casos/medicao-glosa-demonstrativo/index.html",
    "casos/aditivo-art125-demonstrativo/index.html",
)
# Rotas com prancha e tabela em que o rótulo demonstrativo é contado por prova
# (regra 2). Lista explícita: as rotas de /casos/ têm regras próprias abaixo.
LABEL_DENSITY_ROUTES = (
    "inspecao-diagnostico-edificacoes/index.html",
    "seguranca-trabalho-apoio-tecnico/index.html",
    "assistencia-tecnica-pericial-engenharia/index.html",
)
# Exclusão registrada (2026-09-19, campanha CONFENGE-BOFU-FECHAMENTO-20260919,
# WS-E; decisão pendente do dono do fechamento): as quatro rotas de
# projeto/orçamento ficam fora das regras 1 e 2. Citam o "recorte demonstrativo"
# como referência cruzada e a regra 1, rodada nelas em 2026-09-19, devolve 15
# achados, a maioria linha de tabela demonstrativa ('d 01 1 68 m e wn 01 0 56 m',
# 'quantitativos csv orcamento csv ...', extrato de revisão) e não ressalva
# repetida. Só projetos complementares tem repetições de prosa ('a autoria
# arquitetônica permanece com o autor de origem' herói+amostra; 'consulta com
# mais de uma disciplina é acolhida' herói+método; 'pacote incompleto não impede
# o primeiro contato; o canal seguro para arquivos vem depois' 2x em
# #escopo-interfaces). Caminhos: corrigir a prosa e mover a rota para
# RESSALVA_ROUTES, ou manter aqui com issue. Ao mover, remova daqui: o teste
# abaixo reprova rota nas duas listas.
RESSALVA_ROUTES_DEFERRED = ()  # 2026-10-03 campaign removes the old commercial exceptions.
# Frases de identidade/consentimento que a matriz de autoridade e a política de
# privacidade exigem em mais de um bloco (Em 30 segundos, Condições e limites,
# nota de fronteira do contato). Não são ressalva comercial.
REPEAT_ALLOWED = (
    "engenheiro civil",
    "art e nota fiscal",
    "politica de privacidade",
    "retencao de ate 730 dias",
    # dica funcional de interface, uma por tabela
    "deslize a tabela",
)
MIN_SENTENCE_WORDS = 5


def _main_html(html: str) -> str:
    m = re.search(r"<main\b[^>]*>([\s\S]*?)</main>", html, re.I)
    return m.group(1) if m else html


def _visible(fragment: str) -> str:
    text = re.sub(r"<(script|style|noscript|svg)\b[^>]*>[\s\S]*?</\1>", " ", fragment, flags=re.I)
    text = re.sub(r"<!--[\s\S]*?-->", " ", text)
    text = re.sub(r"<[^>]+>", " ", text)
    return " ".join(html_lib.unescape(text).split())


def _top_sections(main: str) -> list[tuple[str, str]]:
    """Blocos <section> de primeiro nível de <main>: (id, html)."""
    out: list[tuple[str, str]] = []
    depth = 0
    start = -1
    for m in re.finditer(r"<section\b[^>]*>|</section>", main, re.I):
        if m.group(0).lower().startswith("<section"):
            if depth == 0:
                start = m.start()
            depth += 1
        else:
            depth -= 1
            if depth == 0 and start >= 0:
                block = main[start : m.end()]
                sid = re.search(r'\bid="([^"]+)"', block[: block.find(">")])
                out.append((sid.group(1) if sid else f"section-{len(out) + 1}", block))
                start = -1
    return out


def _norm_sentences(text: str) -> list[str]:
    rows: list[str] = []
    for raw in re.split(r"(?<=[.!?;:])\s+", text):
        norm = " ".join(re.sub(r"[^a-z0-9 ]+", " ", _strip(raw)).split())
        if len(norm.split()) >= MIN_SENTENCE_WORDS:
            rows.append(norm)
    return rows


def _proof_count(section: str) -> int:
    figures = len(re.findall(r"<figure\b", section, re.I))
    without_figures = re.sub(r"<figure\b[^>]*>[\s\S]*?</figure>", " ", section, flags=re.I)
    tables_outside = len(re.findall(r"<table\b", without_figures, re.I))
    return figures + tables_outside


def _count(pattern: str, text: str) -> int:
    return len(re.findall(pattern, text, re.I))


def _prose_without_contextual_csv_inventories(fragment: str) -> tuple[str, list[str]]:
    """Distinct demonstrative download inventories are technical data, not prose."""
    expected_names = {"quantitativos.csv", "orcamento.csv", "coordenacao.csv", "revisao.csv"}
    expected_text = "arquivos abertos deste recorte quantitativos csv orcamento csv coordenacao csv revisao csv"
    inventories = []
    contexts = set()
    all_hrefs = set()
    problems = []

    def attributes(tag: str) -> dict[str, str]:
        return {match[0].lower(): html_lib.unescape(match[2]) for match in re.findall(r'''([\w-]+)\s*=\s*(["'])(.*?)\2''', tag, re.S)}

    for article in re.finditer(r"<article\b([^>]*)>[\s\S]*?</article>", fragment, re.I):
        attrs = attributes(article.group(1))
        if "qty-proof-entrance" not in attrs.get("class", "").split():
            continue
        context = (attrs.get("data-proof-entrance"), attrs.get("data-demonstrative-id"))
        paragraphs = [match for match in re.finditer(r"<p\b([^>]*)>[\s\S]*?</p>", article.group(0), re.I)
                      if "qty-proof-files" in attributes(match.group(1)).get("class", "").split()]
        if not all(context) or context in contexts or len(paragraphs) != 1:
            problems.append("inventário demonstrativo exige contexto único e um único bloco de arquivos")
            continue
        contexts.add(context)
        paragraph = paragraphs[0].group(0)
        hrefs = [attributes(match.group(1)).get("href", "") for match in re.finditer(r"<a\b([^>]*)>", paragraph, re.I)]
        if (len(hrefs) != 4 or len(set(hrefs)) != 4
                or {href.rsplit("/", 1)[-1] for href in hrefs} != expected_names
                or any(not href.startswith("/") for href in hrefs)
                or " ".join(re.findall(r"[a-z0-9]+", _strip(_visible(paragraph)))) != expected_text
                or all_hrefs.intersection(hrefs)):
            problems.append("inventário demonstrativo exige quatro CSVs distintos por contexto")
            continue
        all_hrefs.update(hrefs)
        inventories.append((article.group(0), paragraph))
    if problems:
        return fragment, problems
    for article, paragraph in inventories:
        fragment = fragment.replace(article, article.replace(paragraph, " ", 1), 1)
    return fragment, []


def redundancy_problems(rel: str, html: str) -> list[str]:
    if rel not in RESSALVA_ROUTES:
        return []
    problems: list[str] = []
    main = _main_html(html)
    sections = _top_sections(main)
    main_text = _visible(main)

    # 1. Frase idêntica (>= 5 palavras normalizadas) repetida dentro da mesma
    #    seção ou em mais de uma seção.
    seen: dict[str, set[str]] = {}
    for sid, block in sections:
        # Measurement rows and code extracts repeat identifiers and criteria
        # deliberately. This rule concerns repeated promotional prose; the
        # technical artifacts retain their separate truth and identity gates.
        prose = re.sub(r"<(table|pre|dl)\b[^>]*>[\s\S]*?</\1>", " ", block, flags=re.I)
        prose = re.sub(r'<span\b[^>]*data-trail-memory="true"[^>]*>[\s\S]*?</span>', " ", prose, flags=re.I)
        if rel == "quantitativos-orcamento-obras/index.html" and sid == "exemplos-conferiveis":
            prose, inventory_problems = _prose_without_contextual_csv_inventories(prose)
            problems.extend(f"{rel}#{sid}: {problem}" for problem in inventory_problems)
        rows = _norm_sentences(_visible(prose))
        for sentence in set(rows):
            if any(tok in sentence for tok in REPEAT_ALLOWED):
                continue
            seen.setdefault(sentence, set()).add(sid)
            if rows.count(sentence) > 1:
                problems.append(f"{rel}#{sid}: frase repetida {rows.count(sentence)}x na mesma seção: {sentence[:110]!r}")
    for sentence, sids in sorted(seen.items()):
        if len(sids) > 1:
            problems.append(f"{rel}: frase repetida em {sorted(sids)}: {sentence[:110]!r}")

    if rel in LABEL_DENSITY_ROUTES:
        # 2. Rótulo demonstrativo uma vez por prova: ocorrências visíveis de
        #    'demonstrativ' por seção <= nº de figure/table (mínimo 1: a
        #    ressalva 'amostra desta página' de Condições e limites).
        for sid, block in sections:
            labels = _count(r"demonstrativ", _visible(block))
            allowed = max(1, _proof_count(block))
            if labels > allowed:
                problems.append(f"{rel}#{sid}: {labels} rótulos demonstrativos para {allowed} prova(s)")

    if rel == "seguranca-trabalho-apoio-tecnico/index.html":
        # RESSALVAS-01: limite material uma vez por contexto (tabela do método +
        # Condições e limites).
        n = _count(r"ato m[eé]dico", main_text)
        if n > 2:
            problems.append(f"{rel}: 'ato médico' {n}x no <main> (máximo 2)")
    if rel == "assistencia-tecnica-pericial-engenharia/index.html":
        # RESSALVAS-05: a distinção de papéis fica inteira no herói e em #distincoes.
        n = _count(r"per[íi]to do ju[íi]zo|per[íi]cia do ju[íi]zo", main_text)
        if n > 4:
            problems.append(f"{rel}: 'perito/perícia do juízo' {n}x no <main> (máximo 4)")
        # B-09: verificação de conflito em no máximo quatro seções com função
        # distinta (condição em Em 30 segundos, passo 1 do método, instrução em
        # como contratar, sequência do contato).
        with_conflict = [
            sid for sid, block in sections
            if re.search(r"verific\w*[^.]{0,80}conflito|conflito[^.]{0,80}verific", _visible(block), re.I)
        ]
        if len(with_conflict) > 4:
            problems.append(f"{rel}: verificação de conflito em {len(with_conflict)} seções {with_conflict} (máximo 4)")
        # B-10: a triagem pré-litígio é um pedido nomeado, não só prosa do método.
        if not re.search(r"pr[ée]-lit[íi]gio", main_text, re.I):
            problems.append(f"{rel}: não explica o apoio técnico pré-litígio")
    if rel == "inspecao-diagnostico-edificacoes/index.html":
        # A-03(b): recebimento, reforma e o construído precisam de critérios
        # e entregas próprios. A apresentação comercial descreve o trabalho;
        # não exige uma demonstração hipotética como prova de execução.
        for term in ("recebimento", "reforma", "constru[íi]do"):
            if not re.search(term, main_text, re.I):
                problems.append(f"{rel}: conteúdo não explica '{term}'")
        desc = re.search(r'<meta\s+content="([^"]*)"\s+name="description"', html, re.I)
        if not desc or not re.search(r"constru[íi]do|as-built", desc.group(1), re.I):
            problems.append(f"{rel}: meta description não nomeia o construído/as-built")
        applications = re.findall(r"<(?:article|li)\b[^>]*>[\s\S]*?</(?:article|li)>", main, re.I)
        for topic, criteria in (
            (r"recebimento", r"condi[çc][ãa]o|aceite|corre[çc][ãa]o|ressalva"),
            (r"reforma", r"interfer[êe]ncias|prioridades|requisitos|interven[çc][ãa]o"),
            (r"constru[íi]do|as-built", r"reconcilia|lacunas|documenta[çc][ãa]o|documentos"),
        ):
            if not any(
                re.search(rf"<h3\b[^>]*>[^<]*(?:{topic})", block, re.I)
                and re.search(criteria, _visible(" ".join(re.findall(r"<p\b[^>]*>[\s\S]*?</p>", block, re.I))), re.I)
                for block in applications
            ):
                problems.append(f"{rel}: aplicação '{topic}' sem critério técnico próprio")
        scope = next((block for _, block in sections if 'data-commercial-presentation="technical-scope"' in block), "")
        records = re.findall(r"<article\b[^>]*>[\s\S]*?</article>", scope, re.I)
        if len(records) < 3 or any(
            not re.search(r"<h3\b[^>]*>[^<]+</h3>", record, re.I)
            or len(re.findall(r"<p\b[^>]*>[\s\S]*?</p>", record, re.I)) < 2
            or not re.search(r"<strong>Entrega:</strong>\s*\S", record, re.I)
            for record in records
        ):
            problems.append(f"{rel}: critérios técnicos precisam relacionar três análises às respectivas entregas")
        if re.search(r"caso real|case de sucesso|portf[óo]lio|economia comprovada", _visible(scope), re.I):
            problems.append(f"{rel}: escopo técnico apresentado como comprovação de caso executado")
    if rel == "casos/index.html":
        # RESSALVAS-06: a ressalva sintética (hipotético) em no máximo duas
        # seções: topo e prova-autorizada.
        with_hypo = [sid for sid, block in sections if re.search(r"hipot[ée]tic", _visible(block), re.I)]
        if len(with_hypo) > 2:
            problems.append(f"{rel}: ressalva 'hipotético' em {len(with_hypo)} seções {with_hypo} (máximo 2)")
    if rel in ("casos/medicao-glosa-demonstrativo/index.html", "casos/aditivo-art125-demonstrativo/index.html"):
        # RESSALVAS-07: cabeçalho (badge + h1) com no máximo dois rótulos;
        # Limitação com um só item de ressalva sintética.
        head = re.search(r'<div class="svc-open__copy">([\s\S]*?)</div>', main, re.I)
        n = _count(r"demonstrativ", _visible(head.group(1) if head else ""))
        if n > 2:
            problems.append(f"{rel}: {n} rótulos demonstrativos no cabeçalho (máximo 2: selo e título)")
        limit = re.search(r"<h3>Limita[çc][ãa]o</h3>\s*<ul>([\s\S]*?)</ul>", main, re.I)
        items = re.findall(r"<li\b[^>]*>[\s\S]*?</li>", limit.group(1) if limit else "", re.I)
        synthetic = [i for i in items if re.search(r"demonstrativ|ilustrativ|hipot", _visible(i), re.I)]
        if len(synthetic) > 1:
            problems.append(f"{rel}: Limitação com {len(synthetic)} itens de ressalva sintética (máximo 1)")
    return problems


# Asserções que dependem de outro workstream da mesma campanha (WS-B, texto de
# /servicos/#servico-avaliacao). Só reprovam quando o arquivo alvo tiver mudado
# em relação à base fedb4768b; até lá ficam registradas como pendentes.
BASE_BLOBS = {"servicos/index.html": "9451174ec55e3cecd41c5c3b98ac915798e5cdab"}


def _git_blob_sha(path: Path) -> str:
    import hashlib

    body = path.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(body) + body).hexdigest()


def cross_workstream_problems(root: Path) -> tuple[list[str], list[str]]:
    """(problemas, pendências)."""
    problems: list[str] = []
    pending: list[str] = []
    servicos = root / "servicos/index.html"
    if not servicos.is_file():
        return problems, pending
    if _git_blob_sha(servicos) == BASE_BLOBS["servicos/index.html"]:
        pending.append("servicos/index.html#servico-avaliacao: partilha/garantia/desapropriação (WS-B) — arquivo ainda na base fedb4768b")
        return problems, pending
    main = _main_html(servicos.read_text(encoding="utf-8", errors="replace"))
    section = next((block for sid, block in _top_sections(main) if sid == "servico-avaliacao"), "")
    if not section:
        # a âncora pode ser um bloco interno (li/article) de uma seção maior
        m = re.search(r'<[a-z]+\b[^>]*id="servico-avaliacao"[^>]*>[\s\S]{0,4000}', main, re.I)
        section = m.group(0) if m else ""
    if not re.search(r"partilha|garantia|desapropria", _visible(section), re.I):
        problems.append("servicos/index.html#servico-avaliacao: não cita partilha, garantia ou desapropriação")
    return problems, pending


def redundancy_findings(root: Path) -> list[str]:
    out: list[str] = []
    for rel in RESSALVA_ROUTES:
        path = root / rel
        if not path.is_file():
            out.append(f"{rel}: ausente em {root}")
            continue
        out.extend(redundancy_problems(rel, path.read_text(encoding="utf-8", errors="replace")))
    return out


def test_ressalva_route_lists_are_explicit_and_disjoint() -> None:
    """A exclusão das rotas de projeto/orçamento é dado do gate, não comentário."""
    assert set(LABEL_DENSITY_ROUTES) <= set(RESSALVA_ROUTES), LABEL_DENSITY_ROUTES
    assert not set(RESSALVA_ROUTES) & set(RESSALVA_ROUTES_DEFERRED), "rota nas duas listas"
    for rel in RESSALVA_ROUTES + RESSALVA_ROUTES_DEFERRED:
        assert (ROOT / rel).is_file(), rel
    # A exclusão é evidenciada, não tautológica: com a rota adiada dentro da
    # lista, a regra 1 tem de apontar algo. Quando deixar de apontar, a
    # exclusão perdeu o motivo e a rota deve ir para RESSALVA_ROUTES.
    original = globals()["RESSALVA_ROUTES"]
    try:
        globals()["RESSALVA_ROUTES"] = original + RESSALVA_ROUTES_DEFERRED
        for rel in RESSALVA_ROUTES_DEFERRED:
            html = (ROOT / rel).read_text(encoding="utf-8", errors="replace")
            assert redundancy_problems(rel, html), f"{rel}: regra 1 já não aponta nada; mover para RESSALVA_ROUTES"
    finally:
        globals()["RESSALVA_ROUTES"] = original
    for rel in RESSALVA_ROUTES_DEFERRED:
        assert redundancy_problems(rel, "<main><p>x</p></main>") == [], f"{rel}: rota adiada está sendo avaliada"


def test_redundancy_rule_catches_repeated_reservation_and_leaves_single_statement_alone() -> None:
    """Contra-prova sintética: repetição reprova; uma afirmação por contexto passa."""
    rel = "seguranca-trabalho-apoio-tecnico/index.html"
    repeated = (
        "<main><section id=\"a\"><p>Dependência de médico do trabalho ou de higienista fica explícita quando o escopo a exigir.</p></section>"
        "<section id=\"b\"><p>Dependência de médico do trabalho ou de higienista fica explícita quando o escopo a exigir.</p></section></main>"
    )
    got = redundancy_problems(rel, repeated)
    assert any("frase repetida" in g for g in got), got
    single = repeated.replace("<section id=\"b\"><p>Dependência de médico do trabalho ou de higienista fica explícita quando o escopo a exigir.</p>", "<section id=\"b\"><p>Peça ausente permanece ausente.</p>")
    assert not any("frase repetida" in g for g in redundancy_problems(rel, single)), redundancy_problems(rel, single)
    labels = (
        "<main><section id=\"amostra\"><p>Exemplo demonstrativo: um canteiro.</p><figure><figcaption><span class=\"tag\">Exemplo demonstrativo</span></figcaption></figure>"
        "<dl><dd>Exemplo demonstrativo</dd></dl></section></main>"
    )
    assert any("rótulos demonstrativos" in g for g in redundancy_problems(rel, labels)), redundancy_problems(rel, labels)
    one_label = labels.replace("<p>Exemplo demonstrativo: um canteiro.</p>", "<p>Um canteiro sintético.</p>").replace("<dd>Exemplo demonstrativo</dd>", "<dd>Nenhum</dd>")
    assert not any("rótulos demonstrativos" in g for g in redundancy_problems(rel, one_label)), redundancy_problems(rel, one_label)
    dense = "<main><section id=\"x\"><p>Não inclui ato médico.</p><p>Nem ato médico.</p><p>Sem ato médico.</p></section></main>"
    assert any("ato médico" in g for g in redundancy_problems(rel, dense)), redundancy_problems(rel, dense)
    assert not redundancy_problems("servicos/index.html", repeated), "regra restrita às rotas do workstream"


def test_csv_inventories_preserve_context_and_do_not_hide_repeated_prose() -> None:
    rel = "quantitativos-orcamento-obras/index.html"
    # The commercial page now explains the contracted technical work.  Keep
    # the demonstrative-download exception covered with an explicit fixture,
    # rather than requiring a teaching example to remain in the sales journey.
    def inventory(context: str, source: str) -> str:
        links = " ".join(
            f'<a href="/casos/{source}/data/{name}.csv">{name}.csv</a>'
            for name in ("quantitativos", "orcamento", "coordenacao", "revisao")
        )
        return (
            f'<article class="qty-proof-entrance" data-proof-entrance="{context}" '
            f'data-demonstrative-id="{source}">'
            f'<p class="qty-proof-files">Arquivos abertos deste recorte: {links}.</p>'
            '</article>'
        )

    document = (
        '<main><section id="exemplos-conferiveis">'
        + inventory("edificacao", "demonstrativo-projeto-privado")
        + inventory("infraestrutura", "demonstrativo-infraestrutura")
        + '</section></main>'
    )
    assert not redundancy_problems(rel, document)
    moved = document.replace('id="exemplos-conferiveis"', 'id="inventario-deslocado"', 1)
    assert moved != document
    assert any("frase repetida" in item for item in redundancy_problems(rel, moved))
    common = "<p>A proposta considera disciplinas, revisões e critérios de medição.</p>"
    repeated = document.replace("</article>", common + "</article>")
    assert any("frase repetida" in item for item in redundancy_problems(rel, repeated))
    first_href = "/casos/demonstrativo-projeto-privado/data/quantitativos.csv"
    second_href = "/casos/demonstrativo-infraestrutura/data/quantitativos.csv"
    inventory = re.search(r'<p class="qty-proof-files">[\s\S]*?</p>', document).group(0)
    mutations = [
        document.replace(second_href, first_href),
        document.replace(second_href, second_href.replace(".csv", ".txt")),
        document.replace(second_href, second_href.replace("quantitativos.csv", "outro.csv")),
        document.replace(inventory, inventory + inventory, 1),
        document.replace('data-proof-entrance="edificacao"', '', 1),
        document.replace(inventory, inventory.replace("</p>", " A proposta considera disciplinas, revisões e critérios de medição.</p>"), 1),
    ]
    for changed in mutations:
        assert changed != document
        assert any("inventário demonstrativo" in item for item in redundancy_problems(rel, changed))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--require-artifact", action="store_true")
    parser.add_argument("--manifest", type=Path, help="artifact inventory (default seo/PUBLIC-ARTIFACT-MANIFEST.json)")
    parser.add_argument("--json", type=Path, help="write the findings map here")
    args = parser.parse_args()
    for test in (
        test_detector_catches_fragmentation_backstage_and_empty_completeness,
        test_detector_leaves_material_truth_examples_and_enumerated_offers_alone,
        test_enumeration_rule_is_the_contract_rule,
        test_coverage_refuses_a_smaller_universe,
        test_contact_paths_reject_public_only_invitation_and_budget_as_inspection,
        test_redundancy_rule_catches_repeated_reservation_and_leaves_single_statement_alone,
        test_csv_inventories_preserve_context_and_do_not_hide_repeated_prose,
        test_ressalva_route_lists_are_explicit_and_disjoint,
    ):
        test()
        print(f"OK {test.__name__}")
    try:
        found, scanned, coverage = scan(args.root, require_artifact=args.require_artifact, manifest=args.manifest)
    except ValueError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    total = sum(len(v) for hits in found.values() for v in hits.values())
    print(f"SCANNED: {len(scanned)} html files under {args.root}")
    print(f"PUBLIC FINDINGS: {len(found)} routes, {total} occurrences")
    by_rule: dict[str, int] = {}
    for hits in found.values():
        for rule_id, snippets in hits.items():
            by_rule[rule_id] = by_rule.get(rule_id, 0) + len(snippets)
    for rule_id, n in sorted(by_rule.items(), key=lambda kv: -kv[1]):
        print(f"  {rule_id:28} {n:5}")
    if args.json:
        args.json.write_text(
            json.dumps({"scanned": len(scanned), "coverage": coverage, "findings": found}, ensure_ascii=False, indent=1),
            encoding="utf-8",
        )
    bad = [f"coverage: {problem}" for problem in coverage]
    bad.extend(f"contact: {problem}" for problem in contact_path_findings(args.root))
    bad.extend(f"ressalvas: {problem}" for problem in redundancy_findings(args.root))
    cross_problems, cross_pending = cross_workstream_problems(args.root)
    bad.extend(f"ws-b: {problem}" for problem in cross_problems)
    for row in cross_pending:
        print(f"PENDING (a ligar no fechamento): {row}")
    for rel, hits in sorted(found.items()):
        for rule_id, snippets in sorted(hits.items()):
            for snippet in snippets:
                bad.append(f"{rel}: '{rule_id}' {snippet!r}")
    if bad:
        print(f"\nFAIL ({len(bad)}):")
        for line in bad:
            print("  " + line)
        return 1
    print("\nPASS: the public surface presents an integral solution")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
