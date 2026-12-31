# Funnel event dictionary

**Schema:** `1.4.0`
**Public source:** `CONFENGE_WEB`  
**Machine registry:** `netlify/functions/lib/event-registry.json`  
**Admit/minimize/reconcile:** `netlify/functions/lib/event-contract.cjs`  
**Source→service:** [docs/seo/source-to-service/CONTRACT.md](../seo/source-to-service/CONTRACT.md)

`confenge.com.br` is the only public surface. extra-cli owns facts. Warmbly owns commercial outcomes. This contract owns public event *names* so page view, engagement, completion, lead, qualified lead and pipeline cannot collapse.

## Envelope

Every admitted event carries:

| Field | Rule |
|---|---|
| `source` | Always `CONFENGE_WEB` |
| `schema_version` | Event schema; `content_to_service` is `1.1.0` |
| `asset_id` / `asset_family` / `route_family` | When known |
| `source_path` / `source_asset_id` / `source_asset_family` | Required on `content_to_service` |
| `destination_path` / `destination_service_id` | Canonical dest on `content_to_service`. Unknown dest is `UNKNOWN_SERVICE` |
| `intent` | When known |
| `cta_id` / `cta_position` | When the event is a CTA |
| `offer_id` / `next_action_id` | Versioned commercial identity and next action when known; never free text |
| `correlation_id` / `idempotency_key` / `event_id` | When the producer has them. `event_id` dedupes one physical click |
| `session_id` / `lead_id` / `opportunity_id` / `proposal_id` / `sale_id` | Stable non-PII join keys for the closed loop. Public browser→receipt uses `sess-` / `lead-`; `opp-` / `prop-` / `sale-` arrive only in Warmbly observations. Never email, phone or free text |
| `journey` | Versioned journey token when known |
| `consent` | `not_required` on aggregate events |
| `pii_policy` | `aggregate_allowlist_empty` |

The aggregate PII allowlist is empty. `nome`, `email`, `telefone`, CNPJ, query text, description/note/comment/free-text fields and PII-like values are never admitted. Join identifiers are validated against their complete declared patterns: `sess-`, `lead-` (plus the rollback-compatible legacy 24-hex lead id), `opp-`, `prop-` and `sale-`. `correlation_id`, `idempotency_key` and `event_id` remain non-PII technical tokens; `@` still fails on every field.

## Indicação de ferramentas

O funil de indicação mede apenas interações agregadas. `tool_referral_visit` registra uma atribuição válida com `touch_outcome=accepted` e `storage_mode=persistent|memory`. `tool_referral_panel_view` registra a abertura do painel autenticado com `tool_id=modela-memoria|shared-wallet` e `destination_kind=modela|catalog`. `shared-wallet` reúne o catálogo e as ferramentas com saldo compartilhado. `tool_referral_action` registra uma tentativa de compartilhar com `share_channel=copy|linkedin|whatsapp|native` e `action_outcome=success|failure|cancelled|blocked`.

`placement=export_notice` identifica o convite que aparece junto do arquivo exportado; sem o campo, a ação ocorreu no painel da conta. Como esse convite aparece em toda exportação, suas visualizações são lidas à parte das aberturas do painel.

Esses campos são enums fechados. Código de indicação, URL com query, conta, pessoa indicada, destinatário, mensagem, saldo e pagamento não entram na telemetria. As métricas de créditos concedidos ou revertidos vêm do livro transacional do comércio, em relatório operacional separado; uma interação de compartilhamento não é conversão.

## Etapas de uso das ferramentas

`tool_workflow_step` acompanha cada tentativa: `view`, `started`, `ready`, `failed`, `left`, `edited` e `exported`. `left` registra que a página foi fechada durante o carregamento. `failed` leva `failure_reason`, uma categoria fechada (por exemplo `too_large`, `other_format` ou `engine_open`), nunca a mensagem, o nome ou o conteúdo do arquivo. `duration_band` usa `under-2s`, `under-8s`, `under-30s`, `under-90s` e `90s-or-more`; `8s-or-more` continua aceito para os registros anteriores.

O simulador de projetos residenciais registra `project_order_step` por `assets/js/ready-project-services.mjs`: etapa, faixa de área e categoria de falha, uma vez por carregamento. Nenhuma etapa significa pagamento; pedido pago vem do registro de pedidos.

A compra do laudo de avaliação registra `valuation_order_step` por `assets/js/valuation-checkout.mjs`: etapa, opção de prazo e categoria de falha. `payment_confirmed` sai uma vez por pedido, só depois que o servidor informa o pedido como pago. O relatório semanal cruza essas etapas com a origem da visita, a abertura do laudo de exemplo e o download do PDF.

As calculadoras sem ciclo próprio registram `tool_view` e `tool_start` por `assets/tool-showcase/showcase.mjs`. O resultado delas aparece durante o preenchimento, e a exportação segue em `tool_commerce_step`.

## Form validation category

`lead_form_error.validation_category` is a finite PII-free aggregate with exactly three admitted values: `required`, `contact_format`, and `rate_limited`. The client and collector reject any other supplied category. It never carries a field name, field value, native validation message, contact, document, free text, or Turnstile token. Older events that predate this instrument remain readable without a category as `UNKNOWN_CATEGORY`; that absence is not a zero. `lead_form_backend_error` remains a distinct semantic.

The primary `pillar_hero → #captura-pilar` anchors on `/atrasos-prorrogacao-obras-publicas/`, `/defesa-tecnica-contratos-publicos/`, and `/acompanhamento-contratos-obras/` use the canonical `cta_click` event. Hash links bind only the named listener, so one physical activation emits exactly one event.

## Layers (denominators)

| Layer | Meaning | May become qualified lead / pipeline? |
|---|---|---|
| `page_view` | Impression | No |
| `engagement` | Interaction, including form start/submit and CTA | No |
| `completion` | Tool / analysis / X-Ray finished | No |
| `lead` | Persist / receipt / hand-raise | No |
| `qualified_lead` | Observed Warmbly qualification only | — |
| `pipeline` | Observed Warmbly commercial outcome only | — |

`session_start` is a session marker. It is not a page view.

`content_to_service` stays on the engagement layer. Aggregator `funnel_layers` reports `transition`, `lead`, `qualified`, `pipeline`, and `won_lost` as separate series. `qualified` / `pipeline` / `won_lost` are observed Warmbly inputs only (#88). Absence of a series is `UNKNOWN`, never numeric zero.

Missing Warmbly evidence stays `UNKNOWN`. Reconciliation never derives qualified lead or pipeline from an earlier stage.

A visitor-initiated `wa.me` activation emits one `whatsapp_click`. When the link
names a versioned commercial hand-raise, that same event carries `offer_id`,
`next_action_id`, `cta_id`, `cta_position` and one `event_id`; its validated
`CFG-WA-*` conversation marker is the event's `correlation_id`, not a redundant
PII-shaped property. It must not be paired with a second alias or CTA event for
the same physical click.

## Compatibility

Documented aliases are rewritten to a canonical name in the **same** layer. They are not a second count and they do not change layer.

Material aliases:

- `lead_created` → `lead_persisted`
- `qualified_scroll` → `scroll_depth`
- `content_to_service_click` / `pseo_to_service` → `content_to_service`
- `service_cta_click` / `offer_cta_click` / `diagnostic_cta_click` / `critical_decision_cta_click` / `pseo_cta_click` → `cta_click`
- `tool_use` → `tool_start`; `tool_result` → `tool_complete`
- `form_start` / `pseo_form_start` → `lead_form_start`

`conversion` is retired (catch-all inflates pipeline). `journey_nav_click` is retired (embarked `data-event-name` without versioned semantics). `custom_*` is rejected.

`qualified_lead` and `pipeline` are `admission: observed_only`. Collect and `confengeTrack` reject them (`observed_owner_only`). Reconciliation accepts counts only from a Warmbly observation; fixture/synthetic/`official_live: false` stay `UNKNOWN` and do not promote a stage.

## Owners

- Public producers and collect: `web-cfg`
- `qualified_lead` and `pipeline`: `warmbly` (reserved; no web-cfg derivation)

## Tests

`npm run test:event-dictionary` drives the shipped registry, `collect` handler and `confengeTrack`. Closed-loop join (session → lead → opportunity → proposal → sale) is `npm run test:revops` via `scripts/revops/test_closed_loop.mjs`. The CI report never derives `qualified_lead` / pipeline / won from collect events.
