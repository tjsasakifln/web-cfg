#!/usr/bin/env python3
"""Direct purchase pages of the fixed-price services (/contratar/) and the short
band that links each service page to its offer.

Scope, price and deadline live only in data/commercial/button-offers.v1.json,
the same file the server charges from.

Usage:
    python scripts/site/button_offers.py --write
    python scripts/site/button_offers.py --check
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote, unquote

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.site.project_offer import HOUSE_PAGES, house_line, with_expiry  # noqa: E402

CATALOG = ROOT / "data/commercial/button-offers.v1.json"
SCRIPT = ROOT / "assets/js/offer-checkout.mjs"
DECISION_SCRIPT = ROOT / "assets/js/offer-decision.mjs"
STYLE = ROOT / "assets/contratar.css"
SHELL = ROOT / "avaliacao-imoveis-urbanos/index.html"
SITE = "https://confenge.com.br"
WHATSAPP = "https://wa.me/5548988344559"
UFS = "AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split()
BAND = re.compile(r"\n?<!-- oferta-direta:inicio -->[\s\S]*?<!-- oferta-direta:fim -->")
FILE_TYPES = ".pdf,.jpg,.jpeg,.png,.webp,.heic,.dwg,.dxf,.ifc,.rvt,.xls,.xlsx,.csv,.doc,.docx,.zip"


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def money(cents: int) -> str:
    reais, centavos = divmod(cents, 100)
    return f"R$ {reais:,}".replace(",", ".") + (f",{centavos:02d}" if centavos else "")


def load() -> dict:
    return json.loads(CATALOG.read_text(encoding="utf-8"))


def asset(path: Path) -> str:
    return f"/{path.relative_to(ROOT).as_posix()}?v={hashlib.sha256(path.read_bytes()).hexdigest()[:12]}"


def route(offer: dict) -> str:
    return f"/contratar/{offer['id']}/"


def deadline(option: dict) -> str:
    return f"{option['daysMin']} a {option['days']} dias úteis" if option.get("daysMin") else f"{option['days']} dias úteis"


def price_label(offer: dict) -> str:
    low = min(o["amountCents"] for o in offer["options"])
    return ("A partir de " if len(offer["options"]) > 1 else "") + money(low)


def deadline_label(offer: dict) -> str:
    days = sorted({o["days"] for o in offer["options"]})
    return f"{days[0]} dias úteis" if len(days) == 1 else f"{days[0]} a {days[-1]} dias úteis"


def terms_text(offer: dict, catalog: dict) -> str:
    """Same clauses as termsText in runtime/project-commerce/offers-policy.cjs."""
    def items(values: list[str]) -> str:
        return "\n".join(f"- {v}" for v in values)

    prices = "\n".join(f"- {o['label']}: {money(o['amountCents'])}, em {deadline(o)}" for o in offer["options"])
    half = any(o["payment"] == "half" for o in offer["options"])
    answers = (offer.get("question") or {}).get("options", [])
    request = offer["mode"] == "request" or any(o["mode"] == "request" for o in [*offer["options"], *answers])
    note = f"\n{offer['priceNote']}" if offer.get("priceNote") else ""
    paid = (" Nas opções a partir de R$ 4.900, metade é paga na contratação e metade na entrega." if half
            else " O valor é pago na contratação.")
    asked = (f" Quando houver conferência prévia, nada é cobrado no envio. A CONFENGE responde em até "
             f"{catalog['responseBusinessDays']} dia útil e, se aceitar o pedido, manda o link de pagamento.") if request else ""
    s = catalog["supplier"]
    supplier = (f"Fornecedor: {s['legalName']}\nCNPJ: {s['registration']}\nEndereço cadastral e fiscal: {s['address']}\n"
                f"{s['serviceLocation']}\nE-mail: {s['email']}\nTelefone: {s['phone']}")
    return "\n\n".join([
        supplier,
        f"CONDIÇÕES DA CONTRATAÇÃO: {offer['name'].upper()}",
        f"1. Serviço. A CONFENGE entrega: {offer['deliverable']}. Está incluído:\n{items(offer['inside'])}",
        f"2. Fora do preço:\n{items(offer['outside'])}",
        f"3. Preço e prazo:\n{prices}{note}",
        f"4. Início do prazo. O prazo conta {offer['startsAfter']}. A CONFENGE confere cada envio em até um dia útil e confirma o início por escrito, ou diz o que falta. A contagem para enquanto se espera documento, acesso ou resposta do cliente. Se a entrega passar do prazo por causa da CONFENGE, o cliente recebe de volta {catalog['commitments']['lateRefundPercent']}% do preço do serviço, uma vez por pedido, pelo mesmo meio de pagamento. Permanecem os demais direitos legais.",
        f"5. O que enviar:\n{items(offer['inputs'])}",
        f"6. Pagamento. O pagamento é feito no Mercado Pago, pelos meios que ele oferecer.{paid}{asked}",
        "7. Se não couber. Se o caso não se enquadrar no escopo publicado, a CONFENGE avisa antes de começar e devolve o valor integral, salvo se o cliente aceitar uma nova proposta.",
        f"8. Resultado. {offer['limit']} Erro da CONFENGE é corrigido sem custo, sem limite de rodadas. Mudança de escopo ou de informação enviada pelo cliente é combinada à parte.",
        "9. Cancelamento. O consumidor pode desistir em até sete dias da contratação, nos termos do Código de Defesa do Consumidor, sem motivo obrigatório, pelo próprio pedido ou pelos canais de atendimento. A devolução é integral e pedida ao Mercado Pago. Permanecem os demais direitos legais.",
        "10. Dados. Os dados e arquivos são usados para executar o serviço, atender o cliente e cumprir obrigações legais, conforme a Política de Privacidade.",
    ])


def whatsapp(offer: dict) -> str:
    return f"{WHATSAPP}?text={quote('Olá, CONFENGE. Tenho interesse em: ' + offer['name'] + f'. Vi em {SITE}{route(offer)}')}"


def whatsapp_page(page: str, offers: list[dict]) -> str:
    what = offers[0]["name"] if len(offers) == 1 else "contratar um serviço com preço publicado"
    extra = " Etapa: ___ Prazo em curso: ___" if any(o["group"] == "pericias" for o in offers) else ""
    return f"{WHATSAPP}?text={quote(f'Olá, CONFENGE. Tenho interesse em: {what}. Vi em {SITE}{page}{extra}')}"


def ul(values: list[str], css: str = "") -> str:
    return f'<ul{f" class={chr(34)}{css}{chr(34)}" if css else ""}>' + "".join(f"<li>{esc(v)}</li>" for v in values) + "</ul>"


def _options(offer: dict) -> str:
    if len(offer["options"]) == 1:
        o = offer["options"][0]
        return f'<input type="hidden" name="option" value="{o["id"]}" data-amount="{o["amountCents"]}" data-payment="{o["payment"]}" data-mode="{o["mode"]}"/>'
    cards = "".join(
        f'<label class="ct-option"><input type="radio" name="option" value="{o["id"]}" data-amount="{o["amountCents"]}" data-payment="{o["payment"]}" data-mode="{o["mode"]}"'
        f'{" checked" if i == 0 else ""} required/><span><strong>{esc(o["label"])}</strong><b>{money(o["amountCents"])}</b>'
        f'<small>{esc(deadline(o))}{". " + esc(o["rule"]) if o.get("rule") else ""}{" Pagamento só depois da nossa resposta." if o["mode"] == "request" else ""}</small></span></label>'
        for i, o in enumerate(offer["options"]))
    return f'<div class="ct-options" role="radiogroup" aria-label="Escolha a opção">{cards}</div>'


def _question(offer: dict) -> str:
    q = offer.get("question")
    if not q:
        return ""
    choices = "".join(
        f'<option value="{o["id"]}" data-mode="{o["mode"]}"{f" data-note={chr(34)}{esc(o["note"])}{chr(34)}" if o.get("note") else ""}>{esc(o["label"])}</option>'
        for o in q["options"])
    return (f'<div class="ct-wide"><label for="ct-answer">{esc(q["label"])}</label><select id="ct-answer" name="answer" required>'
            f'<option value="">Selecione</option>{choices}</select></div>')


def _form(offer: dict, catalog: dict) -> str:
    states = '<option value="">UF</option>' + "".join(f'<option value="{u}">{u}</option>' for u in UFS)
    terms = "".join(f"<p>{esc(p)}</p>" for p in terms_text(offer, catalog).split("\n\n"))
    first = offer["options"][0]
    now = first["amountCents"] // (2 if first["payment"] == "half" else 1)
    label = "Enviar pedido, sem pagar agora" if first["mode"] == "request" else f"Contratar e pagar {money(now)}"
    must = offer["group"] in {"pericias", "licitacoes"}
    mark = "" if must else ' <span class="optional-mark">opcional</span>'
    reason = offer.get("requestReason", "") if first["mode"] == "request" else ""
    help_link = f'<a href="{esc(whatsapp(offer))}" target="_blank" rel="noopener">fale pelo WhatsApp</a>'
    return f'''<section class="section ct-section" id="contratar" aria-labelledby="contratar-title"><div class="container">
<h2 id="contratar-title">{"Peça agora" if offer["mode"] == "request" else "Contrate agora"}</h2>
<form id="ct-form" class="ct-form" action="/api/web/project-orders?op=service-checkout" method="post" novalidate data-service-purchase data-runtime-profile="project_service_checkout_v1" data-offer="{offer["id"]}" data-reason="{esc(offer.get("requestReason", ""))}">
<fieldset id="ct-fields" disabled><legend>Dados do pedido</legend>
{_options(offer)}
<div class="ct-grid">{_question(offer)}
<div><label for="ct-name">Seu nome completo</label><input id="ct-name" name="name" autocomplete="name" minlength="3" maxlength="120" required/></div>
<div><label for="ct-phone">WhatsApp com DDD</label><input id="ct-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" maxlength="24" required/></div>
<div class="ct-wide"><label for="ct-email">E-mail</label><input id="ct-email" name="email" type="email" autocomplete="email" maxlength="180" required/></div>
<div><label for="ct-city">Cidade do serviço</label><input id="ct-city" name="city" minlength="2" maxlength="80" required/></div>
<div><label for="ct-state">Estado</label><select id="ct-state" name="state" required>{states}</select></div>
<div class="ct-wide"><label for="ct-details">{esc(offer["details"])}{mark}</label><textarea id="ct-details" name="reference" rows="3" maxlength="1500"{" required" if must else ""}></textarea></div>
<div class="ct-wide"><label for="ct-files">Arquivos da lista <span class="optional-mark">opcional agora</span></label><input id="ct-files" type="file" data-envio-pedido multiple accept="{FILE_TYPES}" aria-describedby="ct-files-help"/><p class="ct-help" id="ct-files-help">Até 10 arquivos de 20 MB: PDF, imagem, DWG, IFC, Word, Excel ou ZIP. Se não tiver tudo à mão, envie depois por e-mail.</p></div>
</div>
<label class="ct-consent" for="ct-terms"><input id="ct-terms" name="acceptedTerms" type="checkbox" required/><span>Li e aceito as condições abaixo e a <a href="/privacidade/" target="_blank" rel="noopener">Política de Privacidade</a>.</span></label>
<p class="ct-message" id="ct-message" role="alert" hidden></p>
<p class="ct-mode" id="ct-mode" role="status"{"" if reason else " hidden"}>{esc(reason)}</p>
<button class="button button-primary button-lg" id="ct-pay" type="submit">{label}</button>
</fieldset>
<p class="ct-help">Pagamento por Pix ou cartão no Mercado Pago. Se preferir conversar antes, {help_link}.</p>
<details class="ct-terms" id="condicoes"><summary>Condições da contratação</summary><div>{terms}</div></details>
<noscript><p>Para contratar por esta página, ative o JavaScript do navegador. Se preferir, {help_link}.</p></noscript>
</form>
<div class="ct-order" id="pedido" hidden><h3 id="ct-order-title" tabindex="-1">Seu pedido</h3>
<p id="ct-order-state" role="status"></p>
<dl id="ct-order-facts"></dl>
<div id="ct-order-now" hidden><h4>O que acontece agora</h4><ol id="ct-order-steps"></ol></div>
<div id="ct-order-files" hidden><h4>Arquivos</h4><ul id="ct-order-list"></ul>
<label for="ct-more">Enviar mais arquivos</label><input id="ct-more" type="file" data-envio-pedido multiple accept="{FILE_TYPES}"/><p id="ct-files-state" role="status"></p></div>
<p class="ct-actions"><a class="button button-primary" id="ct-order-pay" hidden>Continuar o pagamento</a> <a class="button button-secondary" id="ct-order-help" href="{esc(whatsapp(offer))}" target="_blank" rel="noopener">Falar pelo WhatsApp</a> <button type="button" class="ct-text" id="ct-order-refresh">Atualizar situação</button> <button type="button" class="ct-text" id="ct-order-new" hidden>Fazer outro pedido</button></p>
<details id="ct-support" hidden><summary>Pedir atendimento ou cancelamento</summary>
<form id="ct-support-form" action="/api/web/project-orders?op=service-support" method="post" novalidate data-service-purchase data-runtime-profile="project_service_checkout_v1"><label for="ct-support-kind">Assunto</label><select id="ct-support-kind" name="kind"><option value="support">Atendimento</option><option value="cancellation">Cancelamento</option></select>
<label for="ct-support-message">Mensagem</label><textarea id="ct-support-message" name="message" maxlength="1600" rows="3"></textarea>
<button type="submit" class="button">Enviar mensagem</button><p id="ct-support-status" role="status"></p></form></details></div>
</div></section>'''


GROUP_LABEL = {"condominios": "Condomínios e edificações", "projetos": "Projetos de engenharia", "seguranca": "Segurança do trabalho",
               "pericias": "Perícias", "contratos": "Contratos de obras públicas", "licitacoes": "Inteligência de mercado"}


def _commitments(catalog: dict, scope: str = "") -> str:
    """Late delivery and error correction, in the same words on every page."""
    c = catalog["commitments"]
    rows = "".join(f"<li><strong>{esc(c[k + 'Title'])}</strong> {esc(c[k + 'Text'])}</li>" for k in ("late", "error"))
    return f'<ul class="ct-promises">{rows}</ul>{scope}'


def _main(offer: dict, catalog: dict) -> str:
    half = any(o["payment"] == "half" for o in offer["options"])
    pay = "Metade agora e metade na entrega" if all(o["payment"] == "half" for o in offer["options"]) else (
        "À vista até R$ 4.900. Acima disso, metade agora e metade na entrega" if half else "À vista, por Pix ou cartão")
    if half and offer["id"] == "estudo-inicial-de-projeto":
        pay = "À vista. De 1.501 a 3.000 m², metade agora e metade na entrega"
    if offer["id"] == "relatorios-de-licitacoes":
        pay = "À vista, por Pix ou cartão"
    if offer["mode"] == "request":
        pay = "Só depois da nossa resposta, que sai em até um dia útil"
    button = "Pedir agora" if offer["mode"] == "request" else "Contratar agora"
    pages = [p for p in offer["pages"]]
    more = f'<p class="ct-more"><a href="{esc(pages[0])}">Conheça o serviço completo</a></p>' if pages else ""
    note = f'<p class="ct-help">{esc(offer["priceNote"])}</p>' if offer.get("priceNote") else ""
    return f'''<main id="conteudo">
<nav aria-label="Navegação estrutural" class="breadcrumbs container"><ol><li><a href="/">Início</a></li><li><a href="/contratar/">Contratar</a></li><li aria-current="page">{esc(offer["name"])}</li></ol></nav>
<section class="section ct-hero"><div class="container">
<p class="eyebrow t-kicker">{esc(GROUP_LABEL[offer["group"]])}</p>
<h1>{esc(offer["name"])}</h1>
<p class="content-lead">{esc(offer["lead"])}</p>
<dl class="ct-facts"><div><dt>Preço</dt><dd>{price_label(offer)}</dd></div><div><dt>Prazo</dt><dd>{deadline_label(offer)}</dd></div><div><dt>Pagamento</dt><dd>{pay}</dd></div></dl>
<p class="ct-actions"><a class="button button-primary button-lg" href="#contratar">{button}</a> <a class="button button-secondary" data-cta-id="contratar-whatsapp" href="{esc(whatsapp(offer))}" target="_blank" rel="noopener">Tirar dúvida no WhatsApp</a></p>
<p class="offer-substance"><strong>Você recebe:</strong> {esc(offer["deliverable"])}.</p>
{_commitments(catalog)}
<p class="ct-help">Responsável técnico: engenheiro civil <a href="/especialista/tiago-jun-sasaki/">Tiago Jun Sasaki</a>, CREA-SC 166954-1.</p>{note}
</div></section>
<section class="section" aria-labelledby="escopo-title"><div class="container"><h2 id="escopo-title">O que você contrata</h2>
<p class="measure">{esc(offer["when"])} Para {esc(offer["forWho"][:1].lower() + offer["forWho"][1:])}.</p>
<div class="ct-columns"><div><h3>Está incluído</h3>{ul(offer["inside"], "ct-yes")}</div><div><h3>Fica fora</h3>{ul(offer["outside"], "ct-no")}</div><div><h3>Envie para começar</h3>{ul(offer["inputs"])}</div></div>
<p class="measure"><strong>Você recebe:</strong> {esc(offer["deliverable"])}. O prazo conta {esc(offer["startsAfter"])}.</p></div></section>
{_form(offer, catalog)}
<section class="section" aria-labelledby="depois-title"><div class="container"><h2 id="depois-title">Depois da entrega</h2>
<p class="measure">{esc(offer["next"])}</p><p class="measure">{esc(offer["limit"])}</p>{more}</div></section>
</main>'''


def _document(path: str, title: str, description: str, main: str, script: Path | None, robots: str = "index,follow,max-image-preview:large") -> str:
    from scripts.site.shell_nav import load_brand, sync_text

    shell = SHELL.read_text(encoding="utf-8")
    body = shell[shell.index("<body"):shell.index("<main")]
    body = re.sub(r"<body[^>]*>", '<body data-analytics-surface="contratar">', body, count=1)
    foot = shell[shell.index("</main>") + len("</main>"):]
    module = f'\n<script type="module" src="{asset(script)}"></script>' if script else ""
    head = f'''<!DOCTYPE html>
<html class="no-js" lang="pt-BR">
<head>
<meta charset="utf-8"/>
<meta content="width=device-width, initial-scale=1" name="viewport"/>
<title>{esc(title)} | CONFENGE</title>
<meta content="#061a33" name="theme-color"/>
<link href="/assets/favicon-32.png" rel="icon" sizes="32x32" type="image/png"/>
<link href="/assets/apple-touch-icon.png" rel="apple-touch-icon" sizes="180x180"/>
<link href="/manifest.webmanifest" rel="manifest"/>
<script>document.documentElement.classList.replace('no-js','js');</script>
<link rel="preload" as="font" type="font/woff2" href="/assets/archivo-var-latin-b19be0f7.woff2" crossorigin="anonymous"/>
<link href="/styles.css" rel="stylesheet"/>
<link href="/assets/editorial.css" rel="stylesheet"/>
<link href="/assets/contratar.css" rel="stylesheet"/>{module}
<script defer="" src="/script.js?v=mv09"></script>
<meta name="description" content="{esc(description)}"/>
<meta name="robots" content="{robots}"/>
<link rel="canonical" href="{SITE}{path}"/>
<meta property="og:title" content="{esc(title)} | CONFENGE"/>
<meta property="og:description" content="{esc(description)}"/>
<meta property="og:type" content="website"/>
<meta property="og:url" content="{SITE}{path}"/>
<meta property="og:image" content="{SITE}/assets/og-confenge.jpg"/>
<meta property="og:locale" content="pt_BR"/>
<meta name="twitter:card" content="summary_large_image"/>
</head>
'''
    return sync_text(head + body + main + foot, load_brand(), path)


def _hub(catalog: dict) -> str:
    sections = []
    for group in catalog["groups"]:
        cards = [(route(o), o["name"], o["forWho"], price_label(o), deadline_label(o)) for o in catalog["offers"] if o["group"] == group["id"]]
        cards += [(e["url"], e["name"], e["forWho"], e["price"], e["deadline"]) for e in catalog["external"] if e["group"] == group["id"]]
        items = "".join(
            f'<li class="ct-card"><h3><a href="{esc(u)}">{esc(n)}</a></h3><p>{esc(w)}</p><p class="ct-card-price"><b>{esc(p)}</b> <span>{esc(d)}</span></p></li>'
            for u, n, w, p, d in cards)
        sections.append(f'<section class="section" aria-labelledby="g-{group["id"]}"><div class="container"><h2 id="g-{group["id"]}">{esc(group["title"])}</h2><ul class="ct-cards">{items}</ul></div></section>')
    main = f'''<main id="conteudo">
<nav aria-label="Navegação estrutural" class="breadcrumbs container"><ol><li><a href="/">Início</a></li><li aria-current="page">Contratar</li></ol></nav>
<section class="section ct-hero"><div class="container"><p class="eyebrow t-kicker">Contratação direta</p><h1>Serviços de engenharia com preço e prazo na tela</h1>
<p class="content-lead">Escolha o serviço, envie os documentos da lista e pague pelo Mercado Pago. Nos casos que pedem conferência antes, você envia o pedido e recebe a resposta em até um dia útil.</p>
<p class="offer-substance"><strong>O que está aqui:</strong> laudos, projetos, compatibilização, orçamento, perícias, contratos de obras públicas e licitações.</p>
<p class="ct-actions"><a class="button button-primary button-lg" href="#g-{catalog["groups"][0]["id"]}">Escolher o serviço</a> <a class="button button-secondary" data-cta-id="contratar-whatsapp" href="{WHATSAPP}?text={quote(f"Olá, CONFENGE. Preciso de ajuda para escolher um serviço em {SITE}/contratar/")}" target="_blank" rel="noopener">Não sei qual escolher: falar no WhatsApp</a></p>
{_commitments(catalog, '<p class="ct-help">Vale para os serviços desta página. O laudo de avaliação de imóvel e os projetos residenciais por m² têm condições próprias, na página de cada um.</p>')}</div></section>
{"".join(sections)}
</main>'''
    return _document("/contratar/", "Contratar serviços de engenharia com preço fechado",
                     "Serviços de engenharia com escopo, preço e prazo publicados. Contrate e pague pelo site.", main, None)


def _decision() -> str:
    main = '''<main id="conteudo">
<section class="section ct-section ct-decision"><div class="container"><h1>Responder pedido</h1>
<p id="dc-state" role="status">Carregando o pedido.</p>
<div class="ct-order" id="dc-order" hidden><h2 id="dc-title"></h2><dl id="dc-facts"></dl><ul id="dc-files"></ul>
<div id="dc-answer" hidden><p id="dc-extra-row" hidden><label for="dc-extra">Deslocamento a somar, em reais inteiros</label><input id="dc-extra" type="number" min="0" max="10000" step="1" value="0" inputmode="numeric"/></p>
<p class="ct-actions"><button class="button button-primary" type="button" id="dc-approve">Aceitar e enviar o link de pagamento</button> <button class="button button-secondary" type="button" id="dc-decline">Recusar o pedido</button></p></div>
<p class="ct-actions" id="dc-balance-row" hidden><button class="button button-primary" type="button" id="dc-balance">Cobrar o saldo</button></p></div>
<noscript><p>Ative o JavaScript para responder ao pedido.</p></noscript></div></section>
</main>'''
    return _document("/contratar/decisao/", "Responder pedido", "Página interna para responder a pedidos.", main, DECISION_SCRIPT, "noindex,nofollow")


def has_contact(document: str, page: str) -> bool:
    """The page already has its own lead form or a WhatsApp link that names its route."""
    return 'action="/.netlify/functions/lead"' in document or any(f"{SITE}{page}" in unquote(link) for link in re.findall(r'href="https://wa\.me/[^"]+"', document))


# The deliverables hub states the priced analyses in its own opening, with the
# link beside the price, and has a measured height ceiling: no second block.
OWN_LINK = {"/entregas/"}


def band(page: str, catalog: dict | None = None, contact: bool = False) -> str:
    """Offers of one service page, price and button right after its hero."""
    offers = [o for o in (catalog or load())["offers"] if page in o["pages"]]
    if not offers or page in OWN_LINK:
        return ""
    other = "Outro serviço, para prédio, comércio, indústria ou reforma · " if page in HOUSE_PAGES else ""
    rows = "".join(
        f'<li><div><strong>{esc(o["name"])}</strong><span>{other}{price_label(o)} · {deadline_label(o)}</span></div>'
        f'<a class="button button-primary" href="{route(o)}" aria-label="{"Pedir" if o["mode"] == "request" else "Contratar"}: {esc(o["name"])}">{"Pedir" if o["mode"] == "request" else "Contratar"}</a></li>' for o in offers)
    help_line = "" if contact else (
        f'<p class="ct-band-help">Prefere conversar antes? <a data-cta-id="oferta-direta-whatsapp" href="{esc(whatsapp_page(page, offers))}" target="_blank" rel="noopener">Fale pelo WhatsApp</a>.</p>')
    return (f'\n<!-- oferta-direta:inicio -->\n<section class="ct-band" data-section-archetype="service_index" aria-labelledby="oferta-direta-title"><div class="container"><h2 id="oferta-direta-title">Contrate com preço e prazo fechados</h2>'
            f'<ul>{rows}</ul>{help_line}</div></section>\n<!-- oferta-direta:fim -->')


FAST = re.compile(r"<!-- oferta-direta-linha:inicio -->.*?<!-- oferta-direta-linha:fim -->", re.S)
FAST_GROUPS = {"condominios", "projetos", "seguranca", "pericias"}


def fast_line(page: str, catalog: dict | None = None, button: bool = False) -> str:
    """One line in the opening: what can be hired now, price, deadline and link."""
    offers = [o for o in (catalog or load())["offers"] if page in o["pages"]]
    if not offers or not {o["group"] for o in offers} <= FAST_GROUPS:
        return ""
    offer = offers[0]
    verb = "Pedir" if offer["mode"] == "request" else "Contratar"
    label = price_label(offer)
    label = label[0].lower() + label[1:] if label.startswith("A partir") else label
    # Discipline pages open with the price per m² of a new house. The initial
    # study is another service, for other kinds of work, and says so.
    house = house_line(page, button)
    if house:
        return (f'<!-- oferta-direta-linha:inicio -->{house}<!-- oferta-direta-linha:fim -->'
                f'<!-- oferta-direta-linha:inicio --><p class="ct-other">Prédio, comércio, indústria, reforma ou outro caso: '
                f'<a href="{route(offer)}">{esc(offer["name"][0].lower() + offer["name"][1:])}</a>, {label}, em {deadline_label(offer)}.</p><!-- oferta-direta-linha:fim -->')
    style = ' class="button button-primary"' if button else ""
    return (f'<!-- oferta-direta-linha:inicio --><p class="offer-substance ct-fast"><span><strong>{esc(offer["name"])}:</strong> {label}, em {deadline_label(offer)}.</span> '
            f'<a{style} href="{route(offer)}">{verb} agora</a></p><!-- oferta-direta-linha:fim -->')


def apply_band(document: str, page: str, catalog: dict | None = None) -> str:
    """Idempotent: replaces a previous band and its stylesheet link."""
    text = FAST.sub("", BAND.sub("", document))
    text = re.sub(r'<link href="/assets/contratar\.css[^>]*>\n?', "", text)
    block = band(page, catalog, has_contact(text, page))
    if not block:
        for offer in (catalog or load())["offers"]:
            if page in OWN_LINK and page in offer["pages"] and f'href="{route(offer)}"' not in text:
                raise ValueError(f"{page} must link to {route(offer)}")
        return text
    start = text.index("<main")
    first = re.compile(r"<section\b[^>]*>").search(text, start)
    if not first:
        raise ValueError(f"no section on {page}")
    at = first.start()
    # Stay outside the generated block that may open right before the section.
    while text[:at].rstrip().endswith("-->"):
        at = text.rindex("<!--", 0, at)
    if re.search(r'class="[^"]*\b(?:svc-open|pp-hero|hero|content-hero|page-hero|article-hero)', first.group(0)):
        depth, at = 0, -1
        for tag in re.finditer(r"<(/?)section\b", text[first.start():]):
            depth += -1 if tag.group(1) else 1
            if depth == 0:
                at = first.start() + text[first.start():].index(">", tag.start()) + 1
                break
    text = text[:at].rstrip("\n") + block + text[at:] if at > 0 else text
    # Project pages have a tall opening and no solid button of this family: the
    # line goes right after the H1, as the button. Service pages keep theirs.
    project = re.search(r'<div class="pp-hero__copy">.*?</h1>', text, re.S)
    service = re.search(r'<div class="svc-open__actions">.*?</div>|<div class="svc-open__actions">', text, re.S)
    own_substance = 'class="hero-deliverable"' in text
    line = fast_line(page, catalog, button=bool(project))
    # On discipline pages the other service comes after the opening paragraph,
    # which stays in the first screen right below the price.
    line, mark, other = line.partition('<!-- oferta-direta-linha:fim --><!--')
    line, other = (line + "<!-- oferta-direta-linha:fim -->", "<!--" + other) if mark else (line, "")
    if line and project:
        if other:
            after = text.index("</p>", text.index('<p class="pp-lead">', project.end())) + len("</p>")
            text = text[:after] + other + text[after:]
        text = text[:project.end()] + line + text[project.end():]
    elif line and service:
        at = service.end() if own_substance else service.start()
        if other:
            after = text.index("</div>", service.start()) + len("</div>")
            text = text[:after] + other + text[after:]
        text = text[:at] + line + text[at:]
    return with_expiry(text.replace("</head>", f'<link href="/assets/contratar.css" rel="stylesheet"/>\n</head>', 1))


def llms(text: str, catalog: dict) -> str:
    """Every service sold directly, with price, deadline and delivery, for answer engines."""
    lines = ["## Serviços com contratação direta, preço e prazo publicados",
             "Página geral: https://confenge.com.br/contratar/. O prazo conta depois que os documentos da lista chegam completos. Pagamento por Pix ou cartão no Mercado Pago. Cada página mostra o que está incluído e o que fica fora.",
             f"Em todos os serviços desta lista: se a entrega passar do prazo por causa da CONFENGE, o cliente recebe de volta {catalog['commitments']['lateRefundPercent']}% do preço do serviço; erro da CONFENGE é corrigido sem custo, sem limite de rodadas.", ""]
    for group in catalog["groups"]:
        for o in catalog["offers"]:
            if o["group"] == group["id"]:
                label = price_label(o)
                lines.append(f'- {o["name"]}: {label[0].lower() + label[1:] if label.startswith("A ") else label}, em {deadline_label(o)}. Entrega: {o["deliverable"]}. https://confenge.com.br{route(o)}')
    block = "\n".join(lines) + "\n\n"
    text = re.sub(r"## Serviços com contratação direta, preço e prazo publicados\n.*?(?=## )", "", text, flags=re.S)
    text, n = re.subn(r"(?=## Entregas, exemplos e preços publicados)", lambda _: block, text, count=1)
    if n != 1:
        raise ValueError("llms.txt section not found")
    return text


def render() -> dict[Path, str]:
    catalog = load()
    out = {ROOT / "contratar/index.html": _hub(catalog), ROOT / "contratar/decisao/index.html": _decision()}
    for offer in catalog["offers"]:
        description = f'{offer["lead"]} {price_label(offer)}, em {deadline_label(offer)}.'
        out[ROOT / f'contratar/{offer["id"]}/index.html'] = _document(route(offer), offer["name"], description, _main(offer, catalog), SCRIPT)
    for page in sorted({p for o in catalog["offers"] for p in o["pages"]}):
        path = ROOT / page.strip("/") / "index.html"
        out[path] = apply_band(path.read_text(encoding="utf-8"), page, catalog)
    out[ROOT / "llms.txt"] = llms((ROOT / "llms.txt").read_text(encoding="utf-8"), catalog)
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    pages = render()
    stale = [p for p, text in pages.items() if not p.exists() or p.read_text(encoding="utf-8") != text]
    if args.write:
        for path in stale:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(pages[path], encoding="utf-8", newline="\n")
    elif stale:
        print("OUT_OF_DATE " + " ".join(str(p.relative_to(ROOT)) for p in stale))
        return 1
    print(f"OK {len(pages)} pages, {len(stale)} changed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
