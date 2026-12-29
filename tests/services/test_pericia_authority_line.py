"""Expert-witness and valuation pages name the coordinator and the reply time.

Extends the 2026-12-16 competitive-benchmark pattern of the project pages
to the perícia and valuation routes: a registry-backed authority line in the
hero and the same reply time the thank-you page promises.
"""

from __future__ import annotations

import html
import importlib.util
import json
import re
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
ROUTES = (
    "assistencia-tecnica-pericial-engenharia",
    "assistencia-tecnica-pericia-trabalhista",
    "avaliacao-imoveis-urbanos",
)
COMMON = (
    "person-legal-name",
    "person-titles-civil-sst",
    "person-cptec-registration",
    "person-crea-active",
    "person-analyzed-volume",
)


def registry() -> dict:
    return json.loads((ROOT / "data/site/credential-registry.json").read_text(encoding="utf-8"))


def read(route: str) -> str:
    return (ROOT / route / "index.html").read_text(encoding="utf-8")


def hero(document: str) -> str:
    return document.split('<section aria-labelledby="service-title"', 1)[1].split("</section>", 1)[0]


def plain(fragment: str) -> str:
    return " ".join(html.unescape(re.sub(r"<[^>]+>", "", fragment)).split())


def spaced(fragment: str) -> str:
    """Text with tag boundaries kept as spaces, for phrases split across tags."""
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", fragment)).split())


def renderer():
    spec = importlib.util.spec_from_file_location(
        "institutional_service_renderer_authority",
        ROOT / "scripts/site/render_institutional_service_pages.py",
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("route", ROUTES)
def test_hero_names_coordinator_registered_credentials_and_reply_time(route: str) -> None:
    claims = {claim["id"]: claim for claim in registry()["claims"]}
    document = read(route)
    opening = hero(document)
    team = re.search(r'<p class="svc-open__team">(.*?)</p>\n<p class="svc-open__trust">', opening)
    assert team, route
    trust = re.search(r'<p class="svc-open__trust">(.*?)</p>', opening, re.DOTALL)
    assert trust, route
    lines = team.group(1) + " " + trust.group(1)
    expected = list(COMMON) + (["person-postgrad-valuations"] if route == "avaliacao-imoveis-urbanos" else [])
    for cid in expected:
        assert f'data-credential-id="{cid}"' in lines, (route, cid)
        assert f"/{route}/" in claims[cid]["projection_surfaces"], (route, cid)
    if route != "avaliacao-imoveis-urbanos":
        assert "person-postgrad-valuations" not in trust.group(1)
        assert f"/{route}/" not in claims["person-postgrad-valuations"]["projection_surfaces"]
    # The company leads; the leadership credentials follow as its attribute.
    assert plain(team.group(1)) == (
        "A CONFENGE atua nacionalmente com profissionais selecionados e habilitados, legal e "
        "tecnicamente, de acordo com a necessidade de cada cliente."
    )
    text = plain(trust.group(1))
    assert text.startswith("Liderança técnica: Tiago Jun Sasaki,")
    # The ART/invoice claim stays on /confianca/ and /especialista/ only.
    assert "data-credential-id=\"service-art-nf\"" not in opening
    assert f"/{route}/" not in claims["service-art-nf"]["projection_surfaces"]
    assert "perito cadastrado no CPTEC/TJSC nas especialidades Civil e Segurança do Trabalho" in text
    assert "mais de R$ 700 milhões em obras e projetos analisados" in text
    assert not re.search(r"(?i)autodeclarad|self.attested", text)
    assert 'href="/especialista/tiago-jun-sasaki/"' in trust.group(1)
    # Forbidden wordings of every projected claim stay off the page.
    lowered = plain(document).lower() + "\n" + spaced(document).lower()
    for cid in expected:
        for phrase in claims[cid].get("forbidden_wording") or []:
            assert phrase.lower() not in lowered, (route, cid, phrase)
    # Private identifiers never project.
    for cid in ("person-crea-sc", "person-rnp"):
        assert claims[cid]["projection_surfaces"] == []
        for wording in claims[cid]["allowed_wording"]:
            number = re.sub(r"^\D+", "", wording)
            assert number not in document, (route, cid)
            digits = re.sub(r"\D", "", number)
            tokens = {re.sub(r"\D", "", token) for token in re.findall(r"\d[\d.\-/]*\d", document)}
            assert digits not in tokens, (route, cid)
    for cid, inner in re.findall(r'<(?:span|a)[^>]*data-credential-id="([^"]+)"[^>]*>(.*?)</(?:span|a)>', lines):
        allowed = {w.rstrip(".") for w in claims[cid]["allowed_wording"]}
        allowed |= {w[0].lower() + w[1:] for w in allowed}
        assert inner in allowed, (route, cid, inner)
        assert f"/{route}/" in claims[cid]["projection_surfaces"], (route, cid)
    # Reply time: in the hero, beside the action, and again in the contact block.
    # The valuation report is bought online: the first screen states how fast the
    # documents of a paid order are checked, not the reply time of a proposal.
    if route == "avaliacao-imoveis-urbanos":
        assert "Conferimos cada envio em até um dia útil" in opening
    else:
        assert "Retorno em até 2 dias úteis" in opening
    assert opening.index('class="svc-open__actions"') < opening.index('class="svc-open__response"')
    contact = document.split('data-section-archetype="cta_formal"', 1)[1].split("</section>", 1)[0]
    assert "etorno em até 2 dias úteis." in contact


def test_reply_time_matches_the_thank_you_page() -> None:
    thanks = plain((ROOT / "obrigado.html").read_text(encoding="utf-8"))
    assert "retorno em até 2 dias úteis" in thanks
    data = json.loads((ROOT / "data/services/institutional-service-pages.v1.json").read_text(encoding="utf-8"))
    for page in data["pages"]:
        if page["route"] == "avaliacao-imoveis-urbanos":
            assert "retorno em até 2 dias úteis" in page["response_note_short"]
        elif page["route"] in ROUTES:
            assert page["response_note"].startswith("Retorno em até 2 dias úteis "), page["route"]
            assert page["response_note_short"] == "Retorno em até 2 dias úteis."


def test_trust_line_is_fail_closed_on_the_registry(monkeypatch) -> None:
    module = renderer()
    page = {"route": "avaliacao-imoveis-urbanos", "team_note": "A CONFENGE atua nacionalmente."}
    surface = "/avaliacao-imoveis-urbanos/"
    claims = [
        {"id": "person-legal-name", "entity": "person", "status": "VERIFIED", "revoked": False,
         "allowed_wording": ["Tiago Jun Sasaki"], "projection_surfaces": [surface]},
        {"id": "person-cptec-registration", "entity": "person", "status": "VERIFIED", "revoked": False,
         "allowed_wording": ["Perito cadastrado no CPTEC/TJSC nas especialidades Civil e Segurança do Trabalho"],
         "projection_surfaces": [surface]},
        {"id": "person-postgrad-valuations", "entity": "person", "status": "VERIFIED", "revoked": False,
         "allowed_wording": ["pós-graduação em Avaliações de Imóveis Urbanos e Perícias"],
         "projection_surfaces": [surface]},
    ]
    monkeypatch.setattr(module, "credential_registry", lambda: {"claims": claims})
    line = module.render_trust_line(page)
    assert "perito cadastrado no CPTEC/TJSC" in line
    assert line.index('class="svc-open__team">A CONFENGE') < line.index("Liderança técnica:")
    assert "service-art-nf" not in line
    assert ", com <span data-credential-id=\"person-postgrad-valuations\">" in line
    assert "person-crea-active" not in line
    # A withheld claim leaves the line; a wording outside the registry fails the build.
    claims[1]["status"] = "WITHHELD"
    assert "CPTEC" not in module.render_trust_line(page)
    claims[2]["allowed_wording"] = ["outro texto"]
    with pytest.raises(ValueError):
        module.render_trust_line(page)
    # No projectable coordinator name: no line at all.
    claims[0]["allowed_wording"] = []
    assert module.render_trust_line(page) == ""
