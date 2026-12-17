# Tratamento operacional do lead

## Entrada

1. Formulário → `POST /api/web/lead` no runtime portátil Netcup/nginx (`/.netlify/functions/lead` é alias compatível) → persistência filesystem host-owned (`/var/lib/confenge-web`) → `lead_id` / `receipt_id`
2. Outbox inbound `PENDING` e POST `confenge.inbound.v1` para Warmbly (HMAC server-side). Warmbly fora **não** falha a captura.
3. Entrega pós-persist, em paralelo e com orçamento único por canal (`LEAD_DELIVERY_TIMEOUT_MS`, default 5 s): e-mail Resend para `LEAD_NOTIFY_EMAIL` e, quando configurados, `OPS_WEBHOOK_URL` / `NTFY_URL`. Em produção (2026-09-18) só o e-mail está configurado: `delivery.notify` é sempre `skipped` e o e-mail é o único alerta de lead real.
4. Clique WhatsApp / mailto (sem persistência automática — conversão distinta)

Handoff Warmbly: [WARMBLY-INBOUND.md](./WARMBLY-INBOUND.md). Não usar `OPS_WEBHOOK_URL` como destino inbound.

Money-asset ops chain (auth, no PII): `asset_view` → `contract_analyzed` → `cta_view` → `cta_click` → `lead_persisted` (legacy alias `lead_created`) → handoff `delivered`/`blocked` (plus pending/retryable/skipped/dead). Query `ops?action=inbound_handoff` or `analytics_summary`. Unset inbound URL/secret skips handoff and does not fail capture.

Published inspection (read-only, GET-only, no credential, never creates a lead): `npm run probe:money-asset:prod`. Authenticated synthetic capture/transport proof is `npm run probe:lead:prod` (`LEAD_PROBE_SECRET` required). Its default remains no e-mail. The separately authorized inbox proof requires the per-run opt-in `PROBE_VERIFY_EMAIL=1`, `OPS_TOKEN` and `EXPECTED_SHA` equal to the full served release SHA; it never changes the synthetic classification or commercial metrics.

## Estados

| Status | Significado |
| --- | --- |
| `persisted` | Gravado; notify/email ainda não OK |
| `persisted_notified` | Gravado e pelo menos um canal de notificação OK |
| `suppressed` | Honeypot (não é lead real) |

Handoff (campo `handoff.status`, independente do status de captura): `PENDING` → `DELIVERED` / `RETRYABLE` / `DEAD` / `BLOCKED` / `SKIPPED`.

Closed-loop measurement (raw lead is not a qualified opportunity): [CLOSED-LOOP.md](../revops/CLOSED-LOOP.md).

## Operação nativa sem Warmbly

Em uma release que já suporta operação nativa, troque a URL e o segredo
Warmbly no EnvironmentFile pela flag abaixo. Faça a ativação sob supervisão
com o EnvironmentFile anterior disponível para reversão. Aguarde a validação
de armazenamento e o `/ready` antes de decidir por outro reinício.
Os formulários continuam persistindo. A fila de referência é a aba
**Leads reais** de [Ops](https://confenge.com.br/ops/), ou a API autenticada
`GET /api/web/ops?action=leads&kind=real`. Concilie pedidos antigos nessa
fila e nos canais diretos. Não faça replay automático do histórico.

## Aviso de pedido sem Warmbly (16/12/2026)

O Warmbly está desativado. Em produção, `CONFENGE_INBOUND_WEBHOOK_URL`,
`CONFENGE_INBOUND_WEBHOOK_SECRET` e `CONFENGE_INBOUND_ALLOWED_HOSTS` ficam
vazios e `CONFENGE_INBOUND_RETIRED=1`: a transferência nasce `SKIPPED`
(`not_configured`), não há tentativa que termine em `DEAD`, e a prontidão do
runtime passa a exigir só o aviso por e-mail (`LEAD_NOTIFY_EMAIL` na
`@confenge.com.br` e `RESEND_API_KEY`). Sem a marcação explícita, URL vazia
continua reprovando a prontidão. O aviso de pedido é o e-mail Resend para
`LEAD_NOTIFY_EMAIL`, com cópia para os endereços de `LEAD_NOTIFY_CC` (no máximo
dois, inválidos e repetidos descartados). Fora do modo nativo, o aviso leva
nome, contato, dados da casa e mensagem, e o `Reply-To` é o e-mail do cliente.

Prova do aviso, no servidor, sem gravar pedido nem métrica:

```bash
sudo bash -c 'set -a; . /etc/confenge-web/runtime.env; set +a; node /opt/confenge-web/current/netlify/functions/lib/lead-alert-test.cjs --send'
```

Ele envia o modelo de projeto residencial com assunto `[TESTE DO AVISO]` e um
solicitante fictício. Rode como root: o `runtime.env` só é legível pelo root
(como `confenge-deploy` o comando responde `resend_not_configured` e não envia).
Sem `--send`, só mostra destinatários mascarados e assunto. Depois confira a caixa de entrada e o spam de cada destinatário.

Com `LEAD_NATIVE_OPS_EMAIL=1`, sem URL Warmbly e com
`LEAD_NOTIFY_EMAIL` configurado para uma caixa única `@confenge.com.br`,
o formulário público emite um aviso por Resend para cada novo pedido real
com consentimento, depois de gravá-lo. A configuração também cobre o
formulário adaptativo quando autorizado. Não muda as regras de admissão
nem libera um fluxo retido pela Governança. O aviso só leva o protocolo opaco
e o link da fila. Não leva os campos do visitante nem `Reply-To`. Não envia
para o visitante, não altera cadência ou classificação. Probes, contatos
sintéticos e registros anteriores à ativação ficam fora do novo modo. Falha
no e-mail não reverte a captura. A conciliação existente reaproveita o mesmo
corpo e a mesma chave de idempotência. Não faça replay do histórico.
Sem Warmbly, o runtime exige a configuração nativa completa. Se precisar
reverter para uma release anterior a este modo, restaure a configuração
anterior primeiro. Remover só a flag não permite reiniciar o runtime.

## Rotina de atendimento com Warmbly (registro 2026-09-18)

Enquanto não houver segundo canal push, o atendimento de um lead real tem três
peças, nesta ordem:

1. **Alerta** = e-mail Resend (`From: LEAD_FROM_EMAIL`, `To: LEAD_NOTIFY_EMAIL`,
   assunto `Lead CONFENGE [jornada] estágio · <lead_id>`). Só sai para
   `record_kind=real`; sintético/QA/probe é `delivery.email=skipped`. A prova
   de inbox autorizada usa o canal separado `delivery.qa_email`, descrito
   abaixo, sem modificar essa regra. Depende do domínio
   `confenge.com.br` estar `verified` no Resend (ver
   [EXTERNAL-ACTIONS.md](./EXTERNAL-ACTIONS.md) §2/§3: até 2026-09-18 ele estava
   `failed` e nenhum e-mail de lead real havia saído do host). Um e-mail perdido
   é um lead sem alerta: por isso existe o passo 3.
2. **Fila** = INBOUND NOW do Warmbly (`GET /confenge/inbound`, sessão de
   operador, loopback no host via túnel ssh; runbook `netcup-ops.md` do Warmbly, no host). O
   Warmbly não notifica ninguém: é um "human queue card" que nunca despacha.
   Linhas com `record_kind` sintético ficam fora da fila (skip calculado na
   leitura, `include_synthetic=1` para vê-las).
3. **Checagem diária** = `GET ops?action=leads&kind=real` (Bearer `OPS_TOKEN`)
   e o campo `sla_breaches` (`needs_contact` após `LEAD_SLA_HOURS`, default
   4 h). Nenhum consumidor envia esse alerta; a checagem é humana.

Os novos pedidos reais de Projetos prontos usam o assunto
`Novo pedido de projeto residencial · CONFENGE · <lead_id>`. O corpo contém
o protocolo e o link para a aba autenticada de qualificação. O registro fixa
o modelo na captura para que as retentativas retomem a mesma mensagem.

Opcional (decisão do fundador): configurar `OPS_WEBHOOK_URL` com
`OPS_WEBHOOK_ALLOWED_HOSTS` (allowlist obrigatória em produção, o body carrega
contato) para um canal push. Não usar o inbound do Warmbly como esse canal.

## Consulta por `lead_id` (evidência sem PII)

Protocolo para confirmar um recibo ponta a ponta. Gravar apenas ids, status e
timestamps; nunca imprimir chaves, `to`, e-mail, telefone ou mensagem.

1. Registro durável (host ou público, Bearer `OPS_TOKEN`; sem `pii=1`):
   `GET /.netlify/functions/ops?action=lead&id=<lead_id>` → `status`,
   `record_kind`, `handoff`, `needs_contact`. A mensagem vira `[present]`.
2. Handoff e entrega: `GET ops?action=inbound_handoff&lead_id=<lead_id>` →
   `handoff.{status,attempts,delivered_at,downstream}` e
   `delivery.{notify_status,email_status,qa_email_status,qa_email_provider_id}`.
3. Correlação com o Resend: o store guarda `delivery.email.provider_id` (id da
   mensagem) e `delivery.email.http`; com `pii=1` (somente no shell do host)
   `ops?action=lead&id=…&pii=1` devolve `delivery` inteiro. No host,
   `GET https://api.resend.com/emails/<provider_id>` com a chave do
   `runtime.env`, ou `GET /emails` filtrando `subject` pelo `lead_id`
   (registros anteriores a esta versão não têm `provider_id`). Um `reason`
   `timeout` significa que o Resend não respondeu dentro do orçamento; o
   e-mail pode ter saído mesmo assim — conferir no Resend antes de reenviar.
4. Warmbly (postgres loopback no host): `select lead_id, status,
   suppress_reason, raw_payload->>'record_kind', warmbly_ingested_at,
   commercial_action_id, dedupe_of_lead_id from outreach_inbound_leads where
   lead_id='<lead_id>'` — nunca selecionar `lead_email`, `lead_phone` ou
   `message`. Depois `GET /confenge/inbound` via túnel para confirmar presença
   na fila.

### Verificação controlada de inbox

O ramo QA só é aceito quando todas as condições valem na mesma requisição:

- header de probe válido por comparação constante com `LEAD_PROBE_SECRET`;
- opt-in do script `PROBE_VERIFY_EMAIL=1`, convertido no header interno
  `X-Confenge-QA-Email: 1`;
- prova adicional do `OPS_TOKEN`, comparada em tempo constante no servidor;
- `EXPECTED_SHA` completo igual ao build público e ao `RUNTIME_RELEASE_SHA`
  (ou `COMMIT_REF` legado) do processo;
- registro forçado como `synthetic`, `synthetic_probe_authenticated=true` e
  `next_action=exclude_from_commercial`;
- safety gate Warmbly `READY`, `auto_send_off=true` antes do POST, seguido de
  recibo durável `handoff.status=DELIVERED` antes do e-mail.

O destinatário não vem da requisição: é sempre `LEAD_NOTIFY_EMAIL`, e qualquer
header de override é recusado. O assunto único é
`[TESTE CONTROLADO] CONFENGE <lead_id>`; o corpo tem somente o identificador
opaco e o SHA da release. `delivery.qa_email` guarda status, uma tentativa,
`Idempotency-Key: qa-email/<lead_id>`, HTTP e `provider_id` sanitizado. O
segundo POST com a mesma chave devolve o recibo idempotente e não reenvia. Esse
campo não é lido por `drain_inbound` nem por `reconcileEmailDeliveries`; erros
ou timeouts exigem inspeção manual no provedor pelo assunto antes de nova ação.
Uma execução interrompida recupera o recibo com a mesma chave por até 23 h,
margem conservadora dentro da janela de 24 h do provedor. Depois disso, o estado
passa a `manual_reconcile` e nenhuma chamada de envio é feita automaticamente.

## Comportamento conhecido: reenvio e duplicação

- Mesma aba: a chave `fe-<uuid>` fica em `sessionStorage` por
  página/asset/cta até o sucesso. Reenviar após timeout devolve o **mesmo
  recibo** (200 `idempotent`), inclusive sem novo token Turnstile: o servidor
  consulta antes do siteverify somente chaves explícitas com a forma emitida
  pelo próprio front (`fe-`/`triage-` + uuid ou fallback aleatório;
  `CLIENT_REPLAY_KEY` em `netlify/functions/lead.cjs`) e responde só a
  projeção pública já entregue àquele cliente. Sem chave explícita, ou com
  chave de outra forma (probe, harness, timestamp), a consulta continua atrás
  do Turnstile (evita oráculo de existência com chave derivável).
- Nova aba, navegação privada ou `sessionStorage` bloqueado: chave nova →
  **novo registro e novo e-mail**. A deduplicação por identidade acontece só no
  Warmbly (`dedupe_of_lead_id`); no `web-cfg` os dois recibos são válidos.
- Turnstile: o token é de uso único. Após timeout, 403 ou 429 o front chama
  `turnstile.reset()` quando o widget existe; o reenvio recebe token novo.
- Entrega: um Resend pendurado (cabeçalhos ou corpo) custa no máximo
  `LEAD_DELIVERY_TIMEOUT_MS` (5 s); o registro fica `persisted` com
  `delivery.email.status=error`, `reason=timeout` (ou `timeout_after_http` +
  `http`) e sem `provider_id`. Verificar no Resend antes de qualquer reenvio
  manual.
- Superado em 2026-09-18 (A07, mantido como histórico): pior caso somado do
  POST (siteverify 5 s + handoff Warmbly 8 s + entrega 5 s + store) ≈ 18 s,
  **acima** dos 15 s do navegador; com `intent_kind` o web-intent somava mais
  8 s em série (≈ 26 s).
- Desde 2026-09-18 o handoff Warmbly (e o web-intent) e os canais de entrega
  correm em paralelo depois do persist; a escrita do estado de entrega só
  acontece depois que ambos terminam (nenhuma escrita concorrente no store).
  Medido (teste, store em memória, orçamentos escalados 400/250 ms): o passo
  pós-persist custa o maior orçamento, não a soma — 402 ms contra 653 ms do
  código em série (`handoff_and_delivery_concurrent_within_max_budget` em
  `scripts/site/test_lead_function.mjs`). Calculado, não medido, para
  produção: siteverify 5 s + consulta de idempotência de lead novo
  (`lead.cjs`, 4 tentativas com esperas 0,1+0,2+0,3 s ≈ 0,6 s, mais as
  leituras do backend) + max(handoff 8 s, entrega 5 s) + persist/read-back/
  update do store ≈ 14 s, abaixo dos 15 s do navegador; a folga depende da
  latência real do backend e não é garantida.
- E-mail com `Idempotency-Key: lead-email/<lead_id>` (Resend, ≤ 256 chars,
  retido 24 h; corpo determinístico a partir do registro). A chave usada fica
  em `delivery.email.idempotency_key`. Mesma chave + mesmo corpo → mesmo
  `provider_id` sem novo envio; mesma chave + corpo diferente (p.ex.
  `LEAD_NOTIFY_EMAIL` alterado dentro de 24 h) → 409 e
  `reason=payload_mismatch`; duas requisições simultâneas → 409 e
  `reason=concurrent_idempotent` (retentado mais tarde).
- A verificação QA, quando explicitamente autorizada, ocorre somente no probe
  autenticado: handoff e canais comuns continuam paralelos; depois do recibo
  `DELIVERED`, o canal `qa_email` usa o mesmo orçamento
  `LEAD_DELIVERY_TIMEOUT_MS`. Esse custo serial existe apenas nessa execução
  operacional e não altera o prazo do formulário humano. Replays simultâneos
  compartilham uma única chamada no processo e disputam no store um lease
  durável igual ao orçamento configurado do canal mais 5 s entre processos
  (até 35 s). O estado é atualizado sob a trava do store,
  e um retorno tardio não pode rebaixar um recibo `ok`. Adaptadores sem
  atualização atômica recusam o ramo QA antes da chamada ao provedor.
- Reenvio do e-mail: consumidor `POST ops?action=drain_inbound` (diário via
  `.github/workflows/revops-scheduled.yml` → `scripts/revops/scheduled_daily.mjs`).
  Reenvia, com a MESMA chave, registros `record_kind=real` com
  `delivery.email.status` em `{error, pending}` (pending = processo caiu entre
  persist e entrega), `attempts < 3` e `received_at` dentro de 24 h. Um
  timeout que na verdade enviou converge para o `provider_id` original, não
  para um segundo e-mail. Fora da janela, tentativas esgotadas ou
  `payload_mismatch` só contam em `email_reconcile_required` (com
  `email_retry.reconcile_reasons`), nunca reenvio cego: conferir no Resend
  pelo `lead_id` no assunto antes de qualquer reenvio manual.
- Limites explícitos: janela de 24 h (a do provedor); não há exactly-once —
  o store não tem compare-and-set, dois drains simultâneos são deduplicados
  pelo provedor (mesmo id ou 409), a marca `retry_in_flight_at` (2 min) só
  reduz a corrida; `timeout ≠ não enviado`. O drain nunca devolve nem registra
  e-mail, telefone ou mensagem.

## Limite de autoridade

`web-cfg` registra somente persist/receipt e o estado técnico do handoff. Qualificação, prioridade comercial, proposta, ganho/perda, SLA comercial e next action pertencem ao Warmbly. O relatório fechado consome apenas observações Warmbly explícitas, read-only e sem PII; clique, mensagem ou lead persistido nunca afirmam `qualified`.

## Fluxo

`web-cfg`: entrada → persist/receipt → handoff `CONFENGE_WEB`

`warmbly`: qualificação → next action → proposta → ganho/perdido → observação agregada read-only

## Recuperação e privacidade

O export do store filesystem (`npm run revops:export-leads` / `docs/ops/LEAD-EXPORT-RUNBOOK.md`) serve recuperação, DSAR e auditoria do receipt, não um CRM paralelo. Rollback de release não apaga o store host-owned. Outcomes não são escritos de volta em `web-cfg`.

## Eliminação de teste

Leads sintéticos com nome prefixo `TESTE-INBOUND` ou e-mail `@example.com` devem ser eliminados após E2E (pedido ao store ou script admin interno — não expor delete público).
