const { readFileSync } = require('node:fs');
const path = require('node:path');

const ETP_TOOL = 'gerador-etp';
const ETP_FORMAT = 'bundle';
const ETP_MAX_BODY = 100 * 1024;
const ETP_MAX_VARIABLE_CENTS = 85;
const ETP_OPERATIONS = Object.freeze(['etp-interview', 'etp-prepare', 'etp-generate', 'etp-result', 'etp-recent', 'etp-requote', 'etp-confirm']);
// Small authenticated calls that carry only a request ID and, for confirmation, a signed quote.
const ETP_SMALL_OPERATIONS = Object.freeze(['etp-result', 'etp-recent', 'etp-requote', 'etp-confirm']);
const ETP_STATES = 'etpJobs';
const ETP_EXPORT_READY = 'staged';
const retentionMs = 24 * 60 * 60 * 1000;

// The release promotion delivers the key used by the contract news to protected host storage. A value in
// the runtime environment takes precedence. Read per request, so a rotated key needs no restart.
function providerKey(env) {
  if (env.ANTHROPIC_API_KEY) return String(env.ANTHROPIC_API_KEY);
  if (!env.CONFENGE_STORAGE_DIR) return '';
  try { return readFileSync(path.join(env.CONFENGE_STORAGE_DIR, 'etp', 'anthropic-key'), 'utf8').trim(); } catch { return ''; }
}

function etpSettings(env, cfg) {
  const cents = String(env.CONFENGE_ETP_MONTHLY_BUDGET_USD_CENTS ?? '');
  const budgetMicros = /^\d{1,6}$/.test(cents) ? Number(cents) * 10000 : NaN;
  const requested = env.CONFENGE_ETP_ENABLED === '1';
  const key = requested ? providerKey(env) : '';
  const enabled = cfg.mode !== 'off' && cfg.sharedExportsEnabled === true && !cfg.exportsPaused && requested && /^sk-ant-[A-Za-z0-9_-]{20,240}$/.test(key) &&
    Number.isSafeInteger(budgetMicros) && budgetMicros >= 100000 && budgetMicros <= 200000000 &&
    // Live needs an active deletion path for etpJobs: the confenge-tools-etp-purge timer or a Firestore TTL policy.
    (cfg.mode !== 'live' || env.CONFENGE_ETP_RETENTION_READY === '1');
  return { enabled, key, budgetMicros };
}
module.exports = { ETP_TOOL, ETP_FORMAT, ETP_MAX_BODY, ETP_MAX_VARIABLE_CENTS, ETP_OPERATIONS, ETP_SMALL_OPERATIONS, ETP_STATES, ETP_EXPORT_READY, retentionMs, etpSettings };
