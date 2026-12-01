# CONFENGE portable HTTP runtime

Status: PRODUCTION_PUBLIC_RUNTIME / NETCUP_NGINX_NODE_V2

- Decision state: EXECUTE_NOW
- Executive front: PORTABILIDADE DO RUNTIME
- Priority: P0
- Time to evidence: live `/.well-known/runtime-info.json` plus the hermetic
  runtime-authority gate
- Leverage: automation, trust, distribution and revenue protection

This directory is the production HTTP process behind nginx on the Netcup VPS.
Handlers still live under `netlify/functions` as a source-compatible tree; the
Netlify Functions hosting runtime is not the public production plane. The
authority record is `docs/architecture/RUNTIME-AUTHORITY.md`.

## Architectural outcome

    visitor
      |
      v
    confenge.com.br nginx
      |-- static route ----------> immutable _site/
      |
      |-- dynamic allowlist -----> 127.0.0.1:18100 (Netcup production)
                                     |
                                     |-- HTTP-to-handler adapter
                                     |-- existing netlify/functions/*.cjs
                                     |-- existing validation/auth/store/handoff
                                     |
                                     +-- no CRM, outbound queue, approval or dispatch

The portable process:

- discovers every top-level CommonJS handler instead of maintaining a short
  hand-written function list;
- exposes every non-scheduled handler at both the legacy Netlify URL and the
  host-neutral /api/web alias;
- calls the existing handler export, preserving business validation,
  consent, idempotency, rate limiting, auth, logging, persistence and inbound
  transport in their current owners;
- keeps the scheduled-only handler off the public HTTP router and invokes it
  through the portable scheduler command;
- serves no static files. The _site/ artifact remains independently deployable.

No SmartLic surface, public runtime, brand, CTA or URL is introduced. No CRM,
outbound queue, approval, commercial cadence, dispatch or outcome ownership is
moved from Warmbly or Governance.

## Authority and market-capture evidence

Visitor job: submit a CONFENGE request, first-party measurement event,
correction, nurture consent or allowed offer/ops request without depending on a
Netlify Functions execution environment.

Acquisition/conversion hypothesis: retaining every current URL while replacing
only the execution transport removes a hosting lock-in failure mode without
changing conversion copy, forms, attribution or terminal actions.

Data owner and contract:

- web-cfg owns public capture, minimum persistence and inbound transport;
- extra-cli remains owner of canonical facts, identity and provenance;
- Warmbly remains owner of action, cadence, pipeline and outcomes;
- Governance remains owner of internal intervention and infrastructure;
- source remains CONFENGE_WEB and this adapter adds no analytics payload.

Affected decisions: ADR-STRAT-002 remains the canonical-surface decision.
RUNTIME-AUTHORITY records production as nginx/Netcup (`confenge-nginx-node/v2`).

If repeated 100 times, new compatible handlers are discovered and routed by the
same adapter and the same gates. This improves the system instead of creating
100 per-function wrappers.

## Automatic inventory

Generate or validate the inventory from tracked consumers:

    npm run runtime:inventory
    node runtime/inventory.mjs --check

The scanner reads every file below netlify/functions, loads every top-level
handler, finds legacy/canonical route references and direct module consumers,
then classifies frontend, workflow/schedule, probe/test and ops usage.

Integrated inventory: 36 files, comprising 14 function entrypoints, 21 support
libraries and one bundled data file.

Function entrypoints:

| Function | Automatically observed use | Portable contract | Disposition |
|---|---|---|---|
| asaas-webhook | external/ops production callback documentation and tests | both HTTP aliases | operational |
| asaas-webhook-sandbox | sandbox probes/tests | both HTTP aliases | test or legacy only |
| collect | frontend analytics, ops and tests | both HTTP aliases | public runtime |
| conversion-intake | frontend pilot alias | both HTTP aliases | public runtime |
| correction | public correction form and tests | both HTTP aliases | public runtime |
| lead | frontend, scheduled probes, ops and tests | both HTTP aliases | public runtime |
| market-answer-intake | generated frontend journey and conversion tests | both HTTP aliases | public runtime |
| nurture | public page, scheduled workflow, ops and tests | both HTTP aliases | public runtime |
| offer-checkout | ops/evidence/tests; public checkout remains disabled | both HTTP aliases | operational, flag-off |
| offer-checkout-sandbox | sandbox probes/tests | both HTTP aliases | test or legacy only |
| offer-eligibility | pilot frontend | both HTTP aliases | public runtime |
| offer-terms-accept | tests/documentation, no current frontend caller | both HTTP aliases | test or legacy only |
| ops | ops page, workflows, probes and tests | both HTTP aliases | authenticated operational runtime |
| search-observation-tick | Netlify schedule in netlify.toml | scheduler command only | scheduled |

All files under netlify/functions:

    netlify/functions/asaas-webhook-sandbox.cjs
    netlify/functions/asaas-webhook.cjs
    netlify/functions/collect.cjs
    netlify/functions/conversion-intake.cjs
    netlify/functions/correction.cjs
    netlify/functions/data/gsc-insights.json
    netlify/functions/lead.cjs
    netlify/functions/lib/analytics-agg.cjs
    netlify/functions/lib/commercial-event.cjs
    netlify/functions/lib/correction-core.cjs
    netlify/functions/lib/event-contract.cjs
    netlify/functions/lib/event-registry.json
    netlify/functions/lib/gsc-history.cjs
    netlify/functions/lib/inbound-backlog-policy.cjs
    netlify/functions/lib/inbound-handoff.cjs
    netlify/functions/lib/lead-core.cjs
    netlify/functions/lib/lead-delivery.cjs
    netlify/functions/lib/lead-rate-limit.cjs
    netlify/functions/lib/lead-stages.cjs
    netlify/functions/lib/lead-store.cjs
    netlify/functions/lib/nurture-core.cjs
    netlify/functions/lib/nurture-rate-limit.cjs
    netlify/functions/lib/radar-params.cjs
    netlify/functions/lib/record-kind.cjs
    netlify/functions/lib/search-observation.cjs
    netlify/functions/lib/source-to-service.cjs
    netlify/functions/market-answer-intake.cjs
    netlify/functions/nurture.cjs
    netlify/functions/offer-checkout-sandbox.cjs
    netlify/functions/offer-checkout.cjs
    netlify/functions/offer-eligibility.cjs
    netlify/functions/offer-terms-accept.cjs
    netlify/functions/ops.cjs
    netlify/functions/search-observation-tick.cjs

## Route map and deprecation

For every non-scheduled function named NAME:

| Current route | Portable route | Status |
|---|---|---|
| /.netlify/functions/NAME | /.netlify/functions/NAME | compatibility alias, unchanged |
| /.netlify/functions/NAME | /api/web/NAME | host-neutral canonical alias |

The legacy alias is deprecated for new consumers but has no invented removal
date. It can be removed only after the automatic inventory reports zero
consumers and a separate edge/parity PR approves the URL-level decision.
No script.js or HTML route is changed in this PR.

search-observation-tick is intentionally absent from HTTP routing. The leftover
Netlify schedule declaration is not a production URL contract. Its portable
entrypoint is:

    node runtime/schedule.mjs search-observation-tick

## HTTP adapter contract

The adapter maps:

- method to event.httpMethod;
- the raw UTF-8 body to event.body with isBase64Encoded=false;
- the last query value to queryStringParameters and all values to
  multiValueQueryStringParameters;
- normalized request headers to event.headers;
- pathname, raw URL and raw query to their explicit event fields;
- a trusted client address to requestContext.identity.sourceIp and headers used
  by the existing clientIp helpers.

The default proxy policy trusts forwarded client headers only from loopback.
RUNTIME_TRUST_PROXY=none strips inbound Forwarded, X-Forwarded-For, X-Real-IP,
Client-IP and the Netlify client-IP compatibility header. Container networks can
add explicit IPv4 CIDRs with RUNTIME_TRUST_PROXY_CIDRS. Invalid CIDRs refuse
startup.

The transport enforces a global byte ceiling and valid JSON framing when the
media type is application/json or +json. This is an explicit transport guard;
semantic parsing and all business validation remain in each existing handler.

Handler status, relevant end-to-end headers, multi-value headers, cookies, body
and base64 responses are propagated. Hop-by-hop headers are not forwarded.
Exceptions and timeouts become bounded JSON errors without stack, body, query,
header, path value, token or secret logging.

## Health, readiness and identity

GET /healthz proves only that the process can answer. It does not claim storage,
Warmbly, Resend, Asaas or any other dependency is healthy.

GET /ready checks configuration and access to the host-owned storage
directories without traversing records or taking a writer lock. A missing or
unsafe storage layout returns 503 in production. Production startup validates
the record layout and lead idempotency indexes, then proves write access before
binding. Record access continues to reject corrupt data. Non-production may
bind while readiness is false to support diagnosis.

GET /runtime-identity and GET /.well-known/runtime-info.json return the same
public evidence:

- full release SHA;
- build timestamp;
- portable runtime version and Node version;
- selected storage backend name;
- public artifact and detached release-bundle SHA-256;
- storage contract and host architecture versions;
- environment and profile;
- runtime contract version.

It never returns environment keys, tokens, credentials, filesystem paths or PII.

Production startup requires:

- Node 22 for the Netcup production profile
- the exact full 40-character git release SHA;
- an explicit valid build timestamp;
- safe bind configuration;
- valid transport limits and JSON guard;
- exactly one storage backend: `filesystem` for Netcup production;
- absolute, pre-created, mode-0700 `CONFENGE_STORAGE_DIR` outside the release;
- the existing lead production policy to pass;
- OPS_TOKEN or REVOPS_TOKEN of at least 16 characters;
- NURTURE_TOKEN_SECRET of at least 32 characters;
- configured RESEND_API_KEY;
- all discovered handlers to load.

The existing lead production policy additionally requires origin and Turnstile
guards plus the private IP hash salt. The runtime calls that policy rather than
duplicating it.

## Recuperação de senha da Área do Cliente

O cliente acessa a conta com a senha atual e cadastra um e-mail de recuperação.
O endereço só se torna ativo depois de confirmado pelo link enviado. Ao
esquecer a senha, usa o mesmo e-mail no login para receber um link de uso
único, válido por 30 minutos. A redefinição revoga as sessões da conta cliente
e não altera a conta da Intranet. Sem e-mail previamente confirmado, a conta
existente ainda depende do procedimento de atendimento.

A origem Netcup usa a configuração transacional existente
`RESEND_API_KEY` e `RESEND_FROM`, com `ops@confenge.com.br` como remetente
padrão. Os links usam a origem canônica. E-mail confirmado, estado de
verificação e hashes de links ficam no SQLite persistente do portal.
O cadastro é aditivo. Voltar a um release anterior preserva a nova senha
porque a autenticação continua usando a mesma tabela de contas.

### Recuperar o acesso à Intranet

O usuário `admincfg` entra em `/portal-interno/`. A recuperação não usa
o formulário ou o e-mail de recuperação dos clientes. No host, um operador
autorizado roda, com o usuário do serviço e o Node do runtime:

```sh
node /opt/confenge-web/current/runtime/portal/issue-admin-reset.mjs /var/lib/confenge-web/portal
```

Compartilhe o link retornado somente com o responsável pela conta. O link
vence em 60 minutos, vale uma vez e substitui um link anterior. A senha
só muda quando o responsável escolhe uma nova na Intranet. A conclusão
ativa `admincfg` caso ainda não exista, revoga apenas as sessões
administrativas e usa a mesma tabela de credenciais legível no rollback.
A emissão e a conclusão são registradas sem guardar o link ou a senha.

## Clientes da Área do Cliente e arquivos no Google Drive

A Intranet (`/portal-interno/#clientes`) cadastra clientes sem novo deploy:
nome, usuário, e-mail e a pasta do Google Drive de cada cliente. O cadastro
envia um convite de uso único (7 dias) para o cliente criar a própria senha
em `/area-do-cliente/#convite=…`. Clientes, convites, sessões e o registro de
atividade ficam no SQLite persistente do portal (`$CONFENGE_STORAGE_DIR/portal`).

Cada cliente vê somente a pasta vinculada a ele e as subpastas dela. O
servidor confere, a cada listagem, prévia ou download, que o item pertence à
pasta do cliente, subindo a cadeia de pastas-pai no Drive. O cliente não recebe
acesso ao Drive: o portal lê as pastas com uma conta de serviço própria, com
escopo `drive.readonly`. Documentos, planilhas e apresentações do Google são
exportados (DOCX, XLSX, PPTX para baixar; PDF para visualizar). PDF, imagens e
texto abrem no navegador; os demais tipos só são baixados.

O administrador abre o portal de qualquer cliente pelo botão Ver portal
(`/area-do-cliente/?ver=<id>`), com a própria sessão da Intranet. Essa
visualização é somente leitura: o servidor recusa qualquer escrita
(`read_only_view`) e não marca mensagens como lidas. Visualizações, prévias e
downloads entram no registro de atividade do cliente.

Configuração única no servidor:

1. Crie uma conta de serviço no Google Cloud, ative a Google Drive API no
   projeto e gere uma chave JSON.
2. Grave a chave fora do release, por exemplo
   `/etc/confenge-web/portal-drive.json`, dono `root`, grupo `confenge-web`,
   modo `0640`.
3. Defina `PORTAL_DRIVE_CREDENTIALS_FILE` em `/etc/confenge-web/runtime.env`
   e reinicie `confenge-web-runtime`.
4. Compartilhe a pasta-mãe dos clientes no Drive com o e-mail da conta de
   serviço, como Leitor. A Intranet mostra esse e-mail e lista as subpastas
   para escolha no cadastro.

Sem a variável, o portal continua funcionando e a Intranet indica que o Drive
não está conectado. A primeira conta de cliente (EXTRA) é migrada
automaticamente, com senha, e-mail de recuperação, solicitações e documentos;
a tabela antiga de contas continua recebendo a senha dessa conta para que um
rollback ao release anterior preserve o acesso. Se a EXTRA já foi configurada,
mas ainda não entrou, os documentos importados ficam ligados à conta
pendente, que pode ser conferida na Intranet sem ativá-la.

## Environment variables

Portable process:

| Variable | Default | Meaning |
|---|---|---|
| RUNTIME_HOST | 127.0.0.1 | bind address |
| RUNTIME_PORT | 8787 locally; required in production | Netcup production contract requires 18100 |
| RUNTIME_PROFILE | local or portable-production | Netcup launcher fixes `netcup-production` |
| RUNTIME_RELEASE_SHA | local git SHA outside production | full release SHA; required in production |
| RUNTIME_BUILD_TIMESTAMP | process start outside production | ISO timestamp; required in production |
| RUNTIME_PUBLIC_ARTIFACT_HASH | empty outside production | exact `_site` SHA-256; derived from the immutable release manifest on Netcup |
| RUNTIME_RELEASE_BUNDLE_HASH | empty outside production | exact release tar SHA-256; derived from the immutable detached manifest on Netcup |
| RUNTIME_MAX_BODY_BYTES | 524288 | global transport ceiling |
| RUNTIME_REQUEST_TIMEOUT_MS | 30000 | request receive timeout |
| RUNTIME_HANDLER_TIMEOUT_MS | 25000 | handler response timeout. Market Radar uses a dedicated 57000 ms deadline for its bounded snapshot verification and query. |
| RUNTIME_HEADERS_TIMEOUT_MS | 10000 | header timeout |
| RUNTIME_KEEP_ALIVE_TIMEOUT_MS | 5000 | idle keep-alive timeout |
| RUNTIME_SHUTDOWN_GRACE_MS | 30000 | graceful drain ceiling |
| RUNTIME_TRUST_PROXY | loopback | loopback or none |
| RUNTIME_TRUST_PROXY_CIDRS | empty | explicit trusted IPv4 container CIDRs |
| RUNTIME_ALLOW_PUBLIC_BIND | empty | must be 1 for an intentional non-loopback production bind |
| RUNTIME_VALIDATE_JSON | 1 | must remain enabled in production |

Existing handler requirements used by portable production:

| Variable | Purpose |
|---|---|
| NODE_ENV=production | activates fail-closed profile |
| CONFENGE_STORAGE_BACKEND=filesystem | mandatory Netcup host-owned backend; memory and HTTP are refused |
| CONFENGE_STORAGE_DIR | absolute mode-0700 persistent root outside the immutable release |
| LEAD_REQUIRE_ORIGIN=1 | existing origin guard |
| LEAD_REQUIRE_TURNSTILE=1 | existing anti-abuse guard |
| TURNSTILE_SECRET_KEY | existing Turnstile server secret |
| IP_HASH_SALT | existing private hash salt, at least 32 characters |
| OPS_TOKEN or REVOPS_TOKEN | existing ops authorization |
| NURTURE_TOKEN_SECRET | existing sealed unsubscribe token secret |
| RESEND_API_KEY | existing lead/nurture delivery provider |

Optional business integrations keep their existing names and semantics,
including CONFENGE_INBOUND_WEBHOOK_URL, CONFENGE_INBOUND_WEBHOOK_SECRET,
CONFENGE_INBOUND_ALLOWED_HOSTS, notification settings, NURTURE_STORE_DIR,
RESEND_FROM, PORTAL_DRIVE_CREDENTIALS_FILE (path to the customer-portal
Drive service-account key) and the currently flag-off Asaas variables. See .env.example and
docs/ops/ENV-VARS.md. No environment value is copied into runtime identity or
adapter logs.

RUNTIME_FUNCTIONS_DIR exists only for non-production adapter/lifecycle tests.
Production refuses an override.

## Scheduled execution

Operational schedulers in production:

| Job | Executor | Notes |
|---|---|---|
| RevOps daily/weekly/nurture | GitHub Actions `revops-scheduled.yml` | Hits live HTTPS through nginx |
| search-observation-tick | portable `runtime/schedule.mjs` | Host timer stays gated by `schedule-cutover.json`; leftover Netlify schedule in `netlify.toml` is not the public plane |

    cd /opt/confenge-web/current
    /usr/bin/env node runtime/schedule.mjs search-observation-tick

Manual and scheduled execution use that same command and call the same shipped
handler. The command emits only status/aggregate metadata and exits nonzero when
the handler fails. The host timer and any leftover Netlify schedule must never
run concurrently; see `deploy/netcup/README.md`.

## Local commands without Netlify CLI

Use Node 24.12 or later within Node 24. Keep storage outside the repository:

    RUNTIME_LOCAL_STORE="$(mktemp -d)"
    chmod 700 "$RUNTIME_LOCAL_STORE"
    export NODE_ENV=development
    export CONFENGE_STORAGE_BACKEND=filesystem
    export CONFENGE_STORAGE_DIR="$RUNTIME_LOCAL_STORE"
    export LEAD_PROBE_SECRET="local-probe-secret-change-me"
    npm run runtime:start

In another terminal:

    curl -fsS http://127.0.0.1:8787/healthz
    curl -fsS http://127.0.0.1:8787/ready
    curl -fsS http://127.0.0.1:8787/runtime-identity
    node scripts/site/synthetic_lead_probe.mjs \
      http://127.0.0.1:8787 \
      local-probe-secret-change-me

Build and serve the static artifact separately:

    npm run build:site
    python3 -m http.server 8765 --bind 127.0.0.1 --directory _site

That Python server does not proxy dynamic URLs. For an integrated browser test,
use a local nginx with the routing contract below.

## nginx routing contract

The executable source is `runtime/contract.json`. Run
`npm run host-contract:render`; do not transcribe routes or ports. The generated
`runtime-upstream.generated.conf` fixes the production upstream at
127.0.0.1:18100, and `runtime-locations.generated.conf` proxies only the
discovered non-scheduled handler allowlist plus health/readiness/identity. The
schedule cannot be reached through the HTTP wildcard because no wildcard is
generated. X-Forwarded-For is replaced with the nginx-observed address.

## Tests and parity evidence

    npm run test:runtime
    npm run runtime:inventory -- --check
    npm test

The Node built-in test suite proves:

- all 14 entrypoints load, with current consumers classified automatically;
- all 13 HTTP handlers execute through both aliases;
- direct handler versus portable HTTP parity for status, semantically relevant
  headers and normalized body using fixtures derived from the existing lead,
  analytics, conversion, correction and offer tests;
- scheduled handler direct versus portable scheduler parity;
- explicit method, raw body, query, headers and trusted/untrusted client-IP
  semantics;
- 404, 413 and malformed JSON behavior;
- bounded handler timeout behavior while the underlying invocation remains
  tracked for shutdown;
- production startup refusal with missing critical configuration;
- secret-free runtime identity and request logs;
- real SIGTERM drain of an in-flight request before process exit, plus nonzero
  forced exit when the configured grace period is exhausted.

The parity exception is nominal and intentional: search-observation-tick has no
HTTP path. It is compared through direct handler and portable schedule-command
paths.

## Risks, rollback and the leftover Netlify preview surface

Risks:

- host-owned filesystem corruption or unsafe permissions deliberately take
  readiness down instead of falling back to memory;
- activating the host timer before proving the leftover Netlify schedule is
  disabled would duplicate search-observation work;
- optional checkout/webhook routes retain their existing flag/auth contracts and
  must not be enabled merely because they are portable;
- handler work cannot be forcibly cancelled safely after an HTTP timeout; it is
  tracked and drained during graceful shutdown until the configured deadline.

Production rollback: `/opt/confenge-web/bin/rollback <FULL_SHA>` as documented
in `docs/ops/ROLLBACK.md`. Never blanket-redirect dynamic or legacy URLs to
the home page.

What remains of the Netlify tree after production moved to this host:

- `netlify/functions` source, executed by this portable process;
- leftover hostname `confenge.netlify.app` (not canonical);
- leftover scheduled-function declaration in `netlify.toml` until an authorized
  schedule cutover proves it disabled;
- `_headers` and `_redirects` as renderer inputs; the Netcup release consumes
  their generated nginx snippets;
- `netlify-blobs` adapter only as a non-production fallback, not the live store.

## Integrated release touchpoints

The runtime, host-owned storage, generated host contract and atomic Netcup
release are bound by versioned contracts and the same full SHA/hashes. The
release includes `_site/`, runtime, handler closure, generated nginx snippets,
systemd templates and stage/verify/promote/rollback controls. Packaging does
not alter DNS, enable schedules, checkout or money.
