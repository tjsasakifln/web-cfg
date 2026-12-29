const SHARE_SOURCES = ['confenge_share', 'whatsapp', 'linkedin'];
const RESULTS = ['ready', 'failed', 'left', 'edited', 'exported'];
// Finite categories only: never the message, the file name or its content.
export const FAILURE_REASONS = Object.freeze(['empty', 'too_large', 'old_version', 'new_version', 'damaged', 'compressed',
  'other_format', 'unrecognized', 'read_error', 'example_unavailable', 'engine_start', 'engine_timeout', 'engine_open', 'engine_state']);
function durationBand(elapsed) {
  if (elapsed < 2000) return 'under-2s';
  if (elapsed < 8000) return 'under-8s';
  if (elapsed < 30000) return 'under-30s';
  return elapsed < 90000 ? 'under-90s' : '90s-or-more';
}

function sizeBand(size) {
  if (!Number.isFinite(size) || size <= 0) return 'none';
  if (size <= 1024 ** 2) return 'up-to-1-mib';
  if (size <= 10 * 1024 ** 2) return 'up-to-10-mib';
  return 'over-10-mib';
}

export function createToolMetrics(toolId) {
  const query = new URLSearchParams(location.search);
  const shared = query.getAll('utm_medium').join(',') === 'referral'
    && query.getAll('utm_campaign').join(',') === 'ferramentas'
    && SHARE_SOURCES.includes(query.getAll('utm_source').join(','));
  const entry = shared ? 'share' : 'other';
  const device = matchMedia('(max-width: 660px)').matches ? 'compact' : 'wide';
  const emit = (step, details = {}) => {
    try {
      window.confengeTrack?.('tool_workflow_step', {
        tool_id: toolId, step, entry, device, ...details,
      });
    } catch {
      // Measurement must never delay an editor action or a local download.
    }
  };
  emit('view');
  let active;
  return {
    start(format, input, size) {
      const details = { format, input, size_band: sizeBand(size) };
      const started = performance.now();
      const observed = new Set();
      emit('started', details);
      active = {
        finish(step, reason) {
          if (!RESULTS.includes(step) || observed.has(step)) return;
          observed.add(step);
          if (step === 'ready' || step === 'failed' || step === 'left') {
            emit(step, {
              ...details,
              duration_band: durationBand(performance.now() - started),
              ...(step === 'failed' && FAILURE_REASONS.includes(reason) ? { failure_reason: reason } : {}),
            });
          } else {
            emit(step, details);
          }
        },
      };
      return active;
    },
    finish(step, reason) {
      active?.finish(step, reason);
    },
  };
}
