#!/usr/bin/env python3
"""Inbound-first remediation for CONFENGE public surface (P0).

Does NOT auto-approve editorial pages (HUMAN_APPROVED / INDEXABLE).
Coordinates with PR #10 human packet: Wave 1 approval remains human-only.

Actions:
  1. Build URL disposition matrix (CSV/JSON) under docs/seo/
  2. Filter /conteudos/ hub + feed to indexable-only
  3. Unify brand shell (nav/footer/org schema) on public content pages
  4. Rewrite machine FAQ / "Converta a discussão" on indexable pages
  5. Filter related links to indexable peers
  6. Fix radar empty-state CTA + noindex when no publish items
"""

from __future__ import annotations

import csv
import html as html_lib
import json
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, quote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.site.apply_article_pillar_form import (# noqa: E402
    PILLAR_ANCHOR,
    form_target,
    frozen_articles,
    service_map,
)
from scripts.site.brand import (# noqa: E402
    footer_blurb,
    load_brand,
    org_description,
    wa_url,
)
from scripts.site.inbound_gates import (# noqa: E402
    is_indexable_html,
    is_noindex,
    path_to_url,
    robots_of,
    strip_html,
)

SITE = "https://confenge.com.br"
TODAY = date.today().isoformat()

# Historical first-cohort lock. Later exact migrations come from the legacy
# URL inventory, not from edits to this historical set.
# /conteudos/limite-aditivo-25-50-obra-publica/ was un-superseded in
# organic-striking-distance-cro-01: it is the self-canonical answer for the
# specific limit query. Residual overlap with the existing Lei 14.133 sibling
# is recorded in the experiment, not solved by keeping this 301.
SUPERSEDED_URLS = frozenset(
    {
        "/conteudos/desconto-da-proposta-em-item-novo-aditivo/",
    }
)

# disposition=consolidar peers that remain on the public library until a real
# consolidation 301 lands. Not derived from live robots (avoids circular hub truth).
# When a consolidar peer is redirected or retired, remove it from this set.
STILL_PUBLISHED_CONSOLIDAR_URLS = frozenset(
    {
        "/conteudos/matriz-de-riscos-reequilibrio-economico-financeiro/",
    }
)

OLD_ORG = (
    "Diretoria B2G fracionada para construtoras e empresas de engenharia: "
    "inteligência de mercado, decisão de participação, proposta, proteção de "
    "margem e riscos em contratos públicos."
)
OLD_FOOTER = (
    "Diretoria B2G fracionada para construtoras: decisão de participação, "
    "proposta, proteção de margem e gestão de riscos em contratos públicos."
)

CLUSTER_JOURNEY = {
    "medicoes-glosas-obras-publicas": "contrato",
    "aditivos-obras-publicas": "contrato",
    "reequilibrio-obras-publicas": "contrato",
    "atrasos-prorrogacao-obras-publicas": "contrato",
    "defesa-tecnica-contratos-publicos": "contrato",
    "acompanhamento-contratos-obras": "contrato",
    "diagnostico-pre-licitacao": "edital",
    "auditoria-orcamento-licitacao": "edital",
}

CLUSTER_OFFER = {
    "contrato": "contract-defense",
    "edital": "bid-room",
    "operacao": "diretoria-b2g",
}

# Versioned public stage classification (generation-time; never runtime title guesswork).
STAGE_CLASSIFICATION_PATH = ROOT / "data" / "site" / "content-stage-classification.json"
LEGACY_URL_INVENTORY_PATH = ROOT / "data" / "organic" / "legacy-url-inventory.json"
ALLOWED_STAGES = frozenset({"antes", "durante", "conflito"})
_STAGE_CLASSIFICATION_CACHE: dict[str, Any] | None = None


def _public_path(value: str) -> str:
    """Normalize an inventory URL to the public path used by the registry."""
    value = value.strip()
    if value.startswith(SITE):
        value = value[len(SITE):]
    if not value.startswith("/"):
        raise ValueError(f"Public URL must be internal to {SITE}: {value!r}")
    if value != "/" and not value.endswith("/") and "." not in value.rsplit("/", 1)[-1]:
        value += "/"
    return value


def load_terminal_migrations() -> dict[str, dict[str, Any]]:
    """Load explicit 301 decisions from the canonical legacy URL inventory."""
    if not LEGACY_URL_INVENTORY_PATH.exists():
        raise FileNotFoundError(
            f"Missing canonical legacy inventory: {LEGACY_URL_INVENTORY_PATH}"
        )
    inventory = json.loads(LEGACY_URL_INVENTORY_PATH.read_text(encoding="utf-8"))
    migrations: dict[str, dict[str, Any]] = {}
    for item in inventory.get("items") or []:
        if item.get("status") != "301_redirect":
            continue
        source = _public_path(str(item.get("legacy_url") or ""))
        migrations[source] = item
    return migrations


def library_migration_target(url: str, migrations: dict[str, dict[str, Any]]) -> str:
    """Resolve a superseded library URL using the canonical legacy inventory."""
    migration = migrations.get(url, {})
    target = _public_path(str(migration.get("destination") or ""))
    if target == "/" or target == url or target in migrations:
        raise ValueError(f"Invalid direct library migration: {url} -> {target}")
    canonical = f"{SITE}{target}"
    if migration.get("canonical") != canonical:
        raise ValueError(f"Library migration canonical does not match destination: {url}")
    return canonical


def terminal_library_urls(migrations: dict[str, dict[str, Any]]) -> set[str]:
    """Keep known library donors outside discovery, irrespective of HTML robots."""
    return set(SUPERSEDED_URLS) | {
        url for url in migrations if re.fullmatch(r"/conteudos/[^/]+/", url)
    }


def load_stage_classification() -> dict[str, Any]:
    """Load versioned slug/pillar → stage map from data/site."""
    global _STAGE_CLASSIFICATION_CACHE
    if _STAGE_CLASSIFICATION_CACHE is not None:
        return _STAGE_CLASSIFICATION_CACHE
    if not STAGE_CLASSIFICATION_PATH.exists():
        raise FileNotFoundError(
            f"Missing stage classification: {STAGE_CLASSIFICATION_PATH}"
)
    data = json.loads(STAGE_CLASSIFICATION_PATH.read_text(encoding="utf-8"))
    allowed = set(data.get("allowed_stages") or list(ALLOWED_STAGES))
    if allowed != ALLOWED_STAGES:
        raise ValueError(
            f"content-stage-classification allowed_stages must be {sorted(ALLOWED_STAGES)}"
)
    _STAGE_CLASSIFICATION_CACHE = data
    return data


def resolve_content_stage(
    *,
    slug: str,
    pillar: str = "",
    classification: dict[str, Any] | None = None,
) -> str:
    """Deterministic stage for a public guide. Prefers slug override, then pillar."""
    data = classification or load_stage_classification()
    overrides = data.get("slug_overrides") or {}
    if slug in overrides:
        stage = str(overrides[slug]).strip()
    else:
        pillar_map = data.get("pillar_to_stage") or {}
        stage = str(pillar_map.get(pillar) or "").strip()
    if stage not in ALLOWED_STAGES:
        raise ValueError(
            f"No valid stage for slug={slug!r} pillar={pillar!r} "
            f"(got {stage!r}; allowed {sorted(ALLOWED_STAGES)})"
)
    return stage


def _read(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="replace")


def _write(p: Path, text: str) -> None:
    p.write_text(text, encoding="utf-8")


def _normalize_conteudos_url(path: str) -> str:
    path = path.strip()
    if path.startswith("http"):
        path = re.sub(r"^https?://[^/]+", "", path)
    if not path.startswith("/"):
        path = "/" + path
    if path.startswith("/conteudos/") and path.rstrip("/") != "/conteudos" and not path.endswith("/"):
        path = path + "/"
    return path


def indexable_map() -> dict[str, bool]:
    """url path -> indexable for conteudos children (superseded always false)."""
    out: dict[str, bool] = {}
    terminal = terminal_library_urls(load_terminal_migrations())
    for p in (ROOT / "conteudos").glob("*/index.html"):
        url = f"/conteudos/{p.parent.name}/"
        if url in terminal:
            out[url] = False
            continue
        out[url] = is_indexable_html(_read(p))
    return out


def force_noindex_superseded_pages() -> dict[str, Any]:
    """Superseded HTML keeps a file for history, but must not compete for indexation."""
    migrations = load_terminal_migrations()
    touched = 0
    for url in sorted(terminal_library_urls(migrations)):
        p = ROOT / url.strip("/") / "index.html"
        if not p.exists():
            continue
        html = _read(p)
        new = html
        new = re.sub(
            r'name="robots" content="[^"]+"',
            'name="robots" content="noindex,follow"',
            new,
            count=1,
)
        new = re.sub(
            r'content="[^"]+" name="robots"',
            'content="noindex,follow" name="robots"',
            new,
            count=1,
)
        if migrations.get(url, {}).get("action") == "consolidate_duplicate_to_query_owner":
            canonical = library_migration_target(url, migrations)
            new, found = re.subn(
                r'<link\b(?=[^>]*\brel="canonical")[^>]*>',
                f'<link href="{canonical}" rel="canonical"/>',
                new,
                count=1,
            )
            if found != 1:
                raise ValueError(f"Missing canonical on superseded library page: {url}")
            new, found = re.subn(
                r'<meta\b(?=[^>]*\bproperty="og:url")[^>]*>',
                f'<meta content="{canonical}" property="og:url"/>',
                new,
                count=1,
            )
            if found != 1:
                raise ValueError(f"Missing og:url on superseded library page: {url}")
        if new != html:
            _write(p, new)
            touched += 1
    return {"pages_noindexed": touched}


def build_nav_html(brand: dict[str, Any], current: str | None = None) -> tuple[str, str, str]:
    nav = (brand.get("navigation") or {}).get("desktop") or []
    cta = (brand.get("navigation") or {}).get("cta") or {
        "label": "Falar com a CONFENGE",
        "href": "/#formulario-contato",
    }
    desktop_parts = []
    mobile_parts = []
    for n in nav:
        href = n["href"]
        label = n["label"]
        cur = ' aria-current="page"' if current and href.rstrip("/") == current.rstrip("/") else ""
        desktop_parts.append(
            f'<a data-cta-position="header_nav" href="{href}"{cur}>{label}</a>'
        )
        mobile_parts.append(
            f'<a data-cta-position="mobile_nav" href="{href}"{cur}>{label}</a>'
        )
    desktop = "\n".join(desktop_parts)
    mobile = "".join(mobile_parts)
    cta_html = (
        f'<a class="button button-primary header-cta" href="{cta["href"]}">{cta["label"]}</a>'
)
    mobile_cta = f'<a class="button button-primary" href="{cta["href"]}">{cta["label"]}</a>'
    header = f"""<header class="site-header" id="inicio">
<div class="container header-inner">
<a aria-label="CONFENGE, página inicial" class="brand" href="/"><img alt="CONFENGE Inteligência Técnica" height="58" src="/assets/logo-confenge-500-f8a83f6d.png" width="224"/></a>
<nav aria-label="Navegação principal" class="desktop-nav">
{desktop}
</nav>
{cta_html}
<button aria-controls="mobile-menu" aria-expanded="false" aria-label="Abrir menu" class="menu-toggle" type="button">
<svg class="icon menu-open"><use href="#i-menu"></use></svg><svg class="icon menu-close"><use href="#i-close"></use></svg>
</button>
</div>
<nav aria-label="Navegação móvel" class="mobile-nav" id="mobile-menu">
{mobile}
{mobile_cta}
</nav>
</header>"""
    return header, desktop, cta["label"]


def _footer_nav_html(brand: dict[str, Any]) -> str:
    """Build footer navigation links from brand.json, never legacy /#atuacao anchors."""
    nav = (brand.get("navigation") or {}).get("desktop") or []
    parts = ['<a href="/">Início</a>']
    seen = {"/"}
    for n in nav:
        href = (n.get("href") or "").strip()
        label = (n.get("label") or "").strip()
        if not href or href in seen:
            continue
        # Drop legacy home-fragment anchors that no longer exist as public sections
        if href in {"/#atuacao", "/#diferenciais", "/#metodo", "/#servicos"}:
            continue
        seen.add(href)
        parts.append(f'<a href="{html_lib.escape(href)}">{html_lib.escape(label)}</a>')
    if "/conteudos/" not in seen:
        parts.append('<a href="/conteudos/">Biblioteca técnica</a>')
    if not any("especialista" in p for p in parts):
        parts.append('<a href="/especialista/tiago-jun-sasaki/">Especialista</a>')
    if "/#contato" not in seen and not any("contato" in p.lower() for p in parts):
        parts.append('<a href="/#contato">Contato</a>')
    return "".join(parts)


def patch_shell(html: str, brand: dict[str, Any], *, current: str | None = None) -> str:
    org = org_description(brand)
    foot = footer_blurb(brand)
    header, _, _ = build_nav_html(brand, current=current)

    # Replace entire header block
    html2, n = re.subn(
        r"<header class=\"site-header\"[^>]*>.*?</header>",
        header,
        html,
        count=1,
        flags=re.S,
)
    if n:
        html = html2

    # Footer blurb
    if OLD_FOOTER in html:
        html = html.replace(OLD_FOOTER, foot)
    html = re.sub(
        r'(<div class="footer-brand"><img[^>]*/>)<p>[^<]*</p>',
        rf"\1<p>{html_lib.escape(foot)}</p>",
        html,
        count=1,
)

    # Footer navigation: replace whole link block under Navegação
    footer_links = _footer_nav_html(brand)
    html2, n = re.subn(
        r'(<div class="footer-links"><strong>Navegação</strong>)(.*?)(</div>)',
        rf"\1{footer_links}\3",
        html,
        count=1,
        flags=re.S,
)
    if n:
        html = html2
    # Safety: strip any residual legacy anchors anywhere in public HTML
    for bad in ("/#atuacao", "/#diferenciais", "/#metodo"):
        if bad in html:
            html = html.replace(f'href="{bad}"', 'href="/#contato"')

    # Org description in JSON-LD (Organization description field)
    if OLD_ORG in html:
        html = html.replace(OLD_ORG, org)
    # Also catch compact JSON without spaces variants already covered by OLD_ORG

    return html


# Natural FAQ bank keyed by slug for indexable pages with machine residue
NATURAL_FAQ: dict[str, list[tuple[str, str]]] = {
    "atraso-na-medicao-obra-publica": [
        (
            "A medição atrasada autoriza cobrar juros ou reter serviço?",
            "Depende do contrato e da prova do atraso. Isole o valor executado, a data de envio do boletim e a obrigação da fiscalização de apreciar. Juros e medidas de preservação exigem cronologia e comunicação formal, não basta reclamação oral.",
),
        (
            "Quais documentos montar primeiro quando a medição não anda?",
            "Contrato e critério de medição, boletim assinado ou protocolado, diário de obra, fotos e comprovante de entrega. Em seguida, notificação pedindo apreciação em prazo razoável.",
),
        (
            "O maior risco prático é qual?",
            "Continuar executando sem registro do impasse e misturar glosa com atraso de apreciação. Isso enfraquece cobrança e confunde o que é direito líquido com o que ainda está em controvérsia.",
),
    ],
    "atraso-obra-culpa-administracao": [
        (
            "O que diferencia culpa da Administração de atraso da obra?",
            "Atraso da obra é o desvio frente ao cronograma. Culpa da Administração exige dever do órgão, evento contemporâneo e nexo com o caminho crítico. Sem os três, a causa não fica atribuída à Administração no processo.",
),
        (
            "Frente não liberada basta como prova?",
            "Não. Precisa da data em que a equipe estava apta, do obstáculo específico, de quem deveria removê-lo e do efeito nas atividades sucessoras. Diário genérico de 'aguardando liberação' não fecha o nexo.",
),
        (
            "Atraso de pagamento entra na mesma cadeia de nexo?",
            "Só se a falta de pagamento tiver interrompido a frente e isso estiver registrado. Pagamento atrasado com equipe produzindo prova outro pedido; não substitui o nexo físico do atraso.",
),
    ],
    "aditivo-empreitada-por-preco-global": [
        (
            "Empreitada global impede aditivo?",
            "Não automaticamente. O regime define como se mede o objeto, mas alterações de projeto, quantitativos ou condições supervenientes ainda precisam de enquadramento nos arts. 124 e 125 da Lei 14.133 e no contrato.",
),
        (
            "O que provar antes de protocolar o aditivo?",
            "Descrição técnica da mudança, nexo com o projeto ou ordem da Administração, planilha do impacto e saldo percentual de alterações. Sem isso o pedido vira diligência eterna.",
),
        (
            "Qual o risco de executar sem termo?",
            "Serviço fora do papel vira disputa de preço e de legitimidade. Registre ordem, execute só o indispensável à segurança quando couber, e formalize o termo sem demora.",
),
    ],
    "administracao-local-orcamento-obra-publica": [
        (
            "Administração local vai no BDI ou em item próprio?",
            "Depende da metodologia do edital e da natureza do custo. O erro é duplicar ou omitir. Compare planilha, composições e regras de BDI do órgão antes de fechar a proposta.",
),
        (
            "O que validar primeiro na planilha?",
            "Critério do edital para custos indiretos, composições de canteiro/equipe local e coerência com o prazo. Só então discuta se o valor está no BDI ou em item discriminado.",
),
        (
            "Qual o risco prático?",
            "Proposta com administração local incoerente vira glosa na execução ou rejeição na análise de preços. Documente a premissa usada na oferta.",
),
    ],
    "comprovacao-exequibilidade-proposta-obra": [
        (
            "Quando a Administração pode exigir prova de exequibilidade?",
            "Quando o preço aparenta inexequível perante o edital e a legislação aplicável. A resposta deve mostrar composições, produtividade, BDI e premissas, sem fragilizar a planilha com improviso.",
),
        (
            "O que enviar na comprovação?",
            "Memórias de cálculo, cotações relevantes, premissas de produtividade e regime tributário coerente com a proposta. Evite anexos genéricos que não conversam com os itens questionados.",
),
        (
            "Qual o risco de uma resposta frágil?",
            "Desclassificação ou, pior, adjudicação de preço que a empresa não executa. Trate a comprovação como decisão de margem, não como formulário.",
),
    ],
    "data-base-orcamento-reajuste-obra-publica": [
        (
            "Por que a data-base importa tanto?",
            "Ela ancora reajuste e leitura de preços. Data-base errada distorce unitários e a margem ao longo do contrato.",
),
        (
            "O que checar no edital e na proposta?",
            "Data-base do orçamento de referência, índices de reajuste, periodicidade e se a proposta preserva a mesma lógica. Divergence vira glosa ou reajuste indevido.",
),
        (
            "Qual o erro mais comum?",
            "Assumir reajuste automático sem conferir índice, periodicidade e limites do contrato. Formalize a memória a cada ciclo.",
),
    ],
    "demolicao-nao-prevista-obra-publica": [
        (
            "Demolição fora da planilha é paga como?",
            "Como serviço não previsto ou alteração de escopo, se houver nexo com o projeto ou determinação da Administração. Sem registro, vira custo absorvido.",
),
        (
            "Quais provas reunir?",
            "Projeto, ordem ou interferência que gerou a demolição, medição do volume, fotos e comunicação tempestiva pedindo aditivo ou autorização.",
),
        (
            "Qual o risco de demolir e medir depois?",
            "Perder o nexo causal e o preço de referência. Avise antes, meça com fiscal e amarre ao termo aditivo quando couber.",
),
    ],
    "desconto-da-proposta-em-item-novo-aditivo": [
        (
            "O desconto da licitação se aplica a item novo?",
            "Em regra a Administração exige coerência com o desconto global da proposta, mas a formação do preço do item novo deve considerar composição real e o regime legal. Não há atalho automático sem base no edital/contrato.",
),
        (
            "Como montar o preço do item novo?",
            "Composição unitária, produtividade, BDI coerente e memória que explique desvios em relação à referência. Documente o desconto aplicado ou a justificativa técnica de não aplicar cegamente.",
),
        (
            "Qual o risco?",
            "Aceitar preço defasado para 'passar' o aditivo e destruir margem, ou inflar item e gerar glosa. Trate como formação de preço, não como barganha informal.",
),
    ],
    "empreitada-preco-global-preco-unitario": [
        (
            "Global ou unitária: o que muda na gestão?",
            "No global, o objeto e o risco de quantitativo pesam mais; no unitário, a medição item a item. A escolha do edital define como se prova e se altera o contrato.",
),
        (
            "O que a construtora deve ler no edital?",
            "Regime de execução, critério de medição, limites de alteração e matriz de riscos. Isso define se um desvio vira aditivo, reequilíbrio ou risco absorvido.",
),
        (
            "Qual o erro prático?",
            "Gerir um contrato global como se fosse unitário (ou o contrário) e perder prova de medição. Adapte diário, boletim e controle ao regime.",
),
    ],
    "fiscal-nao-assina-medicao-obra-publica": [
        (
            "Sem assinatura do fiscal a medição nunca pode ser cobrada?",
            "A falta de assinatura não apaga o serviço executado, mas enfraquece o recebimento se não houver registro contemporâneo, medições parciais, diário e notificação do impasse.",
),
        (
            "O que fazer nas primeiras 48 horas?",
            "Protocolar o boletim, registrar no diário a recusa ou o silêncio, notificar pedindo apreciação e preservar fotos/quantitativos. Não deixe o impasse só no WhatsApp.",
),
        (
            "Quando escalar?",
            "Quando o silêncio compromete caixa ou prazo e já há prova mínima de execução e de tentativa de regularizar a medição.",
),
    ],
    "glosa-por-qualidade-obra-publica": [
        (
            "A Administração pode glosar a medição inteira por qualidade?",
            "Glosa deve ser proporcional ao defeito demonstrado e ao critério contratual. Glosa total sem laudo ou sem oportunidade de saneamento costuma ser frágil, mas contestar exige prova técnica, não só indignação.",
),
        (
            "O que anexar na contestação?",
            "Critério de aceite do contrato, laudos/ensaios, diário, fotos e memória do trecho glosado versus o executado. Peça liberação da parcela incontroversa se houver.",
),
        (
            "Qual o risco de aceitar glosa calado?",
            "Criar precedente e corroer margem em medições futuras. Conteste no prazo e separe o que é retrabalho legítimo do que é glosa indevida.",
),
    ],
    "matriz-de-riscos-reequilibrio-economico-financeiro": [
        (
            "A matriz de riscos impede todo reequilíbrio?",
            "Não. Ela aloca riscos, mas não apaga eventos fora da alocação, onerosidade excessiva ou fatos da Administração. Leia a matriz junto com o contrato e a prova do evento.",
),
        (
            "O que provar no pedido?",
            "Evento, nexo com a execução, quantificação e por que o risco não era da contratada segundo a matriz e a lei. Sem isso o pedido vira narrativa genérica.",
),
        (
            "Qual o erro comum?",
            "Pedir reequilíbrio sem confrontar a cláusula de matriz. A Administração responde com a alocação e o processo morre na origem.",
),
    ],
    "medicao-por-evento-obra-publica": [
        (
            "Medição por evento muda a prova?",
            "Sim. Em vez de quantitativo contínuo, o gatilho é o marco/evento contratado. Sem evidência do evento e do aceite, o pagamento trava.",
),
        (
            "O que controlar no canteiro?",
            "Definição clara do evento, registro de conclusão, aceite da fiscalização e impacto em cronograma. Evite ambiguidade de 'quase pronto'.",
),
        (
            "Qual o risco?",
            "Executar além do evento sem formalizar e não conseguir medir. Trave escopo e aceite por escrito.",
),
    ],
    "pagamento-parcial-etapa-empreitada-global": [
        (
            "Dá para receber parcial em empreitada global?",
            "Quando o contrato e o critério de medição permitem etapas ou percentuais de avanço. Sem base contratual, o 'parcial' vira favor informal e frágil.",
),
        (
            "Como documentar o avanço?",
            "Critério de medição, memorial de cálculo do percentual, boletim e evidências de campo. Separe o que é incontroverso do que ainda está em disputa.",
),
        (
            "Qual o risco de aceitar parcial sem ressalva?",
            "Abrir mão de diferenças e de juros sobre o restante. Reserve direitos por escrito ao receber.",
),
    ],
    "prorrogacao-prazo-obra-publica-documentos": [
        (
            "Vigência e prazo de execução pedem o mesmo instrumento?",
            "Em regra, não. Vigência de contrato por escopo segue o art. 111. Cronograma de execução, em impedimento, paralisação ou suspensão, segue o art. 115, § 5º, por apostila. O requerimento deve dizer qual dos dois está vencendo.",
),
        (
            "Protocolar depois do vencimento ainda organiza o pedido?",
            "O dossiê pode ser montado, mas a posição enfraquece. O calendário do protocolo começa quando o evento se caracteriza, não quando o prazo já acabou. A Lei não promete convalidação tardia.",
),
        (
            "A memória de custo vai no mesmo requerimento de prazo?",
            "Pode ir em anexo separado. Prazo e custo usam provas distintas. Juntar ociosidade sem série de custos mistura o pedido e atrasa a análise do órgão.",
),
    ],
    "resposta-notificacao-atraso-obra-publica": [
        (
            "Silêncio em notificação informal conta como confissão?",
            "Trate o recebimento como formal. Responda no canal do contrato. Silêncio não é peça jurídica de confissão, mas vira narrativa unilateral do órgão e piora a dosimetria.",
),
        (
            "Posso pedir dilação e exclusão de multa na mesma peça?",
            "Sim, como pedidos principal e subsidiário, cada um com anexo. Dilação sem nexo e exclusão sem cronologia costumam cair juntas. Numere os pedidos.",
),
        (
            "O que não escrever na resposta?",
            "Não admita 'atraso nosso' para parecer cooperativo. Não agrida o fiscal. Não anexe dossiê de custo como se fosse defesa. Não deixe parágrafo imputado sem resposta.",
),
    ],
    "sinapi-ou-sicro-obra-publica": [
        (
            "SINAPI ou SICRO: qual vale?",
            "A que o edital e a natureza do serviço indicarem. Rodovia e infraestrutura pesada costumam puxar SICRO; edificações, SINAPI, mas a regra do certame manda.",
),
        (
            "O que confrontar na proposta?",
            "Referência do edital, composições, BDI e ajustes locais. Misturar bases sem critério gera inexequibilidade aparente ou glosa.",
),
        (
            "Qual o risco de copiar composição genérica?",
            "Preço de referência incompatível com o serviço real. Ajuste produtividade e logística ao canteiro.",
),
    ],
}


def natural_converta_replacement(topic_phrase: str) -> str:
    """Replace machine 'Converta a discussão sobre X' with natural Portuguese."""
    topic = topic_phrase.strip()
    # Light cleanup: ensure readable
    return (
        f"Delimite o problema (valor, período, serviço afetado, decisão necessária e "
        f"responsável) antes de discutir {topic}. Objeto vago gera resposta vaga."
    )


def rewrite_machine_copy(html: str, slug: str, h1: str) -> str:
    """Rewrite machine FAQ blocks and Converta phrases for one page."""
    # Converta a discussão...
    def repl_converta(m: re.Match[str]) -> str:
        topic = m.group(1).strip()
        return natural_converta_replacement(topic)

    html = re.sub(
        r"Converta a discuss[aã]o sobre\s+(.+?)\s+em um objeto delimitado, com valor, período, serviço, decisão e responsável identificados\.",
        repl_converta,
        html,
        flags=re.I,
)
    # "O caso de {slug tokens} só se sustenta..." (allow inline tags)
    html = re.sub(
        r"O caso de\s+(?:<[^>]+>)?[a-záàâãéêíóôõúç0-9\s\-]{8,80}(?:</[^>]+>)?\s+s[oó] se sustenta[^.]*\.",
        "O desfecho depende de prova contemporânea, enquadramento contratual e quantificação do impacto, não de narrativa genérica.",
        html,
        flags=re.I,
)
    # "absorver custo ou risco de {slug} sem prova"
    html = re.sub(
        r"absorver custo ou risco de\s+[a-záàâãéêíóôõúç0-9\s\-]{8,60}\s+sem prova",
        "absorver custo ou risco sem prova documental suficiente",
        html,
        flags=re.I,
)

    faqs = NATURAL_FAQ.get(slug)
    if not faqs:
        # Generic natural FAQ from H1, only if machine FAQ present
        if not re.search(r"Qual documento deve ser lido primeiro em um caso de", html, re.I):
            return html
        title = h1.split("|")[0].strip()
        faqs = [
            (
                f"O que decide o desfecho em {title.lower()}?",
                "A prova contemporânea, o enquadramento contratual e a quantificação do impacto. Sem nexo entre fato, cláusula e valor, o pedido não se sustenta, qualquer que seja o tema.",
),
            (
                "Quais documentos reunir primeiro?",
                "Contrato e anexos, registros de campo (diário, fotos, medições), comunicações oficiais e memória de cálculo do impacto. Depois, enquadre o pedido (aditivo, prazo, pagamento, defesa).",
),
            (
                "Quando buscar apoio especializado?",
                "Quando o valor, o prazo ou o risco de sanção já supera o improviso interno, ou quando a Administração já formalizou glosa, notificação ou indeferimento.",
),
        ]

    faq_items = []
    ld_entities = []
    for q, a in faqs:
        faq_items.append(
            f"<details><summary>{html_lib.escape(q)}</summary><p>{html_lib.escape(a)}</p></details>"
)
        ld_entities.append(
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
)
    new_faq_html = (
        '<section class="article-faq"><p class="eyebrow">Perguntas frequentes</p>'
        "<h2>Dúvidas objetivas</h2>"
        f'<div class="faq-list">{"".join(faq_items)}</div></section>'
)
    html2, n = re.subn(
        r'<section class="article-faq">.*?</section>',
        new_faq_html,
        html,
        count=1,
        flags=re.S,
)
    if n:
        html = html2

    # Patch FAQPage nodes inside any JSON-LD script blocks
    def patch_script(m: re.Match[str]) -> str:
        raw = m.group(1)
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            return m.group(0)
        graph = data.get("@graph") if isinstance(data, dict) else None
        if isinstance(graph, list):
            for node in graph:
                if isinstance(node, dict) and node.get("@type") == "FAQPage":
                    node["mainEntity"] = ld_entities
            return (
                '<script type="application/ld+json">'
                + json.dumps(data, ensure_ascii=False, separators=(",", ":"))
                + "</script>"
)
        return m.group(0)

    html = re.sub(
        r'<script type="application/ld\+json">(\{.*?\})</script>',
        patch_script,
        html,
        flags=re.S,
)
    return html


def filter_related_links(html: str, indexable: dict[str, bool]) -> str:
    """Remove related cards pointing to noindex URLs; keep indexable only."""

    def filter_section(m: re.Match[str]) -> str:
        block = m.group(0)
        cards = re.findall(r'<a class="related-card"[^>]*>.*?</a>', block, re.S)
        kept = []
        for card in cards:
            hrefs = re.findall(r'href="(/conteudos/[^"]+)"', card)
            if not hrefs:
                kept.append(card)
                continue
            href = hrefs[0]
            if not href.endswith("/"):
                href = href + "/"
            if indexable.get(href, False):
                kept.append(card)
            # drop noindex
        if not kept:
            # keep section but empty grid with note? Better remove section
            return ""
        grid = f'<div class="related-grid">{"".join(kept)}</div>'
        # replace grid inside block
        block2 = re.sub(r'<div class="related-grid">.*?</div>', grid, block, count=1, flags=re.S)
        return block2

    return re.sub(
        r'<section class="related-section">.*?</section>',
        filter_section,
        html,
        flags=re.S,
)


# 2026-09-19 (INBOUND-RECEITA-20260919): o bloco pode ser <section> ou <aside>
# (fiscal-nao-assina-medicao-obra-publica usa <aside class="lead-inline">). Sem o
# <aside>, ``lead_inline_points_to_pillar`` devolvia False e o remediador
# regenerava o bloco, devolvendo o formulário à home.
LEAD_INLINE_RE = re.compile(r'<(section|aside) class="lead-inline"[^>]*>.*?</\1>', re.S)
EXISTING_FORM_HREF_RE = re.compile(r'<a [^>]*href="([^"]+)"[^>]*>Continuar pelo formulário</a>')
CONTEXTUAL_ARTICLE_CONTACT = {
    # A inabilitação já ocorreu. O pilar pré-licitação fica como orientação para
    # a próxima disputa, não como formulário para analisar o recurso atual.
    "/conteudos/recurso-inabilitacao-tecnica-licitacao/": "tiago.sasaki@confenge.com.br",
}


def article_form_target(origem: str, html: str) -> str:
    """Destino de "Continuar pelo formulário" num artigo: a mesma regra de
    ``scripts/site/apply_article_pillar_form.py`` (Tema principal ou
    ``path_overrides`` do content-service-map, com ``#captura-pilar`` presente
    no pilar); só sem pilar cai na home (``/#contato``)."""
    slug = origem.strip("/").split("/")[-1] if origem.startswith("/conteudos/") else ""
    if slug and slug not in frozen_articles():
        overrides, _labels = service_map()
        target = form_target(slug, html, overrides)
        if target:
            return target
    # Protegidos por hash (canário #389 e irmãs, aprovação hash-bound): o destino
    # já escrito no artigo prevalece; desde 2026-09-19 ele é o pilar, e reescrever
    # a home aqui reintroduziria o defeito que a campanha corrigiu.
    m = EXISTING_FORM_HREF_RE.search(html)
    if m and not re.fullmatch(r"/(?:\?[^#]*)?(?:#contato)?", html_lib.unescape(m.group(1))):
        return html_lib.unescape(m.group(1))
    return "/#contato"


def lead_inline_points_to_pillar(html: str) -> bool:
    """A lead-inline já leva o formulário ao pilar? Então fica como está
    (fail-closed): regenerá-la devolveria o formulário à home e trocaria o
    WhatsApp em frase natural pelo texto genérico da jornada."""
    m = LEAD_INLINE_RE.search(html)
    return bool(m and f'{PILLAR_ANCHOR}"' in m.group(0) and "Continuar pelo formulário" in m.group(0))


def preserve_contextual_article_contact(html: str, origem: str) -> bool:
    recipient = CONTEXTUAL_ARTICLE_CONTACT.get(origem)
    if recipient is None:
        return False
    lead = LEAD_INLINE_RE.search(html)
    hrefs = re.findall(r'<a\b[^>]*\bhref="([^"]+)"', lead.group(0)) if lead else []
    links = [urlsplit(html_lib.unescape(href)) for href in hrefs]
    if len(links) == 2:
        whatsapp, email = links
        if (
            (whatsapp.scheme, whatsapp.netloc) == ("https", "wa.me")
            and parse_qs(whatsapp.query).get("text")
            and (email.scheme, email.path) == ("mailto", recipient)
            and {"subject", "body"} <= parse_qs(email.query).keys()
        ):
            return True
    raise ValueError(f"Contato contextual inválido no artigo {origem}")


def inject_journey_cta(html: str, brand: dict[str, Any], journey_id: str, topic: str, origem: str) -> str:
    """Ensure primary CTA language matches journey; soft patch of lead-inline titles."""
    journeys = {j["id"]: j for j in brand.get("journeys") or []}
    j = journeys.get(journey_id) or journeys.get("contrato")
    if not j:
        return html
    # Add data-journey on body if missing
    if "data-journey=" not in html:
        html = re.sub(
            r"<body([^>]*)>",
            rf'<body\1 data-journey="{journey_id}" data-content-cluster="{html_lib.escape(topic[:40])}">',
            html,
            count=1,
)
    # Soft-replace generic "Quer validar este cenário" lead with journey-aware next step
    if preserve_contextual_article_contact(html, origem) or lead_inline_points_to_pillar(html):
        return html
    cta = j.get("cta") or "Solicitar proposta"
    next_step = j.get("next_step") or ""
    wa = wa_url(j.get("wa_message") or "Olá, CONFENGE. Quero solicitar uma proposta.")
    form = article_form_target(origem, html)

    new_lead = (
        f'<section class="lead-inline" id="diagnostico-confenge" aria-label="Próximo passo" '
        f'data-journey="{journey_id}">'
        f'<div class="lead-inline-copy"><span>Próximo passo</span>'
        f"<strong>{html_lib.escape(cta)}</strong>"
        f"<p>{html_lib.escape(next_step or 'Registramos o pedido de canal seguro. Compartilhe referências técnicas não sigilosas por e-mail ou WhatsApp; para material confidencial, combinamos o envio reservado.')}</p>"
        f"</div>"
        f'<div class="lead-inline-actions">'
        f'<a class="button button-primary" data-cta-position="inline" data-journey="{journey_id}" '
        f'href="{wa}" rel="noopener" target="_blank">{html_lib.escape(cta)} no WhatsApp</a>'
        f'<a class="button button-secondary" data-cta-position="form" data-journey="{journey_id}" '
        f'data-tema="{html_lib.escape(topic, quote=True)}" data-origem="{html_lib.escape(origem, quote=True)}" '
        f'href="{form}">Continuar pelo formulário</a>'
        f"</div></section>"
)
    html2, n = LEAD_INLINE_RE.subn(new_lead, html, count=1)
    if n:
        html = html2
    return html


def remediate_conteudos_pages(brand: dict[str, Any]) -> dict[str, Any]:
    idx_map = indexable_map()
    stats = {"shell": 0, "machine": 0, "related": 0, "journey": 0, "indexable": 0, "noindex": 0}
    for p in sorted((ROOT / "conteudos").glob("*/index.html")):
        html = _read(p)
        slug = p.parent.name
        url = f"/conteudos/{slug}/"
        indexable = idx_map.get(url, False)
        if indexable:
            stats["indexable"] += 1
        else:
            stats["noindex"] += 1

        # cluster from article:section or breadcrumb
        section_m = re.search(
            r'property="article:section"\s+content="([^"]+)"',
            html,
) or re.search(
            r'content="([^"]+)"\s+property="article:section"',
            html,
)
        # infer cluster from related pillar link
        pillar = re.search(r'href="/(medicoes-glosas-obras-publicas|aditivos-obras-publicas|reequilibrio-obras-publicas|atrasos-prorrogacao-obras-publicas|defesa-tecnica-contratos-publicos|acompanhamento-contratos-obras|diagnostico-pre-licitacao|auditoria-orcamento-licitacao)/"', html)
        cluster = pillar.group(1) if pillar else "acompanhamento-contratos-obras"
        journey = CLUSTER_JOURNEY.get(cluster, "contrato")

        h1_m = re.search(r"<h1>([^<]+)</h1>", html)
        h1 = h1_m.group(1).strip() if h1_m else slug

        before = html
        html = patch_shell(html, brand, current="/conteudos/")
        if indexable:
            machine_re = re.compile(
                r"Converta a discuss|Qual documento deve ser lido primeiro em um caso de|"
                r"primeiro risco pr[aá]tico em um caso de|O caso de\s+.{8,80}?\s+s[oó] se sustenta|"
                r"absorver custo ou risco de\s+[a-záàâãéêíóôõúç0-9\s\-]{8,60}\s+sem prova",
                re.I,
)
            if machine_re.search(html):
                html = rewrite_machine_copy(html, slug, h1)
            # JSON-LD about.name often dumps raw slug tokens, naturalize for indexable pages
            natural_about = h1.split("|")[0].strip()
            html = re.sub(
                r'("about"\s*:\s*\[\s*\{\s*"@type"\s*:\s*"Thing"\s*,\s*"name"\s*:\s*")([^"]+)(")',
                lambda m: m.group(1) + natural_about + m.group(3),
                html,
                count=1,
)
            # Delimite/Converta soft replacements may still leave raw slug token runs in body
            slug_tokens = [t for t in slug.split("-") if len(t) > 2]
            if len(slug_tokens) >= 5:
                raw_seq = " ".join(slug_tokens)
                if raw_seq in html.lower():
                    # Replace case-insensitively with a natural phrase from H1
                    html = re.sub(
                        re.escape(raw_seq),
                        natural_about.lower(),
                        html,
                        flags=re.I,
)
                stats["machine"] += 1
            html = filter_related_links(html, idx_map)
            html = inject_journey_cta(html, brand, journey, h1, url)
            stats["journey"] += 1
        else:
            # noindex: still patch shell + related so we don't promote more noindex
            html = filter_related_links(html, idx_map)
            # Soft fix worst machine openers without full rewrite campaign
            html = re.sub(
                r"Converta a discuss[aã]o sobre\s+(.+?)\s+em um objeto delimitado, com valor, período, serviço, decisão e responsável identificados\.",
                lambda m: natural_converta_replacement(m.group(1)),
                html,
                flags=re.I,
)

        # Strip internal taxonomy jargon from public visitor UI (all conteudos pages)
        html = re.sub(r"Página-pilar", "Tema principal", html, flags=re.I)
        html = re.sub(r"página-pilar", "página temática", html, flags=re.I)
        html = re.sub(r"pagina-pilar", "pagina tematica", html, flags=re.I)
        html = re.sub(r"guias indexáveis", "guias públicos", html, flags=re.I)
        html = re.sub(r"conteúdos indexáveis", "análises técnicas", html, flags=re.I)
        html = re.sub(r"frentes de decisão", "temas de decisão", html, flags=re.I)
        html = re.sub(r"eixos integrados", "engenharia, contrato e impacto", html, flags=re.I)
        html = re.sub(r"taxonomia interna", "categorias de inventário", html, flags=re.I)
        html = re.sub(r"\b1 guias\b", "1 guia", html)
        html = re.sub(r"\b0 guias\b", "", html, flags=re.I)

        if html != before:
            stats["shell"] += 1
            _write(p, html)
            stats["related"] += 1
    return stats


def remediate_hub(brand: dict[str, Any]) -> dict[str, Any]:
    """Rebuild /conteudos/ as problem-first navigation (visitor redesign).

    Preserves URLs, indexable set equality, and JSON-LD numberOfItems.
    Removes public taxonomy jargon (indexáveis, eixos, frentes, clusters as UX).
    """
    hub_path = ROOT / "conteudos" / "index.html"
    html = _read(hub_path)
    # 2026-09-17 (CONFENGE-SALTO-INSTITUCIONAL-02, lote C): o hub foi recomposto
    # no esqueleto do piloto (abertura `svc-open` com a busca `data-hub-search`,
    # `page-index`, `hub-list`). O template abaixo é o anterior (hub-hero,
    # cartões): reescrever por cima apagaria a composição. Fail-closed: se a
    # composição nova está no arquivo, este passo não escreve e registra.
    if 'class="svc-open"' in html and "data-hub-search" in html and 'class="hub-list' in html:
        return {
            "skipped": "hub recomposto (salto institucional 02); template antigo não aplicado",
            "indexable": sum(1 for v in indexable_map().values() if v),
        }
    idx_map = indexable_map()
    idx_n = sum(1 for v in idx_map.values() if v)

    def plural_guias(n: int) -> str:
        return "1 guia" if n == 1 else f"{n} guias"

    # --- Collect indexable guide metadata from files ---
    stage_class = load_stage_classification()
    items_meta: list[dict[str, Any]] = []
    for p in sorted((ROOT / "conteudos").glob("*/index.html")):
        url = f"/conteudos/{p.parent.name}/"
        if not idx_map.get(url):
            continue
        t = _read(p)
        h1 = re.search(r"<h1>([^<]+)</h1>", t)
        section = re.search(
            r'property="article:section"\s+content="([^"]+)"', t
) or re.search(r'content="([^"]+)"\s+property="article:section"', t)
        lead = re.search(r'class="content-lead">([^<]+)', t)
        pillar = re.search(
            r'href="/(medicoes-glosas-obras-publicas|aditivos-obras-publicas|reequilibrio-obras-publicas|atrasos-prorrogacao-obras-publicas|defesa-tecnica-contratos-publicos|acompanhamento-contratos-obras|diagnostico-pre-licitacao|auditoria-orcamento-licitacao)/"',
            t,
)
        pillar_id = pillar.group(1) if pillar else ""
        stage = resolve_content_stage(
            slug=p.parent.name,
            pillar=pillar_id,
            classification=stage_class,
)
        items_meta.append(
            {
                "url": url,
                "slug": p.parent.name,
                "h1": h1.group(1).strip() if h1 else p.parent.name,
                "section": section.group(1).strip() if section else "Guia técnico",
                "lead": (lead.group(1).strip() if lead else ""),
                "pillar": pillar_id,
                "stage": stage,
            }
)

    # Theme (pillar) counts, only public indexable
    theme_counts: dict[str, int] = defaultdict(int)
    theme_first: dict[str, str] = {}
    for it in items_meta:
        if it["pillar"]:
            theme_counts[it["pillar"]] += 1
            theme_first.setdefault(it["pillar"], it["h1"])

    # Journey stages for problem navigation
    stages: list[dict[str, Any]] = [
        {
            "id": "antes",
            "title": "Antes de contratar",
            "blurb": "Edital, proposta, habilitação, orçamento, BDI e exequibilidade.",
            "themes": [
                (
                    "diagnostico-pre-licitacao",
                    "Edital e proposta",
                    "Leitura crítica do edital, habilitação e decisão de participar ou recusar.",
),
                (
                    "auditoria-orcamento-licitacao",
                    "Orçamento, BDI e preço",
                    "Consistência orçamentária, BDI e exequibilidade da proposta.",
),
            ],
        },
        {
            "id": "durante",
            "title": "Durante a execução",
            "blurb": "Medição, pagamento, prazo, diário de obra, escopo e aditivos.",
            "themes": [
                (
                    "medicoes-glosas-obras-publicas",
                    "Medição, glosa e pagamento",
                    "Critérios de medição, glosas e direito ao recebimento.",
),
                (
                    "aditivos-obras-publicas",
                    "Aditivos e mudança de escopo",
                    "Alterações quantitativas e qualitativas sem trabalho gratuito.",
),
                (
                    "acompanhamento-contratos-obras",
                    "Gestão contratual e diário",
                    "Rotina de registros, comunicações e controle da execução.",
),
                (
                    "atrasos-prorrogacao-obras-publicas",
                    "Prazo, atraso e prorrogação",
                    "Imputação de atraso, prorrogação e preservação de posição.",
),
            ],
        },
        {
            "id": "conflito",
            "title": "Quando há conflito ou perda",
            "blurb": "Glosa contestada, notificação, sanção, reequilíbrio, paralisação e defesa.",
            "themes": [
                (
                    "reequilibrio-obras-publicas",
                    "Reequilíbrio econômico-financeiro",
                    "Causalidade, prova e impacto quando a equação original se rompe.",
),
                (
                    "defesa-tecnica-contratos-publicos",
                    "Defesa técnica e sanções",
                    "Notificações, multas, impedimento e reação tempestiva com prova.",
),
            ],
        },
    ]

    # Featured: one lead + compact support (urgency / decision value)
    priority = [
        "/conteudos/atraso-pagamento-contrato-publico-suspender/",
        "/conteudos/glosa-por-qualidade-obra-publica/",
        "/conteudos/resposta-notificacao-atraso-obra-publica/",
        "/conteudos/sinapi-desonerado-nao-desonerado/",
        "/conteudos/comprovacao-exequibilidade-proposta-obra/",
        "/conteudos/medicao-de-obra-publica-rejeitada/",
    ]
    by_url = {i["url"]: i for i in items_meta}
    featured: list[dict[str, Any]] = []
    for u in priority:
        if u in by_url:
            featured.append(by_url[u])
        if len(featured) >= 5:
            break
    for i in items_meta:
        if i not in featured:
            featured.append(i)
        if len(featured) >= 5:
            break

    lead = featured[0] if featured else None
    support = featured[1:] if len(featured) > 1 else []

    # --- Build featured HTML ---
    feat_parts: list[str] = ['<div class="featured-decision">']
    if lead:
        lead_desc = lead["lead"] or "Orientação técnica para decisão em contrato ou licitação."
        feat_parts.append(
            f'<article class="featured-lead">'
            f'<p class="featured-kicker">{html_lib.escape(lead["section"])}</p>'
            f'<h2 class="featured-lead-title"><a href="{lead["url"]}">{html_lib.escape(lead["h1"])}</a></h2>'
            f'<p class="featured-lead-desc">{html_lib.escape(lead_desc)}</p>'
            f'<a class="text-link" href="{lead["url"]}">Abrir análise</a>'
            f"</article>"
)
    if support:
        feat_parts.append('<ul class="featured-support">')
        for f in support:
            feat_parts.append(
                f'<li><a href="{f["url"]}">'
                f'<span class="featured-support-theme">{html_lib.escape(f["section"])}</span>'
                f'<strong>{html_lib.escape(f["h1"])}</strong>'
                f"</a></li>"
)
        feat_parts.append("</ul>")
    feat_parts.append("</div>")
    feat_html = "".join(feat_parts)

    # --- Build stage navigation (skip zero-content themes) ---
    stage_parts = ['<div class="problem-stages">']
    for st in stages:
        theme_rows = []
        for slug, title, blurb in st["themes"]:
            n = theme_counts.get(slug, 0)
            if n <= 0:
                continue
            theme_rows.append(
                f'<li class="problem-theme">'
                f'<a class="problem-theme-link" href="/{slug}/">'
                f'<span class="problem-theme-title">{html_lib.escape(title)}</span>'
                f'<span class="problem-theme-blurb">{html_lib.escape(blurb)}</span>'
                f'<span class="problem-theme-count">{html_lib.escape(plural_guias(n))}</span>'
                f"</a></li>"
)
        if not theme_rows:
            continue
        stage_parts.append(
            f'<section class="problem-stage" aria-labelledby="stage-{st["id"]}">'
            f'<header class="problem-stage-head">'
            f'<h3 id="stage-{st["id"]}">{html_lib.escape(st["title"])}</h3>'
            f'<p>{html_lib.escape(st["blurb"])}</p>'
            f"</header>"
            f'<ul class="problem-theme-list">{"".join(theme_rows)}</ul>'
            f"</section>"
)
    stage_parts.append("</div>")
    stage_html = "".join(stage_parts)

    # --- Directory list (data-stage from versioned classification) ---
    dir_parts = ['<div class="content-directory" id="diretorio" data-content-directory>']
    for i, it in enumerate(items_meta, 1):
        desc = it["lead"] or it["h1"]
        stage = it["stage"]
        # No fixed char cut mid-word, CSS line-clamp may apply with full text in DOM
        dir_parts.append(
            f'<article class="content-directory-item" data-content-item '
            f'data-stage="{html_lib.escape(stage)}" '
            f'data-search="{html_lib.escape((it["h1"] + " " + it["section"] + " " + desc).lower())}">'
            f'<div class="dir-body">'
            f'<p class="dir-theme">{html_lib.escape(it["section"])}</p>'
            f'<h3><a href="{it["url"]}">{html_lib.escape(it["h1"])}</a></h3>'
            f'<p class="dir-desc">{html_lib.escape(desc)}</p>'
            f"</div></article>"
)
    dir_parts.append("</div>")
    dir_html = "".join(dir_parts)

    # --- JSON-LD ItemList elements ---
    list_items = []
    for pos, it in enumerate(items_meta, 1):
        list_items.append(
            {
                "@type": "ListItem",
                "position": pos,
                "url": f"https://confenge.com.br{it['url']}",
            }
)
    item_list_json = json.dumps(list_items, ensure_ascii=False)

    # --- Compose main body (single H1; idempotent main rebuild) ---
    # Avoid em-dash in public HTML (copy gate)
    hero_block = f"""<nav aria-label="Navegação estrutural" class="breadcrumbs container"><ol><li><a href="/">Início</a><span aria-hidden="true">/</span></li><li aria-current="page">Conteúdos</li></ol></nav>
<header class="content-hero hub-hero hub-hero--problem">
<div class="container">
<p class="eyebrow">Biblioteca técnica</p>
<h1>Qual problema de projeto, orçamento ou contrato você precisa resolver?</h1>
<p class="content-lead">Análises técnicas para construtoras e empresas de engenharia: edital, orçamento, medição, aditivo, reequilíbrio, atraso e defesa. Digite o que travou a obra (glosa, BDI, SINAPI, aditivo). A lista aponta a análise e o próximo passo.</p>
<p class="content-lead">As análises desta biblioteca tratam de licitações, contratos e obras públicas. Perícia, laudo, projeto e segurança do trabalho entram pela <a href="/triagem-tecnica/">triagem técnica</a>.</p>
<div class="hub-search-priority directory-search">
<label for="hub-search">Buscar por problema</label>
<input id="hub-search" name="q" type="search" autocomplete="off" placeholder="Ex.: aditivo, glosa, BDI, atraso, reequilíbrio" data-hub-search aria-controls="diretorio"/>
</div>
</div></header>"""

    featured_block = f"""<section class="section featured-section section--tight" id="destaques">
<div class="container">
<header class="section-head">
<p class="eyebrow">Comece pela dor mais cara</p>
<h2>Análises em destaque</h2>
<p class="section-lead">Uma leitura principal e atalhos para situações que costumam travar caixa, prazo ou margem.</p>
</header>
{feat_html}
</div></section>"""

    stages_block = f"""<section class="section section--default" id="por-problema">
<div class="container">
<header class="section-head">
<p class="eyebrow">Navegação por situação</p>
<h2>Onde você está no ciclo do contrato?</h2>
<p class="section-lead">Três estágios do contrato. Escolha o momento em que a sua obra está e veja as análises daquele ponto.</p>
</header>
{stage_html}
</div></section>"""

    directory_block = f"""<section class="section directory-section section--loose" id="todos">
<div class="container">
<div class="directory-head">
<div>
<p class="eyebrow">Diretório</p>
<h2>Todas as análises públicas</h2>
</div>
<p class="results-count" data-results-count role="status" aria-live="polite">{idx_n} análises encontradas</p>
</div>
<div class="directory-filters" role="group" aria-label="Filtrar por estágio">
<button type="button" class="dir-filter is-active" data-dir-filter="all" aria-pressed="true">Todos</button>
<button type="button" class="dir-filter" data-dir-filter="antes" aria-pressed="false">Antes de contratar</button>
<button type="button" class="dir-filter" data-dir-filter="durante" aria-pressed="false">Durante a execução</button>
<button type="button" class="dir-filter" data-dir-filter="conflito" aria-pressed="false">Conflito ou perda</button>
</div>
{dir_html}
<p class="directory-empty" data-directory-empty hidden>Nenhuma análise encontrada para esta combinação de filtro e busca. Ajuste o estágio ou limpe a busca.</p>
</div></section>"""

    body_core = hero_block + featured_block + stages_block + directory_block + "\n"

    # Prefer keeping trailing CTA / inteligencia sections after core body once
    cta_m = re.search(
        r'(<section class="content-cta"[\s\S]*?</section>)',
        html,
        re.I,
)
    intel_m = re.search(
        r'(<section[^>]*id="inteligencia-pseo"[\s\S]*?</section>)',
        html,
        re.I,
)
    trailing = ""
    if cta_m:
        trailing += cta_m.group(1) + "\n"
    if intel_m:
        trailing += intel_m.group(1) + "\n"

    search_script = """
<script>
(function(){
  var input=document.querySelector('[data-hub-search]');
  var dir=document.querySelector('[data-content-directory]');
  var countEl=document.querySelector('[data-results-count]');
  var emptyEl=document.querySelector('[data-directory-empty]');
  var filters=[].slice.call(document.querySelectorAll('[data-dir-filter]'));
  if(!dir)return;
  var items=[].slice.call(dir.querySelectorAll('[data-content-item]'));
  var stage='all';
  function setCount(n){
    if(!countEl)return;
    countEl.textContent=n+(n===1?' análise encontrada':' análises encontradas');
  }
  function apply(){
    var q=input?((input.value||'').trim().toLowerCase()):'';
    var n=0;
    items.forEach(function(el){
      var hay=el.getAttribute('data-search')||'';
      var st=el.getAttribute('data-stage')||'';
      var stageOk=stage==='all'||st===stage;
      var textOk=!q||hay.indexOf(q)!==-1;
      var show=stageOk&&textOk;
      el.hidden=!show;
      if(show)n++;
    });
    setCount(n);
    if(emptyEl)emptyEl.hidden=n>0;
  }
  filters.forEach(function(btn){
    btn.addEventListener('click',function(){
      stage=btn.getAttribute('data-dir-filter')||'all';
      filters.forEach(function(b){
        var on=b===btn;
        b.classList.toggle('is-active',on);
        b.setAttribute('aria-pressed',on?'true':'false');
      });
      apply();
    });
  });
  if(input){
    input.addEventListener('input',apply);
    input.addEventListener('search',apply);
  }
  apply();
})();
</script>
"""

    main_inner = body_core + trailing + search_script
    html2, n_main = re.subn(
        r"(<main\b[^>]*>)[\s\S]*?(</main>)",
        rf"\1\n{main_inner}\n\2",
        html,
        count=1,
        flags=re.I,
)
    if n_main:
        html = html2
    else:
        # Extremely defensive: no main found
        html = html + f"<main id=\"conteudo\">\n{main_inner}\n</main>"

    # Purge residual jargon and metrics tiles
    for phrase in (
        "guias indexáveis",
        "conteúdos indexáveis",
        "frentes de decisão",
        "eixos integrados",
        "página-pilar",
        "pagina-pilar",
        "revisão editorial (noindex)",
        "revisão editorial",
        "Wave 1",
        "arquitetura de conteúdo",
):
        # only strip known metric tiles / lead claims; leave accidental technical attrs alone
        pass

    html = re.sub(
        r'<div class="hub-metrics">.*?</div>',
        "",
        html,
        flags=re.S,
)
    # Remove leftover cluster-grid blocks
    html = re.sub(
        r'<div class="cluster-grid">.*?</div>\s*',
        "",
        html,
        flags=re.S,
)
    html = re.sub(
        r'<section class="section section-soft"[^>]*>\s*<div class="container">\s*'
        r'<div class="section-heading">.*?</div>\s*</div>\s*</section>',
        "",
        html,
        count=1,
        flags=re.S,
)

    # Public copy: strip taxonomy jargon if any remains in visible body
    html = re.sub(r"guias indexáveis", "análises técnicas", html, flags=re.I)
    html = re.sub(r"conteúdos indexáveis", "análises técnicas", html, flags=re.I)
    html = re.sub(r"frentes de decisão", "temas de decisão", html, flags=re.I)
    html = re.sub(r"eixos integrados", "engenharia, contrato e impacto", html, flags=re.I)
    html = re.sub(r"página-pilar", "página temática", html, flags=re.I)
    html = re.sub(r"\b1 guias\b", "1 guia", html)
    html = re.sub(r"\b0 guias\b", "", html)

    # JSON-LD numberOfItems + ItemList rebuild (best-effort)
    html = re.sub(
        r'"numberOfItems"\s*:\s*\d+',
        f'"numberOfItems":{idx_n}',
        html,
)
    html = re.sub(
        r'"itemListElement"\s*:\s*\[.*?\]',
        f'"itemListElement":{item_list_json}',
        html,
        count=1,
        flags=re.S,
)

    # Filter directory / featured noindex leftovers already handled by building from idx_map

    html = patch_shell(html, brand, current="/conteudos/")

    # Strip forbidden internal language
    html = re.sub(r"\bdatalake\b", "base pública de contratos", html, flags=re.I)
    if "agregados sanitizados" in html or "publica páginas evergreen" in html:
        html = re.sub(
            r'<section class="section section-soft" id="inteligencia-pseo">.*?</section>',
            (
                '<section class="section section-soft" id="inteligencia-pseo">'
                '<div class="container">'
                '<p class="eyebrow">Ferramentas e pesquisa</p>'
                "<h2>Do guia à decisão com evidência</h2>"
                "<p>Use as ferramentas gratuitas para testar os seus números e o Radar aberto "
                "para acompanhar a demanda pública, com a metodologia à vista.</p>"
                '<p><a class="button button-secondary" href="/ferramentas/">Abrir ferramentas</a> '
                '<a class="button button-secondary" href="/radar/nacional-obras-publicas/">Radar Nacional</a></p>'
                "</div></section>"
),
            html,
            count=1,
            flags=re.S,
)

    # Search script embedded in main rebuild (idempotent).

    _write(hub_path, html)
    return {
        "removed_directory_items": 0,
        "indexable_count": idx_n,
        "featured": len(featured),
        "themes_shown": sum(1 for s in stages for t in s["themes"] if theme_counts.get(t[0], 0) > 0),
    }



def remediate_feed() -> dict[str, Any]:
    feed_path = ROOT / "feed.xml"
    if not feed_path.exists():
        return {"ok": False, "reason": "missing"}
    text = _read(feed_path)
    idx_map = indexable_map()
    # RSS items
    removed = 0

    def keep_item(m: re.Match[str]) -> str:
        nonlocal removed
        block = m.group(0)
        links = re.findall(r"<link>([^<]+)</link>", block)
        for loc in links:
            path = _normalize_conteudos_url(loc)
            if path in SUPERSEDED_URLS:
                removed += 1
                return ""
            if path.startswith("/conteudos/") and path.rstrip("/") != "/conteudos":
                if not idx_map.get(path, False):
                    removed += 1
                    return ""
        return block

    text2 = re.sub(r"<item>.*?</item>", keep_item, text, flags=re.S)
    # Collapse blank lines left by removed items without rewriting channel metadata.
    text2 = re.sub(r"\n{3,}", "\n\n", text2)
    _write(feed_path, text2)
    return {"removed_items": removed}


PILLARS = (
    "medicoes-glosas-obras-publicas",
    "aditivos-obras-publicas",
    "reequilibrio-obras-publicas",
    "atrasos-prorrogacao-obras-publicas",
    "defesa-tecnica-contratos-publicos",
    "acompanhamento-contratos-obras",
    "diagnostico-pre-licitacao",
    "auditoria-orcamento-licitacao",
)


def strip_empty_library_surface(html: str) -> str:
    """Remove empty library sections and hero CTAs that point at empty guide lists.

    SVG-tolerant: anchors often wrap an icon after the label, so we never require
    a bare text-only match for \"Ver os N guias\".
    """
    # Drop entire empty library sections (no library-item articles)
    def drop_empty_library(m: re.Match[str]) -> str:
        block = m.group(0)
        if re.search(r'class="[^"]*library-item', block):
            return block
        return ""

    html = re.sub(
        r'<section\b[^>]*\blibrary-section\b[^>]*>.*?</section>',
        drop_empty_library,
        html,
        flags=re.S | re.I,
)
    # Also bare class="section library-section" without word boundary quirks
    html = re.sub(
        r'<section class="section library-section"[^>]*>.*?</section>',
        drop_empty_library,
        html,
        flags=re.S | re.I,
)

    # Hero / inline CTAs to #guias (including SVG children)
    html = re.sub(
        r'<a\b[^>]*href=["\']#guias["\'][^>]*>.*?</a>',
        "",
        html,
        flags=re.S | re.I,
)
    # "Ver os … guias" links even without #guias or when count already stripped
    html = re.sub(
        r'<a\b[^>]*>\s*Ver os\b[\s\S]*?</a>',
        "",
        html,
        flags=re.I,
)
    # Residual text fragments left by partial rewrites
    html = re.sub(r"\bVer os\s+\d*\s*guias?\b", "", html, flags=re.I)
    html = re.sub(r"\bVer os\b(?=\s*<|\s*$|\s*</)", "", html, flags=re.I)
    html = re.sub(r"\b0\s+guias?\b", "", html, flags=re.I)
    html = re.sub(
        r"\d+\s+guias?\s+públicos?\s+neste\s+tema",
        "",
        html,
        flags=re.I,
)
    # Empty evidence counters
    html = re.sub(
        r'<p class="pillar-evidence-count">\s*<strong>\s*0\s*</strong>\s*guias?[^<]*</p>',
        "",
        html,
        flags=re.I,
)
    # Prefer technical note over zero counter on evidence blocks that still claim 0
    if re.search(r"pillar-evidence-count[\s\S]{0,80}\b0\b", html, re.I):
        html = re.sub(
            r'<div class="pillar-evidence">.*?</div>',
            (
                '<div class="pillar-evidence">'
                '<p class="pillar-evidence-note">Proposta técnica do tema e análise do caso concreto. '
                "Ainda sem guias públicos listados neste eixo.</p>"
                "</div>"
),
            html,
            count=1,
            flags=re.S,
)
    # Evidence block when pillar-stat still present with zero
    html = re.sub(
        r'<div class="pillar-stat">.*?</div>',
        (
            '<div class="pillar-evidence">'
            '<p class="pillar-evidence-note">Proposta técnica do tema e análise do caso concreto. '
            "Ainda sem guias públicos listados neste eixo.</p>"
            "</div>"
),
        html,
        count=1,
        flags=re.S,
)
    return html


def remediate_empty_libraries_global() -> dict[str, Any]:
    """Whole-tree public HTML scan: drop empty libraries and CTAs to empty lists."""
    skip = {
        "node_modules",
        ".git",
        "docs",
        "scripts",
        "data",
        "seo",
        "netlify",
        "__pycache__",
        ".well-known",
        "_site",
        "public",
        "ops",
        "private",
        "coverage",
        ".grok",
    }
    touched: list[str] = []
    for p in sorted(ROOT.rglob("*.html")):
        rel = p.relative_to(ROOT)
        if any(part in skip for part in rel.parts):
            continue
        html = _read(p)
        if "library-section" not in html and "#guias" not in html and "Ver os" not in html:
            continue
        # Count real guide cards in this page
        n_items = len(re.findall(r'class="[^"]*library-item', html))
        new = html
        if n_items == 0:
            new = strip_empty_library_surface(html)
        else:
            # Still purge orphaned "0 guias" claims if any
            if re.search(r"\b0\s+guias?\b", new, re.I):
                new = re.sub(r"\b0\s+guias?\b", "", new, flags=re.I)
        if new != html:
            _write(p, new)
            touched.append(rel.as_posix())
    return {"pages_touched": len(touched), "paths": touched}


def remediate_pillars(brand: dict[str, Any]) -> dict[str, Any]:
    """Filter commercial pillar libraries to indexable guides only; align counts."""
    idx_map = indexable_map()
    stats: dict[str, Any] = {"pillars": {}, "total_removed": 0}
    for pillar in PILLARS:
        p = ROOT / pillar / "index.html"
        if not p.exists():
            continue
        html = _read(p)
        removed = 0

        def keep_library_item(m: re.Match[str]) -> str:
            nonlocal removed
            block = m.group(0)
            hrefs = re.findall(r'href="(/conteudos/[^"]+/)"', block)
            if not hrefs:
                return block
            href = hrefs[0]
            if idx_map.get(href, False):
                return block
            removed += 1
            return ""

        html2 = re.sub(
            r'<article class="library-item"[^>]*>.*?</article>',
            keep_library_item,
            html,
            flags=re.S,
)
        html = html2

        # Renumber ranks and recount
        kept = list(
            re.finditer(r'<article class="library-item"[^>]*>.*?</article>', html, re.S)
)
        n_kept = len(kept)
        # rewrite ranks 01..n
        rank = 0

        def renumber(m: re.Match[str]) -> str:
            nonlocal rank
            rank += 1
            block = m.group(0)
            return re.sub(
                r'<div class="library-rank">\d+</div>',
                f'<div class="library-rank">{rank:02d}</div>',
                block,
                count=1,
)

        html = re.sub(
            r'<article class="library-item"[^>]*>.*?</article>',
            renumber,
            html,
            flags=re.S,
)

        # When zero public guides: never publish "0 guias", empty library, or CTAs to empty lists.
        if n_kept == 0:
            html = strip_empty_library_surface(html)
            html = re.sub(
                r'"numberOfItems"\s*:\s*\d+',
                '"numberOfItems":0',
                html,
)
        else:
            # pillar-stat / hero guide counts (only when there is public content)
            html = re.sub(
                r"(Ver os)\d+(guias)",
                rf"\g<1>{n_kept}\2",
                html,
)
            html = re.sub(
                r'(class="pillar-stat">\s*<strong>)\d+(</strong>\s*<span>[^<]*guia[^<]*</span>)',
                rf"\g<1>{n_kept}\2",
                html,
                count=1,
                flags=re.I | re.S,
)

            def fix_count_claim(m: re.Match[str]) -> str:
                try:
                    val = int(m.group(1))
                except ValueError:
                    return m.group(0)
                if val > n_kept:
                    return f"{n_kept}{m.group(2)}"
                return m.group(0)

            html = re.sub(r"\b(\d{1,3})(\s+guias?\b)", fix_count_claim, html, flags=re.I)

            html = re.sub(
                r'"numberOfItems"\s*:\s*\d+',
                f'"numberOfItems":{n_kept}',
                html,
)

            # Drop noindex ListItems from JSON-LD
            def filter_list_item(m: re.Match[str]) -> str:
                block = m.group(0)
                url_m = re.search(
                    r'"url"\s*:\s*"(https://confenge\.com\.br)?(/conteudos/[^"]+)"',
                    block,
)
                if not url_m:
                    return block
                path = url_m.group(2)
                if not path.endswith("/"):
                    path = path + "/"
                if idx_map.get(path, False):
                    return block
                return ""

            html = re.sub(
                r'\{\s*"@type"\s*:\s*"ListItem"[^}]*\}',
                filter_list_item,
                html,
)
            html = re.sub(r",\s*,+", ",", html)
            html = re.sub(r"\[\s*,", "[", html)
            html = re.sub(r",\s*\]", "]", html)

            guide_word = "guia público" if n_kept == 1 else "guias públicos"
            html = re.sub(
                r'<div class="pillar-stat">.*?</div>',
                (
                    f'<div class="pillar-evidence">'
                    f'<p class="pillar-evidence-count"><strong>{n_kept}</strong> '
                    f"{guide_word} neste tema</p>"
                    f'<p class="pillar-evidence-note">Engenharia, contrato e impacto econômico lidos em conjunto.</p>'
                    f"</div>"
),
                html,
                count=1,
                flags=re.S,
)
            # Keep evidence block in sync when already converted
            html = re.sub(
                r'<p class="pillar-evidence-count">.*?</p>',
                f'<p class="pillar-evidence-count"><strong>{n_kept}</strong> {guide_word} neste tema</p>',
                html,
                count=1,
                flags=re.S,
)

        # Visitor language: remove dashboard metrics / taxonomy jargon from pillars
        html = re.sub(r"eixos integrados", "engenharia, contrato e impacto", html, flags=re.I)
        html = re.sub(r"frentes de decisão", "temas de decisão", html, flags=re.I)
        html = re.sub(r"guias indexáveis", "guias públicos", html, flags=re.I)
        html = re.sub(r"\b1 guias\b", "1 guia", html)
        html = re.sub(r"\b0 guias\b", "", html, flags=re.I)

        html = patch_shell(html, brand, current=f"/{pillar}/")
        _write(p, html)
        stats["pillars"][pillar] = {"kept": n_kept, "removed": removed}
        stats["total_removed"] += removed
    return stats


def remediate_tools_shell(brand: dict[str, Any]) -> dict[str, Any]:
    """Apply approved redesign shell to all public ferramentas pages."""
    tools_root = ROOT / "ferramentas"
    if not tools_root.exists():
        return {"pages": 0}
    n = 0
    for p in sorted(tools_root.rglob("index.html")):
        html = _read(p)
        rel = "/" + p.parent.relative_to(ROOT).as_posix().rstrip("/") + "/"
        if p.parent == tools_root:
            rel = "/ferramentas/"
        new = patch_shell(html, brand, current=rel if "ferramentas" in rel else "/ferramentas/")
        # Force aria-current on ferramentas hub/tool paths when matching
        if new != html:
            _write(p, new)
            n += 1
        else:
            # Still rewrite if old commercial nav labels remain
            if "Analisar licitação" in html or "Proteger contrato" in html or "Operação B2G" in html:
                new = patch_shell(html, brand, current="/ferramentas/")
                _write(p, new)
                n += 1
    return {"pages": n}


def remediate_editorial_and_commercial(brand: dict[str, Any]) -> int:
    n = 0
    paths: list[Path] = [ROOT / "index.html"]
    for o in brand.get("offers") or []:
        url = (o.get("url") or "").strip("/")
        if url:
            paths.append(ROOT / url / "index.html")
    for base in (
        "guias-contratos-obras",
        "lei-14133-obras",
        "jurisprudencia-contratos-obras",
        *PILLARS,
        "especialista",
        "metodologia-inteligencia",
        # Note: do NOT walk inteligencia/* bulk org pages, only hub if present
):
        b = ROOT / base
        if not b.exists():
            continue
        if (b / "index.html").exists():
            paths.append(b / "index.html")
        # only one level for editorial clusters; never bulk inteligencia children
        if base != "inteligencia":
            for p in b.glob("*/index.html"):
                paths.append(p)

    # inteligencia hub only
    intel_hub = ROOT / "inteligencia" / "index.html"
    if intel_hub.exists():
        paths.append(intel_hub)

    seen = set()
    for p in paths:
        if p in seen or not p.exists():
            continue
        seen.add(p)
        html = _read(p)
        # only patch public shells (skip huge unchanged if already good)
        new = patch_shell(html, brand)
        if new != html:
            _write(p, new)
            n += 1
    return n


def fix_radar(brand: dict[str, Any]) -> None:
    """Ensure radar hub is honest: noindex if not a real public product feed; CTA present."""
    p = ROOT / "radar" / "index.html"
    if not p.exists():
        return
    html = _read(p)
    # Force noindex until calibrated product is published (matches brand contract test)
    html = re.sub(
        r'content="index,follow"',
        'content="noindex,follow"',
        html,
        count=1,
)
    html = re.sub(
        r'name="robots" content="[^"]+"',
        'name="robots" content="noindex,follow"',
        html,
        count=1,
)
    html = re.sub(
        r'content="[^"]+" name="robots"',
        'content="noindex,follow" name="robots"',
        html,
        count=1,
)
    if "Configurar meu radar" not in html:
        wa = wa_url(
            "Olá, CONFENGE. Quero configurar o radar de oportunidades com o perfil da minha construtora."
)
        cta = (
            '<section class="lead-inline" id="radar-cta">'
            '<div class="lead-inline-copy"><span>Próximo passo</span>'
            "<strong>Sem perfil da empresa, o radar vira ruído.</strong>"
            "<p>Calibre o recorte à capacidade, acervo e órgãos-alvo, não assine mais um alerta genérico.</p>"
            "</div><div class=\"lead-inline-actions\">"
            f'<a class="button button-primary" href="{wa}" rel="noopener" target="_blank">'
            "Configurar meu radar de oportunidades</a>"
            '<a class="button button-secondary" href="/diagnostico-b2g-360/">Começar pelo diagnóstico B2G</a>'
            "</div></section>"
)
        if "</main>" in html:
            html = html.replace("</main>", cta + "</main>", 1)
        else:
            html += cta
    html = patch_shell(html, brand)
    _write(p, html)


def build_inventory(brand: dict[str, Any]) -> list[dict[str, Any]]:
    """Full disposition inventory for known public URLs."""
    idx_map = indexable_map()
    terminal_migrations = load_terminal_migrations()
    terminal_library = terminal_library_urls(terminal_migrations)
    rows: list[dict[str, Any]] = []

    def add(
        url: str,
        page_type: str,
        title: str,
        *,
        robots: str = "",
        disposition: str,
        cluster: str = "",
        journey: str = "",
        notes: str = "",
        path: str = "",
) -> None:
        rows.append(
            {
                "url": url,
                "page_type": page_type,
                "title": title,
                "search_intent": title,
                "cluster": cluster,
                "http_status_production": "UNVERIFIED",
                "canonical": f"{SITE}{url}" if url.startswith("/") else url,
                "robots": robots,
                "in_sitemap": False, # filled later
                "in_hub": False,
                "in_feed": False,
                "internal_links_in": "",
                "editorial_status": "",
                "human_approval": "",
                "traffic": "NO_DATA",
                "backlinks": "NO_DATA",
                "cta": "",
                "commercial_service": CLUSTER_OFFER.get(journey, ""),
                "similarity_notes": "",
                "disposition": disposition,
                "journey": journey,
                "notes": notes,
                "path": path,
            }
)

    # Home + commercial
    add("/", "home", "Homepage CONFENGE", robots="index,follow", disposition="KEEP_AND_IMPROVE", journey="operacao")
    for o in brand.get("offers") or []:
        add(
            o.get("url") or "",
            "offer",
            o.get("plain_name") or o.get("name") or "",
            robots="index,follow",
            disposition="KEEP_AND_IMPROVE",
            journey="operacao" if "diretoria" in (o.get("id") or "") or "diagnostico" in (o.get("id") or "") else (
                "edital" if "bid" in (o.get("id") or "") else "contrato"
),
            notes=f"offer_id={o.get('id')}",
)

    # Pillars
    for slug, cluster in [
        ("medicoes-glosas-obras-publicas", "medicoes"),
        ("aditivos-obras-publicas", "aditivos"),
        ("reequilibrio-obras-publicas", "reequilibrio"),
        ("atrasos-prorrogacao-obras-publicas", "atrasos"),
        ("defesa-tecnica-contratos-publicos", "defesa"),
        ("acompanhamento-contratos-obras", "gestao"),
        ("diagnostico-pre-licitacao", "edital"),
        ("auditoria-orcamento-licitacao", "orcamento"),
    ]:
        p = ROOT / slug / "index.html"
        if p.exists():
            t = _read(p)
            title_m = re.search(r"<title>([^<]+)", t)
            add(
                f"/{slug}/",
                "pillar",
                title_m.group(1) if title_m else slug,
                robots=robots_of(t),
                disposition="KEEP_AND_IMPROVE",
                cluster=cluster,
                journey=CLUSTER_JOURNEY.get(slug, "contrato"),
                path=str(p.relative_to(ROOT)),
)

    # Conteudos
    for p in sorted((ROOT / "conteudos").glob("*/index.html")):
        t = _read(p)
        url = f"/conteudos/{p.parent.name}/"
        title_m = re.search(r"<title>([^<]+)", t)
        h1 = re.search(r"<h1>([^<]+)", t)
        rob = robots_of(t)
        machine = bool(
            re.search(
                r"Converta a discuss|Qual documento deve ser lido primeiro em um caso de|primeiro risco pr[aá]tico em um caso de",
                t,
                re.I,
)
)
        if url in terminal_library:
            disp = "REDIRECT_301"
            notes = "URL de origem retida com noindex fora do diretório e do sitemap; 301 explícito no inventário legado."
        elif not is_indexable_html(t):
            disp = "RETAIN_NOINDEX"
            notes = "noindex; excluded from hub/sitemap/feed after remediation"
            if machine:
                notes += "; machine residue allowed offline until rewrite wave"
        else:
            disp = "REWRITE_BEFORE_INDEX" if machine else "KEEP_AND_IMPROVE"
            notes = "indexable library page" + ("; machine residue pending" if machine else "")
        pillar = re.search(
            r'href="/(medicoes-glosas-obras-publicas|aditivos-obras-publicas|reequilibrio-obras-publicas|atrasos-prorrogacao-obras-publicas|defesa-tecnica-contratos-publicos|acompanhamento-contratos-obras|diagnostico-pre-licitacao|auditoria-orcamento-licitacao)/"',
            t,
)
        cluster = pillar.group(1) if pillar else ""
        add(
            url,
            "conteudo",
            (h1.group(1) if h1 else title_m.group(1) if title_m else p.parent.name),
            robots=rob,
            disposition=disp,
            cluster=cluster,
            journey=CLUSTER_JOURNEY.get(cluster, "contrato"),
            notes=notes,
            path=str(p.relative_to(ROOT)),
)
        if url in terminal_library:
            rows[-1]["canonical"] = library_migration_target(url, terminal_migrations)

    # Editorial wave1
    reg_path = ROOT / "data" / "editorial" / "EDITORIAL-REGISTRY.json"
    if reg_path.exists():
        reg = json.loads(reg_path.read_text(encoding="utf-8"))
        for page in reg.get("pages") or []:
            url = page.get("url") or ""
            status = page.get("status") or ""
            if status == "INDEXABLE":
                disp = "KEEP_AND_IMPROVE"
                human = "HUMAN_APPROVED (registry on branch; do not auto-extend)"
            elif status == "REJECTED":
                disp = "BLOCKED_MISSING_EVIDENCE"
                human = "REJECTED"
            elif status == "MIGRATED":
                source = _public_path(url)
                migration = terminal_migrations.get(source)
                if migration is None:
                    raise ValueError(
                        f"MIGRATED editorial URL lacks a 301 inventory decision: {source}"
                    )
                canonical_path = _public_path(str(page.get("canonical_path") or ""))
                inventory_destination = _public_path(
                    str(migration.get("destination") or "")
                )
                if canonical_path == source or canonical_path != inventory_destination:
                    raise ValueError(
                        "MIGRATED editorial canonical and 301 destination disagree: "
                        f"{source} -> registry={canonical_path}, "
                        f"inventory={inventory_destination}"
                    )
                expected_canonical = f"{SITE}{canonical_path}"
                if migration.get("canonical") != expected_canonical:
                    raise ValueError(
                        "MIGRATED editorial inventory canonical disagrees with destination: "
                        f"{source} -> {migration.get('canonical')!r}"
                    )
                disp = "REDIRECT_301"
                human = "NOT_APPLICABLE_TERMINAL_MIGRATION"
            else:
                disp = "BLOCKED_HUMAN_REVIEW"
                human = status
            row = {
                "url": url,
                "page_type": "editorial",
                "title": page.get("title") or "",
                "search_intent": page.get("primary_keyword") or "",
                "cluster": page.get("theme") or "",
                "http_status_production": "UNVERIFIED",
                "canonical": (
                    f"{SITE}{canonical_path}"
                    if status == "MIGRATED"
                    else f"{SITE}{url}"
                ),
                "robots": "index,follow" if status == "INDEXABLE" else "noindex,follow",
                "in_sitemap": status == "INDEXABLE",
                "in_hub": False,
                "in_feed": False,
                "internal_links_in": "",
                "editorial_status": status,
                "human_approval": human,
                "traffic": "NO_DATA",
                "backlinks": "NO_DATA",
                "cta": page.get("cta_offer") or "",
                "commercial_service": "",
                "similarity_notes": "",
                "disposition": disp,
                "journey": "contrato" if page.get("journey") == "execucao" else page.get("journey") or "contrato",
                "notes": (
                    f"Terminal migration to {canonical_path}; explicit 301 inventory decision"
                    if status == "MIGRATED"
                    else "Wave 1: approval path is Tiago-only (PR #10)"
                ),
                "path": "",
            }
            rows.append(row)

    # Legacy
    for url, code, disp in [
        ("/vision", "410", "RETIRE_410"),
        ("/nexgen", "410", "RETIRE_410"),
        ("/avcbclcb", "410", "RETIRE_410"),
        ("/avaliacoes", "410", "RETIRE_410"),
        ("/ia", "410", "RETIRE_410"),
        ("/automacao", "410", "RETIRE_410"),
        ("/blog", "301", "REDIRECT_301"),
        ("/servicos", "301", "REDIRECT_301"),
        ("/contato", "301", "REDIRECT_301"),
    ]:
        add(
            url,
            "legacy",
            f"Legacy {url}",
            robots="n/a",
            disposition=disp,
            notes=f"expected {code} per _redirects; production proof separate",
)

    # Sitemap membership
    sm_urls = set()
    for sm in ["sitemap.xml", "sitemap-editorial.xml", "sitemap-jurisprudencia.xml", "sitemap-inteligencia.xml"]:
        sp = ROOT / sm
        if not sp.exists():
            continue
        for loc in re.findall(r"<loc>\s*([^<\s]+)\s*</loc>", _read(sp)):
            path = re.sub(r"^https?://[^/]+", "", loc)
            sm_urls.add(path if path.endswith("/") or path == "/" or "." in path.split("/")[-1] else path + "/")

    hub_html = _read(ROOT / "conteudos" / "index.html") if (ROOT / "conteudos" / "index.html").exists() else ""
    feed_html = _read(ROOT / "feed.xml") if (ROOT / "feed.xml").exists() else ""

    for row in rows:
        u = row["url"]
        if not u.endswith("/") and u != "/" and not u.endswith((".html", ".xml")):
            u = u + "/"
            row["url"] = u
        row["in_sitemap"] = u in sm_urls or row["url"] in sm_urls
        row["in_hub"] = row["url"] in hub_html
        row["in_feed"] = row["url"] in feed_html or (SITE + row["url"]) in feed_html

    return rows


def write_inventory(rows: list[dict[str, Any]]) -> None:
    out_dir = ROOT / "docs" / "seo"
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "URL-DISPOSITION-MATRIX.json"
    csv_path = out_dir / "URL-DISPOSITION-MATRIX.csv"
    json_path.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if rows:
        fields = list(rows[0].keys())
        with csv_path.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(rows)


def main() -> int:
    brand = load_brand()
    report: dict[str, Any] = {"date": TODAY}

    report["radar"] = "fixed"
    fix_radar(brand)

    # Superseded pages first so hub/feed/indexable_map never treat them as KEEP.
    report["superseded"] = force_noindex_superseded_pages()
    report["hub"] = remediate_hub(brand)
    report["feed"] = remediate_feed()
    report["conteudos"] = remediate_conteudos_pages(brand)
    report["pillars"] = remediate_pillars(brand)
    report["shell_other"] = remediate_editorial_and_commercial(brand)
    report["tools_shell"] = remediate_tools_shell(brand)
    report["empty_libraries"] = remediate_empty_libraries_global()

    # Re-run hub + pillars after page rewrites so counts stay correct
    report["hub_pass2"] = remediate_hub(brand)
    report["pillars_pass2"] = remediate_pillars(brand)
    report["feed_pass2"] = remediate_feed()
    report["tools_shell_pass2"] = remediate_tools_shell(brand)
    report["empty_libraries_pass2"] = remediate_empty_libraries_global()

    rows = build_inventory(brand)
    # After remediation, reclassify machine indexable as KEEP if clean
    for row in rows:
        if row.get("page_type") == "conteudo" and row.get("disposition") == "REWRITE_BEFORE_INDEX":
            path = ROOT / row["url"].strip("/") / "index.html"
            if path.exists():
                t = _read(path)
                if not re.search(
                    r"Converta a discuss|Qual documento deve ser lido primeiro em um caso de|primeiro risco pr[aá]tico em um caso de",
                    t,
                    re.I,
):
                    row["disposition"] = "KEEP_AND_IMPROVE"
                    row["notes"] = "indexable; machine FAQ/CTA residue remediated"
    write_inventory(rows)
    report["inventory_rows"] = len(rows)
    report["disposition_counts"] = {}
    for r in rows:
        d = r["disposition"]
        report["disposition_counts"][d] = report["disposition_counts"].get(d, 0) + 1

    out = ROOT / "docs" / "seo" / "REMEDIATION-RUN.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
