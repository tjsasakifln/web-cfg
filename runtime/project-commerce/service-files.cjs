'use strict';

// Private storage of the files a buyer sends with an order. Chunks travel as
// base64 text inside JSON, so no public upload surface or proxy limit changes.
// Files are only ever served as attachments, through a signed link.
const fs = require('node:fs');
const path = require('node:path');
const { randomUUID } = require('node:crypto');
const { check, UUID } = require('./service-policy.cjs');

const CHUNK = 262_144;
const MAX_FILE = 20 * 1024 * 1024;
const MAX_ORDER = 60 * 1024 * 1024;
const MAX_FILES = 10;
const MAX_STORE = 5 * 1024 ** 3;
const EXTENSIONS = ['pdf', 'jpg', 'jpeg', 'png', 'webp', 'heic', 'dwg', 'dxf', 'ifc', 'rvt', 'xls', 'xlsx', 'csv', 'doc', 'docx', 'zip'];
const ACTIVE = /^(?:\s|\ufeff)*(?:<!doctype|<html|<script|<svg|MZ|#!)/i;

function fileName(value) {
  check(typeof value === 'string' && value.length <= 200, 'INVALID_FILE', 422);
  const clean = value.normalize('NFC').split(/[\\/]/).pop().replace(/[\u0000-\u001f\u007f<>:"|?*\u202a-\u202e\u2066-\u2069]/g, '_').trim().slice(-120);
  const ext = clean.split('.').pop().toLowerCase();
  check(clean.includes('.') && !clean.startsWith('.') && EXTENSIONS.includes(ext), 'FILE_TYPE_NOT_ACCEPTED', 422);
  return clean;
}

function createServiceFiles({ storageRoot, mode, clock = Date.now, maxStore = MAX_STORE } = {}) {
  const root = path.join(storageRoot, `project-service-files-${mode}`);
  const dir = id => { check(UUID.test(id || ''), 'INVALID_FILE', 422); return path.join(root, id.toLowerCase()); };
  const part = (order, file) => path.join(dir(order), `${dir(file) && file.toLowerCase()}.part`);
  const final = (order, file) => path.join(dir(order), `${dir(file) && file.toLowerCase()}.bin`);
  const size = file => { try { return fs.lstatSync(file).size; } catch { return -1; } };
  const used = folder => { try { return fs.readdirSync(folder).reduce((sum, name) => sum + Math.max(0, size(path.join(folder, name))), 0); } catch { return 0; } };
  const total = () => { try { return fs.readdirSync(root).reduce((sum, name) => sum + used(path.join(root, name)), 0); } catch { return 0; } };

  // Appends one chunk. Returns null while incomplete and the record when done.
  // A repeated chunk is accepted without writing, so a retry never corrupts.
  function append(order, input) {
    const { fileId, offset, size: declared, data } = input;
    const name = fileName(input.name);
    check(UUID.test(fileId || '') && Number.isSafeInteger(declared) && declared > 0 && declared <= MAX_FILE, 'FILE_TOO_LARGE', 422);
    check(Number.isSafeInteger(offset) && offset >= 0 && offset < declared && typeof data === 'string' &&
      data.length > 0 && data.length <= Math.ceil(CHUNK / 3) * 4 && /^[A-Za-z0-9+/]+={0,2}$/.test(data), 'INVALID_FILE', 422);
    const done = (order.files || []).find(f => f.id === fileId.toLowerCase());
    if (done) { check(done.size === declared && done.name === name, 'INVALID_FILE', 422); return done; }
    const bytes = Buffer.from(data, 'base64');
    check(bytes.length > 0 && offset + bytes.length <= declared, 'INVALID_FILE', 422);
    if (offset === 0) {
      check((order.files || []).length < MAX_FILES, 'TOO_MANY_FILES', 422);
      check((order.files || []).reduce((sum, f) => sum + f.size, 0) + declared <= MAX_ORDER, 'ORDER_FILES_TOO_LARGE', 422);
      check(!ACTIVE.test(bytes.subarray(0, 64).toString('latin1')), 'FILE_TYPE_NOT_ACCEPTED', 422);
      check(total() + declared <= maxStore, 'FILES_UNAVAILABLE', 503);
      fs.mkdirSync(dir(order.id), { recursive: true, mode: 0o700 });
      const open = fs.readdirSync(dir(order.id)).filter(f => f.endsWith('.part') && f !== `${fileId.toLowerCase()}.part`);
      check(open.length < MAX_FILES, 'TOO_MANY_FILES', 422);
    }
    const target = part(order.id, fileId), current = Math.max(0, size(target));
    check(offset <= current, 'FILE_OUT_OF_ORDER', 409);
    if (offset === current) fs.appendFileSync(target, bytes, { mode: 0o600 });
    const now = size(target);
    check(now <= declared, 'INVALID_FILE', 422);
    if (now < declared) return null;
    fs.renameSync(target, final(order.id, fileId));
    return { id: fileId.toLowerCase(), name, size: declared, at: clock() };
  }
  function read(orderId, fileId) {
    const file = final(orderId, fileId);
    check(size(file) > 0 && fs.lstatSync(file).isFile(), 'FILE_NOT_FOUND', 404);
    return fs.readFileSync(file);
  }
  function remove(orderId) { fs.rmSync(dir(orderId), { recursive: true, force: true }); }
  return { append, read, remove, newId: randomUUID };
}
module.exports = { createServiceFiles, fileName, CHUNK, MAX_FILE, MAX_FILES, MAX_ORDER, EXTENSIONS };
