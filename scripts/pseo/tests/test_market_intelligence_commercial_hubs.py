from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import unquote

from scripts.pseo import build as pseo_build


COMMERCIAL = {
    "/inteligencia/": "im-hub-v1",
    "/inteligencia/orgaos/": "im-clientes-v1",
    "/inteligencia/mercados/": "im-mercados-v1",
    "/inteligencia/concorrencia/": "im-concorrencia-v1",
    "/inteligencia/acompanhamento/": "im-acompanhamento-v1",
    "/inteligencia/precos/": "im-precos-v1",
    "/inteligencia/pesquisa-sob-encomenda/": "im-institucional-v1",
}
EXPECTED_H1 = {
    "/inteligencia/orgaos/": "Mapeamento de distribuidores e clientes para sua empresa",
    "/inteligencia/mercados/": "Estudo de mercado para expansão comercial",
    "/inteligencia/concorrencia/": "Análise de concorrentes e carteira pública de empresas",
    "/inteligencia/acompanhamento/": "Acompanhe mudanças em contratações públicas",
    "/inteligencia/precos/": "Pesquisa de preços e condições de fornecimento",
    "/inteligencia/pesquisa-sob-encomenda/": "Pesquisa de mercado sob encomenda para uso institucional",
}


def _page(root: Path, route: str) -> str:
    return (root / route.strip("/") / "index.html").read_text(encoding="utf-8")


def test_commercial_hubs_survive_pseo_rebuild(monkeypatch, tmp_path: Path):
    monkeypatch.setattr(pseo_build, "ROOT", tmp_path)
    written = {path.replace("\\", "/") for path in pseo_build.render_hubs([])}

    for route, asset_id in COMMERCIAL.items():
        rel = f"{route.strip('/')}/index.html"
        assert rel in written
        html = _page(tmp_path, route)
        assert 'content="index,follow"' in html
        assert html.count("<form") == 1
        assert html.count('id="captura-estudo"') == 1
        assert 'action="/.netlify/functions/lead"' in html
        assert 'data-runtime-profile="shared_lead_form_v1"' in html
        assert 'data-receipt-required="true"' in html
        assert 'data-route-family="inteligencia-mercado"' in html
        assert 'name="jornada" value="outro"' in html
        assert 'name="estagio" value="pesquisa de mercado"' in html
        assert 'id="jornada-hidden" type="hidden" name="jornada"' in html
        assert 'id="estagio" type="hidden" name="estagio"' in html
        assert 'name="intent" value="market_research_scope"' in html
        assert 'name="evidence_pack_version"' not in html
        assert "data-evidence-pack-version" not in html
        assert 'data-cta-position="hero-proof"' in html
        if route in EXPECTED_H1:
            assert f'<h1 class="t-service">{EXPECTED_H1[route]}</h1>' in html
        assert f'name="asset_id" value="{asset_id}"' in html
        assert 'name="offer_id" value=""' in html
        assert 'name="mensagem"' in html and 'name="nome"' in html
        assert 'name="email"' in html and 'name="telefone"' in html
        assert 'name="consentimento"' in html
        assert "SmartLic" not in html
        assert not re.search(r"relat[oó]rio personalizado instant[aâ]neo|alerta instant[aâ]neo disponível", html, re.I)

    root = _page(tmp_path, "/inteligencia/")
    for route in tuple(COMMERCIAL)[1:]:
        assert f'href="{route}"' in root
    assert 'data-cta-position="hero-proof"' in root
    assert 'href="/inteligencia/relacoes-compradores-fornecedores/"' in root
    assert "/diagnostico-b2g-360/" not in root
    assert "/diretoria-b2g/" not in root


def test_commercial_sitemap_is_finite_and_uses_material_date(monkeypatch, tmp_path: Path):
    monkeypatch.setattr(pseo_build, "ROOT", tmp_path)
    sitemap = pseo_build.write_sitemap([], "2026-08-02").read_text(encoding="utf-8")

    public_routes = tuple(COMMERCIAL) + tuple(
        route for route, _title, _summary in pseo_build.MARKET_INTELLIGENCE_APPROVED_ANALYSES
    )
    assert sitemap.count("<url>") == len(public_routes)
    updated = {
        "/inteligencia/", "/inteligencia/mercados/",
        "/inteligencia/acompanhamento/", "/inteligencia/pesquisa-sob-encomenda/",
    }
    for route in public_routes:
        material_date = "2026-11-28" if route in updated else "2026-10-14"
        if route == "/inteligencia/":
            material_date = "2026-12-29"  # secao para fornecedores de qualquer setor
        assert f"<loc>https://confenge.com.br{route}</loc>\n <lastmod>{material_date}</lastmod>" in sitemap


def test_expansion_hero_connects_the_decision_to_verifiable_proof_and_existing_capture(monkeypatch, tmp_path: Path):
    monkeypatch.setattr(pseo_build, "ROOT", tmp_path)
    pseo_build.render_hubs([])
    root = _page(tmp_path, "/inteligencia/")
    market = _page(tmp_path, "/inteligencia/mercados/")
    hero = market.split('<header class="content-hero article-hero">', 1)[1].split("</header>", 1)[0]

    assert 'href="/inteligencia/mercados/"' in root
    assert "Compare regiões e compradores para o que sua empresa fornece" in root
    assert "Em quais regiões vale concentrar sua próxima rodada de vendas?" in hero
    assert 'href="/inteligencia/fornecedores-climatizacao-contratos-publicos/"' in hero
    assert "cinco contratos públicos do PNCP, conferidos em 14/10/2026" in hero
    assert 'href="#captura-estudo">Solicitar estudo para meu mercado' in hero
    assert 'name="origem" value="/inteligencia/mercados/"' in market
    assert 'name="landing_page" value="https://confenge.com.br/inteligencia/mercados/"' in market
    assert market.count('id="captura-estudo-exemplo"') == 1
    assert '>Ex.: fornecemos equipamentos de climatização.' in market
    assert re.search(r'<textarea\b[^>]*id="mensagem"[^>]*aria-describedby="captura-estudo-exemplo"', market)
    assert 'id="captura-estudo-exemplo"' not in root
    assert "Minha empresa fornece __. Regiões que considero __. O que preciso decidir __." in unquote(market)
    for html, iso, shown in ((root, "2026-12-29", "29/12/2026"), (market, "2026-11-28", "28/11/2026")):
        assert f'<time datetime="{iso}">{shown}</time>' in html
        assert f'"dateModified":"{iso}"' in html


def test_only_approved_analyses_render_in_the_public_proof_block():
    html = pseo_build._market_intelligence_root_content()
    assert 'id="analises-publicas-title"' in html
    for route, title, _summary in pseo_build.MARKET_INTELLIGENCE_APPROVED_ANALYSES:
        assert f'href="{route}"' in html
        assert title in html
    assert "/inteligencia/valor-tipico-contratos-pavimentacao/" not in html


def test_followup_and_institutional_briefs_offer_distinct_jobs_and_channels(monkeypatch, tmp_path: Path):
    monkeypatch.setattr(pseo_build, "ROOT", tmp_path)
    pseo_build.render_hubs([])
    cases = {
        "/inteligencia/acompanhamento/": (
            "compras planejadas quando publicadas", "sem representar uma série de atualizações",
            "/inteligencia/composicao-contratos-amostra/", "Solicitar proposta de acompanhamento",
            "Produto ou serviço: __. Região: __. O que muda minha decisão: __.",
        ),
        "/inteligencia/pesquisa-sob-encomenda/": (
            "consultorias, associações, redes e fabricantes", "exemplifica o método de pesquisa",
            "/inteligencia/relacoes-compradores-fornecedores/", "Solicitar proposta de pesquisa",
            "Pergunta a responder: __. Quem usará o estudo: __. Uso previsto: __.",
        ),
    }
    for route, (job, proof_limit, proof, cta, whatsapp) in cases.items():
        page = _page(tmp_path, route)
        hero = page.split('<header class="content-hero article-hero">', 1)[1].split("</header>", 1)[0]
        assert job in hero and proof_limit in hero
        assert f'href="{proof}"' in hero
        assert re.search(r'<a\b[^>]*data-cta-position="hero"[^>]*href="#captura-estudo">\s*' + re.escape(cta) + r'\s*<', hero)
        assert page.count('id="captura-estudo-exemplo"') == 1
        assert re.search(r'<textarea\b[^>]*id="mensagem"[^>]*aria-describedby="captura-estudo-exemplo"', page)
        assert whatsapp in unquote(page)
        assert f'name="origem" value="{route}"' in page
        assert '"dateModified":"2026-11-28"' in page
    followup = _page(tmp_path, "/inteligencia/acompanhamento/")
    assert 'href="/ferramentas/radar-mercado-publico/">Abra o Radar de Mercado Público' in followup
    assert "Término previsto não significa compra aberta" in followup
