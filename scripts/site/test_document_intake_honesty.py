#!/usr/bin/env python3
"""Truthful channels and durable receipts after the 2026-10-03 campaign.

The founder authorizes non-confidential references through email/WhatsApp.
The text-only form must never claim upload; persisted-success guards stay enforced.
"""
from __future__ import annotations
import re
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from scripts.site.document_intake import LOCAL_FILE_TOOLS, capture_forms_with_file_input, dishonest_hits, visitor_html_files


def test_seo_confirmation_gate_rejects_unconditional_success_and_missing_guard():
    from seo.scripts.validate_seo import confirmation_state_problems
    html = (ROOT / "obrigado.html").read_text(encoding="utf-8")
    assert confirmation_state_problems(html) == []
    assert "unconditional_lead_success" in confirmation_state_problems(html.replace("<body", '<body data-lead-success="1"', 1))
    assert "guarded_receipt_confirmation_missing" in confirmation_state_problems(html.replace('r !== stored', 'false'))


def test_proposal_channels_are_available_without_file_upload():
    for rel in ("index.html", "triagem-tecnica/index.html", "bid-room-licitacoes-obras/index.html", "defesa-margem-contratos-publicos/index.html"):
        html = (ROOT / rel).read_text(encoding="utf-8")
        assert re.search(r'href="(?:https://wa\.me/|mailto:)', html), rel
        assert not capture_forms_with_file_input(html), rel
    contact = (ROOT / "triagem-tecnica/index.html").read_text(encoding="utf-8").lower()
    assert "referências técnicas não sigilosas" in contact
    assert "documentos confidenciais" in contact


def test_direct_confirmation_url_cannot_claim_a_persisted_request():
    for name in ("obrigado.html", "obrigado-contrato.html", "obrigado-edital.html", "obrigado-operacao.html"):
        html = (ROOT / name).read_text(encoding="utf-8")
        body_tag = re.search(r"<body\b[^>]*>", html, re.I)
        assert body_tag and "data-lead-success" not in body_tag.group(0), name
        h1 = re.search(r"<h1\b[^>]*>(.*?)</h1>", html, re.I | re.S)
        assert h1 and not re.search(r"\brecebemos\b|\bregistrad[ao]\b", h1.group(1), re.I), name
        assert 'id="receipt-id"' in html and "Protocolo" in html, name
        assert 'q.get("receipt")' in html and 'sessionStorage.getItem("confenge_last_receipt")' in html, name
        assert 'sessionStorage.getItem("confenge_last_receipt_destination")' in html, name
        assert "r !== stored" in html, name
        assert 'document.body.setAttribute("data-lead-success", "1")' in html, name
        assert len(re.findall(r"data-confirmed-only hidden", html)) >= 2, name
        for false_prefill in ("%20Acabei%20", "%0AEnviei%20", "%0APedi%20"):
            assert false_prefill not in html, name


def test_upload_detection_distinguishes_real_channels_from_false_capabilities():
    assert not dishonest_hits("Envie trechos do edital por e-mail ou WhatsApp.")
    assert dishonest_hits("O formulário recebe arquivos")
    assert capture_forms_with_file_input('<form action="/.netlify/functions/lead"><input type="file"></form>')
    assert not capture_forms_with_file_input('<form action="/.netlify/functions/lead"><textarea name="mensagem"></textarea></form>')


def test_home_form_keeps_labels_consent_and_return_channel():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    assert 'id="formulario-contato"' in html
    for field in ("nome", "email", "telefone", "consentimento"):
        assert f'id="{field}"' in html and f'for="{field}"' in html, field
    assert 'type="submit"' in html
    assert not capture_forms_with_file_input(html)


def test_local_bim_file_picker_cannot_become_document_intake():
    local = '<input type="file" data-leitura-local>'
    assert "projetos-prontos/index.html" in LOCAL_FILE_TOOLS
    assert "ferramentas/analises-de-obra/index.html" in LOCAL_FILE_TOOLS
    for route in sorted(LOCAL_FILE_TOOLS):
        assert not capture_forms_with_file_input(local, route), route
        assert capture_forms_with_file_input('<input type=file>', route), route
        assert capture_forms_with_file_input(f'<form action="/envio">{local}</form>', route), route
        for attribute in ("name", "form", "action", "formaction", "formmethod", "formenctype"):
            for value in ("", "lead"):
                control = f'<input type="file" data-leitura-local {attribute}="{value}">'
                assert capture_forms_with_file_input(control, route), (route, attribute, value)
        assert capture_forms_with_file_input(
            '<form id="lead"></form><input type="file" data-leitura-local form="lead">', route
        ), route
    assert capture_forms_with_file_input(local, "triagem-tecnica/index.html")
    assert capture_forms_with_file_input(local, "bim/web/novo.html")
    assert capture_forms_with_file_input(local, "ferramentas/novo/index.html")


def test_order_upload_is_limited_to_purchase_pages_and_their_marker():
    page = '<form action="/api/web/project-orders?op=service-checkout"><input type="file" data-envio-pedido></form>'
    route = "contratar/visita-tecnica-condominio/index.html"
    assert not capture_forms_with_file_input(page, route)
    assert capture_forms_with_file_input(page, "triagem-tecnica/index.html")
    assert capture_forms_with_file_input(page.replace(" data-envio-pedido", ""), route)
    assert capture_forms_with_file_input(page.replace("data-envio-pedido", 'data-envio-pedido name="arquivo"'), route)
    assert "service-file" in (ROOT / "runtime/project-commerce/service-http.cjs").read_text(encoding="utf-8")


def test_all_visitor_forms_remain_truthful_about_upload():
    failures = []
    files = visitor_html_files(ROOT)
    assert len(files) > 50
    for path in files:
        html = path.read_text(encoding="utf-8")
        if capture_forms_with_file_input(html, path.relative_to(ROOT).as_posix()) or dishonest_hits(html):
            failures.append(str(path.relative_to(ROOT)))
    assert not failures, failures


def test_privacy_retention_and_contact_remain_accessible():
    html = (ROOT / "privacidade/index.html").read_text(encoding="utf-8").lower()
    assert "730" in html and "protocolo" in html
    assert "tiago.sasaki@confenge.com.br" in html
    assert "não recebe arquivo" in html or "nao recebe arquivo" in html
    assert "/contratar/" in html and "30 dias" in html


if __name__ == "__main__":
    failed = 0
    for name, test in list(globals().items()):
        if name.startswith("test_") and callable(test):
            try:
                test()
                print("OK", name)
            except Exception as exc:
                failed += 1
                print("FAIL", name, exc)
    sys.exit(1 if failed else 0)
