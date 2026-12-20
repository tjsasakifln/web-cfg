/**
 * Host-owned durable JSON storage for the single-VPS runtime.
 *
 * The configured root is a pre-provisioned, private directory outside the
 * release tree. Logical keys are never used as paths: filenames are full
 * SHA-256 digests. Writes are durable (temp + fsync + atomic link/rename), and
 * every reader fails explicitly on corruption, unsafe permissions or symlinks.
 */
const crypto = require("crypto");
const fs = require("fs");
const path = require("path");

const SCHEMA = "confenge-host-file-record/v1";
const LAYOUT = "v1";
const DIR_MODE = 0o700;
const FILE_MODE = 0o600;
const DEFAULT_MAX_BYTES = 2 * 1024 * 1024;
const LOCK_STALE_MS = 120_000;
// A burst may queue 50+ independent server processes behind the same durable
// write. Keep the wait bounded while allowing a slow single-VPS disk to drain.
const LOCK_WAIT_MS = 30_000;
const sleepCell = new Int32Array(new SharedArrayBuffer(4));
const LOCK_OWNER_SCHEMA = "confenge-host-file-lock/v1";

class StorageError extends Error {
  constructor(code, message, details = {}) {
    super(message || code);
    this.name = "StorageError";
    this.code = code;
    this.details = details;
  }
}

function fail(code, message, details) {
  throw new StorageError(code, message, details);
}

function sha256(value) {
  return crypto.createHash("sha256").update(value).digest("hex");
}

function canonicalize(value) {
  if (Array.isArray(value)) return value.map(canonicalize);
  if (value && typeof value === "object") {
    const out = {};
    for (const key of Object.keys(value).sort()) out[key] = canonicalize(value[key]);
    return out;
  }
  return value;
}

function canonicalJson(value) {
  return JSON.stringify(canonicalize(value));
}

function isWithin(candidate, parent) {
  const rel = path.relative(parent, candidate);
  return rel === "" || (!rel.startsWith(`..${path.sep}`) && rel !== "..");
}

function checkMode(stat, expected, code, target) {
  if ((stat.mode & 0o777) !== expected) {
    fail(code, `${target} must have mode ${expected.toString(8)}`, {
      actual_mode: (stat.mode & 0o777).toString(8),
    });
  }
}

function checkDirectory(target, { mode = DIR_MODE } = {}) {
  let stat;
  try {
    stat = fs.lstatSync(target);
  } catch (err) {
    if (err && err.code === "ENOENT") fail("STORE_ROOT_MISSING", "storage directory does not exist");
    fail("STORE_DIRECTORY_UNAVAILABLE", "storage directory is unavailable");
  }
  if (stat.isSymbolicLink()) fail("STORE_SYMLINK", "storage directory must not be a symlink");
  if (!stat.isDirectory()) fail("STORE_NOT_DIRECTORY", "storage path is not a directory");
  checkMode(stat, mode, "STORE_INSECURE_PERMISSIONS", "storage directory");
  try {
    fs.accessSync(target, fs.constants.R_OK | fs.constants.W_OK | fs.constants.X_OK);
  } catch {
    fail("STORE_PERMISSION_DENIED", "storage directory is not readable and writable");
  }
}

function ensurePrivateDirectory(target) {
  try {
    fs.mkdirSync(target, { mode: DIR_MODE });
  } catch (err) {
    if (!err || err.code !== "EEXIST") {
      fail("STORE_DIRECTORY_CREATE_FAILED", "could not create private storage directory");
    }
  }
  checkDirectory(target);
}

function processIsAlive(pid) {
  if (!Number.isSafeInteger(pid) || pid <= 0) return false;
  try {
    process.kill(pid, 0);
    return true;
  } catch (err) {
    // EPERM still proves that a process owns the PID. Unknown platform errors
    // remain conservative and never authorize lock takeover.
    return Boolean(err && err.code !== "ESRCH");
  }
}

function sameFile(left, right) {
  return Boolean(
    left && right
    && left.dev === right.dev
    && left.ino === right.ino,
  );
}

function fsyncDirectory(target) {
  let fd;
  try {
    fd = fs.openSync(target, fs.constants.O_RDONLY | (fs.constants.O_DIRECTORY || 0));
    fs.fsyncSync(fd);
  } catch (err) {
    fail("STORE_FSYNC_FAILED", "could not fsync storage directory", { reason: err && err.code });
  } finally {
    if (fd != null) fs.closeSync(fd);
  }
}

function safeFileStat(file) {
  let stat;
  try {
    stat = fs.lstatSync(file);
  } catch (err) {
    if (err && err.code === "ENOENT") return null;
    fail("STORE_READ_FAILED", "could not inspect storage record");
  }
  if (stat.isSymbolicLink()) fail("STORE_SYMLINK", "storage record must not be a symlink");
  if (!stat.isFile()) fail("STORE_RECORD_TYPE_INVALID", "storage record is not a regular file");
  checkMode(stat, FILE_MODE, "STORE_INSECURE_PERMISSIONS", "storage record");
  return stat;
}

function makeEnvelope(namespace, key, value) {
  const keyText = String(key);
  const payload = canonicalJson(value);
  return {
    schema: SCHEMA,
    namespace,
    key: keyText,
    key_sha256: sha256(keyText),
    payload_sha256: sha256(payload),
    value,
  };
}

function validateEnvelope(envelope, namespace, expectedDigest, file) {
  if (!envelope || typeof envelope !== "object" || Array.isArray(envelope)) {
    fail("STORE_CORRUPT", "storage envelope is malformed", { file: path.basename(file) });
  }
  if (
    envelope.schema !== SCHEMA ||
    envelope.namespace !== namespace ||
    typeof envelope.key !== "string" ||
    envelope.key_sha256 !== sha256(envelope.key) ||
    envelope.key_sha256 !== expectedDigest ||
    envelope.payload_sha256 !== sha256(canonicalJson(envelope.value))
  ) {
    fail("STORE_CORRUPT", "storage envelope checksum or identity mismatch", {
      file: path.basename(file),
    });
  }
  return envelope;
}

class HostFileBackend {
  constructor(root, options = {}) {
    if (!root || !path.isAbsolute(String(root))) {
      fail("STORE_PATH_NOT_ABSOLUTE", "CONFENGE_STORAGE_DIR must be an absolute path");
    }
    this.root = path.resolve(String(root));
    this.releaseRoot = path.resolve(
      options.releaseRoot || path.resolve(__dirname, "../../.."),
    );
    if (!options.allowInsideRelease && isWithin(this.root, this.releaseRoot)) {
      fail("STORE_PATH_INSIDE_RELEASE", "storage directory must be outside the release tree");
    }
    this.maxBytes = Number(options.maxBytes || DEFAULT_MAX_BYTES);
    this.readOnly = options.readOnly === true;
    checkDirectory(this.root);
    const real = fs.realpathSync.native(this.root);
    if (real !== this.root) fail("STORE_SYMLINK", "storage root must resolve to itself");
    this.layoutDir = path.join(this.root, LAYOUT);
    this.layoutExists = true;
    if (this.readOnly) {
      try {
        checkDirectory(this.layoutDir);
      } catch (err) {
        if (err instanceof StorageError && err.code === "STORE_ROOT_MISSING") {
          this.layoutExists = false;
        } else {
          throw err;
        }
      }
    } else {
      ensurePrivateDirectory(this.layoutDir);
    }
    this.lockPath = path.join(this.layoutDir, ".writer-lock");
    this.lockRecoveryPath = path.join(this.layoutDir, ".writer-lock-recovery");
  }

  namespace(name) {
    return new DurableJsonNamespace(this, name);
  }

  _createLockCandidate(role) {
    const token = crypto.randomBytes(24).toString("hex");
    const candidate = `${this.lockPath}.${role}-${process.pid}-${token}`;
    let fd;
    try {
      fd = fs.openSync(
        candidate,
        fs.constants.O_CREAT | fs.constants.O_EXCL | fs.constants.O_WRONLY | (fs.constants.O_NOFOLLOW || 0),
        FILE_MODE,
      );
      fs.fchmodSync(fd, FILE_MODE);
      fs.writeFileSync(fd, JSON.stringify({
        schema: LOCK_OWNER_SCHEMA,
        role,
        token,
        pid: process.pid,
        acquired_at: new Date().toISOString(),
      }));
      fs.fsyncSync(fd);
      const stat = fs.fstatSync(fd);
      fs.closeSync(fd);
      fd = null;
      return { candidate, token, dev: stat.dev, ino: stat.ino };
    } catch {
      if (fd != null) {
        try { fs.closeSync(fd); } catch { /* noop */ }
      }
      try { fs.unlinkSync(candidate); } catch { /* noop */ }
      fail("STORE_LOCK_FAILED", "could not create storage lock owner");
    }
  }

  _tryLinkLock(target, role) {
    const owner = this._createLockCandidate(role);
    try {
      fs.linkSync(owner.candidate, target);
      fs.unlinkSync(owner.candidate);
      return owner;
    } catch (err) {
      try { fs.unlinkSync(owner.candidate); } catch { /* noop */ }
      if (err && err.code === "EEXIST") return null;
      fail("STORE_LOCK_FAILED", "could not acquire storage writer lock");
    }
  }

  _readLockOwner(target) {
    let fd;
    try {
      fd = fs.openSync(target, fs.constants.O_RDONLY | (fs.constants.O_NOFOLLOW || 0));
      const stat = fs.fstatSync(fd);
      const bytes = fs.readFileSync(fd);
      fs.closeSync(fd);
      fd = null;
      let record = null;
      try { record = JSON.parse(bytes.toString("utf8")); } catch { /* incomplete legacy/crash record */ }
      return { stat, record };
    } catch (err) {
      if (fd != null) {
        try { fs.closeSync(fd); } catch { /* noop */ }
      }
      if (err && err.code === "ENOENT") return null;
      fail("STORE_LOCK_FAILED", "could not inspect storage writer lock");
    }
  }

  _releaseOwnedLock(target, owner, { recovery = false } = {}) {
    const current = this._readLockOwner(target);
    if (
      !current
      || !sameFile(current.stat, owner)
      || !current.record
      || current.record.token !== owner.token
    ) {
      fail(
        recovery ? "STORE_LOCK_RECOVERY_OWNERSHIP_LOST" : "STORE_LOCK_OWNERSHIP_LOST",
        "storage lock ownership changed before release",
      );
    }
    try {
      fs.unlinkSync(target);
    } catch {
      fail(
        recovery ? "STORE_LOCK_RECOVERY_RELEASE_FAILED" : "STORE_LOCK_RELEASE_FAILED",
        "could not release storage writer lock",
      );
    }
  }

  _recoverAbandonedLock() {
    const observed = this._readLockOwner(this.lockPath);
    if (!observed || Date.now() - observed.stat.mtimeMs <= LOCK_STALE_MS) return false;
    const ownerPid = Number(observed.record && observed.record.pid);
    if (processIsAlive(ownerPid)) return false;

    // Recovery has a separate, create-only ownership record. A normal acquirer
    // checks it both before and after linking the main lock, so no participant
    // can enter while takeover is in progress. If a recoverer itself crashes,
    // later writers fail bounded instead of guessing and risking two writers.
    const recovery = this._tryLinkLock(this.lockRecoveryPath, "recovery");
    if (!recovery) return false;
    try {
      const current = this._readLockOwner(this.lockPath);
      if (
        !current
        || !sameFile(current.stat, observed.stat)
        || Date.now() - current.stat.mtimeMs <= LOCK_STALE_MS
        || processIsAlive(Number(current.record && current.record.pid))
      ) {
        return false;
      }
      try {
        fs.unlinkSync(this.lockPath);
      } catch (err) {
        if (!err || err.code !== "ENOENT") {
          fail("STORE_LOCK_FAILED", "could not recover abandoned storage lock");
        }
      }
      return true;
    } finally {
      this._releaseOwnedLock(this.lockRecoveryPath, recovery, { recovery: true });
    }
  }

  _acquireLock() {
    const started = Date.now();
    for (;;) {
      if (!safeFileStat(this.lockRecoveryPath)) {
        const owner = this._tryLinkLock(this.lockPath, "writer");
        if (owner) {
          // A recoverer may have started after our first check. Relinquish and
          // retry before any protected work if so.
          if (!safeFileStat(this.lockRecoveryPath)) return owner;
          this._releaseOwnedLock(this.lockPath, owner);
        }
      }
      this._recoverAbandonedLock();
      if (Date.now() - started >= LOCK_WAIT_MS) {
        fail("STORE_LOCK_TIMEOUT", "timed out waiting for storage writer lock");
      }
      const elapsed = Date.now() - started;
      const backoff = Math.min(100, 20 + Math.floor(elapsed / 100) + (process.pid % 17));
      Atomics.wait(sleepCell, 0, 0, backoff);
    }
  }

  _releaseLock(owner) {
    this._releaseOwnedLock(this.lockPath, owner);
  }

  withExclusiveLock(fn) {
    if (this.readOnly) fail("STORE_READ_ONLY", "read-only storage cannot acquire a writer lock");
    const owner = this._acquireLock();
    try {
      return fn();
    } finally {
      this._releaseLock(owner);
    }
  }

  checkAccess() {
    checkDirectory(this.root);
    if (fs.realpathSync.native(this.root) !== this.root) {
      fail("STORE_SYMLINK", "storage root must resolve to itself");
    }
    try {
      checkDirectory(this.layoutDir);
      return { ok: true, backend: "filesystem", initialized: true };
    } catch (err) {
      if (this.readOnly && err instanceof StorageError && err.code === "STORE_ROOT_MISSING") {
        return { ok: true, backend: "filesystem", initialized: false };
      }
      throw err;
    }
  }

  _validateUnlocked() {
    checkDirectory(this.root);
    if (!this.layoutExists) return;
    checkDirectory(this.layoutDir);
    const namespaces = fs.readdirSync(this.layoutDir, { withFileTypes: true });
    for (const entry of namespaces) {
      if (
        entry.name === ".writer-lock"
        || entry.name.startsWith(".writer-lock.stale-")
        || /^\.writer-lock\.(?:writer|recovery)-\d+-[0-9a-f]{48}$/.test(entry.name)
      ) continue;
      if (!entry.isDirectory() || entry.isSymbolicLink()) {
        fail("STORE_NAMESPACE_INVALID", "storage layout contains an unsafe entry");
      }
      const ns = this.namespace(entry.name);
      ns.list({ rejectTemps: true });
    }
  }

  _validateLeadIdempotencyUnlocked({ repair = false } = {}) {
    const records = this.namespace("leads");
    const indexes = this.namespace("leads-idempotency");
    const expected = new Map();
    for (const row of records.list({ rejectTemps: true })) {
      const value = row.value;
      if (!value || !value.idempotency_key) continue;
      const digest = sha256(String(value.idempotency_key));
      if (expected.has(digest) && expected.get(digest).lead_id !== value.lead_id) {
        fail("STORE_CORRUPT", "duplicate durable idempotency key");
      }
      expected.set(digest, value);
    }
    const seen = new Set();
    for (const row of indexes.list({ rejectTemps: true })) {
      const value = row.value;
      const record = value && value.lead_id ? records.get(String(value.lead_id)) : null;
      if (
        !value || value.idempotency_sha256 !== row.key || !record
        || sha256(String(record.idempotency_key || "")) !== row.key
      ) {
        fail("STORE_CORRUPT", "idempotency index is corrupt or dangling");
      }
      seen.add(row.key);
    }
    for (const [digest, record] of expected) {
      if (seen.has(digest)) continue;
      if (!repair) fail("STORE_INDEX_MISSING", "durable idempotency index is missing");
      indexes._putUnlocked(digest, {
        lead_id: String(record.lead_id),
        idempotency_sha256: digest,
      }, { onlyIfNew: true });
    }
  }

  validate({ writeProbe = true } = {}) {
    const validate = () => {
      this._validateUnlocked();
      if (!this.layoutExists) return;
      this._validateLeadIdempotencyUnlocked({ repair: writeProbe });
    };
    // Audits explicitly requesting a read-only check must not create the
    // writer lock. Concurrent atomic commits may make this conservative check
    // fail closed for one sample, but it must never mutate host-owned storage.
    if (writeProbe) this.withExclusiveLock(validate);
    else validate();
    if (writeProbe) {
      const probe = this.namespace("readiness-probes");
      const key = `probe:${process.pid}:${crypto.randomBytes(8).toString("hex")}`;
      probe.put(key, { at: new Date().toISOString() }, { onlyIfNew: true });
      probe.delete(key);
    }
    return { ok: true, backend: "filesystem" };
  }
}

class DurableJsonNamespace {
  constructor(backend, name) {
    const value = String(name || "");
    if (!/^[a-z0-9][a-z0-9-]{0,63}$/.test(value)) {
      fail("STORE_NAMESPACE_INVALID", "invalid storage namespace");
    }
    this.backend = backend;
    this.name = value;
    this.dir = path.join(backend.layoutDir, value);
    this.exists = true;
    if (backend.readOnly) {
      try {
        checkDirectory(this.dir);
      } catch (err) {
        if (err instanceof StorageError && err.code === "STORE_ROOT_MISSING") {
          this.exists = false;
        } else {
          throw err;
        }
      }
    } else {
      ensurePrivateDirectory(this.dir);
    }
  }

  _digest(key) {
    const value = String(key == null ? "" : key);
    if (!value || Buffer.byteLength(value, "utf8") > 2048 || value.includes("\0")) {
      fail("STORE_KEY_INVALID", "storage key is empty or too large");
    }
    return sha256(value);
  }

  pathForKey(key) {
    return path.join(this.dir, `${this._digest(key)}.json`);
  }

  _readFile(file, digest) {
    const stat = safeFileStat(file);
    if (!stat) return null;
    if (stat.size > this.backend.maxBytes) fail("STORE_RECORD_TOO_LARGE", "storage record exceeds limit");
    let fd;
    let raw;
    try {
      fd = fs.openSync(file, fs.constants.O_RDONLY | (fs.constants.O_NOFOLLOW || 0));
      raw = fs.readFileSync(fd, "utf8");
    } catch {
      fail("STORE_READ_FAILED", "could not read storage record");
    } finally {
      if (fd != null) fs.closeSync(fd);
    }
    let envelope;
    try {
      envelope = JSON.parse(raw);
    } catch {
      fail("STORE_CORRUPT", "storage record is not valid JSON", { file: path.basename(file) });
    }
    return validateEnvelope(envelope, this.name, digest, file);
  }

  _getEnvelope(key) {
    const digest = this._digest(key);
    return this._readFile(path.join(this.dir, `${digest}.json`), digest);
  }

  get(key) {
    const envelope = this._getEnvelope(key);
    return envelope ? envelope.value : null;
  }

  _writeTemp(envelope) {
    const raw = Buffer.from(JSON.stringify(envelope), "utf8");
    if (raw.length > this.backend.maxBytes) fail("STORE_RECORD_TOO_LARGE", "storage record exceeds limit");
    const temp = path.join(
      this.dir,
      `.tmp-${process.pid}-${crypto.randomBytes(12).toString("hex")}`,
    );
    let fd;
    try {
      fd = fs.openSync(
        temp,
        fs.constants.O_CREAT | fs.constants.O_EXCL | fs.constants.O_WRONLY | (fs.constants.O_NOFOLLOW || 0),
        FILE_MODE,
      );
      fs.fchmodSync(fd, FILE_MODE);
      fs.writeFileSync(fd, raw);
      fs.fsyncSync(fd);
      fs.closeSync(fd);
      fd = null;
      return temp;
    } catch (err) {
      if (fd != null) {
        try { fs.closeSync(fd); } catch { /* noop */ }
      }
      try { fs.unlinkSync(temp); } catch { /* noop */ }
      fail("STORE_WRITE_FAILED", "could not write durable storage temp file", { reason: err && err.code });
    }
  }

  _putUnlocked(key, value, { onlyIfNew = false } = {}) {
    const digest = this._digest(key);
    const file = path.join(this.dir, `${digest}.json`);
    const existingStat = safeFileStat(file);
    if (onlyIfNew && existingStat) {
      return { inserted: false, value: this._readFile(file, digest).value };
    }
    const envelope = makeEnvelope(this.name, String(key), value);
    const temp = this._writeTemp(envelope);
    try {
      if (onlyIfNew) {
        try {
          fs.linkSync(temp, file);
        } catch (err) {
          if (err && err.code === "EEXIST") {
            return { inserted: false, value: this._readFile(file, digest).value };
          }
          fail("STORE_WRITE_FAILED", "could not atomically create storage record", {
            reason: err && err.code,
          });
        }
      } else {
        if (safeFileStat(file)?.isSymbolicLink?.()) fail("STORE_SYMLINK", "unsafe record target");
        fs.renameSync(temp, file);
      }
      fs.chmodSync(file, FILE_MODE);
      fsyncDirectory(this.dir);
      return { inserted: !existingStat, value };
    } finally {
      try { fs.unlinkSync(temp); } catch (err) {
        if (err && err.code !== "ENOENT") fail("STORE_TEMP_CLEANUP_FAILED", "could not clean storage temp file");
      }
    }
  }

  put(key, value, options = {}) {
    if (this.backend.readOnly) fail("STORE_READ_ONLY", "read-only storage cannot be mutated");
    return this.backend.withExclusiveLock(() => this._putUnlocked(key, value, options));
  }

  _deleteUnlocked(key) {
    const file = this.pathForKey(key);
    const existing = this._getEnvelope(key);
    if (!existing) return false;
    try {
      fs.unlinkSync(file);
      fsyncDirectory(this.dir);
      return true;
    } catch {
      fail("STORE_DELETE_FAILED", "could not delete storage record");
    }
  }

  delete(key) {
    if (this.backend.readOnly) fail("STORE_READ_ONLY", "read-only storage cannot be mutated");
    return this.backend.withExclusiveLock(() => this._deleteUnlocked(key));
  }

  /**
   * modifiedSince (ms) skips, without opening them, records last written before
   * that instant. It is for append-only history whose caller needs a recent
   * window; type, symlink and permission checks still cover every entry.
   */
  list({ prefix = "", rejectTemps = false, modifiedSince = null } = {}) {
    if (modifiedSince !== null && !Number.isFinite(modifiedSince)) {
      fail("STORE_LIST_OPTION_INVALID", "modifiedSince must be a finite timestamp");
    }
    if (!this.exists) return [];
    checkDirectory(this.dir);
    const out = [];
    let names;
    try {
      names = fs.readdirSync(this.dir).sort();
    } catch {
      fail("STORE_LIST_FAILED", "could not list storage namespace");
    }
    for (const name of names) {
      if (name.startsWith(".tmp-")) {
        if (rejectTemps) fail("STORE_TEMP_ORPHANED", "orphaned storage temp file requires review", { file: name });
        continue;
      }
      if (!/^[0-9a-f]{64}\.json$/.test(name)) {
        fail("STORE_CORRUPT", "unexpected entry in storage namespace", { file: name });
      }
      const digest = name.slice(0, 64);
      const file = path.join(this.dir, name);
      if (modifiedSince !== null) {
        const stat = safeFileStat(file);
        if (!stat || stat.mtimeMs < modifiedSince) continue;
      }
      const envelope = this._readFile(file, digest);
      if (!prefix || envelope.key.startsWith(prefix)) out.push({ key: envelope.key, value: envelope.value });
    }
    return out.sort((a, b) => a.key.localeCompare(b.key));
  }
}

module.exports = {
  SCHEMA,
  DIR_MODE,
  FILE_MODE,
  StorageError,
  HostFileBackend,
  DurableJsonNamespace,
  canonicalJson,
  sha256,
  isWithin,
};
