import assert from 'node:assert/strict';
import { test } from 'node:test';
import { browserBootWasUnresponsive } from './run-browser-with-boot-retry.mjs';

const startedAt = Date.parse('2026-11-29T21:37:21.000Z');
const unresponsive = {
  status: 'failed', updatedAt: '2026-11-29T21:42:41.000Z', failedPhase: 'boot:wait-ready',
  failure: 'TimeoutError: Waiting failed: 300000ms exceeded\n    at waitReady',
  state: null, nativeLog: 'unavailable',
  diagnosticErrors: ['page-state', 'native-log'].map(action => ({
    action, error: `Error: Diagnostic ${action} exceeded 5000 ms.`,
  })),
};

test('only a fresh, unresponsive Chromium boot is eligible for one full retry', () => {
  assert.equal(browserBootWasUnresponsive(unresponsive, startedAt), true);
  for (const override of [
    { updatedAt: '2026-11-29T21:37:20.999Z' },
    { failure: 'AssertionError: the runtime reported a terminal startup failure' },
    { failedPhase: 'after-check-20' }, { state: { workReady: false } },
    { nativeLog: '[error] invalid runtime signature' }, { diagnosticErrors: [] },
    { diagnosticErrors: unresponsive.diagnosticErrors.slice(0, 1) },
  ]) assert.equal(browserBootWasUnresponsive({ ...unresponsive, ...override }, startedAt), false);
});
