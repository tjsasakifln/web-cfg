"""Purchase section of the urban property valuation page.

Prices and terms come from the same offer the server charges; the browser never
computes an amount.
"""

from __future__ import annotations

import hashlib
import html
import json
import re
from pathlib import Path

from scripts.site.project_offer import coverage_block

COVERAGE_CTA = (' data-route-family="avaliacao-imoveis-urbanos" data-asset-id="urban_property_valuation" data-offer-id="urban_property_valuation" '
                'data-journey="avaliacao" data-next-action-id="confirmar_agenda_whatsapp"')

ROOT = Path(__file__).resolve().parents[2]
OFFER = ROOT / "data/commercial/urban-property-valuation-checkout.v1.json"
SCRIPT = ROOT / "assets/js/valuation-checkout.mjs"
STYLE = ROOT / "assets/valuation-checkout.css"
ASSET_ID = "urban_property_valuation"
UFS = "AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split()


def esc(value: str) -> str:
    return html.escape(str(value), quote=True)


def money(cents: int) -> str:
    reais, centavos = divmod(cents, 100)
    return f"R$ {reais:,}".replace(",", ".") + (f",{centavos:02d}" if centavos else "")


def load_offer(public_offer: dict) -> dict:
    offer = json.loads(OFFER.read_text(encoding="utf-8"))
    amounts = [public_offer["published_price"]["amount_cents"], public_offer["express_delivery"]["amount_cents"]]
    if [o["amountCents"] for o in offer["options"]] != amounts:
        raise ValueError("valuation checkout and published price disagree")
    return offer


SAMPLE_PDF = "/assets/avaliacao-imobiliaria/laudo-de-avaliacao-exemplo-ficticio.pdf"
SAMPLE_PAGES = json.loads((ROOT / "data/services/sample-valuation-report.build.json").read_text(encoding="utf-8"))["pages"]


def asset(path: Path) -> str:
    digest = hashlib.sha256(path.read_bytes()).hexdigest()[:12]
    return f"/{path.relative_to(ROOT).as_posix()}?v={digest}"


def versioned(url: str) -> str:
    """The CDN keeps a file for hours: the address changes with its bytes."""
    return f"{url}?v={hashlib.sha256((ROOT / url[1:]).read_bytes()).hexdigest()[:8]}"


def terms_text(offer: dict) -> str:
    """Same text the server hashes and stores with the order."""
    s = offer["supplier"]
    return (f"Fornecedor: {s['legalName']}\nCNPJ: {s['registration']}\nEndereço cadastral e fiscal: {s['address']}\n"
            f"{s['serviceLocation']}\nE-mail: {s['email']}\nTelefone: {s['phone']}\n\n{offer['terms']['text']}")


def options_html(entries: dict[str, str]) -> str:
    return '<option value="">Selecione</option>' + "".join(
        f'<option value="{esc(k)}">{esc(v)}</option>' for k, v in entries.items())


def render(public_offer: dict, whatsapp: str) -> str:
    offer = load_offer(public_offer)
    notes = {
        "standard": "Contados do início confirmado, com os documentos completos.",
        "express": "Contadas após conferirmos os documentos, em até um dia útil, e da vistoria, se for necessária.",
    }
    cards = "".join(
        f'<label class="vc-option"><input type="radio" name="delivery" value="{o["id"]}" data-amount="{money(o["amountCents"])}"'
        f'{" checked" if o["id"] == "standard" else ""} required/><span><strong>Em {esc(o["label"])}</strong>'
        f'<b>{money(o["amountCents"])}</b><small>{notes[o["id"]]}</small></span></label>'
        for o in offer["options"])
    documents = "".join(f"<li>{esc(d)}</li>" for d in offer["documents"])
    states = '<option value="">UF</option>' + "".join(f'<option value="{u}">{u}</option>' for u in UFS)
    terms = "".join(f"<p>{esc(p)}</p>" for p in terms_text(offer).split("\n\n"))
    help_link = f'<a data-asset-id="{ASSET_ID}" data-offer-id="{ASSET_ID}" data-next-action-id="confirmar_agenda_whatsapp" href="{esc(whatsapp)}" target="_blank" rel="noopener">fale pelo WhatsApp</a>'
    return f'''<section class="section vc-section" id="comprar" aria-labelledby="comprar-title"><div class="container">
<h2 id="comprar-title">Compre seu laudo de avaliação</h2>
<p class="measure">Escolha o prazo, informe o imóvel e pague por Pix ou cartão no Mercado Pago.</p>
<p class="vc-sample"><a href="/conteudos/modelo-laudo-avaliacao-imovel/#laudo-completo"><img src="{versioned("/assets/avaliacao-imobiliaria/laudo-exemplo-ficticio-pagina-1.jpg")}" alt="Primeira página do laudo de exemplo, com aviso de exemplo fictício" width="240" height="340" loading="lazy" decoding="async"/><span>Leia um laudo de exemplo completo antes de comprar</span></a> <span>Dados fictícios, em {SAMPLE_PAGES} páginas. Mostra vistoria, fotos, amostra, gráficos, cálculo, valor e anexos. <a href="{versioned(SAMPLE_PDF)}" download>Baixar em PDF</a></span></p>
{coverage_block(subject="laudo", form="#contato-avaliacao-imoveis-urbanos", css="vc-coverage", button="button button-secondary", link="text-link", attrs=COVERAGE_CTA)}
<form id="vc-form" class="vc-form" action="/api/web/project-orders?op=service-checkout" method="post" novalidate data-service-purchase data-runtime-profile="project_service_checkout_v1">
<fieldset id="vc-fields" disabled><legend>Dados da compra</legend>
<div class="vc-options" role="radiogroup" aria-label="Prazo de entrega">{cards}</div>
<div class="vc-grid">
<div><label for="vc-type">Tipo de imóvel</label><select id="vc-type" name="propertyType" required>{options_html(offer["propertyTypes"])}</select></div>
<div><label for="vc-purpose">Para que você precisa do laudo?</label><select id="vc-purpose" name="purpose" required>{options_html(offer["purposes"])}</select></div>
<div><label for="vc-city">Município do imóvel</label><input id="vc-city" name="city" minlength="2" maxlength="80" required/></div>
<div><label for="vc-state">Estado</label><select id="vc-state" name="state" required>{states}</select></div>
<div><label for="vc-name">Seu nome completo</label><input id="vc-name" name="name" autocomplete="name" minlength="3" maxlength="120" required/></div>
<div><label for="vc-phone">WhatsApp com DDD</label><input id="vc-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" maxlength="24" required/></div>
<div class="vc-wide"><label for="vc-email">E-mail</label><input id="vc-email" name="email" type="email" autocomplete="email" maxlength="180" required/></div>
</div>
<label class="vc-consent" for="vc-terms"><input id="vc-terms" name="acceptedTerms" type="checkbox" required/><span>Li e aceito as <a href="#condicoes-da-compra" data-open-terms>condições da compra</a> e a <a href="/privacidade/" target="_blank" rel="noopener">Política de Privacidade</a>.</span></label>
<p class="vc-message" id="vc-message" role="alert" hidden></p>
<button class="button button-primary button-lg" id="vc-pay" type="submit">Pagar {money(offer["options"][0]["amountCents"])}</button>
</fieldset>
<dl class="vc-facts">
<div><dt>Quem assina</dt><dd>O responsável técnico da CONFENGE, <a href="/especialista/tiago-jun-sasaki/">Tiago Jun Sasaki</a>, engenheiro civil pela EESC-USP com pós-graduação em Avaliações de Imóveis Urbanos e Perícias, CREA-SC 166954-1. A ART acompanha o laudo.</dd></div>
<div><dt>Depois de pagar</dt><dd>Esta página confirma o pagamento e você envia os documentos pelo WhatsApp. Conferimos em até um dia útil e confirmamos por escrito o início do prazo.</dd></div>
<div><dt>Documentos</dt><dd><ul>{documents}</ul></dd></div>
<div><dt>Se desistir</dt><dd>Você pode cancelar em até sete dias da contratação, sem explicar o motivo, e recebe tudo de volta pelo Mercado Pago.</dd></div>
</dl>
<p class="vc-note" id="vc-availability">A vistoria está no preço. Fora de Santa Catarina, um profissional parceiro da região visita o imóvel e o engenheiro responsável da CONFENGE elabora e assina o laudo. Se o imóvel for isolado ou não pudermos atender sua finalidade, avisamos antes de começar e você pode receber tudo de volta. Em caso de dúvida, {help_link}.</p>
<details class="vc-terms" id="condicoes-da-compra"><summary>Condições da compra</summary><div>{terms}</div></details>
<noscript><p>Para comprar por esta página, ative o JavaScript do navegador. Se preferir, {help_link}.</p></noscript>
</form>
<div class="vc-order" id="pedido" hidden><h3 id="vc-order-title" tabindex="-1">Seu pedido</h3>
<p id="vc-order-state" role="status"></p>
<dl id="vc-order-facts"></dl>
<div id="vc-order-paid" hidden><h4>Envie agora estes documentos</h4><ul>{documents}</ul>
<a class="button button-primary button-lg" id="vc-order-send" data-asset-id="{ASSET_ID}" data-offer-id="{ASSET_ID}" data-next-action-id="confirmar_agenda_whatsapp" href="{esc(whatsapp)}" target="_blank" rel="noopener">Enviar documentos pelo WhatsApp</a></div>
<p class="vc-actions"><a class="button button-primary" id="vc-order-pay" hidden>Continuar o pagamento</a> <a class="button button-primary" id="vc-order-help" data-asset-id="{ASSET_ID}" data-offer-id="{ASSET_ID}" data-next-action-id="confirmar_agenda_whatsapp" href="{esc(whatsapp)}" target="_blank" rel="noopener" hidden>Falar sobre este pedido</a> <button type="button" class="vc-text" id="vc-order-refresh">Atualizar situação</button> <button type="button" class="vc-text" id="vc-order-new" hidden>Fazer outro pedido</button></p>
<details id="vc-support" hidden><summary>Pedir atendimento ou cancelamento</summary>
<form id="vc-support-form" action="/api/web/project-orders?op=service-support" method="post" novalidate data-service-purchase data-runtime-profile="project_service_checkout_v1"><label for="vc-support-kind">Assunto</label><select id="vc-support-kind" name="kind"><option value="support">Atendimento</option><option value="cancellation">Cancelamento</option></select>
<label for="vc-support-message">Mensagem</label><textarea id="vc-support-message" name="message" maxlength="1600" rows="3"></textarea>
<button type="submit" class="button">Enviar solicitação</button><p id="vc-support-status" role="status"></p></form></details></div>
</div></section>'''


def link_assets(document: str) -> str:
    """Idempotently load the section's own style and module in the page head."""
    document = re.sub(r'\n?<(?:link|script)\b[^>]*valuation-checkout\.(?:css|mjs)[^>]*>(?:</script>)?', "", document)
    tags = (f'\n<link href="/{STYLE.relative_to(ROOT).as_posix()}" rel="stylesheet"/>'
            f'\n<script type="module" src="{asset(SCRIPT)}"></script>')
    anchor = '<link href="/assets/editorial.css" rel="stylesheet"/>'
    if document.count(anchor) != 1:
        raise ValueError("valuation page head anchor not found")
    return document.replace(anchor, anchor + tags, 1)
