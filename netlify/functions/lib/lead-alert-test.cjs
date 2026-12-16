#!/usr/bin/env node
/**
 * Operator proof of the request alert, run on the host with the runtime env:
 *
 *   sudo -u confenge-deploy bash -c 'set -a; . /etc/confenge-web/runtime.env; set +a; \
 *     node /opt/confenge-web/current/netlify/functions/lib/lead-alert-test.cjs --send'
 *
 * It sends the exact residential-request template that a real request
 * receives (same sender, recipients, reply-to and body layout), with the
 * subject marked "[TESTE DO AVISO]" and an obviously fictitious requester.
 * Nothing is persisted: no lead record, no metric, no commercial queue.
 * Without --send it only prints what would be sent (recipients masked).
 * Lives under lib/ so the runtime never exposes it as an HTTP function.
 */
const {
  READY_PROJECT_OPS_TEMPLATE,
  buildLeadAlertEmail,
} = require("./lead-delivery.cjs");

const TEST_SUBJECT_PREFIX = "[TESTE DO AVISO] ";

function maskAddress(address) {
  const [user, domain] = String(address).split("@");
  if (!domain) return "***";
  return `${user.slice(0, 2)}***@${domain}`;
}

function testRecord(now = new Date()) {
  const stamp = now.toISOString().replace(/[-:]/g, "").replace(/\.\d+Z$/, "Z");
  return {
    lead_id: `teste-aviso-${stamp}`,
    received_at: now.toISOString(),
    record_kind: "synthetic",
    ops_alert_template: READY_PROJECT_OPS_TEMPLATE,
    nome: "Teste do aviso (não é cliente)",
    telefone: "",
    email: "leads@confenge.com.br",
    landing_page: "/projetos-prontos/",
    mensagem: "Mensagem de teste do aviso de pedido. Nenhuma ação comercial.",
    project_interest: {
      kind: "custom",
      city: "Florianópolis",
      uf: "SC",
      lot_width_m: "12",
      lot_depth_m: "30",
      lot_status: "owned",
      bedrooms: "3",
      build_when: "0_6m",
    },
  };
}

function buildTestAlert(env = process.env, now = new Date()) {
  const record = testRecord(now);
  const alert = buildLeadAlertEmail(record, { env });
  return {
    record,
    payload: {
      from: env.LEAD_FROM_EMAIL || "CONFENGE Leads <leads@confenge.com.br>",
      to: alert.to,
      reply_to: alert.reply_to,
      subject: (TEST_SUBJECT_PREFIX + alert.subject).slice(0, 160),
      text: alert.text,
    },
  };
}

async function main(argv = process.argv.slice(2), env = process.env) {
  const send = argv.includes("--send");
  const { record, payload } = buildTestAlert(env);
  const summary = {
    lead_id: record.lead_id,
    subject: payload.subject,
    recipients: payload.to.map(maskAddress),
    reply_to: payload.reply_to ? maskAddress(payload.reply_to) : null,
  };
  if (!send) {
    console.log(JSON.stringify({ mode: "dry_run", ...summary }, null, 2));
    return 0;
  }
  const apiKey = String(env.RESEND_API_KEY || "").trim();
  if (!apiKey) {
    console.error(JSON.stringify({ mode: "send", ok: false, reason: "resend_not_configured" }));
    return 2;
  }
  const res = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${apiKey}`,
      "Content-Type": "application/json",
      "Idempotency-Key": `lead-alert-test/${record.lead_id}`,
    },
    body: JSON.stringify(payload),
  });
  const data = await res.json().catch(() => ({}));
  const providerId = typeof data.id === "string" ? data.id.slice(0, 64) : null;
  console.log(JSON.stringify({ mode: "send", ok: res.ok, http: res.status, provider_id: providerId, ...summary }, null, 2));
  return res.ok ? 0 : 1;
}

if (require.main === module) {
  main().then((code) => process.exit(code), (err) => {
    console.error(JSON.stringify({ ok: false, reason: String(err && err.message || err).slice(0, 120) }));
    process.exit(1);
  });
}

module.exports = { TEST_SUBJECT_PREFIX, buildTestAlert, main, maskAddress };
