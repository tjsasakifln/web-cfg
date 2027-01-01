#!/usr/bin/env python3
"""Render /en/ and /es/, the entry pages for clients writing from abroad.

Founder decision 2027-01-01: the home carries a discreet PT/ES/EN selector and
each option opens a real, indexable page in that language. The three URLs are
declared as alternates of each other (hreflang) and the same selector markup is
used in the three headers.

Usage: render_language_pages.py [--check]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from html import escape
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[2]
SITE = "https://confenge.com.br"
PHONE = "5548988344559"
EMAIL = "tiago.sasaki@confenge.com.br"
ROUTES = {"pt": "/", "es": "/es/", "en": "/en/"}
# Names for screen readers, in the language of the page that shows the selector.
NAMES = {
    "pt": {"pt": "português", "es": "espanhol", "en": "inglês"},
    "es": {"pt": "portugués", "es": "español", "en": "inglés"},
    "en": {"pt": "Portuguese", "es": "Spanish", "en": "English"},
}
# Measurement preference written by js/modules/analytics.js in the footer.
MEASUREMENT = {
    "en": ["Optional measurement with Google Analytics and Microsoft Clarity. ", "Allow measurement", "Do not allow", "Turn off measurement", "Privacy policy (in Portuguese)"],
    "es": ["Medición opcional con Google Analytics y Microsoft Clarity. ", "Permitir medición", "No permitir", "Desactivar medición", "Política de privacidad (en portugués)"],
}
# Each field shown in the strip (same order and images as the home) opens its service.
AREA_SERVICE = {
    "pontes": "infra", "fundacoes": "foundations", "concreto": "structures", "metalicas": "structures", "madeira": "structures",
    "reforco": "structures", "instalacoes": "mep", "pavimentacao": "infra", "drenagem": "infra", "sinalizacao": "infra",
    "aeroportos": "infra", "orcamento": "estimating", "inspecao": "inspection", "pericia": "expert", "avaliacao": "valuation",
    "sst": "safety", "contratos-publicos": "government", "inteligencia": "market",
}
ALT_BEGIN, ALT_END = "<!-- idiomas:alternates -->", "<!-- /idiomas:alternates -->"
SEL_BEGIN, SEL_END = "<!-- idiomas:seletor -->", "<!-- /idiomas:seletor -->"

PAGES = {
    "en": {
        "og": "en_US",
        "title": "Civil, structural and MEP engineering services | CONFENGE",
        "description": "Engineering design for buildings and infrastructure, estimating, inspections, valuations and expert reports for projects in Brazil or abroad.",
        "skip": "Skip to content", "home": "CONFENGE, English home page", "nav": "Main navigation",
        "links": [("#services", "Services"), ("#brazil", "Building in Brazil"), ("#company", "Company")],
        "cta": "Request a proposal", "wa": "Message us on WhatsApp", "mail": "Send an email",
        "wa_text": "Hello, CONFENGE. I would like to discuss an engineering project or service and request a proposal.",
        "subject": "Proposal request - CONFENGE",
        "eyebrow": "Engineering company in Brazil, open to clients worldwide",
        "h1": "Engineering design, inspections and reports <span>from Brazil.</span>",
        "lead": "CONFENGE designs buildings and infrastructure, estimates costs, inspects and values property, writes expert reports and supports companies that sell to the Brazilian government. We design to Brazilian or foreign standards, agreed with you before the work starts.",
        "see": "See services",
        "scope_label": "Fields of work",
        "scope": ["Engineering design", "Estimating", "Inspections and reports", "Valuation and safety", "Public contracts"],
        "img_alt": "Concrete road viaduct on tall piers across a valley",
        "areas_label": "Choose a field of work",
        "areas_note": "Images are illustrative.",
        "area_lead": "Design and verification of bridges, viaducts and footbridges.",
        "areas": {"pontes": "Bridges and viaducts", "fundacoes": "Foundations, retaining walls", "concreto": "Concrete structures",
                  "metalicas": "Steel structures", "madeira": "Timber structures", "reforco": "Structural strengthening",
                  "instalacoes": "Building services (MEP)", "pavimentacao": "Roads and pavement", "drenagem": "Drainage and sanitation",
                  "sinalizacao": "Road signs and markings", "aeroportos": "Airports", "orcamento": "Construction estimating",
                  "inspecao": "Inspections and reports", "pericia": "Court expert work", "avaliacao": "Property valuation",
                  "sst": "Occupational safety", "contratos-publicos": "Public tenders and contracts", "inteligencia": "Market intelligence"},
        "who": ("Where you are starting from", "Tell us where the project is. We set up the work around it.",
                "The location decides which standards apply, who signs and whether a site visit is needed. All three are settled before the work starts."),
        "cases": [
            ("Your project is in Brazil", "Design, inspections and reports on the ground.",
             "We visit sites anywhere in the country by appointment and report back to you wherever you are. An engineer registered in Brazil takes technical responsibility for the contracted work."),
            ("You want to outsource engineering", "Extra capacity for your team.",
             "Outsource civil, structural and MEP design, drafting, clash detection or quantity takeoffs, prepared for your deadlines and deliverables. Your firm keeps the client relationship."),
            ("Your project is in another country", "Designs that comply with foreign standards.",
             "Tell us which codes apply and we design to them. The proposal records the standards, units, file formats and language of the documents. Where local law requires a locally licensed engineer to sign, the proposal also defines that role."),
        ],
        "services_head": ("Services", "From the first drawing to the final report.",
                          "Hire a single document or a complete, coordinated package."),
        "services": [
            ("infra", "Civil and infrastructure design", "Roads, pavement, bridges, airports, road signs, drainage, water and sewage networks, and site development."),
            ("structures", "Structural engineering services", "Reinforced concrete, steel and timber structures, and strengthening of existing buildings, with calculations and drawings."),
            ("foundations", "Foundation and retaining wall design", "Footings, piles and retaining walls sized from the soil investigation of the site."),
            ("mep", "MEP engineering services", "Electrical, plumbing, drainage, fire protection and lightning protection design, also known as building services design."),
            ("coordination", "Design review, drafting and BIM coordination", "Independent review, structural drafting and clash detection between disciplines, with drawings, models and IFC files."),
            ("estimating", "Construction estimating and quantity takeoff", "Quantities linked to the drawings and cost spreadsheets you can use to compare contractors' bids."),
            ("inspection", "Property condition assessment", "Building inspection, defect diagnosis and handover surveys in Brazil, with photographs and recommended actions."),
            ("valuation", "Property valuation reports", "Supported values for urban property in Brazil, for purchase, sale, partnership or collateral."),
            ("expert", "Engineering reports and expert witness support", "Findings and engineering evidence for repairs, claims, negotiations and court cases in Brazil."),
            ("safety", "Occupational health and safety", "Risk management programs, site documents and technical support for workplaces and construction in Brazil."),
            ("government", "Selling to the Brazilian government", "For suppliers in any sector: choosing tenders, preparing bids and supporting the contract after the award."),
            ("market", "Market research in Brazil", "Who buys, what they pay and where to grow, based on public contract data with verifiable sources."),
        ],
        "br": ("Building in Brazil", "Buying property or building in Brazil? Start here.",
               "Six points that often surprise owners and companies arriving from abroad."),
        "facts": [
            ("Buying property in Brazil", "Before you commit, an inspection shows the condition of the building and a valuation report supports the price you negotiate."),
            ("Who can sign", "Engineering work in Brazil requires a professional registered with the regional engineering council, CREA. A foreign degree alone is not enough."),
            ("ART", "Each engineering contract is recorded in an ART, the document that identifies the engineer responsible for the work. Ask for it."),
            ("Building permit", "The permit, called alvará, is issued by the city. Requirements and review times vary from one municipality to another."),
            ("Fire safety", "Approval is handled by each state's fire department, under that state's rules."),
            ("Standards", "Projects built in Brazil follow ABNT standards, such as NBR 6118 for concrete structures and NBR 6122 for foundations."),
        ],
        "how": ("From first message to delivery", "A defined scope, a price and a delivery date.",
                "You will know what you are going to receive, who is responsible for it and when it arrives."),
        "steps": [
            ("Tell us what you need", "Send the location, the type of project and any drawings, photos or documents you already have."),
            ("Receive a proposal", "It sets out the scope, deliverables, responsibilities, standards, schedule and fees."),
            ("Follow the work", "We develop the engineering, coordinate the disciplines and bring you the decisions that are yours to make."),
            ("Get the documents", "Drawings, calculations, spreadsheets or reports, checked against each other before they are issued."),
        ],
        "co": ("CONFENGE", "An engineer leads every project.",
               "Tiago Jun Sasaki leads the company and its technical coordination. Qualified professionals from other disciplines join according to what each contract requires."),
        "portrait": "Tiago Jun Sasaki, engineer and partner at CONFENGE",
        "role": "Civil Engineer and Occupational Safety Engineer",
        "cofacts": [
            ("Education", "Civil Engineering from EESC-USP, University of São Paulo, and Occupational Safety Engineering."),
            ("Registration", "CREA-SC 166954-1, the engineering council of the state of Santa Catarina."),
            ("Experience", "Private and public sector work, including construction supervision, contract management and cost control."),
        ],
        "final": ("Start the conversation", "Tell us about your project.",
                  "Write in English. Include the location, the stage of the project and your deadline, if you have them. Incomplete information is fine for a first message."),
        "tag": "Engineering, expert reports and market intelligence for private and public clients.",
        "privacy": "Privacy policy (in Portuguese)", "selector": "Language", "quick": "Quick contact",
    },
    "es": {
        "og": "es_ES",
        "title": "Servicios de ingeniería, proyectos e informes | CONFENGE",
        "description": "Proyectos de edificación e infraestructura, presupuesto de obra, inspecciones, tasaciones y peritajes para clientes en Brasil o en el exterior.",
        "skip": "Ir al contenido", "home": "CONFENGE, página de inicio en español", "nav": "Navegación principal",
        "links": [("#services", "Servicios"), ("#brazil", "Construir en Brasil"), ("#company", "Empresa")],
        "cta": "Solicitar propuesta", "wa": "Escribir por WhatsApp", "mail": "Enviar un correo",
        "wa_text": "Hola, CONFENGE. Quiero conversar sobre un proyecto o servicio de ingeniería y solicitar una propuesta.",
        "subject": "Solicitud de propuesta - CONFENGE",
        "eyebrow": "Empresa de ingeniería en Brasil, abierta a clientes de todo el mundo",
        "h1": "Servicios de ingeniería: proyectos, <span>inspecciones e informes.</span>",
        "lead": "CONFENGE proyecta edificios e infraestructura, calcula presupuestos, inspecciona y tasa inmuebles, elabora peritajes y apoya a empresas que venden al gobierno brasileño. Proyectamos según normas brasileñas o extranjeras, acordadas con usted antes de empezar.",
        "see": "Ver servicios",
        "scope_label": "Áreas de trabajo",
        "scope": ["Proyectos", "Presupuestos", "Inspección y peritaje", "Tasación y seguridad", "Contratos públicos"],
        "img_alt": "Viaducto de hormigón sobre pilares altos en un valle",
        "areas_label": "Elija un área de trabajo",
        "areas_note": "Imágenes ilustrativas.",
        "area_lead": "Proyecto, cálculo y verificación de puentes, viaductos y pasarelas.",
        "areas": {"pontes": "Puentes y viaductos", "fundacoes": "Cimentaciones y contención", "concreto": "Estructuras de hormigón",
                  "metalicas": "Estructuras metálicas", "madeira": "Estructuras de madera", "reforco": "Refuerzo estructural",
                  "instalacoes": "Instalaciones de edificios", "pavimentacao": "Carreteras y pavimentos", "drenagem": "Drenaje y saneamiento",
                  "sinalizacao": "Señalización vial", "aeroportos": "Aeropuertos", "orcamento": "Presupuesto de obra",
                  "inspecao": "Inspecciones e informes", "pericia": "Peritaje judicial", "avaliacao": "Tasación de inmuebles",
                  "sst": "Seguridad en el trabajo", "contratos-publicos": "Licitaciones y contratos", "inteligencia": "Inteligencia de mercado"},
        "who": ("Su punto de partida", "Díganos dónde está el proyecto. Organizamos el trabajo a partir de ahí.",
                "La ubicación define qué normas se aplican, quién firma y si hace falta una visita. Todo queda acordado antes de empezar."),
        "cases": [
            ("Su proyecto está en Brasil", "Proyectos, inspecciones e informes en el lugar.",
             "Visitamos obras e inmuebles en todo el país con cita previa y le informamos donde usted esté. Un ingeniero registrado en Brasil asume la responsabilidad técnica del trabajo contratado."),
            ("Dirige un estudio o una ingeniería", "Más capacidad para su equipo.",
             "Proyectos de infraestructura, estructuras e instalaciones, revisión, coordinación de interferencias y mediciones, según sus plazos y entregables. Su empresa mantiene la relación con el cliente."),
            ("Su proyecto está en otro país", "Proyectos conformes a normas extranjeras.",
             "Indíquenos qué normas se aplican y proyectamos según ellas. La propuesta registra las normas, las unidades, los formatos y el idioma de los documentos. Si la ley local exige la firma de un ingeniero habilitado en ese país, la propuesta también define esa función."),
        ],
        "services_head": ("Servicios", "Del primer plano al informe final.",
                          "Contrate un solo documento o un conjunto completo y coordinado."),
        "services": [
            ("infra", "Proyecto de infraestructura vial y urbana", "Carreteras, pavimentos, puentes, aeropuertos, señalización, drenaje, redes de agua y alcantarillado, y urbanización."),
            ("structures", "Cálculo y diseño estructural", "Estructuras de hormigón armado, acero y madera, y refuerzo de edificios, con memoria de cálculo y planos."),
            ("foundations", "Cimentaciones y muros de contención", "Zapatas, pilotes y muros dimensionados a partir del estudio del suelo."),
            ("mep", "Proyecto de instalaciones", "Electricidad, agua, saneamiento, protección contra incendios y protección contra rayos."),
            ("coordination", "Revisión y coordinación BIM", "Verificación independiente y detección de interferencias entre disciplinas, con planos, modelos y archivos IFC."),
            ("estimating", "Presupuesto de obra y mediciones", "Cantidades vinculadas a los planos y hojas de costos para comparar ofertas de constructoras."),
            ("inspection", "Inspección de edificios y dictamen estructural", "Estado de conservación, diagnóstico de daños y recepción de obra en Brasil, con fotografías y medidas recomendadas."),
            ("valuation", "Tasación o avalúo de inmuebles", "Informes de valor de inmuebles urbanos en Brasil para compra, venta, sociedad o garantía."),
            ("expert", "Informe pericial y peritaje estructural", "Fundamento de ingeniería para reclamaciones, negociaciones y procesos judiciales en Brasil."),
            ("safety", "Seguridad y salud en el trabajo", "Programas de gestión de riesgos, documentos de obra y apoyo técnico para empresas y construcciones en Brasil."),
            ("government", "Licitaciones y contratos públicos en Brasil", "Para proveedores de cualquier sector: elección de licitaciones, preparación de ofertas y apoyo durante el contrato."),
            ("market", "Estudio de mercado en Brasil", "Quién compra, cuánto paga y dónde crecer, a partir de contratos públicos con fuentes verificables."),
        ],
        "br": ("Construir en Brasil", "¿Comprar casa o construir en Brasil? Empiece por aquí.",
               "Seis puntos que suelen sorprender a propietarios y empresas que llegan del exterior."),
        "facts": [
            ("Comprar siendo extranjero", "Antes de comprometerse, una inspección muestra el estado del inmueble y una tasación respalda el precio que usted negocia."),
            ("Quién puede firmar", "La ingeniería en Brasil exige un profesional registrado en el consejo regional, el CREA. Un título extranjero, por sí solo, no basta."),
            ("ART", "Cada contrato de ingeniería se registra en una ART, el documento que identifica al ingeniero responsable del trabajo. Pídala siempre."),
            ("Licencia de obra", "La licencia, llamada alvará, la emite el municipio. Los requisitos y los plazos cambian de una ciudad a otra."),
            ("Incendios", "La aprobación corresponde al cuerpo de bomberos de cada estado, con sus propias reglas."),
            ("Normas", "Las obras en Brasil siguen las normas ABNT, como la NBR 6118 para estructuras de hormigón y la NBR 6122 para cimentaciones."),
        ],
        "how": ("Del primer mensaje a la entrega", "Alcance definido, precio y fecha de entrega.",
                "Usted sabrá qué va a recibir, quién responde por ello y cuándo llega."),
        "steps": [
            ("Cuéntenos qué necesita", "Envíe la ubicación, el tipo de proyecto y los planos, fotos o documentos que ya tenga."),
            ("Reciba una propuesta", "Define el alcance, los entregables, las responsabilidades, las normas, el plazo y los honorarios."),
            ("Siga el trabajo", "Desarrollamos la ingeniería, coordinamos las disciplinas y le presentamos las decisiones que dependen de usted."),
            ("Reciba los documentos", "Planos, cálculos, hojas de costos o informes, comprobados entre sí antes de su emisión."),
        ],
        "co": ("CONFENGE", "Un ingeniero dirige cada proyecto.",
               "Tiago Jun Sasaki dirige la empresa y la coordinación técnica. Profesionales habilitados de otras disciplinas se suman según lo que exige cada contrato."),
        "portrait": "Tiago Jun Sasaki, ingeniero y socio de CONFENGE",
        "role": "Ingeniero Civil e Ingeniero de Seguridad en el Trabajo",
        "cofacts": [
            ("Formación", "Ingeniería Civil por la EESC-USP, Universidad de São Paulo, e Ingeniería de Seguridad en el Trabajo."),
            ("Registro", "CREA-SC 166954-1, consejo de ingeniería del estado de Santa Catarina."),
            ("Experiencia", "Trabajo en el sector privado y en el público, con supervisión de obras, gestión de contratos y control de costos."),
        ],
        "final": ("Conversemos", "Cuéntenos su proyecto.",
                  "Escriba en español. Indique la ubicación, la etapa del proyecto y el plazo, si los tiene. Para un primer mensaje basta con la información disponible."),
        "tag": "Ingeniería, peritajes e inteligencia de mercado para clientes privados y públicos.",
        "privacy": "Política de privacidad (en portugués)", "selector": "Idioma", "quick": "Contacto rápido",
    },
}


def alternates() -> str:
    rows = [f'<link rel="alternate" hreflang="{code}" href="{SITE}{route}"/>' for code, route in ROUTES.items()]
    rows.append(f'<link rel="alternate" hreflang="x-default" href="{SITE}/en/"/>')
    return "\n".join([ALT_BEGIN, *rows, ALT_END])


def selector(current: str, label: str) -> str:
    items = []
    for code, route in ROUTES.items():
        here = ' aria-current="page"' if code == current else ""
        items.append(
            f'<a href="{route}" hreflang="{code}" aria-label="{code.upper()}, {NAMES[current][code]}"'
            f' data-event-name="cta_click" data-cta-id="language-{code}" data-cta-position="header_language"{here}>{code.upper()}</a>'
        )
    return f'{SEL_BEGIN}<nav class="idiomas" aria-label="{label}">{"".join(items)}</nav>{SEL_END}'


def _schema(code: str, page: dict) -> str:
    url = SITE + ROUTES[code]
    graph = [
        {"@type": "WebPage", "@id": url + "#webpage", "url": url, "name": page["title"], "description": page["description"],
         "isPartOf": {"@id": SITE + "/#website"}, "about": {"@id": SITE + "/#organization"}, "inLanguage": code},
        {"@type": "Organization", "@id": SITE + "/#organization", "name": "CONFENGE", "url": SITE + "/",
         "logo": SITE + "/assets/logo-confenge.png", "email": EMAIL, "telephone": "+55-48-98834-4559"},
    ]
    graph += [{"@type": "Service", "name": name, "url": url, "provider": {"@id": SITE + "/#organization"}}
              for _, name, _ in page["services"]]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, separators=(",", ":"))


def render(code: str) -> str:
    p = PAGES[code]
    e = escape
    url = SITE + ROUTES[code]
    wa = f"https://wa.me/{PHONE}?text={quote(p['wa_text'], safe='')}"
    mail = f"mailto:{EMAIL}?subject={quote(p['subject'], safe='')}"
    home = (ROOT / "index.html").read_text(encoding="utf-8")
    critical = re.search(r'<style data-home-deliverables-critical="">.*?</style>', home, re.S).group(0)
    script = re.search(r'<script defer="" src="/script\.js[^"]*"></script>', home).group(0)
    wa_symbol = re.search(r'<symbol id="i-whatsapp".*?</symbol>', home, re.S).group(0)

    def head(key: str, ident: str, extra: str = "") -> str:
        kicker, title, text = p[key]
        return (f'<header class="home-section-head{extra}">\n<div><p class="eyebrow">{e(kicker)}</p>'
                f'<h2 id="{ident}">{e(title)}</h2></div>\n<p>{e(text)}</p>\n</header>')

    nav = "".join(f'<a href="{href}">{e(label)}</a>' for href, label in p["links"])
    cases = "\n".join(f'<article>\n<p class="home-evidence__kind">{e(k)}</p>\n<h3>{e(t)}</h3>\n<p>{e(b)}</p>\n</article>'
                      for k, t, b in p["cases"])
    services = "\n".join(f'<div id="{key}"><dt>{e(t)}</dt><dd>{e(b)}</dd></div>' for key, t, b in p["services"])
    areas = "\n".join(
        f'<li><a href="#{AREA_SERVICE[area]}" data-event-name="cta_click" data-cta-id="{code}-area-{area}"'
        f' data-cta-position="hero_areas"{" data-atual" if area == "pontes" else ""}>{e(name)}</a></li>'
        for area, name in p["areas"].items())
    facts = "\n".join(f"<div><dt>{e(t)}</dt><dd>{e(b)}</dd></div>" for t, b in p["facts"])
    steps = "\n".join(f"<li><span>{i:02d}</span><div><h3>{e(t)}</h3><p>{e(b)}</p></div></li>"
                      for i, (t, b) in enumerate(p["steps"], 1))
    cofacts = "\n".join(f"<div><dt>{e(t)}</dt><dd>{e(b)}</dd></div>" for t, b in p["cofacts"])
    scope = "".join(f"<li>{e(item)}</li>" for item in p["scope"])
    title, desc = e(p["title"]), e(p["description"])
    spanish_glyphs = (
        '<link rel="preload" as="font" type="font/woff2" href="/assets/archivo-var-es-dca29096.woff2" crossorigin="anonymous"/>\n'
        if code == "es" else ""
    )
    return f"""<!DOCTYPE html>
<!-- Gerado por scripts/site/render_language_pages.py. Não editar à mão. -->
<html class="no-js" lang="{code}">
<head>
<meta charset="utf-8"/>
<meta content="width=device-width, initial-scale=1" name="viewport"/>
<title>{title}</title>
<meta name="description" content="{desc}"/>
<meta content="#061a33" name="theme-color"/>
<meta content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1" name="robots"/>
<link href="{url}" rel="canonical"/>
{alternates()}
<link rel="preload" as="font" type="font/woff2" href="/assets/archivo-var-latin-b19be0f7.woff2" crossorigin="anonymous"/>
{spanish_glyphs}<link href="/assets/favicon-32.png" rel="icon" sizes="32x32" type="image/png"/>
<link href="/assets/apple-touch-icon.png" rel="apple-touch-icon" sizes="180x180"/>
<link href="/manifest.webmanifest" rel="manifest"/>
<script>document.documentElement.classList.replace('no-js','js');</script>
{critical}
<link href="/assets/home-base.css" rel="stylesheet"/>
<link href="/assets/home-10x.css" rel="stylesheet"/>
<link href="/assets/idiomas.css" rel="stylesheet"/>
{script}
<meta property="og:type" content="website"/>
<meta property="og:locale" content="{p['og']}"/>
<meta property="og:site_name" content="CONFENGE"/>
<meta property="og:title" content="{title}"/>
<meta property="og:description" content="{desc}"/>
<meta property="og:url" content="{url}"/>
<meta property="og:image" content="{SITE}/assets/og-confenge.jpg"/>
<meta property="og:image:width" content="1200"/>
<meta property="og:image:height" content="630"/>
<meta property="og:image:type" content="image/jpeg"/>
<meta property="og:image:alt" content="CONFENGE"/>
<meta name="twitter:card" content="summary_large_image"/>
<meta name="twitter:title" content="{title}"/>
<meta name="twitter:description" content="{desc}"/>
<meta name="twitter:image" content="{SITE}/assets/og-confenge.jpg"/>
<meta name="twitter:image:alt" content="CONFENGE"/>
<script type="application/ld+json">{_schema(code, p)}</script>
</head>
<body data-content-cluster="home" data-route-family="language-entry" data-measurement-text="{e('|'.join(MEASUREMENT[code]))}">
<a class="skip-link" href="#conteudo">{e(p['skip'])}</a>
<svg aria-hidden="true" class="svg-sprite" height="0" width="0">
<symbol id="i-arrow" viewBox="0 0 24 24"><path d="M5 12h14M13 6l6 6-6 6"></path></symbol>
{wa_symbol}
</svg>

<header class="site-header" id="inicio">
<div class="container header-inner">
<a aria-label="{e(p['home'])}" class="brand" href="{ROUTES[code]}"><img alt="CONFENGE" height="58" src="/assets/logo-confenge-500-f8a83f6d.png" width="224"/></a>
<nav aria-label="{e(p['nav'])}" class="idiomas-nav">{nav}</nav>
{selector(code, p['selector'])}
<a class="button button-primary header-cta" href="#contact" data-event-name="cta_click" data-cta-id="{code}-header-proposal" data-cta-position="header">{e(p['cta'])}</a>
</div>
</header>

<main id="conteudo">
<section aria-labelledby="hero-title" class="hero home-opening" data-section-archetype="hero_split">
<div class="container" data-areas data-pronto>
<div class="home-opening__grid">
<div class="home-opening__copy">
<p class="eyebrow hero-eyebrow">{e(p['eyebrow'])}</p>
<h1 id="hero-title">{p['h1']}</h1>
<p class="hero-lead">{e(p['lead'])}</p>
<div class="hero-actions">
<a class="button button-primary button-lg" data-cta-position="hero" data-cta-id="{code}-hero-proposal" data-event-name="cta_click" href="#contact">{e(p['cta'])} <svg class="icon"><use href="#i-arrow"></use></svg></a>
<a class="seta text-link hero-secondary" data-cta-position="hero" data-cta-id="{code}-hero-services" data-event-name="cta_click" href="#services">{e(p['see'])}</a>
</div>
<ul class="home-opening__scope" aria-label="{e(p['scope_label'])}">{scope}</ul>
</div>
<div class="areas__palco">
<picture><source media="(max-width:640px)" srcset="/assets/areas/pontes-480.avif" type="image/avif"/><source srcset="/assets/areas/pontes-1120.avif" type="image/avif"/><img alt="{e(p['img_alt'])}" fetchpriority="high" height="840" src="/assets/areas/pontes-1120.webp" width="1120"/></picture>
<a class="areas__legenda" href="#infra" data-event-name="cta_click" data-cta-id="{code}-area-highlight" data-cta-position="hero_areas"><strong>{e(p['areas']['pontes'])}</strong><span>{e(p['area_lead'])}</span></a>
</div>
</div>
<ul class="areas__regua" aria-label="{e(p['areas_label'])}">
{areas}
</ul>
<p class="form-hint idiomas-nota">{e(p['areas_note'])}</p>
</div>
</section>

<section aria-labelledby="who-title" class="section home-evidence" data-section-archetype="content_editorial" id="start">
<div class="container">
{head('who', 'who-title')}
<div class="home-evidence__grid">
{cases}
</div>
</div>
</section>

<section aria-labelledby="services-title" class="section home-services" data-section-archetype="service_index" id="services">
<div class="container">
{head('services_head', 'services-title')}
<dl class="idiomas-lista">
{services}
</dl>
</div>
</section>

<section aria-labelledby="how-title" class="section home-conduction" data-section-archetype="delivery_flow" id="how">
<div class="container">
{head('how', 'how-title', ' home-section-head--light')}
<ol class="home-conduction__flow">
{steps}
</ol>
</div>
</section>

<section aria-labelledby="brazil-title" class="section home-contexts" data-section-archetype="content_editorial" id="brazil">
<div class="container">
{head('br', 'brazil-title')}
<dl class="idiomas-lista">
{facts}
</dl>
</div>
</section>

<section aria-labelledby="company-title" class="section home-company" data-section-archetype="authority_editorial" id="company">
<div class="container home-company__grid">
<figure class="home-company__portrait">
<picture><source srcset="/assets/tiago-sasaki-retrato-v12-800.avif" type="image/avif"/><source srcset="/assets/tiago-sasaki-retrato-v12-800.webp" type="image/webp"/><img alt="{e(p['portrait'])}" decoding="async" height="815" loading="lazy" src="/assets/tiago-sasaki-retrato-v12-800.png" width="800"/></picture>
<figcaption><strong>Tiago Jun Sasaki</strong><span>{e(p['role'])}</span></figcaption>
</figure>
<div class="home-company__copy">
<p class="eyebrow">{e(p['co'][0])}</p>
<h2 id="company-title">{e(p['co'][1])}</h2>
<p>{e(p['co'][2])}</p>
<dl class="home-company__facts">
{cofacts}
</dl>
</div>
</div>
</section>

<section aria-labelledby="contact-title" class="section home-proposal idiomas-contato" data-section-archetype="cta_formal" id="contact">
<div class="container home-proposal__grid">
<div><p class="eyebrow">{e(p['final'][0])}</p><h2 id="contact-title">{e(p['final'][1])}</h2></div>
<div><p>{e(p['final'][2])}</p>
<div class="hero-actions"><a class="button button-primary button-lg" data-cta-position="contact" data-cta-id="{code}-contact-whatsapp" data-event-name="whatsapp_click" href="{wa}" rel="noopener" target="_blank">{e(p['wa'])}</a>
<a class="text-link" data-cta-position="contact" data-cta-id="{code}-contact-email" href="{mail}">{e(p['mail'])}</a></div>
<p class="idiomas-dados"><a href="mailto:{EMAIL}">{EMAIL}</a><br/><a href="tel:+{PHONE}">+55 48 98834-4559</a></p></div>
</div>
</section>
</main>

<footer class="site-footer">
<div class="container footer-top idiomas-rodape">
<div class="footer-brand"><img alt="CONFENGE" decoding="async" height="58" loading="lazy" src="/assets/logo-confenge-white-500-1677038e.png" width="224"/><p>{e(p['tag'])}</p></div>
</div>
<div class="container footer-bottom"><span>© <span id="year">2027</span> CONFENGE. CNPJ 52.407.089/0001-09.</span><nav class="footer-authority" aria-label="{e(p['privacy'])}"><a href="/privacidade/" hreflang="pt">{e(p['privacy'])}</a></nav></div>
</footer>
</body>
</html>
"""


def _put(html: str, begin: str, end: str, block: str, anchor: str) -> str:
    """Replace the marked block or insert it right after ``anchor``."""
    if begin in html:
        return html[: html.index(begin)] + block + html[html.index(end) + len(end):]
    if html.count(anchor) != 1:
        raise ValueError(f"language_anchor_not_unique:{anchor}")
    return html.replace(anchor, anchor + "\n" + block)


def outputs() -> dict[str, str]:
    home = (ROOT / "index.html").read_text(encoding="utf-8")
    home = _put(home, ALT_BEGIN, ALT_END, alternates(), f'<link href="{SITE}/" rel="canonical"/>')
    if SEL_BEGIN in home:
        home = _put(home, SEL_BEGIN, SEL_END, selector("pt", "Idioma"), "")
    else:
        cta = '<a class="button button-primary header-cta"'
        if home.count(cta) != 1:
            raise ValueError("language_home_header_cta")
        home = home.replace(cta, selector("pt", "Idioma") + "\n" + cta)
    return {"index.html": home, **{f"{code}/index.html": render(code) for code in PAGES}}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    stale = []
    for rel, html in outputs().items():
        path = ROOT / rel
        if path.is_file() and path.read_text(encoding="utf-8") == html:
            continue
        stale.append(rel)
        if not check:
            path.parent.mkdir(exist_ok=True)
            path.write_text(html, encoding="utf-8", newline="\n")
    if check and stale:
        print("FAIL language pages stale: " + ", ".join(stale))
        return 1
    print("language pages: " + (", ".join(stale) or "up to date"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
