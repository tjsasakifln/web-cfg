# ADR-STRAT-002 — CONFENGE como superfície pública canônica

- **Status:** Accepted (amended 2026-09-05)
- **Date:** 2026-08-14
- **Amended:** 2026-09-05
- **Decision owner:** CONFENGE
- **Supersedes:** SmartLic `ADR-STRAT-001` and SmartLic issue #1262
- **Amendment authority:** [#577](https://github.com/tjsasakifln/web-cfg/issues/577), [#578](https://github.com/tjsasakifln/web-cfg/issues/578), [#583](https://github.com/tjsasakifln/web-cfg/issues/583) and ADR-STRAT-004
- **Taxonomy contract:** `CONFENGE_CORPORATE_TAXONOMY/1.0.0` in `data/corporate/taxonomy.v1.json`

## Application prepared on 2026-11-08: self-service tool exports

## Aplicação autorizada em 2026-11-29: software sob medida para engenharia

O fundador solicitou publicar a oferta de desenvolvimento de software para
escritórios e profissionais de engenharia, inclusive para uso individual.
A aplicação de [ADR-STRAT-004](ADR-STRAT-004-commercial-constitution-and-finite-portfolio.md)
vincula a oferta e os dois guias à intenção de automatizar uma rotina. O catálogo
e ferramentas pertinentes apontam para a oferta sem se tornarem etapas
obrigatórias. Publicação no domínio e fluxo Netcup existentes, com reversão pela
release anterior. Sem mudar o modelo comercial das ferramentas públicas.

## Aplicação autorizada em 2026-11-12: projeto residencial por disciplina

O fundador autorizou preço por área e prazo de 15 a 90 dias, pagamento pelo
Mercado Pago e publicação da oferta de elaboração residencial. A fronteira
está em [ADR-PROJECTS-001](ADR-PROJECTS-001-ready-projects.md): contratação e
recibo privados na superfície canônica, sem CRM paralelo, sem liberar produtos
de arquivo não aprovados e sem alterar a autorização dos créditos de ferramentas.
O preço é decisão comercial inicial; margem e pagamento operante exigem
evidências próprias. A configuração do runtime decide disponibilidade de compra.

## Aplicação autorizada em 2026-11-12: marketplace de engenharia

O fundador solicitou investigar, adaptar e publicar uma plataforma de contratação
entre clientes e prestadores, com perfis, avaliações e pagamentos. A fronteira
específica e a implantação estão em [ADR-MARKETPLACE-001](ADR-MARKETPLACE-001-engineering-services.md).
O serviço usa a marca CONFENGE e o domínio canônico. A operação comercial própria
continua no Warmbly; os participantes e transações do marketplace não são um CRM
de prospecção. Publicação de código não comprova serviço ou pagamento operante.

## Aplicação autorizada em 2026-11-09: Radar de Mercado Público

O fundador autorizou implementar e publicar no catálogo uma ferramenta de
pesquisa estratégica de contratos para empresas que vendem ao governo.
`/ferramentas/radar-mercado-publico/` consome o contrato versionado de leitura
produzido pelo `extra-cli`, por projeção sanitizada e descartável fora do
release público. Aquisição, identidade e proveniência continuam no produtor;
não há acesso do visitante ao banco operacional, nova marca, CRM ou outbound.
O snapshot declara cobertura, exclusões e validade; falha fecha apenas o radar.
Valores legados sem natureza discriminada não são somados nem ordenados.
O desenho, a hipótese de aquisição e a recuperação estão em
[`docs/products/market-radar.md`](../products/market-radar.md).

### Self-service tool exports (2026-11-08)

The founder requested preparation of prepaid exports for the CONFENGE browser
tools. [ADR-TOOLS-001](ADR-TOOLS-001-export-entitlements.md) defines the narrow
tool entitlement boundary. This preparation does not authorize checkout or
public price activation, and does not move proposal, invoicing or commercial
orchestration out of Warmbly.

## Amendment 2026-09-09 (current)

## Aplicação autorizada de 2026-10-14: inteligência de mercado

O objetivo do fundador autoriza ampliar a oferta com pesquisa multissetorial
baseada em contratações públicas, preservar a home agnóstica e publicar pela
Netcup com reversão. As seis situações de pesquisa entram na matriz pública e
nas rotas canônicas de inteligência, sem preços novos, checkout ou outro sistema.

O ownership operacional da expertise em dados públicos permanece no agrupamento
`public_works_b2g`; isso não restringe o setor do comprador nem o conduz a uma
jornada de licitação ou engenharia. A família `market_intelligence_research`
identifica o trabalho de pesquisa; os cinco núcleos e o catálogo B2G permanecem.
Pedidos usam a captura canônica com jornada genérica e contexto próprio.

Amostras públicas fixas conservam fonte, corte, identidade, método e hashes.
São retratos não censitários, com rechecagem dos registros determinantes, sem
alegar atualização contínua, interesse comercial, autoria ou revisão humana.
extra-cli continua dono dos fatos e da proveniência; Warmbly recebe o pedido e
mantém ação, proposta e resultado. Não há campanha outbound autorizada.

## Aplicação autorizada de 2026-12-29: licitações e contratos em qualquer setor

O fundador autorizou apresentar, já na abertura da home, a inteligência de
negócios e a consultoria em licitações e contratos públicos para empresas de
qualquer setor (medicamentos, veículos, vestuário e outros), e não só de
engenharia. A oferta é explicada em `/inteligencia/#vender-ao-governo` e usa a
captura já existente nessa página. Não há taxonomia, preço, checkout, domínio
ou jornada nova; `public_works_b2g` segue como vertical especializada em obras
e o seu catálogo não muda. Atos privativos de advogado ficam com o advogado da
empresa; a CONFENGE entrega o apoio técnico e documental.

## Amendment 2026-10-03 (current editorial application)

The founder's Comunicação Institucional, Competência e Conversão decision
supersedes earlier commercial/editorial rules that require automatic evidence
labels, limitation-led institutional copy, classified-style offer composition
or a complement-only definition of CONFENGE. Public copy is evaluated by its
function for the buyer, coherence with the service and factual truthfulness.
Registry provenance, permissions, privacy, professional responsibility,
material conditions and URL-level recovery remain mandatory controls; they do
not require repetitive visitor-facing caveats.

The founder's EXECUTE_NOW decision authorizes the continuing #611 commercial
revision, including shared contracts, generators, public copy and publication
checks. The public opening names engineering projects and services for public
and private needs. The 2026-09-05 restrictions preserving B2G-only home/chrome
and limiting shared-registry integration to MV-09 are superseded. URL-specific
remediation may correct approved analyses or withdraw unapproved drafts while
preserving their internal sources; noindex is not access control. Protect useful
public-works routes and genuine sources, not obsolete editorial deficits.
Price/contact and professional-responsibility semantics follow the 2026-09-09
amendment of ADR-STRAT-004. Identity, owner planes and runtime are unchanged.

The canonical release workflow executes the release controller carried by the
same checksummed, attested bundle, after matching its bytes to the exact gated
checkout and its payload manifest. SSH streams those verified bytes to Python
under the existing deploy account; it does not replace root-owned launchers,
change sudo permissions or edit public files. Automatic and manual promotions
share one workflow concurrency group, with a host-side predecessor check under
the deployment lock. Rollback uses the verified controller of the promoted
bundle and verifies the previous release, including its accepted data snapshot.
This replaces the assumption that a one-time installed controller incorporates
future repository fixes. Root-owned runtime launchers and persistent order
storage remain unchanged.

## Amendment 2026-09-05 (structural decision; editorial limits amended above)

On 2026-09-04 the founder recorded that CONFENGE is the umbrella public brand
for **Engenharia, Perícias e Inteligência Técnica** (Engineering, Expert
Evidence and Technical Intelligence). `confenge.com.br` remains the only public
brand, domain and canonical visitor surface. No sub-brand, second domain or
independent public runtime is authorized.

B2G / obras públicas is a **protected specialist vertical**, not the corporate
category and not a deprecated leftover. Current B2G URLs, offers, proof, index
and conversion stay in force until a later campaign mutates those families
URL-by-URL.

The architecture reads one versioned commercial constitution. The five nuclei
are internal operational groupings; the public entry point is a versioned
situation/intent matrix. Neither is a Python/JS constant. Consumers pin contract
and content hashes. Missing or divergent version/hash fails closed.

### Five internal operational nuclei

| ID | Operational label | Current publication state |
|---|---|---|
| `expert_evidence_assistance` | Perícias e Assistência Técnica | draft |
| `property_valuation` | Avaliações de Imóveis | draft |
| `building_engineering_documentation` | Engenharia de Edificações e Documentação | draft |
| `occupational_safety` | Segurança do Trabalho | draft |
| `public_works_b2g` | Obras Públicas e B2G | published, protected vertical |

Each nucleus carries ownership, limits, conflict, sensitivity, field rule,
proof classes, references and measurement. Its label is not required public
copy and does not decide a route. `CONFENGE_PUBLIC_INTENT_MATRIX/1.0.0` maps a
recognizable situation to a canonical service family, finite offer IDs or
`NEEDS_CONTEXT`/GAP. Audience examples never become route truth.

### Owner planes (unchanged split, named explicitly)

| Plane | Canonical owner | Responsibility |
|---|---|---|
| Public inbound | `web-cfg` / `confenge.com.br` | pages, tools, datasets, SEO, capture, visitor journey, public analytics |
| Truth | `extra-cli` | acquisition, normalization, identity, provenance and versioned public-read contracts when data acquisition is required |
| Policy | Governance / Control Center | policy, approval, exception and kill switch |
| Action | `warmbly` | commercial orchestration, cadence, opportunity state, dispatch, proposal, billing and outcomes |
| Accepted context | Meetcfg | consumer of context already accepted by the commercial owner |

`web-cfg` does not own CRM, dispatch, cadence, opportunity state, proposal or
billing. If a commercial function would still be required after replacing the
public site, it does not belong here.

### North Star

Qualified Commercial Opportunities remain the corporate North Star. QCO is
segmented by `nucleus_id` and connected to downstream proposal and revenue.
Page count, raw leads, impressions, commits and closed issues are not success
metrics.

### Coexistence and non-cannibalization of B2G

- Do not rewrite, redirect or noindex B2G routes to make room for new nuclei.
- Do not dilute B2G equity, catalog 54/54 or conversion gates as “strategy”.
- Shared chrome and service pages start from buyer situations. Nucleus names may
  be secondary organization only when useful. This ADR does not change home,
  navigation, footer or forms.
- New nuclei reuse the same taxonomy, family registry, capture contract and
  conversion gate. The 100th offer or route does not get special-case code.

### Rules for adding a nucleus, offer, route, location or proof

1. **Nucleus:** founder decision, ADR amendment, taxonomy version bump, unique
   ASCII id, every required field, no sub-brand.
2. **Offer:** catalog owner references an existing `nucleus_id`; missing
   nucleus fails closed. Taxonomy stores `offer_id` only.
3. **Route:** `public-family-registry.json` remains fail-closed (visitor job,
   terminal action and gate coverage). MV-09 must bind each new route to an
   existing `intent_family`, resolve its canonical service family and retain an
   operational `nucleus_id` only as ownership metadata. This campaign does not
   edit that shared registry.
4. **Location:** distinct visitor utility; no doorway pages; geography is a
   field rule, not a nucleus.
5. **Proof:** source, date and permission class. Invented credentials, cases,
   rankings or seals fail closed.
6. **National service:** commercial availability may be national, but technical
   acceptance confirms scope, location, field/logistics, professional and PJ
   formalities, proven attribution, registration or visa and ART when applicable.

### What this amendment does not change

- Single public brand/domain/surface on `confenge.com.br`.
- No SmartLic product, brand, handoff, CTA or independent public runtime.
- `web-cfg` consumes SELECT-only contracts from `extra-cli`.
- Warmbly receives normalized source `CONFENGE_WEB`.
- Programmatic expansion still requires utility, provenance, canonical
  hygiene, editorial/data gates and monitoring.
- URL-level MIGRATE/REDIRECT/RETIRE; no blanket home redirects.
- Truthfulness, privacy, security, professional-scope, provenance and
  rollback controls remain mandatory.

## Historical decision 2026-08-14 (preserved)

The 2026-08-14 decision remains in force for the public-surface, plane-ownership
and SmartLic-retirement clauses above. The **category thesis** of that date —
CONFENGE as a B2G-only acquisition asset — is superseded by this amendment.
B2G continues as the first shipped inbound vertical (`#60`) and as nucleus
`public_works_b2g`.

<!-- SUPERSEDED_THESIS_START -->

### Original context (2026-08-14)

A estratégia anterior distribuía descoberta pública, inteligência e conversão entre marcas e domínios. Isso fragmentava autoridade, jornada, observabilidade e investimento. A nova ambição é fazer de `confenge.com.br` o principal ativo brasileiro de aquisição B2G para obras públicas, com utilidade real e inteligência pública defensável.

### Original decision (2026-08-14)

`confenge.com.br` is the only public brand, domain and canonical surface.

| Plane | Canonical owner | Responsibility |
|---|---|---|
| Truth | `extra-cli` | acquisition, normalization, identity, provenance and versioned public-read contracts |
| Public | `web-cfg` / `confenge.com.br` | pages, tools, datasets, SEO, capture and visitor journey |
| Action | `warmbly` | commercial orchestration, next action and revenue operations |
| Legacy donor | `SmartLic` | selective asset harvest, redirects and historical evidence until archive |

There is no steady-state SmartLic product, brand, sub-brand, co-brand, “powered by” layer, visitor handoff or independent public runtime. Visitors remain in CONFENGE throughout discovery, evaluation and conversion.

Public intelligence is an acquisition product, not a content volume program. Every surface must provide a useful answer, visible source/provenance, freshness, a natural next step and measurable demand or commercial learning.

<!-- SUPERSEDED_THESIS_END -->

## Growth model

Work is classified into three motors:

1. **Revenue Now:** commercial execution in Warmbly and immediate high-intent conversion.
2. **Inbound Core:** technical quality, crawlability, conversion, measurement and the shipped verticals, starting with the protected B2G vertical and expanding through the taxonomy.
3. **Inbound Compounding:** reusable data assets, tools, reports and programmatic surfaces that become more valuable with coverage and citation.

Priority is assessed with a shared model: `(demand × commercial relevance × reuse × defensibility × conversion potential) / (effort × dependency risk)`.

## Consequences

- New public capabilities are implemented only in `web-cfg`.
- `web-cfg` consumes versioned, SELECT-only contracts from `extra-cli`; it does not create a crawler, second DataLake or competing identity model.
- Warmbly receives normalized source `CONFENGE_WEB` plus attribution and next-action context.
- SmartLic work is limited to inventory, migration, redirects, reversible bridge operations and decommissioning.
- Programmatic SEO expansion is blocked without unique utility, editorial/data gates, canonical hygiene, provenance and monitoring.
- Legacy URLs are mapped individually to migrate, redirect or retire; blanket redirects to the home page are prohibited.
- Existing implementation role names may remain temporarily for compatibility but do not define architectural ownership.
- The public runtime host for `confenge.com.br` is the nginx/Netcup VPS plane recorded in [RUNTIME-AUTHORITY.md](RUNTIME-AUTHORITY.md) (`confenge-nginx-node/v2`). Netlify is a leftover/preview plane, not production.
- Navigation, footer, home, forms and rendered schema consume the public intent matrix for public and private engineering needs. Preserve the public-works specialization within that broader offer.

## Aplicação autorizada em 2026-12-30: contratação direta

A superfície pública passa a receber pedido, arquivo e pagamento de serviços com escopo, preço e prazo publicados, em `/contratar/`. O pagamento usa o fluxo do Mercado Pago já existente. O registro do pedido fica em `web-cfg` só para cobrar, confirmar e avisar; cadência, proposta sob medida e relacionamento continuam no Warmbly. Decisão e reversão: `docs/campaigns/2026-12-30-ofertas-de-botao.md`.

## Rejected alternatives

- Maintaining SmartLic as an independent product or brand.
- Sending CONFENGE visitors to a SmartLic experience.
- Replicating ingestion or canonical data in the web repository.
- Publishing pages at scale primarily for rankings without differentiated user value.
- Making B2G the only corporate category (superseded 2026-09-04).
- Deprecating or cannibalizing the B2G vertical to advertise four new nuclei.
- Moving CRM, dispatch, cadence, proposal or billing into `web-cfg`.
- Introducing a sub-brand or second public domain per nucleus.

## Execution anchors

- [Runtime authority map](RUNTIME-AUTHORITY.md)
- [Corporate taxonomy](../../data/corporate/taxonomy.v1.json)
- [Commercial constitution and finite portfolio](ADR-STRAT-004-commercial-constitution-and-finite-portfolio.md)
- [B2G exclusive-hardcode inventory](B2G-EXCLUSIVE-HARDCODE-INVENTORY.md)
- [#577 — umbrella positioning epic](https://github.com/tjsasakifln/web-cfg/issues/577)
- [#578 — architectural generalization](https://github.com/tjsasakifln/web-cfg/issues/578)
- [#61 — central epic](https://github.com/tjsasakifln/web-cfg/issues/61)
- [#60 — first public B2G vertical](https://github.com/tjsasakifln/web-cfg/issues/60)
- [#62 — equity migration](https://github.com/tjsasakifln/web-cfg/issues/62)
- [#63 — asset harvest and portfolio](https://github.com/tjsasakifln/web-cfg/issues/63)
