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
import hashlib
import json
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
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
# Brazilian Central Bank (PTAX) closing buying rates, olinda.bcb.gov.br, 2026-12-31. To refresh, change the
# three values together; the worked price below is recomputed from the published table.
RATE = {"usd": Decimal("5.6762"), "eur": Decimal("6.0088"), "date": {"en": "December 31, 2026", "es": "31 de diciembre de 2026"}}
EXAMPLE_M2 = 150
OFFER = ROOT / "data/projects-ready/service-offer.v1.json"
ALT_BEGIN, ALT_END = "<!-- idiomas:alternates -->", "<!-- /idiomas:alternates -->"
SEL_BEGIN, SEL_END = "<!-- idiomas:seletor -->", "<!-- /idiomas:seletor -->"

PAGES = {
    "en": {
        "og": "en_US",
        "title": "Engineering design services at Brazilian prices | CONFENGE",
        "description": "Calculations, drawings and models produced in Brazil under the direction of your local engineer, who signs. 10% back if we are late, our errors fixed free.",
        "skip": "Skip to content", "home": "CONFENGE, English home page", "nav": "Main navigation",
        "links": [("#price", "Price"), ("#guarantees", "Guarantees"), ("#services", "Services"), ("#brazil", "Building in Brazil")],
        "cta": "Get a price", "wa": "Message us on WhatsApp", "mail": "Email your drawings or scope",
        "wa_text": "Hello, CONFENGE. I would like a price for an engineering job. Location: / What I need: / Deadline: ",
        "subject": "Price request - CONFENGE",
        "mail_body": "Project location:\nWhat I need:\nCodes or standards, if known:\nDeadline:\nQuote I already have (attach it, if any):\n",
        "eyebrow": "For engineering firms, architects, builders and developers abroad",
        "h1": "Engineering design services <span>at Brazilian prices.</span>",
        "lead": "We do the work: calculations, drawings, models and quantities. Your local engineer directs the design, makes the decisions and signs. You get more done without hiring, at a price built on Brazilian costs and with guarantees in writing.",
        "see": "Sample price: 150 m² house design in Brazil, US$ {total}", "see_href": "#price",
        "scope_label": "What you can count on",
        "scope": ["10% back if we deliver late", "Our errors fixed free", "5% below a qualifying written quote on your first contract", "Led by a civil engineer registered in Brazil, CREA-SC 166954-1", "Reply within 1 business day"],
        "img_alt": "Concrete road viaduct on tall piers across a valley",
        "areas_label": "Choose a field of work",
        "areas_note": "Images are illustrative.",
        "area_lead": "Design and design review for bridges, viaducts and footbridges.",
        "areas": {"pontes": "Bridges and viaducts", "fundacoes": "Foundations, retaining walls", "concreto": "Concrete structures",
                  "metalicas": "Steel structures", "madeira": "Wood structures", "reforco": "Structural strengthening",
                  "instalacoes": "Building services (MEP)", "pavimentacao": "Roads and pavement", "drenagem": "Drainage and sanitation",
                  "sinalizacao": "Road signs and markings", "aeroportos": "Airports", "orcamento": "Construction estimating",
                  "inspecao": "Inspections and reports", "pericia": "Expert witness work", "avaliacao": "Property valuation",
                  "sst": "Occupational safety", "contratos-publicos": "Public tenders and contracts", "inteligencia": "Market intelligence"},
        "price": ("Price", "Your currency goes further in Brazil.",
                  "Our costs are in reais, and so are our prices. On {date}, one US dollar bought R$ {usd} at the Brazilian Central Bank rate."),
        "price_caption": "Published price: structural, electrical and plumbing design for a new {area}\u00a0m² ({sqft} sq ft) house in Brazil",
        "price_cols": ("Design", "Reais", "US dollars"),
        "price_rows": ("Structural, including foundations", "Electrical", "Cold water, sewage and stormwater"), "price_total": "All three",
        "price_note": "List price for delivery in 28 days or more, before any discount, for a conventional house of up to two floors on flat or gently sloping land, without basement, pool or special retaining walls, using your soil report. Dollar amounts are conversions at the rate above, for reference.",
        "price_abroad": ("Project outside Brazil?", "This is our domestic list price, so you can see our cost level. Send us the scope and we price it under your codes, before any work starts."),
        "quote": ("Already have a quote?", "Send it to us. If our price isn't already lower, we beat it by 5%.",
                  "Valid before your first contract with us, for a written design or engineering report quote up to 30 days old, from a registered engineer, architect or firm, with the same scope, area, schedule, deliverables and technical responsibility. If it includes the local engineer's signature, we compare the design work. We confirm that the quote is authentic. Not combined with other discounts, and not valid for public tenders or public agencies.",
                  "Send my quote"),
        "quote_text": "Hello, CONFENGE. I have a written quote for an engineering job and would like you to beat it.",
        "guar": ("Guarantees", "If we get it wrong, we fix it free.",
                 "Hiring in another country takes trust, so we put our price behind our work. The guarantees that apply to your job are written into your proposal."),
        "guarantees": [
            ("10% back", "if we deliver late.", "If we miss the delivery date through our own fault, we refund 10% of the price of the service, once per order. Time spent waiting for your files or decisions does not count."),
            ("$0", "to correct our errors.", "If the mistake is ours, we fix it at no cost, as many times as it takes."),
            ("100% back", "on your first house design, in Brazil or abroad, if the preview is not right for you.", "Before detailing the structural, electrical or plumbing design of a new house, we send you a preview. You have three business days to approve it or ask for a full refund of those designs. For conventional houses from 50 to 1,000 m², up to two floors, on flat or gently sloping land, without basement, pool or special retaining walls, ordered by May 31, 2027."),
            ("5% less", "than your current written quote.", "On your first contract, if our price isn't already lower, we charge 5% less than a written design or report quote from a registered professional or firm for the same work. See the conditions under Price."),
        ],
        "who": ("Who it is for", "You keep the client. We carry the workload.",
                "Hire one discipline, a complete package or a steady flow of work. Start with something small and judge us by it."),
        "cases": [
            ("Engineering and architecture firms", "Take on more work without hiring.",
             "Outsource civil, structural and MEP design, drafting, BIM coordination or quantity takeoffs. We follow your templates, naming and sheet standards, and the client relationship stays yours."),
            ("Builders and developers", "Know the quantities before you hire a contractor.",
             "Coordinated drawings, quantities and cost spreadsheets to compare contractors' bids on the same basis. Your local engineer leads the design from the first criteria, and we produce under that direction."),
            ("Owners and investors in Brazil", "Your engineer on the ground.",
             "We visit sites anywhere in the country by appointment and report to you in English. For work in Brazil, an engineer registered here signs and takes technical responsibility."),
        ],
        "services_head": ("Services", "From the first drawing to the final report.",
                          "Hire a single document or a complete, coordinated package."),
        "services": [
            ("infra", "Civil and infrastructure design", "Roads, pavement, bridges, airports, road signs, drainage, water and sewage networks, and site development."),
            ("structures", "Structural engineering services", "Reinforced concrete, steel and wood structures, and strengthening of existing buildings, with calculations and drawings."),
            ("foundations", "Foundation and retaining wall design", "Footings, piles and retaining walls sized from the soil investigation of the site."),
            ("mep", "MEP engineering services", "Electrical, plumbing, drainage, fire protection and lightning protection design, also known as building services design."),
            ("coordination", "Design review, drafting and BIM coordination", "Independent review, structural drafting and clash detection between disciplines, with drawings, models and IFC files."),
            ("estimating", "Construction estimating and quantity takeoff", "Quantities linked to the drawings and cost spreadsheets you can use to compare contractors' bids."),
            ("inspection", "Property condition assessment", "Building inspection, defect diagnosis and handover inspections in Brazil, with photographs and recommended actions."),
            ("valuation", "Property valuation reports", "Documented values for urban property in Brazil, for purchase, sale, partnership or collateral."),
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
        "how": ("How it works with your engineer", "We produce. Your engineer directs and signs.",
                "In the United States, the engineer who seals the work is expected to direct it, not just review it once it is finished. So your engineer makes the decisions from day one and spends time directing and reviewing, not drafting."),
        "steps": [
            ("Agree on the criteria", "Your engineer sets the codes, loads, units and drawing standards with us. They go into the proposal with the scope, price and delivery date."),
            ("Approve the concept", "We present the proposed solution before detailing. Your engineer comments, decides and approves the direction."),
            ("We do the heavy work", "Calculations, drawings, models and quantities, produced under your engineer's direction and checked against each other."),
            ("Review and sign", "Your engineer receives the calculations and the editable files, verifies every assumption, asks for changes and signs under local rules."),
        ],
        "samples": [("/casos/demonstrativo-projeto-privado/", "Open a demonstration project (in Portuguese)"), ("/ferramentas/", "Test our free engineering tools (in Portuguese)")],
        "ask": ("Before you hire", "Clear answers before the first email.", "Everything we agree on goes into the proposal, so you decide with the full picture."),
        "answers": [
            ("What if I do not have a local engineer?", "For projects outside Brazil, appoint one before the design starts, licensed where the project will be built. The proposal spells out who does what."),
            ("Which codes and units do you use?", "The ones your project requires. Your engineer confirms the codes, editions and local amendments, and the proposal lists them, along with metric or imperial units."),
            ("What language do you work in?", "Write to us in English and we reply in English. The language of the drawings and documents is set in the proposal."),
            ("What files will I receive?", "Drawings in PDF and editable DWG, calculation reports and spreadsheets, and IFC models when BIM is part of the scope."),
            ("What about the time difference?", "We work at UTC-3: one or two hours ahead of New York, depending on the season. Your team and ours are at work at the same time."),
            ("How do I pay?", "The proposal states the price, the currency, the payment method and the payment dates. Nothing is charged before you accept it."),
            ("Will my project stay confidential?", "Yes. We arrange a private way to send your files before you share anything sensitive. Confidentiality and the use of the files are written into the contract."),
            ("Can I start small?", "Yes. One discipline, one building or the review of one set of drawings is enough to judge our work."),
        ],
        "co": ("CONFENGE", "You know who leads our team.",
               "Tiago Jun Sasaki leads the company and coordinates our work on every project. Qualified professionals from other disciplines join as each contract requires."),
        "portrait": "Tiago Jun Sasaki, engineer and partner at CONFENGE",
        "role": "Civil Engineer and Occupational Safety Engineer",
        "cofacts": [
            ("Experience", "More than R$ 700 million (about US$ {career} million at the rate above) in construction projects and designs reviewed over his career, in the private and public sectors."),
            ("Education", "Civil Engineering from EESC-USP, University of São Paulo, with graduate studies in property valuation and expert reports."),
            ("Registration", "CREA-SC No. 166954-1, issued by the engineering council of the state of Santa Catarina. Listed in the register of experts of the Santa Catarina state court, in civil and safety engineering."),
            ("Company", "Confenge Serviços de Desenhos Técnicos Ltda, CNPJ 52.407.089/0001-09, in Florianópolis, Brazil. You can look up both numbers in the public registers."),
        ],
        "final": ("Get a price", "Send what you have. We reply within one business day.",
                  "Tell us where the project is, what you need and when. A sketch, a set of drawings or a quote from someone else is enough to start. You get back our questions, what we would deliver and what we still need to finalize the price."),
        "tag": "Engineering, expert reports and market intelligence for private and public clients.",
        "privacy": "Privacy policy (in Portuguese)", "selector": "Language", "quick": "Quick contact",
    },
    "es": {
        "og": "es_ES",
        "title": "Servicios de ingeniería a precios de Brasil | CONFENGE",
        "description": "Cálculos, planos y modelos producidos en Brasil bajo la dirección de su ingeniero local, que firma. Devolución del 10% si nos atrasamos y errores corregidos sin cargo.",
        "skip": "Ir al contenido", "home": "CONFENGE, página de inicio en español", "nav": "Navegación principal",
        "links": [("#price", "Precio"), ("#guarantees", "Garantías"), ("#services", "Servicios"), ("#brazil", "Construir en Brasil")],
        "cta": "Solicitar precio", "wa": "Escribir por WhatsApp", "mail": "Enviar un correo",
        "wa_text": "Hola, CONFENGE. Quiero un precio para un trabajo de ingeniería. Ubicación: / Qué necesito: / Plazo: ",
        "subject": "Solicitud de precio - CONFENGE",
        "mail_body": "Ubicación del proyecto:\nQué necesito:\nNormas aplicables, si las conoce:\nPlazo:\nPresupuesto que ya tengo (adjúntelo, si lo hay):\n",
        "eyebrow": "Para empresas de ingeniería, arquitectos, constructoras y promotoras inmobiliarias del exterior",
        "h1": "Servicios de ingeniería <span>a precios de Brasil.</span>",
        "lead": "Nosotros hacemos el trabajo: cálculos, planos, modelos y cantidades de obra. Su ingeniero local dirige el proyecto, decide y firma. Usted avanza más sin ampliar su equipo, con un precio basado en costos de Brasil y garantías por escrito.",
        "see": "Ejemplo: proyecto de casa de 150 m² en Brasil, US$ {total}", "see_href": "#price",
        "scope_label": "Con qué puede contar",
        "scope": ["Devolución del 10% si nos atrasamos", "Errores nuestros corregidos sin cargo", "5% menos que una oferta escrita válida, en su primer contrato", "Dirige un ingeniero civil registrado en Brasil, CREA-SC 166954-1", "Respuesta en 1 día hábil"],
        "img_alt": "Viaducto de hormigón sobre pilares altos en un valle",
        "areas_label": "Elija un área de trabajo",
        "areas_note": "Imágenes ilustrativas.",
        "area_lead": "Proyecto, cálculo y verificación de puentes, viaductos y pasarelas.",
        "areas": {"pontes": "Puentes y viaductos", "fundacoes": "Cimentaciones y contención", "concreto": "Estructuras de hormigón",
                  "metalicas": "Estructuras metálicas", "madeira": "Estructuras de madera", "reforco": "Refuerzo estructural",
                  "instalacoes": "Instalaciones de edificios", "pavimentacao": "Carreteras y pavimentos", "drenagem": "Drenaje y saneamiento",
                  "sinalizacao": "Señalización vial", "aeroportos": "Aeropuertos", "orcamento": "Presupuesto de obra",
                  "inspecao": "Inspecciones e informes", "pericia": "Peritaje judicial", "avaliacao": "Tasación de inmuebles",
                  "sst": "Seguridad en el trabajo", "contratos-publicos": "Licitaciones y contratos", "inteligencia": "Estudio de mercado"},
        "price": ("Precio", "Su moneda rinde más en Brasil.",
                  "Nuestros gastos están en reales y nuestros precios también. El {date}, un dólar equivalía a R$ {usd} y un euro, a R$ {eur}, según el Banco Central de Brasil."),
        "price_caption": "Precio publicado: estructura, electricidad y agua para una casa nueva de {area}\u00a0m² en Brasil",
        "price_cols": ("Proyecto", "Reales", "Dólares"),
        "price_rows": ("Estructura, con cimentación", "Electricidad", "Agua fría, saneamiento y aguas pluviales"), "price_total": "Los tres",
        "price_note": "Precio de lista para entrega en 28 días o más, sin descuentos, para una casa convencional de hasta dos plantas en terreno plano o de pendiente suave, sin sótano, piscina ni contenciones especiales, con su estudio de suelo. Los valores en dólares son conversiones al tipo de cambio indicado, como referencia. El total equivale a {euros} euros.",
        "price_abroad": ("¿Proyecto fuera de Brasil?", "Este es nuestro precio de lista en Brasil, para que vea nuestro nivel de precios. Envíe el alcance y lo cotizamos con sus normas, antes de empezar cualquier trabajo."),
        "quote": ("¿Ya tiene una oferta o cotización?", "Envíela. Si nuestro precio no es ya menor, la mejoramos un 5%.",
                  "Válido antes de su primer contrato con nosotros, para una oferta escrita de proyecto o informe técnico de hasta 30 días, de un ingeniero, arquitecto o empresa con registro profesional, con el mismo alcance, superficie, plazo, entregables y responsabilidad técnica. Si incluye la firma del ingeniero local, comparamos el trabajo de proyecto. Comprobamos que la oferta sea auténtica. No se suma a otros descuentos ni se aplica a licitaciones u organismos públicos.",
                  "Enviar mi oferta"),
        "quote_text": "Hola, CONFENGE. Tengo una oferta escrita para un trabajo de ingeniería y quiero que la mejoren.",
        "guar": ("Garantías", "Si fallamos, lo corregimos sin cargo.",
                 "Contratar en otro país exige confianza; por eso respaldamos el trabajo con nuestro precio. Las garantías que correspondan a su trabajo quedan escritas en la propuesta."),
        "guarantees": [
            ("10%", "de devolución si entregamos tarde.", "Si incumplimos la fecha de entrega por nuestra causa, devolvemos el 10% del precio del servicio, una vez por pedido. No cuenta el tiempo en espera de sus archivos o decisiones."),
            ("Sin cargo", "la corrección de nuestros errores.", "Si el error es nuestro, lo corregimos sin cobrarle, tantas veces como haga falta."),
            ("100%", "de devolución en su primera casa, en Brasil o en otro país, si la propuesta preliminar no le convence.", "Antes de detallar la estructura, la electricidad o el agua y saneamiento de una casa nueva, le enviamos una propuesta preliminar del proyecto. Tiene tres días hábiles para aprobarla o pedir la devolución total de esos proyectos. Para casas convencionales de 50 a 1.000 m², de hasta dos plantas, en terreno plano o de pendiente suave, sin sótano, piscina ni contenciones especiales, con pedido hasta el 31 de mayo de 2027."),
            ("5% menos", "que la oferta escrita que ya tiene.", "En su primer contrato, si nuestro precio no es ya menor, cobramos un 5% menos que la oferta escrita de proyecto o informe de un profesional o empresa con registro por el mismo trabajo. Vea las condiciones en Precio."),
        ],
        "who": ("Para quién es", "Usted conserva el cliente. Nosotros asumimos la carga de trabajo.",
                "Contrate una disciplina, un paquete completo o un flujo continuo de trabajo. Empiece con algo pequeño y júzguenos por el resultado."),
        "cases": [
            ("Empresas de ingeniería y arquitectura", "Acepte más trabajo sin ampliar su equipo.",
             "Proyectos de infraestructura, estructuras e instalaciones, dibujo técnico, coordinación BIM o cantidades de obra. Seguimos sus formatos, su nomenclatura y su presentación de planos, y usted conserva la relación con el cliente."),
            ("Constructoras, promotoras y desarrolladoras", "Conozca las cantidades antes de contratar la obra.",
             "Planos coordinados, cantidades y presupuestos desglosados para comparar ofertas de contratistas sobre la misma base. Su ingeniero local dirige el proyecto desde los primeros criterios y nosotros producimos bajo su dirección."),
            ("Propietarios e inversores en Brasil", "Su ingeniero en Brasil.",
             "Visitamos obras e inmuebles en todo el país con cita previa y le informamos en español. Para trabajos en Brasil, un ingeniero registrado aquí firma y asume la responsabilidad técnica."),
        ],
        "services_head": ("Servicios", "Desde los planos hasta el informe final.",
                          "Contrate un solo documento o un conjunto completo y coordinado."),
        "services": [
            ("infra", "Proyecto de infraestructura vial y urbana", "Carreteras, pavimentos, puentes, aeropuertos, señalización, drenaje, redes de agua y alcantarillado, y urbanización."),
            ("structures", "Cálculo y diseño estructural", "Estructuras de hormigón (concreto) armado, acero y madera, y refuerzo de edificios, con memoria de cálculo y planos."),
            ("foundations", "Cimentaciones y muros de contención", "Zapatas, pilotes y muros dimensionados a partir del estudio del suelo."),
            ("mep", "Proyecto de instalaciones", "Electricidad, agua, saneamiento, protección contra incendios y protección contra rayos."),
            ("coordination", "Revisión y coordinación BIM", "Verificación independiente y detección de interferencias entre disciplinas, con planos, modelos y archivos IFC."),
            ("estimating", "Presupuesto de obra y mediciones", "Cantidades vinculadas a los planos y presupuesto desglosado para comparar ofertas de constructoras."),
            ("inspection", "Inspección de edificios y dictamen estructural", "Estado de conservación, diagnóstico de daños y recepción de obra en Brasil, con fotografías y medidas recomendadas."),
            ("valuation", "Tasación o avalúo de inmuebles", "Informes de valor de inmuebles urbanos en Brasil para compraventa, aportes a sociedades o garantías."),
            ("expert", "Informe pericial y peritaje estructural", "Fundamentación técnica para reparaciones, reclamaciones, negociaciones y procesos judiciales en Brasil."),
            ("safety", "Seguridad y salud en el trabajo", "Programas de gestión de riesgos, documentos de obra y apoyo técnico para empresas y obras en Brasil."),
            ("government", "Licitaciones y contratos públicos en Brasil", "Para proveedores de cualquier sector: selección de licitaciones, preparación de ofertas y apoyo durante el contrato."),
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
        "how": ("Cómo trabajamos con su ingeniero", "Nosotros producimos. Su ingeniero dirige y firma.",
                "Quien firma un proyecto responde por él y necesita conocerlo por dentro. Por eso su ingeniero toma las decisiones desde el primer día y dedica su tiempo a dirigir y revisar, no a dibujar."),
        "steps": [
            ("Acordar los criterios", "Su ingeniero define con nosotros las normas, las cargas, las unidades y el formato de los planos. Todo entra en la propuesta, con el alcance, el precio y la fecha de entrega."),
            ("Decidir la solución", "Presentamos la solución antes de detallarla. Su ingeniero comenta, decide y aprueba el planteamiento."),
            ("Hacemos el trabajo pesado", "Cálculos, planos, modelos y cantidades, producidos bajo la dirección de su ingeniero y cotejados entre sí."),
            ("Revisar y firmar", "Su ingeniero recibe la memoria de cálculo y los archivos editables, comprueba cada hipótesis, pide cambios y firma según las reglas locales."),
        ],
        "samples": [("/casos/demonstrativo-projeto-privado/", "Ver un proyecto de demostración (en portugués)"), ("/ferramentas/", "Probar nuestras herramientas gratuitas (en portugués)")],
        "ask": ("Antes de contratar", "Respuestas claras antes del primer correo.", "Lo que se acuerde queda en la propuesta, para que decida con toda la información."),
        "answers": [
            ("¿Y si no tengo un ingeniero local?", "Para proyectos fuera de Brasil, designe uno antes de empezar el proyecto, habilitado en el lugar de la obra. La propuesta define qué hace cada parte."),
            ("¿Con qué normas y unidades proyectan?", "Con las que exija su proyecto. Su ingeniero confirma las normas, sus ediciones y las reglas locales, y la propuesta las enumera junto con las unidades."),
            ("¿Qué archivos recibiré?", "Planos en PDF y DWG editable, memorias de cálculo y hojas de cálculo de Excel, y modelos IFC cuando el alcance incluye BIM."),
            ("¿Y la diferencia horaria?", "Trabajamos en UTC-3: la misma hora de Buenos Aires, dos más que Bogotá y Lima, tres más que Ciudad de México y cuatro o cinco menos que Madrid."),
            ("¿Cómo se paga?", "La propuesta indica el precio, la moneda, el medio y las fechas de pago. No se cobra nada antes de que usted la acepte."),
            ("¿Mi proyecto será confidencial?", "Sí. Acordamos una vía privada de envío antes de que comparta material sensible. La confidencialidad y el uso de los archivos quedan escritos en el contrato."),
            ("¿En qué idioma trabajan?", "Puede escribirnos en español y le responderemos en español. El idioma de los planos y documentos se fija en la propuesta."),
            ("¿Puedo empezar con algo pequeño?", "Sí. Una disciplina, un edificio o la revisión de un juego de planos basta para juzgar nuestro trabajo."),
        ],
        "co": ("CONFENGE", "Usted sabe quién dirige nuestro equipo.",
               "Tiago Jun Sasaki dirige la empresa y coordina nuestro trabajo en cada proyecto. Profesionales habilitados de otras disciplinas se suman según lo que exige cada contrato."),
        "portrait": "Tiago Jun Sasaki, ingeniero y socio de CONFENGE",
        "role": "Ingeniero Civil e Ingeniero de Seguridad en el Trabajo",
        "cofacts": [
            ("Experiencia", "Más de R$ 700 millones (unos US$ {career} millones al cambio indicado arriba) en obras y proyectos analizados a lo largo de su carrera, en el sector privado y en el público."),
            ("Formación", "Ingeniería Civil por la EESC-USP, Universidad de São Paulo, con posgrado en tasación de inmuebles y peritajes."),
            ("Registro", "CREA-SC n.º 166954-1, emitido por el consejo de ingeniería del estado de Santa Catarina. Inscrito en el registro de peritos del tribunal de Santa Catarina, en ingeniería civil y de seguridad."),
            ("Empresa", "Confenge Serviços de Desenhos Técnicos Ltda, CNPJ 52.407.089/0001-09, en Florianópolis, Brasil. Puede consultar ambos números en los registros públicos."),
        ],
        "final": ("Solicite un precio", "Envíe lo que tenga. Respondemos en un día hábil.",
                  "Díganos dónde está el proyecto, qué necesita y para cuándo. Un boceto, un juego de planos o la oferta de otra empresa bastan para empezar. Recibirá nuestras preguntas, lo que entregaríamos y lo que falta para cerrar el precio."),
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


def example_prices() -> list[int]:
    """Published list price, in cents, of the three disciplines for the example house (28 days or more)."""
    values = []
    disciplines = {d["id"]: d for d in json.loads(OFFER.read_text(encoding="utf-8"))["pricing"]["disciplines"]}
    for key in ("estrutura", "eletrica", "hidrossanitario"):
        d = disciplines[key]
        cents = max(d["rateCents"] * EXAMPLE_M2, d["minCents"])
        for cap in d.get("caps", []):
            if cap["aboveM2"] < EXAMPLE_M2 <= cap["upToM2"]:
                cents = min(cents, cap["maxCents"])
        values.append(cents)
    return values


def _whole(value: Decimal, code: str) -> str:
    text = f"{int(value.quantize(Decimal(1), ROUND_HALF_UP)):,}"
    return text if code == "en" else text.replace(",", ".")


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
    mail = f"mailto:{EMAIL}?subject={quote(p['subject'], safe='')}&amp;body={quote(p['mail_body'], safe='')}"
    home = (ROOT / "index.html").read_text(encoding="utf-8")
    critical = re.search(r'<style data-home-deliverables-critical="">.*?</style>', home, re.S).group(0)
    script = re.search(r'<script defer="" src="/script\.js[^"]*"></script>', home).group(0)
    wa_symbol = re.search(r'<symbol id="i-whatsapp".*?</symbol>', home, re.S).group(0)

    css_version = hashlib.sha256((ROOT / "assets/idiomas.css").read_bytes()).hexdigest()[:8]

    def head(key: str, ident: str, extra: str = "") -> str:
        kicker, title, text = p[key]
        return (f'<header class="home-section-head{extra}">\n<div><p class="eyebrow">{e(kicker)}</p>'
                f'<h2 id="{ident}">{e(title)}</h2></div>\n<p>{e(text)}</p>\n</header>')

    cents = example_prices()
    cents.append(sum(cents))
    price_rows = "\n".join(
        f'<tr><th scope="row">{e(name)}</th><td>R$ {_whole(Decimal(c) / 100, code)}</td><td>US$ {_whole(Decimal(c) / 100 / RATE["usd"], code)}</td></tr>'
        for name, c in zip((*p["price_rows"], p["price_total"]), cents, strict=True))
    decimal = (lambda v: f"{v:.2f}") if code == "en" else (lambda v: f"{v:.2f}".replace(".", ","))
    p = {**p, "see": p["see"].format(total=_whole(Decimal(cents[-1]) / 100 / RATE["usd"], code)),
         "cofacts": [(t, b.format(career=_whole(Decimal(700) / RATE["usd"], code))) for t, b in p["cofacts"]],
         "price": (*p["price"][:2], p["price"][2].format(date=RATE["date"][code], usd=decimal(RATE["usd"]), eur=decimal(RATE["eur"])))}
    caption = p["price_caption"].format(area=EXAMPLE_M2, sqft=_whole(Decimal(EXAMPLE_M2) * Decimal("10.7639"), code))
    quote_wa = f"https://wa.me/{PHONE}?text={quote(p['quote_text'], safe='')}"
    guarantees = "\n".join(f'<li><h3><strong>{e(big)}</strong> {e(rest)}</h3><p>{e(text)}</p></li>' for big, rest, text in p["guarantees"])
    whatsapp, email = ((f'<a class="button {{}} button-lg" data-cta-position="contact" data-cta-id="{code}-contact-whatsapp" data-event-name="whatsapp_click" href="{wa}" rel="noopener" target="_blank">{e(p["wa"])}</a>'),
                       (f'<a class="button {{}} button-lg" data-cta-position="contact" data-cta-id="{code}-contact-email" href="{mail}">{e(p["mail"])}</a>'))
    order = (email, whatsapp) if code == "en" else (whatsapp, email)  # US firms send drawings by email
    channels = order[0].format("button-primary") + order[1].format("button-secondary")
    samples = " ".join(f'<a class="seta text-link" href="{href}" hreflang="pt">{e(label)}</a>' for href, label in p["samples"])
    answers = "\n".join(f"<div><dt>{e(t)}</dt><dd>{e(b)}</dd></div>" for t, b in p["answers"])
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
<link href="/assets/idiomas.css?v={css_version}" rel="stylesheet"/>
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
<a class="button button-primary button-lg" data-cta-position="hero" data-cta-id="{code}-hero-quote" data-event-name="cta_click" href="#contact">{e(p['cta'])} <svg class="icon"><use href="#i-arrow"></use></svg></a>
<a class="seta text-link hero-secondary" data-cta-position="hero" data-cta-id="{code}-hero-price" data-event-name="cta_click" href="{p['see_href']}">{e(p['see'])}</a>
</div>
<ul class="home-opening__scope idiomas-provas" aria-label="{e(p['scope_label'])}">{scope}</ul>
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

<section aria-labelledby="price-title" class="section home-evidence" data-section-archetype="content_editorial" id="price">
<div class="container">
{head('price', 'price-title')}
<div class="idiomas-preco">
<div>
<table>
<caption>{e(caption)}</caption>
<thead><tr>{"".join(f'<th scope="col">{e(c)}</th>' for c in p['price_cols'])}</tr></thead>
<tbody>
{price_rows}
</tbody>
</table>
<p class="idiomas-exterior"><strong>{e(p['price_abroad'][0])}</strong> {e(p['price_abroad'][1])}</p>
<p class="idiomas-condicao">{e(p['price_note'].format(euros=_whole(Decimal(cents[-1]) / 100 / RATE['eur'], code)))}</p>
</div>
<div class="idiomas-oferta">
<p class="eyebrow">{e(p['quote'][0])}</p>
<h3>{e(p['quote'][1])}</h3>
<p><a class="button button-primary" data-cta-position="price" data-cta-id="{code}-quote-whatsapp" data-event-name="whatsapp_click" href="{quote_wa}" rel="noopener" target="_blank">{e(p['quote'][3])}</a></p>
<p class="idiomas-condicao">{e(p['quote'][2])}</p>
</div>
</div>
</div>
</section>

<section aria-labelledby="guarantees-title" class="section home-contexts" data-section-archetype="content_editorial" id="guarantees">
<div class="container">
{head('guar', 'guarantees-title')}
<ul class="idiomas-garantias">
{guarantees}
</ul>
<p class="idiomas-acao"><a class="button button-primary button-lg" data-cta-position="guarantees" data-cta-id="{code}-guarantees-quote" data-event-name="cta_click" href="#contact">{e(p['cta'])} <svg class="icon"><use href="#i-arrow"></use></svg></a></p>
</div>
</section>

<section aria-labelledby="how-title" class="section home-conduction" data-section-archetype="delivery_flow" id="how">
<div class="container">
{head('how', 'how-title', ' home-section-head--light')}
<ol class="home-conduction__flow">
{steps}
</ol>
<p class="home-conduction__action idiomas-amostras">{samples}</p>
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

<section aria-labelledby="services-title" class="section home-services" data-section-archetype="service_index" id="services">
<div class="container">
{head('services_head', 'services-title')}
<dl class="idiomas-lista">
{services}
</dl>
<p class="idiomas-acao"><a class="button button-primary button-lg" data-cta-position="services" data-cta-id="{code}-services-quote" data-event-name="cta_click" href="#contact">{e(p['cta'])} <svg class="icon"><use href="#i-arrow"></use></svg></a></p>
</div>
</section>

<section aria-labelledby="ask-title" class="section home-evidence" data-section-archetype="content_editorial" id="questions">
<div class="container">
{head('ask', 'ask-title')}
<dl class="idiomas-lista">
{answers}
</dl>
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

<section aria-labelledby="contact-title" class="section home-proposal idiomas-contato" data-section-archetype="cta_formal" id="contact">
<div class="container home-proposal__grid">
<div><p class="eyebrow">{e(p['final'][0])}</p><h2 id="contact-title">{e(p['final'][1])}</h2></div>
<div><p>{e(p['final'][2])}</p>
<div class="hero-actions idiomas-canais">{channels}</div>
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
