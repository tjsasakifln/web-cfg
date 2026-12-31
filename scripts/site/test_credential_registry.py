"""Fail-closed tests for the shipped credential registry projection.

Drives scripts.site.credential_registry (load, project, revoke, expire,
apply_to_html) and the live owned pages. A passing test must fail when the
shipped function would publish a withheld, expired, revoked, unknown or
forbidden claim.
"""

from __future__ import annotations

import copy
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.site.authority import check_credentials_against_proof  # noqa: E402
from scripts.site.credential_registry import (  # noqa: E402
    OWNED_SURFACES,
    allowed_schema_values,
    apply_to_html,
    client_proof_approved_count,
    expire_claim,
    extract_jsonld_nodes,
    is_projectable,
    jsonld_blob,
    load_registry,
    project,
    projection_defects,
    revoke_claim,
    self_deprecation_defects,
    set_claim_status,
    validate_registry,
    visible_text_of,
    withheld_visible_claim_errors,
)
from scripts.site.structured_identity import audit_html, sanitize_html  # noqa: E402


# A registration NUMBER beside CREA is what stays withheld: "CREA-SC 166954-1",
# "CREA nº 999999-D", "CREA 205402". The bare word, in the owner-attested
# sentence "Registro profissional ativo no CREA", is authorised copy.
CREA_NUMBER_RE = r"CREA\s*(?:[-/]\s*[A-Z]{2})?\s*(?:n[\u00ba\u00b0o.]{0,2}\s*)?\d"

CONFIANCA = ROOT / "confianca" / "index.html"
ESPECIALISTA = ROOT / "especialista" / "tiago-jun-sasaki" / "index.html"


def _surface_html() -> dict[str, str]:
    return {
        "/confianca/": CONFIANCA.read_text(encoding="utf-8"),
        "/especialista/tiago-jun-sasaki/": ESPECIALISTA.read_text(encoding="utf-8"),
    }


def test_registry_is_valid_and_every_claim_has_source_status():
    registry = load_registry()
    errors = validate_registry(registry)
    assert errors == [], errors
    for claim in registry["claims"]:
        assert claim["status"] in {
            "VERIFIED",
            "SELF_ATTESTED",
            "WITHHELD",
            "EXPIRED",
            "UNKNOWN",
        }
        assert claim.get("source_class")
        assert claim.get("source_reference")
        assert claim.get("as_of")
        assert claim.get("owner")
        assert "rollback" in claim


def test_all_nine_personal_credentials_are_verified_by_official_sources():
    registry = load_registry()
    final_sources = {
        "official_judicial_registry",
        "official_primary_document",
        "official_professional_registry",
    }
    credentials = [
        claim
        for claim in registry["claims"]
        if claim.get("entity") == "person" and claim.get("claim_category") == "credential"
    ]
    assert len(credentials) == 9
    assert {claim["status"] for claim in credentials} == {"VERIFIED"}
    assert all(claim["source_class"] in final_sources for claim in credentials)
    assert not any(claim["status"] == "SELF_ATTESTED" for claim in credentials)


def test_personal_credential_temporal_fields_fail_closed():
    registry = load_registry()
    for field, value in (
        ("as_of", "invalid"),
        ("expires_at", "invalid"),
    ):
        invalid = copy.deepcopy(registry)
        claim = next(
            c for c in invalid["claims"] if c["id"] == "person-titles-civil-sst"
        )
        if value is None:
            claim.pop(field, None)
        else:
            claim[field] = value
        errors = validate_registry(invalid)
        assert any("credential_" in error and claim["id"] in error for error in errors)


def test_personal_verified_credential_rejects_owner_attested_source():
    registry = copy.deepcopy(load_registry())
    claim = next(c for c in registry["claims"] if c["id"] == "person-titles-civil-sst")
    claim["source_class"] = "owner_attested_public"

    assert f"credential_verified_source_invalid:{claim['id']}" in validate_registry(registry)
    assert not is_projectable(claim)


def test_personal_credential_future_as_of_fails_validation_and_projection():
    registry = copy.deepcopy(load_registry())
    claim = next(c for c in registry["claims"] if c["id"] == "person-titles-civil-sst")
    claim["as_of"] = "2099-01-01"

    assert f"credential_as_of_future:{claim['id']}" in validate_registry(registry)
    assert not is_projectable(claim)


def test_private_crea_identifier_never_projects_when_presentation_controls_change():
    registry = copy.deepcopy(load_registry())
    claim = next(c for c in registry["claims"] if c["id"] == "person-crea-sc")
    claim.pop("never_project", None)
    claim["projection_surfaces"] = ["/confianca/"]

    assert not is_projectable(claim)
    projection = project(registry, "/confianca/")
    assert claim["id"] not in projection.claim_ids
    assert "166954-1" not in projection.visible_text


def test_verified_cnpj_projects_to_visible_and_schema_together():
    registry = load_registry()
    for surface in OWNED_SURFACES:
        proj = project(registry, surface)
        assert "org-cnpj" in proj.claim_ids
        assert "52.407.089/0001-09" in proj.visible_text
        assert proj.schema_org.get("taxID") == "52.407.089/0001-09"
        assert proj.schema_org.get("legalName") == "Confenge Serviços de Desenhos Técnicos Ltda"
        assert projection_defects(proj) == []


def test_nonpublic_unknown_expired_revoked_do_not_project():
    registry = load_registry()
    withheld_ids = [
        "org-crea-pj",
        "person-crea-sc",
        "person-rnp",
        "person-cptec-registration",
        "person-cptec-work-count",
        "person-postgrad-valuations",
        "person-active-tjsc-matters",
    ]
    for surface in OWNED_SURFACES:
        proj = project(registry, surface)
        for cid in withheld_ids:
            assert cid not in proj.claim_ids
        blob = proj.visible_text + json.dumps(proj.schema_nodes, ensure_ascii=False)
        # The verified active-registration claim projects. Identifiers and unrelated
        # credentials remain intentionally absent from these public surfaces.
        assert not re.search(CREA_NUMBER_RE, blob)
        assert "CREA-SC" not in blob
        assert "166954-1" not in blob
        assert "205402-8" not in blob
        assert "2613212632" not in blob
        assert "CPTEC" not in blob
        assert "6 trabalhos" not in blob
        assert "perito do TJSC" not in blob.lower()

    unknown = set_claim_status(copy.deepcopy(registry), "org-cnpj", "UNKNOWN")
    expired = expire_claim(copy.deepcopy(registry), "org-cnpj", as_of="2020-01-01")
    revoked = revoke_claim(copy.deepcopy(registry), "org-cnpj")
    for mutated, label in ((unknown, "UNKNOWN"), (expired, "EXPIRED"), (revoked, "revoked")):
        for surface in OWNED_SURFACES:
            proj = project(mutated, surface)
            assert "org-cnpj" not in proj.claim_ids, label
            assert "52.407.089/0001-09" not in proj.visible_text, label
            assert proj.schema_org.get("taxID") != "52.407.089/0001-09", label


def test_nonprojectable_aliases_are_rejected_anywhere_in_visible_page_content():
    registry = load_registry()
    clean = '<main><p>Responsável pela página: Tiago Jun Sasaki.</p></main>'
    poisoned = '<main><p>6 trabalhos registrados na consulta pública do CPTEC/TJSC.</p></main>'
    assert withheld_visible_claim_errors(clean, registry) == []
    errors = withheld_visible_claim_errors(poisoned, registry)
    assert any(error.startswith("withheld_claim_visible:person-cptec-work-count:") for error in errors)
    for path in (CONFIANCA, ESPECIALISTA, ROOT / "ferramentas/prontidao-tecnica-obra-privada/index.html"):
        assert withheld_visible_claim_errors(path.read_text(encoding="utf-8"), registry) == [], path


def test_revocation_removes_claim_from_every_owned_html_and_jsonld():
    registry = load_registry()
    pages = _surface_html()
    revoked = revoke_claim(registry, "org-legal-name")
    for surface, html in pages.items():
        before = apply_to_html(html, project(registry, surface))
        after = apply_to_html(html, project(revoked, surface))
        assert "Confenge Serviços de Desenhos Técnicos Ltda" in visible_text_of(before)
        before_org = next(
            n
            for n in extract_jsonld_nodes(before)
            if "Organization" in (n.get("@type") if isinstance(n.get("@type"), list) else [n.get("@type")])
        )
        assert before_org.get("legalName") == "Confenge Serviços de Desenhos Técnicos Ltda"
        assert "Confenge Serviços de Desenhos Técnicos Ltda" not in visible_text_of(after)
        org = next(
            n
            for n in extract_jsonld_nodes(after)
            if "Organization" in (n.get("@type") if isinstance(n.get("@type"), list) else [n.get("@type")])
        )
        assert "legalName" not in org
        assert "Confenge Serviços de Desenhos Técnicos Ltda" not in jsonld_blob(after)


def test_credential_snapshot_as_of_does_not_change_editorial_jsonld_date_modified():
    registry = copy.deepcopy(load_registry())
    registry["as_of"] = "2026-10-01"
    pages = _surface_html()

    for surface, html in pages.items():
        page_type = "WebPage" if surface == "/confianca/" else "ProfilePage"
        original = next(
            node
            for node in extract_jsonld_nodes(html)
            if page_type in (node.get("@type") if isinstance(node.get("@type"), list) else [node.get("@type")])
        )["dateModified"]

        rendered = apply_to_html(html, project(registry, surface))
        patched = next(
            node
            for node in extract_jsonld_nodes(rendered)
            if page_type in (node.get("@type") if isinstance(node.get("@type"), list) else [node.get("@type")])
        )
        assert patched["dateModified"] == original
        assert f'data-credential-as-of="{registry["as_of"]}"' in rendered


def test_revocation_scrubs_legal_name_duplicated_in_webpage_and_meta():
    legal = "Confenge Serviços de Desenhos Técnicos Ltda"
    registry = load_registry()
    html = CONFIANCA.read_text(encoding="utf-8")
    poisoned = html.replace(
        "conduzida pelo engenheiro civil Tiago Sasaki",
        f"{legal}, conduzida pelo engenheiro civil Tiago Sasaki",
    )
    assert legal in jsonld_blob(poisoned)
    assert f'content="' in poisoned and legal in poisoned
    after = apply_to_html(poisoned, project(revoke_claim(registry, "org-legal-name"), "/confianca/"))
    assert legal not in jsonld_blob(after)
    assert legal not in after


def test_withheld_crea_is_stripped_from_owned_surface_schema():
    registry = load_registry()
    crea = next(c for c in registry["claims"] if c["id"] == "org-crea-pj")
    assert not is_projectable(crea)
    allowed = allowed_schema_values(registry)
    assert "CREA-SC PJ 205402-8" not in allowed["name"]
    assert "CREA-SC PJ 205402-8" not in allowed["hasCredential"]
    assert "166954-1" not in allowed["hasCredential"]
    html = CONFIANCA.read_text(encoding="utf-8")
    injected = html.replace(
        '"taxID":"52.407.089/0001-09"',
        '"taxID":"52.407.089/0001-09","hasCredential":{"@type":"EducationalOccupationalCredential","credentialCategory":"ProfessionalLicense","name":"CREA-SC PJ 205402-8","identifier":"205402-8"}',
    )
    assert "CREA-SC PJ 205402-8" in injected
    sanitized, removed = sanitize_html(injected, relative_path="confianca/index.html")
    assert removed >= 1
    assert "CREA-SC PJ 205402-8" not in sanitized
    assert "205402-8" not in sanitized
    assert '"taxID":"52.407.089/0001-09"' in sanitized
    assert '"legalName":"Confenge Serviços de Desenhos Técnicos Ltda"' in sanitized


def test_expired_claim_fails_closed_even_if_wording_remains_in_record():
    registry = load_registry()
    expired = expire_claim(copy.deepcopy(registry), "org-cadastral-address", as_of="2020-01-01")
    claim = next(c for c in expired["claims"] if c["id"] == "org-cadastral-address")
    assert claim["allowed_wording"]
    assert not is_projectable(claim, now="2026-09-04")
    for surface in OWNED_SURFACES:
        proj = project(expired, surface)
        assert "org-cadastral-address" not in proj.claim_ids
        assert "address" not in proj.schema_org
        assert "88015-100" not in proj.visible_text


def test_unchanged_claim_stays_projectable_without_periodic_recheck():
    """Founder 2026-12-04: no calendar re-verification. The owner reports changes."""
    registry = load_registry()
    assert not any("recheck_after" in c for c in registry["claims"])
    claim = copy.deepcopy(next(c for c in registry["claims"] if c["id"] == "org-cnpj"))
    claim["expires_at"] = None
    assert is_projectable(claim, now="2026-09-05")
    assert is_projectable(claim, now="2036-09-05")
    claim["expires_at"] = "2026-09-04"
    assert not is_projectable(claim, now="2026-09-05")


def test_registry_backed_crea_has_visible_schema_parity_and_unbacked_crea_fails():
    registry = load_registry()
    live = CONFIANCA.read_text(encoding="utf-8")
    assert "CREA" not in live or not is_projectable(
        next(c for c in registry["claims"] if c["id"] == "org-crea-pj")
    )
    errors = check_credentials_against_proof(
        '<ul class="profile-list"><li>CREA nº 999999-D</li></ul>'
    )
    assert any("CREA" in e or "credential" in e for e in errors)

    verified = set_claim_status(
        copy.deepcopy(registry),
        "org-crea-pj",
        "VERIFIED",
        revoked=False,
        withheld_reason=None,
    )
    proj = project(verified, "/confianca/", now="2026-10-04")
    assert "org-crea-pj" in proj.claim_ids
    assert "CREA-SC PJ 205402-8" in proj.visible_text
    cred = proj.schema_org.get("hasCredential") or {}
    if isinstance(cred, list):
        cred = cred[0]
    assert cred.get("identifier") == "205402-8" or cred.get("name") == "CREA-SC PJ 205402-8"
    rendered = apply_to_html(live, proj)
    assert "CREA-SC PJ 205402-8" in visible_text_of(rendered)
    assert "205402-8" in jsonld_blob(rendered)


def test_cptec_registration_is_not_court_appointment():
    registry = load_registry()
    verified = set_claim_status(
        copy.deepcopy(registry),
        "person-cptec-registration",
        "VERIFIED",
        revoked=False,
        withheld_reason=None,
        never_project=False,
        projection_surfaces=["/especialista/tiago-jun-sasaki/"],
    )
    proj = project(verified, "/especialista/tiago-jun-sasaki/")
    assert "person-cptec-registration" in proj.claim_ids
    text = proj.visible_text.lower()
    assert "cadastrado no cptec/tjsc" in text
    assert "perito do tjsc" not in text
    assert "perito oficial" not in text
    assert "nomeado pelo tribunal" not in text
    poisoned = copy.deepcopy(verified)
    for claim in poisoned["claims"]:
        if claim["id"] == "person-cptec-registration":
            claim["allowed_wording"] = ["perito do TJSC"]
    try:
        project(poisoned, "/especialista/tiago-jun-sasaki/")
    except ValueError as exc:
        assert "forbidden_copy" in str(exc)
    else:
        raise AssertionError("appointment wording must fail closed")


def test_cadastral_address_is_not_storefront():
    registry = load_registry()
    proj = project(registry, "/confianca/")
    text = proj.visible_text.lower()
    assert "endereço cadastral e fiscal" in text
    assert "atendimento online ou no local do cliente" in text
    assert "escritório aberto ao público" not in text
    address = proj.schema_org.get("address") or {}
    assert address.get("streetAddress") == "Avenida Prefeito Osmar Cunha, 416, sala 1108"
    assert "openingHours" not in address
    poisoned = copy.deepcopy(registry)
    for claim in poisoned["claims"]:
        if claim["id"] == "org-cadastral-address":
            claim["allowed_wording"] = ["escritório aberto ao público na Avenida Prefeito Osmar Cunha"]
    try:
        project(poisoned, "/confianca/")
    except ValueError as exc:
        assert "forbidden_copy" in str(exc) or "storefront" in str(exc)
    else:
        raise AssertionError("storefront wording must fail closed")


def test_active_cases_never_render():
    registry = load_registry()
    claim = next(c for c in registry["claims"] if c["id"] == "person-active-tjsc-matters")
    assert claim.get("never_project") is True
    forced = set_claim_status(
        copy.deepcopy(registry),
        "person-active-tjsc-matters",
        "VERIFIED",
        revoked=False,
        never_project=True,
        allowed_wording=["processo nº 0000000-00.2026.8.24.0000"],
        projection_surfaces=["/confianca/", "/especialista/tiago-jun-sasaki/"],
    )
    for surface in OWNED_SURFACES:
        proj = project(forced, surface)
        assert "person-active-tjsc-matters" not in proj.claim_ids
        blob = proj.visible_text + json.dumps(proj.schema_nodes, ensure_ascii=False)
        assert "0000000-00.2026.8.24.0000" not in blob
        assert "processo nº" not in blob.lower()


def test_client_proof_comes_only_from_the_registry():
    registry = json.loads(
        (ROOT / "data" / "site" / "permissioned-proof-registry.json").read_text(encoding="utf-8")
    )
    active = [row for row in registry["records"] if row.get("withdrawn_at") is None]
    assert client_proof_approved_count() == len(active)
    if active:
        return
    for html in _surface_html().values():
        low = html.lower()
        assert "caso de sucesso" not in low
        assert "depoimento de cliente" not in low
        assert '"review"' not in low
        assert '"aggregaterating"' not in low


def test_forbidden_copy_rejected_on_projection():
    registry = load_registry()
    for phrase in (
        "perito oficial",
        "homologado pelo Tribunal",
        "selo de ART",
        "visite nosso escritório",
    ):
        poisoned = copy.deepcopy(registry)
        for claim in poisoned["claims"]:
            if claim["id"] == "service-art-nf":
                claim["allowed_wording"] = [phrase]
        try:
            project(poisoned, "/confianca/")
        except ValueError as exc:
            assert "forbidden_copy" in str(exc) or "storefront" in str(exc)
        else:
            raise AssertionError(f"forbidden phrase leaked: {phrase}")


def test_owned_pages_match_projection_and_sanitizer_keeps_registry_fields():
    registry = load_registry()
    mapping = {
        "/confianca/": CONFIANCA,
        "/especialista/tiago-jun-sasaki/": ESPECIALISTA,
    }
    for surface, path in mapping.items():
        html = path.read_text(encoding="utf-8")
        proj = project(registry, surface)
        assert "credential-registry:start" in html
        assert proj.visible_html in html
        # Source, date and permission remain in the registry for validation;
        # automatic evidence labels do not occupy the institutional surface.
        assert 'class="credential-source"' not in html
        assert "Fonte:" not in visible_text_of(html)
        nodes = extract_jsonld_nodes(html)
        org = next(n for n in nodes if "Organization" in (n.get("@type") if isinstance(n.get("@type"), list) else [n.get("@type")]))
        assert org.get("legalName") == "Confenge Serviços de Desenhos Técnicos Ltda"
        assert org.get("taxID") == "52.407.089/0001-09"
        person = next(n for n in nodes if "Person" in (n.get("@type") if isinstance(n.get("@type"), list) else [n.get("@type")]))
        assert person.get("jobTitle") == "Engenheiro Civil e Engenheiro de Segurança do Trabalho"
        if surface == "/especialista/tiago-jun-sasaki/":
            # Software identity evidence stays in the registry. The engineering
            # leadership profile projects only identities declared for it.
            assert sorted(person.get("sameAs") or []) == sorted(proj.schema_person.get("sameAs") or [])
        else:
            assert "sameAs" not in person
        service = next(
            n
            for n in nodes
            if "ProfessionalService" in (n.get("@type") if isinstance(n.get("@type"), list) else [n.get("@type")])
        )
        description = service.get("description") or ""
        assert "ART" in description and "nota fiscal" in description
        # The affirmative fact leads; the scope note is a note, never the lead.
        assert description.startswith("Serviços técnicos emitidos com ART e nota fiscal")
        sanitized, _removed = sanitize_html(html, relative_path=path.relative_to(ROOT).as_posix())
        assert audit_html(sanitized, relative_path=path.relative_to(ROOT).as_posix()) == []
        assert '"legalName":"Confenge Serviços de Desenhos Técnicos Ltda"' in sanitized
        assert '"taxID":"52.407.089/0001-09"' in sanitized
        # The officially verified active-registration claim ships; private identifiers do not.
        assert "Registro profissional ativo no CREA" in visible_text_of(html)
        assert not re.search(CREA_NUMBER_RE, sanitized)
        assert "166954-1" not in sanitized and "205402-8" not in sanitized
        assert check_credentials_against_proof(html) == []


def test_verified_crea_claims_ship_without_leaking_nonpublic_identifiers():
    """Official credentials project only where the registry allows them."""
    registry = load_registry()
    for cid in ("person-crea-active", "person-titles-civil-sst", "person-sst-engineer"):
        claim = next(c for c in registry["claims"] if c["id"] == cid)
        assert claim["status"] == "VERIFIED"
        assert is_projectable(claim)
        assert claim["as_of"] == "2026-09-26"
        assert "CREA" in claim["source_reference"]["label"]
    # Verified identifiers exist in the registry but have no public projection.
    for cid in ("person-crea-sc", "person-rnp"):
        claim = next(c for c in registry["claims"] if c["id"] == cid)
        assert claim["status"] == "VERIFIED"
        assert claim["projection_surfaces"] == []
    assert not is_projectable(next(c for c in registry["claims"] if c["id"] == "org-crea-pj"))
    volume = next(c for c in registry["claims"] if c["id"] == "person-analyzed-volume")
    assert volume["status"] == "SELF_ATTESTED"
    for surface in OWNED_SURFACES:
        proj = project(registry, surface)
        assert "person-crea-active" in proj.claim_ids
        assert "person-titles-civil-sst" in proj.claim_ids
        assert "person-analyzed-volume" in proj.claim_ids
        assert "Registro profissional ativo no CREA" in proj.visible_text
        assert "Engenheiro Civil e Engenheiro de Segurança do Trabalho" in proj.visible_text
        assert "Mais de R$ 700 milhões em obras e projetos analisados" in proj.visible_text
        assert "166954-1" not in proj.visible_text
        assert "205402-8" not in proj.visible_text
        # "analisados" must never be promoted into a savings or a result claim.
        low = proj.visible_text.lower()
        for forbidden in ("economizad", "recuperad", "obras entregues", "obras executadas"):
            assert forbidden not in low


def test_sst_route_manual_title_is_guarded_by_registry_revocation():
    """A manual commercial surface must fail closed if the verified title is revoked."""
    registry = load_registry()
    sst = ROOT / "seguranca-trabalho-apoio-tecnico" / "index.html"
    html = sst.read_text(encoding="utf-8")
    assert withheld_visible_claim_errors(html, registry) == []
    revoked = revoke_claim(copy.deepcopy(registry), "person-titles-civil-sst")
    errors = withheld_visible_claim_errors(html, revoked)
    assert any(error.startswith("withheld_claim_visible:person-titles-civil-sst:") for error in errors)


def test_self_deprecating_framing_fails_the_projection():
    """Counter-case: a generator or registry edit cannot bring the shape back."""
    registry = load_registry()
    for phrase in (
        "Registro no CREA e obras anteriores não estão afirmados aqui",
        "Declaração do titular, sem comprovação",
        "Classe de permissão: demonstrativo",
    ):
        poisoned = copy.deepcopy(registry)
        for claim in poisoned["claims"]:
            if claim["id"] == "service-art-nf":
                claim["allowed_wording"] = [phrase]
        try:
            project(poisoned, "/confianca/")
        except ValueError as exc:
            assert "self_deprecation" in str(exc), phrase
        else:
            raise AssertionError(f"self-deprecating phrase projected: {phrase}")
    # The literal registry key must never reach the visitor as a word.
    assert self_deprecation_defects("as_of 4 de setembro de 2026")
    # An honest method sentence about the work is NOT swept.
    assert self_deprecation_defects(
        "Fatos, cálculos e pontos ainda sem prova são separados na entrega."
    ) == []


def test_registry_keeps_sources_without_automatic_visitor_labels():
    """Evidence remains auditable without turning every credential into a caveat."""
    registry = load_registry()
    assert all(claim.get("source_reference") for claim in registry["claims"])
    projection = project(registry, "/especialista/tiago-jun-sasaki/")
    assert "Fonte:" not in projection.visible_text


def test_unbacked_identity_fields_still_stripped_off_owned_surfaces():
    html = (
        '<link rel="canonical" href="https://confenge.com.br/bid-room-licitacoes-obras/"/>'
        '<script type="application/ld+json">'
        '{"@type":"Organization","name":"CONFENGE","legalName":"unsupported","taxID":"00.000.000/0000-00"}'
        "</script>"
    )
    sanitized, removed = sanitize_html(html)
    assert removed >= 2
    assert "legalName" not in sanitized
    assert "taxID" not in sanitized


if __name__ == "__main__":
    tests = [v for k, v in list(globals().items()) if k.startswith("test_") and callable(v)]
    failed = 0
    for test in tests:
        try:
            test()
            print("OK", test.__name__)
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print("FAIL", test.__name__, exc)
    raise SystemExit(1 if failed else 0)
