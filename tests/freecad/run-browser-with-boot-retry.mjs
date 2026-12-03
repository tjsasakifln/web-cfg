import { spawnSync } from 'node:child_process';
import { copyFileSync, readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

export function browserBootWasUnresponsive(report, startedAt) {
  return report?.status === 'failed'
    && Date.parse(report.updatedAt) >= startedAt
    && report.failedPhase === 'boot:wait-ready'
    && /^TimeoutError: Waiting failed: 300000ms exceeded\b/.test(report.failure ?? '')
    && report.state === null
    && report.nativeLog === 'unavailable'
    && ['page-state', 'native-log'].every(action => report.diagnosticErrors?.some(entry =>
      entry.action === action && entry.error?.includes(`Diagnostic ${action} exceeded 5000 ms.`)));
}

function qualify() {
  const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
  const reportPath = resolve(root, 'build/reports/freecad/browser.json');
  const run = () => spawnSync(process.execPath, ['tests/freecad-browser.mjs'], { cwd: root, stdio: 'inherit' });
  const startedAt = Date.now();
  const first = run();
  if (first.error) throw first.error;
  if (first.status !== 1) return first.status ?? 1;

  let report;
  try { report = JSON.parse(readFileSync(reportPath, 'utf8')); }
  catch { return first.status; }
  if (!browserBootWasUnresponsive(report, startedAt)) return first.status;

  // A stalled Chromium process cannot report an application result. Preserve
  // its evidence and run the same complete gate once in a fresh process/profile.
  copyFileSync(reportPath, resolve(dirname(reportPath), 'browser-first-boot-timeout.json'));
  console.warn('FreeCAD qualification: Chromium was unresponsive at boot; repeating the full gate once.');
  const second = run();
  if (second.error) throw second.error;
  return second.status ?? 1;
}

if (process.argv[1] && pathToFileURL(resolve(process.argv[1])).href === import.meta.url) {
  process.exitCode = qualify();
}
