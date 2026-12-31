# AGENTS.md — public-surface guardrails

Read [ADR-STRAT-002](docs/architecture/ADR-STRAT-002-confenge-canonical-public-surface.md), [ADR-STRAT-004](docs/architecture/ADR-STRAT-004-commercial-constitution-and-finite-portfolio.md), [RUNTIME-AUTHORITY](docs/architecture/RUNTIME-AUTHORITY.md), [MARKET-CAPTURE-OS](docs/strategy/MARKET-CAPTURE-OS.md), the [commercial constitution](data/corporate/commercial-constitution.v1.json), [corporate taxonomy](data/corporate/taxonomy.v1.json) and [public intent matrix](data/corporate/intent-family-matrix.v1.json) before changing public architecture, market strategy, data contracts, SEO templates or conversion flows.

## Non-negotiable boundaries

- `confenge.com.br` is the only public brand, domain and canonical visitor surface.
- CONFENGE is the umbrella brand for Engenharia, Perícias e Inteligência Técnica. B2G / obras públicas is a protected specialist vertical (`public_works_b2g`), not the corporate category and not deprecated.
- The five nuclei are internal operational groupings. Public routes start from a situation in `CONFENGE_PUBLIC_INTENT_MATRIX/1.0.0`, never from a persona or mandatory nucleus label. Do not invent a second taxonomy or identity model.
- New public pages, tools and datasets belong in this repository.
- Do not introduce SmartLic branding, navigation, handoff, CTA, independent runtime or public canonical URL. Do not introduce a sub-brand or second domain per nucleus.
- `extra-cli` owns acquisition, canonical facts, identity and provenance. Consume versioned SELECT-only contracts; do not build a crawler, parallel DataLake or second identity model here.
- `warmbly` owns commercial action, cadence, opportunity state, dispatch, proposal, billing and outcomes. Emit normalized source `CONFENGE_WEB`, attribution and next-action context without leaking PII into analytics. Do not build CRM or sales-ops in this repository.
- Governance owns policy, approval, exception and kill switch. Meetcfg consumes accepted context; it is not a second public surface.
- Programmatic expansion requires distinct user utility, provenance/freshness, canonical hygiene, editorial/data gates and monitoring. Page count is not a success metric.
- The conversion gate is fail-closed. Every indexable public route must belong to a family declared in `data/organic/public-family-registry.json` (visitor job, profile, terminal action, gate coverage), integrated with the intent/taxonomy contracts. Validate the rendered HTML: published prices and material conditions must be authorized and truthful, with functional contextual contact and accurately named events. A price alone does not require a particular form. Active forms still require validation, consent, attribution and real persistence before a receipt is claimed. Commercial debt exceptions are route-exact, dated, owned by an issue and reported on every `npm run inbound:gates`; permanent trust/legal exemptions require an explicit reason and may not hide a priced offer.
- National availability is conditional: before technical acceptance confirm scope, location, field/logistics, proven professional attribution, PJ/professional registration or visa and ART when applicable. Unconfirmed demand is `NEEDS_CONTEXT`, not a promise.
- `FOUNDER_AUTHORIZED_EXPERIMENT`, `MARGIN_VALIDATED`, public-price authorization and checkout authorization are separate states. Never infer one from another.
- Preserve reversible migration and explicit URL-level MIGRATE/REDIRECT/RETIRE decisions. Never blanket-redirect legacy URLs to the home page. Do not cannibalize B2G routes to advertise new nuclei.

## Founder decision, 2026-12-31 (EXECUTE_NOW): commercial progress first

Strategy shapes the locks, never the reverse (founder, 2026-12-31). An internal rule or test that hides a true credential, weakens authority, or reduces traffic or conversion is changed or removed in the same PR. The CREA number (CREA-SC 166954-1) may appear on any page.

No internal rule about process, wording, freezing, measurement windows, scoring
or format may stop commercial progress. When one blocks a task, change or remove
the rule, its test and its documentation in the same pull request, without
asking for a new authorization. Prefer deleting to creating an exception. This
decision prevails over any earlier rule in this repository.

Only these protections still block:

1. Security, secrets, anti-abuse and access control.
2. Payment: amount computed on the server, no wrong or duplicate charge.
3. Privacy and consent.
4. Truth: real price, deadline, credential, client and result; a fictional
   example is identified as such.
5. Technical responsibility: new engineering content is reviewed by the founder.
6. The site stays up, the order is recorded and a rollback is possible.

For any other block ask: "what concrete harm to a client, money, data, law or
operation does it prevent?" Without an answer, it falls. Never remove one of the
six to make CI pass. Lighthouse and excellence scores, word and CTA counts and
style are warnings; speed blocks only an unusable page
(`scripts/site/lighthouse_thresholds.mjs`). Dates of approval or measurement are
information. Publishing real client proof takes the client's written
authorization, its scope and a way to withdraw it; the authorization and personal
data stay outside this repository (`docs/ops/proof-collection-kit/README.md`).

## Pull-request evidence

Founder decision EXECUTE_NOW, 2026-11-30 (AIDA): public content follows an Attention → Interest → Desire → Action text structure, applied through [AIDA-STANDARD](docs/editorial/AIDA-STANDARD.md) without visible stage labels or a repeated template. Truthfulness and material conditions prevail over persuasion. (Since 2026-12-31 approval hashes, frozen bodies and measurement windows no longer do.) The backlog is reviewed by visits and commercial value; see `docs/campaigns/2026-11-30-aida-conversao.md`.

Founder decision EXECUTE_NOW, 2026-10-03 (Comunicação Institucional,
Competência e Conversão): this campaign supersedes prior commercial/editorial
rules that require defensive caveats, evidence labels beside every institutional
statement, limitation-led copy, classified-style offer architecture or a
complement-only definition of the company. Apply function, coherence and
truthfulness instead. Preserve factual sources, privacy, permissions,
professional responsibility and route-level recovery; do not turn those
protections into promotional warnings.

Founder decision EXECUTE_NOW, 2026-09-09: public communication explains projects and engineering services for public and private needs, concrete deliverables and their utility. Founder decision 2026-09-13 (SOLUCAO-INTEGRAL): public communication presents a complete, tailored technical solution (need → solution → work and deliverables → conduction and integration → technical conclusion → contact); never fragmentation as a closing ("isso é outra compra"), abandonment after diagnosis, or internal capability inventory as copy. Distinctions between modalities explain how the proposal combines them. Material conditions of a specific offer, demonstrative labels, tool limits and third-party roles stay. Enforced by `scripts/site/test_integral_solution_copy.py` and `GX-06`; see `docs/campaigns/2026-09-13-solucao-integral.md`. Keep operational states internal; distinguish demonstrative examples from client work and published commercial terms. Welcome any size of demand and incomplete initial context. Confirm professional responsibility before technical acceptance. Apply this decision through contracts, generators, rendered output and publication checks; earlier editorial freezes and maturity inventories do not override it. The continuing campaign and revocation evidence are in `docs/campaigns/2026-09-08-comunicacao-publica-comercial.md`.

State the visitor job, acquisition/conversion hypothesis, data owner/contract, quality-gate result, analytics, rollback and affected ADR. If a change crosses a boundary, update the ADR before implementation.

## Market-capture gate

P0/P1 work must name its decision state (EXECUTE_NOW/VALIDATE/DEFER/SUNSET/SUPERSEDED), executive front, time to evidence and at least one leverage type: revenue, distribution, data, automation, trust or customer. Ask whether 100 repetitions improve the system or merely create 100 units of work. Qualified commercial opportunities—segmented by nucleus and connected to proposal and revenue—not development volume, raw leads, messages or page count, are the corporate North Star.
