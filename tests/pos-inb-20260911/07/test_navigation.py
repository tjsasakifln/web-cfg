#!/usr/bin/env python3
"""POS-INB-07: shipped hub HTML and owned offer pages, no reimplemented href list."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.site.hub_link_composition import (  # noqa: E402
    Overlay,
    audit_hubs,
    compose_links,
    extract_hrefs,
    hub_html,
    journey_table,
    load_matrix,
)

EIGHT = (
    "orcamento",
    "revisao",
    "compat",
    "elaboracao",
    "inspecao",
    "pericia",
    "avaliacao",
    "sst",
)

OFFERS = {
    "orcamento": "/quantitativos-orcamento-obras/",
    "revisao": "/revisao-tecnica-projetos-engenharia/",
    "compat": "/compatibilizacao-projetos-engenharia/",
    "elaboracao": "/projetos-complementares-engenharia/",
    "inspecao": "/inspecao-diagnostico-edificacoes/",
    "pericia": "/assistencia-tecnica-pericial-engenharia/",
    # Desde 221d1b72e a avaliação tem página própria; /servicos/ e /conteudos/ apontam para ela.
    "avaliacao": "/avaliacao-imoveis-urbanos/",
    "sst": "/seguranca-trabalho-apoio-tecnico/",
}

OWNED_PAGES = (
    "projetos-complementares-engenharia/index.html",
    "conteudos/como-contratar-projetos-complementares/index.html",
    "inspecao-diagnostico-edificacoes/index.html",
    "assistencia-tecnica-pericial-engenharia/index.html",
    "seguranca-trabalho-apoio-tecnico/index.html",
)

# As cinco respostas de cada página própria (situação, entrega, amostra, condições
# materiais e pedido de proposta). O guia de conteúdo mantém as âncoras de 11/09.
# As páginas de serviço trocaram esse molde pelo de 03/10 (8cc14cec9), e
# tests/services/test_institutional_service_pages.py proíbe voltar a ele
# (id="limites-materiais"); por isso cada resposta aponta para o bloco atual.
_LEGACY_FIVE = {
    "situacao-atendida": r'\bid=["\']situacao-atendida["\']',
    "entrega": r'\bid=["\']entrega["\']',
    "amostra-disponivel": r'\bid=["\']amostra-disponivel["\']',
    "limites-materiais": r'\bid=["\']limites-materiais["\']',
    "pedido-proposta": r'\bid=["\']pedido-proposta["\']',
}
_SERVICE_FIVE = {
    "situacao-atendida": r'\bid=["\']competencias["\']',
    "entrega": r'\bid=["\'](?:entregas-servico|entregaveis)["\']',
    # Nestas páginas id="amostra-disponivel" ficou como <span> vazio de compatibilidade;
    # a amostra é a apresentação do escopo técnico, etapa a etapa, com a entrega de
    # cada uma (os demonstrativos ficam em /casos/, pela navegação do site).
    "amostra-disponivel": r'<section\b[^>]*data-commercial-presentation=["\']technical-scope["\'][\s\S]*?Entrega:',
    "limites-materiais": r'id=["\']proposta-tecnica["\'][\s\S]*?class=["\']conditions["\'][\s\S]*?</section>',
    "pedido-proposta": r'<section\b[^>]*data-section-archetype=["\']cta_formal["\']',
}
_SST_FIVE = {
    "situacao-atendida": r'\bid=["\']escolher-servico["\']',
    "entrega": r'\bid=["\']como-funciona["\']',
    "amostra-disponivel": r'\bid=["\']amostra-disponivel["\']',
    "limites-materiais": r'\bid=["\']escopo-remoto["\']',
    "pedido-proposta": r'<section\b[^>]*data-section-archetype=["\']cta_formal["\']',
}
FIVE_BY_PAGE = {
    "projetos-complementares-engenharia/index.html": _SERVICE_FIVE,
    "conteudos/como-contratar-projetos-complementares/index.html": _LEGACY_FIVE,
    "inspecao-diagnostico-edificacoes/index.html": _SERVICE_FIVE,
    "assistencia-tecnica-pericial-engenharia/index.html": _SERVICE_FIVE,
    "seguranca-trabalho-apoio-tecnico/index.html": _SST_FIVE,
}
assert set(FIVE_BY_PAGE) == set(OWNED_PAGES)

INTERNAL = (
    "núcleo interno",
    "nucleos internos",
    "execute_now",
    "hard_at_release",
    "aprovado pelo fundador",
    "aprovação pelo fundador",
    "resolved_in_r01",
    "quando esta página estiver publicada",
    "FOUNDER_AUTHORIZED",
    "SELECT do demonstrativo",
)

FORBIDDEN_CONTACT = (
    "preço mínimo",
    "preco minimo",
    "agendamento obrigatório",
    "upload completo",
    "cotação automática",
    "cotacao automatica",
)


def _fail(message: str) -> None:
    raise AssertionError(message)


def _read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def _main(html: str) -> str:
    match = re.search(r"<main\b[^>]*>([\s\S]*?)</main>", html, flags=re.I)
    return match.group(1) if match else html


def _visible(html: str) -> str:
    text = re.sub(r"<script\b[\s\S]*?</script>", " ", html, flags=re.I)
    text = re.sub(r"<style\b[\s\S]*?</style>", " ", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    return re.sub(r"\s+", " ", text)


def test_audit_shipped_hubs() -> None:
    failures = audit_hubs(ROOT)
    if failures:
        _fail("shipped hubs:\n" + "\n".join(failures))


def test_eight_offers_from_servicos_and_conteudos() -> None:
    servicos = hub_html("/servicos/", ROOT)
    conteudos = hub_html("/conteudos/", ROOT)
    for name, href in OFFERS.items():
        assert any(href.rstrip("/") in found or found == href for found in extract_hrefs(servicos)), (
            f"servicos missing {name} {href}"
        )
        assert any(href.rstrip("/") in found or found == href for found in extract_hrefs(conteudos)), (
            f"conteudos missing {name} {href}"
        )
    lower = servicos.lower()
    for term in ("orçamento", "revis", "compatibiliz", "elabor", "inspecion", "perícia", "avalia", "segurança do trabalho"):
        assert term in lower, term
    assert "núcleos" not in lower
    assert "verticais" not in lower
    assert re.search(r'\bid=["\']servico-avaliacao["\']', servicos)
    assert re.search(r'\bid=["\']servico-sst["\']', servicos)


def test_journeys_at_most_two_useful_hops() -> None:
    rows = {row["id"]: row for row in journey_table(ROOT)}
    required = {
        "servico-revisao",
        "servico-compat",
        "servico-elaboracao",
        "servico-inspecao",
        "servico-pericia",
        "servico-sst",
        "servico-avaliacao",
        "private-orcamento",
        "conteudo-revisao",
        "conteudo-compat",
        "conteudo-elaboracao",
        "conteudo-inspecao",
        "conteudo-pericia",
        "conteudo-sst",
        "conteudo-avaliacao",
        "conteudo-orcamento",
        "casos-demonstrativo-privado",
    }
    missing = required - set(rows)
    if missing:
        _fail(f"missing journeys {sorted(missing)}")
    bad = [row for row in rows.values() if row["id"] in required and not row["ok"]]
    if bad:
        _fail("reachability:\n" + str(bad))
    for key in required:
        hops = rows[key]["hops"]
        assert hops is not None and hops <= 2, (key, hops)


def test_casos_uses_current_demonstrative_not_retired_url() -> None:
    html = hub_html("/casos/", ROOT)
    composed = compose_links(ROOT)
    privada = next(link for link in composed if link.spec["id"] == "casos-prova-privada")
    assert privada.present and privada.included
    assert privada.href == "/casos/demonstrativo-projeto-privado/"
    assert "/casos/demonstrativo-projeto-privado/" in html
    assert "/casos/prova-tecnica-obra-privada/" not in html
    assert "em breve" not in html.lower()
    assert not re.search(r"categoria vazia", html, flags=re.I)


def test_owned_pages_five_answers_and_distinctions() -> None:
    for rel in OWNED_PAGES:
        html = _read(rel)
        main = _main(html)
        for answer, patterns in FIVE_BY_PAGE[rel].items():
            for pattern in (patterns,) if isinstance(patterns, str) else patterns:
                assert re.search(pattern, main), f"{rel} missing {answer}"
        assert re.search(r'href=["\']/casos/["\']', html), f"{rel} without a path to /casos/"
        lower = html.lower()
        for term in INTERNAL:
            assert term.lower() not in lower, f"{rel} leaked {term}"
        assert "wa.me/5548988344559" in html or "whatsapp" in lower
        assert "mailto:tiago.sasaki@confenge.com.br" in html
        for phrase in FORBIDDEN_CONTACT:
            assert phrase not in lower, f"{rel} {phrase}"
        assert not re.search(r'type=["\']file["\']', html, flags=re.I)
        assert not re.search(r"cnpj[^.]{0,40}obrigat", lower)
        assert "—" not in html and "–" not in html

    # As distinções de 11/09 continuam publicadas. Desde 03/10 (8cc14cec9) a cópia
    # as afirma pelo papel de cada um, sem a negativa "não é perícia" que o teste fixava.
    assist = _visible(_main(_read("assistencia-tecnica-pericial-engenharia/index.html"))).lower()
    assert "assistente técnico" in assist
    assert "perito do juízo" in assist
    assert "inspeção" in assist
    assert "perito do juízo é nomeado pelo juiz" in assist or "não é perícia do juízo" in assist

    insp = _visible(_main(_read("inspecao-diagnostico-edificacoes/index.html"))).lower()
    assert "inspeção" in insp
    assert "perícia" in insp
    assert (
        "assistência da parte permanece distinta da perícia do juízo" in insp
        or "não é perícia" in insp
        or "não misturamos inspeção privada com laudo judicial" in insp
    )

    sst = _visible(_main(_read("seguranca-trabalho-apoio-tecnico/index.html"))).lower()
    assert "ato médico" in sst or "atos médicos" in sst
    assert (
        "atos médicos fora desta oferta" in sst
        or "não inclui ato médico" in sst
        or "não oferece exame médico ocupacional" in sst
    )
    assert "pgr" in sst and "ltcat" in sst
    assert (
        "a proposta combina somente as peças que a sua situação exige" in sst
        or "pacote automático" in sst
        or "não saem como pacote" in sst
    )

    elab = _visible(_main(_read("projetos-complementares-engenharia/index.html"))).lower()
    assert "elaboração" in elab
    assert "revisão" in elab
    # Desde 212101df4 (12/11) a página mostra as pranchas demonstrativas do pacote
    # (seção provas-pacote), e o demonstrativo privado fica a um salto, em /casos/
    # (conferido em test_casos_uses_current_demonstrative_not_retired_url).
    elab_html = _read("projetos-complementares-engenharia/index.html")
    proofs = re.search(r'<section\b[^>]*id=["\']provas-pacote["\'][\s\S]*?</section>', elab_html)
    assert proofs and "<figure" in proofs.group(0) and "exemplo demonstrativo" in proofs.group(0).lower()
    assert 'href="/casos/"' in elab_html or "/casos/demonstrativo-projeto-privado/" in elab_html


def test_js_off_required_hrefs_remain_in_static_html() -> None:
    matrix = load_matrix()
    for spec in matrix["links"]:
        if spec.get("kind") != "REQUIRED_LINK":
            continue
        html = hub_html(spec["hub"], ROOT)
        href = spec["href"]
        pattern = rf'<a\b[^>]*href=["\']{re.escape(href)}'
        alt = rf'<a\b[^>]*href=["\']{re.escape(href.rstrip("/"))}'
        assert re.search(pattern, html) or re.search(alt, html), spec["id"]
        assert f'data-hub-link="{spec["marker"]}"' in html, spec["id"]


def test_avaliacao_stays_on_hub_path() -> None:
    servicos = hub_html("/servicos/", ROOT)
    assert 'id="servico-avaliacao"' in servicos
    assert "Avaliação de imóvel" in servicos
    # A garantia de 11/09 continua: pessoa física começa sem CNPJ. A frase saiu de
    # /servicos/ em 8cc14cec9, quando o pedido passou para a página da oferta; o
    # teste agora confere a garantia em si (nenhum campo de CNPJ obrigatório) no
    # hub e no destino do pedido.
    offer = "/avaliacao-imoveis-urbanos/"
    assert offer in extract_hrefs(servicos)
    offer_html = _read("avaliacao-imoveis-urbanos/index.html")
    for rel, html in (("servicos/index.html", servicos), ("avaliacao-imoveis-urbanos/index.html", offer_html)):
        assert not re.search(r'name=["\']cnpj["\'][^>]*required|required[^>]*name=["\']cnpj["\']', html, flags=re.I), rel
        assert not re.search(r"cnpj[^.<]{0,80}obrigat", html, flags=re.I), rel
    assert not (ROOT / "avaliacao-imoveis/index.html").is_file()
    assert not (ROOT / "avaliacao-imobiliaria/index.html").is_file()


def test_heading_order_and_skip_link() -> None:
    for rel in (
        "servicos/index.html",
        "conteudos/index.html",
        "casos/index.html",
        "ferramentas/index.html",
        *OWNED_PAGES,
    ):
        html = _read(rel)
        assert 'class="skip-link"' in html or "skip-link" in html, rel
        assert re.search(r"<h1\b", html), rel
        first_h = re.search(r"<h([1-6])\b", _main(html) or html)
        assert first_h and first_h.group(1) == "1", rel


def test_overlay_delete_does_not_affect_unrelated_composition_import() -> None:
    # Guard: composition Overlay is the real mutation seam used by counterexamples.
    overlay = Overlay().without_file("revisao-tecnica-projetos-engenharia/index.html")
    failures = audit_hubs(ROOT, overlay=overlay)
    joined = "\n".join(failures)
    assert failures
    assert "revisao" in joined.lower() or "/revisao-tecnica-projetos-engenharia/" in joined


def main() -> int:
    tests = [
        test_audit_shipped_hubs,
        test_eight_offers_from_servicos_and_conteudos,
        test_journeys_at_most_two_useful_hops,
        test_casos_uses_current_demonstrative_not_retired_url,
        test_owned_pages_five_answers_and_distinctions,
        test_js_off_required_hrefs_remain_in_static_html,
        test_avaliacao_stays_on_hub_path,
        test_heading_order_and_skip_link,
        test_overlay_delete_does_not_affect_unrelated_composition_import,
    ]
    failed = 0
    for fn in tests:
        try:
            fn()
            print("PASS", fn.__name__)
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print("FAIL", fn.__name__, exc)
    if failed:
        print(f"{failed} failed")
        return 1
    print(f"{len(tests)} passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
