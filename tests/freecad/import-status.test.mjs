import assert from 'node:assert/strict';
import test from 'node:test';
import { autosaveNotice, installImportCapture } from './imports.mjs';

const opening = 'Abrindo o modelo neste dispositivo…';
const success = 'Modelo aberto. Salve uma cópia FCStd para preservar suas alterações.';
const importerError = 'O arquivo não produziu geometria compatível. Confira o formato e tente novamente.';

function fixture(t) {
  class Tokens extends Set {
    contains(token) { return this.has(token); }
    toggle(token, force = !this.has(token)) {
      if (force) this.add(token);
      else this.delete(token);
      return force;
    }
  }
  const status = { textContent: '', classList: new Tokens() };
  const append = () => undefined;
  const prior = Object.fromEntries(['document', 'window'].map(key => [key, Object.getOwnPropertyDescriptor(globalThis, key)]));
  globalThis.document = { querySelector: selector => {
    assert.equal(selector, '#status');
    return status;
  } };
  globalThis.window = { append };
  installImportCapture(autosaveNotice);
  const capture = window.__freecadImportCapture;
  t.after(() => {
    capture.disconnect();
    assert.equal(status.classList.toggle, Tokens.prototype.toggle);
    assert.equal(window.append, append);
    for (const [key, descriptor] of Object.entries(prior)) {
      if (descriptor) Object.defineProperty(globalThis, key, descriptor);
      else delete globalThis[key];
    }
  });
  const post = (text, error = false) => {
    status.textContent = text;
    status.classList.toggle('error', error);
  };
  return { capture, post, status };
}

test('an autosave warning in the same turn cannot overwrite the successful import outcome', t => {
  const { capture, post, status } = fixture(t);
  post(opening);
  post(success);
  post(autosaveNotice, true);
  assert.equal(status.textContent, autosaveNotice);
  assert.equal(status.classList.contains('error'), true); // The old DOM-only oracle reported a failure.
  assert.deepEqual(capture.outcome(), { text: success, error: false });
  assert.deepEqual(capture.autosaveWarnings, [{ text: autosaveNotice, error: true }]);
  assert.deepEqual(capture.statuses.map(({ text }) => text), [opening, success, autosaveNotice]);
});

test('autosave and an open status before this operation cannot manufacture completion', t => {
  const { capture, post } = fixture(t);
  post(success);
  post(opening);
  post(autosaveNotice, true);
  assert.equal(capture.outcome(), false);
  post(success);
  assert.deepEqual(capture.outcome(), { text: success, error: false });
});

test('only the exact persistence warning is separate from an importer error', t => {
  const { capture, post } = fixture(t);
  post(opening);
  post(autosaveNotice, true);
  post(importerError, true);
  post(autosaveNotice, true);
  post(success);
  assert.deepEqual(capture.outcome(), { text: importerError, error: true });
});

test('a validation error can happen before opening, and a later native error is not masked', t => {
  const { capture, post } = fixture(t);
  post(importerError, true);
  assert.deepEqual(capture.outcome(), { text: importerError, error: true });
  capture.statuses = [];
  post(opening);
  post(success);
  post(importerError, true);
  assert.deepEqual(capture.outcome(), { text: importerError, error: true });
});
