import { readFileSync } from "node:fs";
import { randomUUID } from "node:crypto";
import { Readable } from "node:stream";
import { pipeline } from "node:stream/promises";
import { legacyClientId, legacyFeatures, openPortalStore, readPortalSetup } from "./store.mjs";
import { intelligenceCsv } from "./intelligence.mjs";
import { DriveError, driveFolderId, isDriveId } from "./drive.mjs";
import {
  adminUsername, digest, equalDigest, getSessionToken, isPasswordHash, legacyClientUsername, passwordHash,
  randomToken, sessionCookie, sessionLifetime, verifyPassword,
} from "./security.mjs";

const api = "/api/portal";
const pages = new Set(["/area-do-cliente/", "/portal-interno/"]);
const portalHeaders = {
  "Cache-Control": "private, no-store, max-age=0",
  "X-Robots-Tag": "noindex, nofollow, noarchive",
  "X-Content-Type-Options": "nosniff",
  "Referrer-Policy": "no-referrer",
};
const pageHeaders = {
  ...portalHeaders,
  "Content-Type": "text/html; charset=utf-8",
  "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; font-src 'self'; connect-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'",
};
const categories = new Set(["proposta", "documentos", "habilitacao", "orcamento", "contrato", "outro"]);
const statuses = new Set(["aberto", "em_analise", "aguardando_cliente", "concluido"]);
const fileTypes = {
  pdf: "application/pdf",
  zip: "application/zip",
  docx: "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
  xlsx: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
  csv: "text/csv; charset=utf-8",
};
const maxFile = 20 * 1024 * 1024;
const loginWindow = 10 * 60 * 1000;
const recoveryLifetime = 30 * 60 * 1000;
const inviteLifetime = 7 * 24 * 3600 * 1000;
const usernamePattern = /^[A-Za-z0-9][A-Za-z0-9._-]{2,39}$/;
const previewPolicy = {
  "application/pdf": "default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'",
};
const recoveryIssueWindow = 60 * 60 * 1000;
function recoveryEmail(value) {
  if (typeof value !== "string") return null;
  const email = value.trim();
  if (email.length > 254) return null;
  const match = /^([a-z0-9.!#$%&'*+/=?^_`{|}~-]{1,64})@([a-z0-9-]+(?:\.[a-z0-9-]+)+)$/i.exec(email);
  if (!match) return null;
  const [, local, domain] = match;
  if (local.startsWith(".") || local.endsWith(".") || local.includes("..")
    || domain.split(".").some((label) => label.length > 63 || label.startsWith("-") || label.endsWith("-"))) return null;
  return local + "@" + domain.toLowerCase();
}
const sameRecoveryEmail = (a, b) => Boolean(a && b && a.toLowerCase() === b.toLowerCase());
function maskEmail(email) {
  if (!email) return null;
  const [local, domain] = email.split("@");
  return local[0] + "•••@" + domain;
}

class PortalError extends Error {
  constructor(status, code) {
    super(code);
    this.status = status;
  }
}

function fail(status, code) {
  throw new PortalError(status, code);
}

function send(res, status, value, extra = {}) {
  res.writeHead(status, { ...portalHeaders, "Content-Type": "application/json; charset=utf-8", ...extra });
  res.end(JSON.stringify(value));
}

function cleanText(value, max, required = true) {
  if (typeof value !== "string" || value.trim().length > max || (required && !value.trim())
    || /[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/.test(value)) {
    fail(422, "invalid_field");
  }
  return value.trim();
}

function optionalText(value, max) {
  return value == null ? "" : cleanText(value, max, false);
}

async function readBody(req, limit) {
  if (Number(req.headers["content-length"] || 0) > limit) {
    req.resume();
    fail(413, "body_too_large");
  }
  const chunks = [];
  let size = 0;
  for await (const chunk of req.iterator({ destroyOnReturn: false })) {
    size += chunk.length;
    if (size > limit) {
      req.resume();
      fail(413, "body_too_large");
    }
    chunks.push(chunk);
  }
  return Buffer.concat(chunks, size);
}

async function readJson(req, limit = 16 * 1024) {
  if (req.headers["content-type"]?.split(";")[0].trim() !== "application/json") {
    fail(415, "json_required");
  }
  const body = await readBody(req, limit);
  let data;
  try { data = JSON.parse(body.toString("utf8")); } catch { fail(400, "invalid_json"); }
  if (!data || typeof data !== "object" || Array.isArray(data)) fail(400, "invalid_json");
  return data;
}

function header(req, name) {
  const value = req.headers["x-portal-" + name];
  try { return value ? decodeURIComponent(value) : ""; } catch { fail(422, "invalid_field"); }
}

function cleanFileName(value) {
  const filename = cleanText(value, 180);
  if (/[\\/\r\n]/.test(filename) || !/\.[A-Za-z]+$/.test(filename)) fail(422, "invalid_filename");
  return filename;
}

const extension = (filename) => filename.split(".").at(-1).toLowerCase();

function validateFile(content, ext) {
  const prefix = content.subarray(0, 5).toString("ascii");
  if (!content.length || (ext === "pdf" && prefix !== "%PDF-")
    || (["zip", "docx", "xlsx"].includes(ext) && (content.length < 4 || content.readUInt32LE(0) !== 0x04034b50))) {
    fail(422, "invalid_file");
  }
}

function attachment(filename, disposition = "attachment") {
  const safeAscii = filename.normalize("NFKD").replace(/[^a-zA-Z0-9._ -]+/g, "_");
  return `${disposition}; filename="${safeAscii}"; filename*=UTF-8''${encodeURIComponent(filename).replace(
    /['()*]/g, (char) => "%" + char.charCodeAt(0).toString(16).toUpperCase(),
  )}`;
}

function optionalId(value) {
  const id = optionalText(value, 96);
  if (!id) return null;
  if (!/^[A-Za-z0-9._:/|-]+$/.test(id)) fail(422, "invalid_id");
  return id;
}

function httpsUrl(value) {
  if (!value) return "";
  try {
    const url = new URL(value);
    if (url.protocol === "https:" && !url.username && !url.password) return url.href;
  } catch { /* Invalid or non-HTTPS links are omitted. */ }
  return "";
}

function controlSnapshot(data, now) {
  if (!Array.isArray(data.rows) || !data.rows.length || data.rows.length > 5000) fail(422, "invalid_control");
  const seen = new Set();
  const rows = data.rows.map((row) => {
    if (!row || typeof row !== "object") fail(422, "invalid_control");
    const id = optionalId(row.id);
    if (!id) fail(422, "invalid_id");
    const date = optionalText(row.date, 50);
    const group = optionalText(row.group, 80) || "Propostas";
    const key = JSON.stringify([group, id]);
    if (seen.has(key)) fail(422, "duplicate_opportunity");
    seen.add(key);
    return {
      id, object: cleanText(row.object, 800), agency: optionalText(row.agency, 350),
      location: optionalText(row.location, 180), number: optionalText(row.number, 180),
      date, value: optionalText(row.value == null ? "" : String(row.value), 90),
      status: optionalText(row.status, 320), stage: optionalText(row.stage, 320),
      url: httpsUrl(optionalText(row.url, 1100)), group,
    };
  });
  let sourceUpdatedAt = null;
  if (data.sourceUpdatedAt) {
    const sourceTime = Date.parse(cleanText(data.sourceUpdatedAt, 50));
    if (!Number.isFinite(sourceTime)) fail(422, "invalid_control");
    sourceUpdatedAt = new Date(sourceTime).toISOString();
  }
  return { updatedAt: new Date(now).toISOString(), sourceUpdatedAt, rows };
}

export function isPortalRoute(url = "") {
  const path = url.split("?", 1)[0];
  return pages.has(path) || path.startsWith(api + "/") || path === api;
}

function maskedRecovery(client) {
  return client?.emailVerifiedAt ? maskEmail(client.email) : null;
}

function clientSummary(client, db, now) {
  return {
    id: client.id, username: client.username, name: client.name, email: client.email,
    emailVerified: Boolean(client.emailVerifiedAt), activated: client.activated,
    disabled: Boolean(client.disabledAt), features: client.features,
    driveFolderId: client.driveFolderId, driveFolderName: client.driveFolderName,
    driveFolderUrl: client.driveFolderId ? "https://drive.google.com/drive/folders/" + client.driveFolderId : null,
    createdAt: client.createdAt, lastLoginAt: client.lastLoginAt,
    pendingInvite: client.activated ? null : db.pendingInvite(client.id, now),
  };
}

export function createPortal({
  directory, origin = "https://confenge.com.br", logger = () => {}, deliverRecovery = null, readIntelligence = null,
  drive = null, clock = Date.now,
} = {}) {
  let store;
  let shell;
  let interfaceStyle;
  let loginJobs = 0;
  let globalAttempts = 0;
  let resetAt = 0;
  let uploadActive = false;
  const attempts = new Map();
  const recoveryPeers = new Map();
  let recoveryRateResetAt = 0;
  let recoveryRequests = 0;
  const getStore = () => {
    if (!directory) fail(503, "portal_unavailable");
    return store ||= openPortalStore(directory);
  };
  const getSetup = () => readPortalSetup(directory);
  const needDrive = () => {
    if (!drive?.configured) fail(503, "drive_unavailable");
    return drive;
  };

  async function hashJob(operation) {
    if (loginJobs >= 3) fail(429, "too_many_attempts");
    loginJobs++;
    try { return await operation(); } finally { loginJobs--; }
  }
  function newPasswordFor(value, previous) {
    if (typeof value !== "string" || value.length > 256 || value.trim().length < 14 || value === previous) {
      fail(422, "invalid_new_password");
    }
    return value;
  }
  function startSession(res, token, body, req) {
    const oldToken = getSessionToken(req);
    if (oldToken) getStore().logout(digest(oldToken));
    return send(res, 200, body, { "Set-Cookie": sessionCookie(token) });
  }

  async function login(req, res, now) {
    if (now >= resetAt) {
      resetAt = now + loginWindow;
      globalAttempts = 0;
      attempts.clear();
    }
    const ip = req.headers["x-real-ip"] || req.socket.remoteAddress;
    const peerAttempts = (attempts.get(ip) || 0) + 1;
    if (peerAttempts > 20 || globalAttempts >= 240 || loginJobs >= 3) {
      fail(429, "too_many_attempts");
    }
    attempts.set(ip, peerAttempts);
    globalAttempts++;
    loginJobs++;
    try {
      const { role, username, password, activationCode, newPassword } = await readJson(req);
      if (!["client", "admin"].includes(role) || typeof username !== "string" || username.length > 256
        || typeof password !== "string" || !password || password.length > 256) {
        fail(401, "invalid_credentials");
      }
      const db = getStore();
      const name = username.trim();
      const token = randomToken();
      const expires = now + sessionLifetime * 1000;
      if (role === "admin") {
        const existing = db.account("admin");
        const setup = existing ? null : getSetup();
        if (!existing && !isPasswordHash(setup?.admin)) fail(503, "portal_unavailable");
        const matches = await verifyPassword(password, existing?.password || setup.admin);
        if (!matches || name.toLowerCase() !== adminUsername.toLowerCase()
          || (!existing && !equalDigest(activationCode, setup.adminActivation))) {
          fail(401, "invalid_credentials");
        }
        let newHash;
        if (!existing) {
          if (newPassword == null || newPassword === "") fail(409, "password_change_required");
          newHash = await passwordHash(newPasswordFor(newPassword, password));
        }
        if (!db.adminLogin({ currentHash: existing?.password ?? null, newHash, token: digest(token), now, expires })) {
          fail(409, "retry_login");
        }
        return startSession(res, token, { role, username: adminUsername }, req);
      }

      const credential = db.clientCredential(name);
      // Only the configured, not yet activated legacy customer can bootstrap.
      const legacyPending = !credential || (credential.id === legacyClientId && credential.password === null
        && !credential.disabledAt && db.client(legacyClientId)?.features.intelligence === true);
      const setupHash = legacyPending && name.toLowerCase() === legacyClientUsername.toLowerCase()
        ? getSetup().client : null;
      const initial = isPasswordHash(setupHash);
      const stored = credential?.disabledAt ? null : credential?.password || (initial ? setupHash : null);
      const matches = await verifyPassword(password, stored);
      if (!matches) fail(401, "invalid_credentials");
      let newHash;
      if (initial || credential.mustChange) {
        if (newPassword == null || newPassword === "") fail(409, "password_change_required");
        newHash = await passwordHash(newPasswordFor(newPassword, password));
      }
      const clientId = credential?.id || legacyClientId;
      if (!db.clientLogin({
        clientId, currentHash: initial ? null : credential.password, newHash, token: digest(token), now, expires,
        initial: initial ? { username: legacyClientUsername, name: legacyClientUsername, features: legacyFeatures } : null,
      })) fail(409, "retry_login");
      const client = db.client(clientId);
      return startSession(res, token, { role, username: client.username, name: client.name }, req);
    } finally {
      loginJobs--;
    }
  }

  function gateRecovery(req, now) {
    if (now >= recoveryRateResetAt) {
      recoveryPeers.clear();
      recoveryRateResetAt = now + loginWindow;
      recoveryRequests = 0;
    }
    const ip = req.headers["x-real-ip"] || req.socket.remoteAddress;
    const count = recoveryPeers.get(ip) || 0;
    if (count >= 12 || recoveryRequests >= 240) fail(429, "too_many_attempts");
    recoveryPeers.set(ip, count + 1);
    recoveryRequests++;
  }
  const linkHashes = { verify: "confirmar-email=", reset: "redefinir-senha=", invite: "convite=" };
  function prepareLink(db, clientId, purpose, email, expectedPasswordHash, now) {
    const token = randomToken();
    const tokenHash = digest(token);
    const invite = purpose === "invite";
    if (!db.issueClientLink({ clientId, purpose, email, tokenHash, expectedPasswordHash,
      now, expires: now + (invite ? inviteLifetime : recoveryLifetime), windowMs: recoveryIssueWindow,
      max: invite ? 6 : 4, cooldownMs: invite ? 10_000 : 60_000 })) return null;
    const url = new URL("/area-do-cliente/", origin);
    url.hash = linkHashes[purpose] + token;
    const client = db.client(clientId);
    return async () => {
      try {
        await deliverRecovery({ email, purpose, url: url.href, idempotencyKey: tokenHash,
          name: client.name, username: client.username });
        return true;
      } catch {
        db.revokeClientLink(tokenHash);
        logger("error", "portal_recovery_delivery_failed", { purpose });
        return false;
      }
    };
  }
  async function requestRecovery(req, res, db, now) {
    if (!deliverRecovery) fail(503, "recovery_unavailable");
    gateRecovery(req, now);
    const { email } = await readJson(req, 2048);
    const candidate = recoveryEmail(email);
    const deliveries = candidate ? db.clientsByRecoveryEmail(candidate)
      .map((client) => prepareLink(db, client.id, "reset", client.email, db.clientPassword(client.id), now))
      .filter(Boolean) : [];
    send(res, 202, { ok: true });
    for (const deliver of deliveries) await deliver();
  }
  async function updateRecoveryEmail(req, res, db, client, now) {
    if (!deliverRecovery) fail(503, "recovery_unavailable");
    gateRecovery(req, now);
    const { email, password } = await readJson(req, 4096);
    const candidate = recoveryEmail(email);
    if (!candidate) fail(422, "invalid_recovery_email");
    const existing = db.clientPassword(client.id);
    if (typeof password !== "string" || !password || password.length > 256 || !existing) fail(401, "invalid_credentials");
    if (!await hashJob(() => verifyPassword(password, existing))) fail(401, "invalid_credentials");
    if (client.emailVerifiedAt && sameRecoveryEmail(client.email, candidate)) return send(res, 200, { verified: true });
    const deliver = prepareLink(db, client.id, "verify", candidate, existing, now);
    if (!deliver) fail(429, "recovery_cooldown");
    if (!await deliver()) fail(503, "recovery_unavailable");
    return send(res, 202, { verified: false });
  }
  function linkToken(value) {
    if (typeof value !== "string" || !/^[A-Za-z0-9_-]{43}$/.test(value)) fail(410, "invalid_recovery_link");
    return digest(value);
  }
  async function redeemAdminReset(req, res, db, now) {
    gateRecovery(req, now);
    const { token, newPassword } = await readJson(req, 4096);
    const tokenHash = linkToken(token);
    if (!db.validAdminReset(tokenHash, now)) fail(410, "invalid_recovery_link");
    newPasswordFor(newPassword);
    const newHash = await hashJob(() => passwordHash(newPassword));
    if (!db.consumeAdminReset(tokenHash, newHash, clock())) fail(410, "invalid_recovery_link");
    return send(res, 200, { ok: true });
  }
  async function redeemLink(req, res, db, purpose, now) {
    const { token, newPassword } = await readJson(req, 4096);
    const tokenHash = linkToken(token);
    const link = db.clientLink(tokenHash, purpose, now);
    if (!link) fail(410, "invalid_recovery_link");
    const expectedPasswordHash = db.clientPassword(link.clientId);
    if (purpose !== "invite" && !expectedPasswordHash) fail(410, "invalid_recovery_link");
    let newHash;
    if (purpose !== "verify") {
      newPasswordFor(newPassword);
      newHash = await hashJob(() => passwordHash(newPassword));
    }
    const session = purpose === "invite" ? randomToken() : null;
    const clientId = db.consumeClientLink({ tokenHash, purpose, now: clock(), expectedPasswordHash, newHash,
      session: session && { token: digest(session), expires: now + sessionLifetime * 1000 } });
    if (!clientId) fail(410, "invalid_recovery_link");
    if (!session) return send(res, 200, { ok: true });
    db.audit("client", "invite_accepted", clientId, null, new Date(now).toISOString());
    const client = db.client(clientId);
    return startSession(res, session, { role: "client", username: client.username, name: client.name }, req);
  }
  async function inviteDetails(req, res, db, now) {
    const { token } = await readJson(req, 2048);
    const link = db.clientLink(linkToken(token), "invite", now);
    if (!link) fail(410, "invalid_recovery_link");
    const client = db.client(link.clientId);
    return send(res, 200, { name: client.name, username: client.username });
  }

  function validateOpportunity(db, opportunityId) {
    if (opportunityId && !JSON.parse(db.setting("control") || "null")?.rows.some((row) => row.id === opportunityId)) {
      fail(422, "unknown_opportunity");
    }
  }

  async function upload(req, res, db, now, seed = false) {
    if (uploadActive) fail(429, "upload_in_progress");
    const filename = cleanFileName(header(req, "filename"));
    const ext = extension(filename);
    if (!Object.hasOwn(fileTypes, ext)) fail(415, "unsupported_file");
    const title = optionalText(header(req, "title"), 220) || filename;
    const ticketId = optionalId(header(req, "ticket"));
    const ticket = ticketId ? db.ticket(ticketId) : null;
    if (ticketId && !ticket) fail(404, "ticket_not_found");
    const opportunityId = optionalId(header(req, "opportunity")) || ticket?.opportunityId || null;
    if (opportunityId !== ticket?.opportunityId) validateOpportunity(db, opportunityId);
    // Opportunities and the initial import belong to the first customer.
    const requested = optionalId(header(req, "client"));
    const clientId = ticket?.clientId || requested || (opportunityId || seed ? legacyClientId : null);
    if (!clientId || (ticket && requested && requested !== ticket.clientId)
      || !(db.client(clientId) || (seed && clientId === legacyClientId))) {
      fail(422, "client_required");
    }
    uploadActive = true;
    try {
      const content = await readBody(req, maxFile);
      validateFile(content, ext);
      const id = db.addDocument({ id: randomUUID(), clientId, filename, title, ticketId, opportunityId,
        now: new Date(now).toISOString(), checksum: digest(content), content });
      return send(res, 201, { id });
    } finally {
      uploadActive = false;
    }
  }

  // Resolves who the request acts for. An administrator may open a customer's
  // portal through the Intranet, read-only.
  function context(req, db, token, now, method) {
    const session = token ? db.session(digest(token), now) : null;
    if (!session) return null;
    if (session.role === "client") return { role: "client", clientId: session.clientId, viewer: null };
    const params = new URLSearchParams(req.url.split("?", 2)[1]);
    const viewAs = req.headers["x-portal-view-as"] || params.get("ver");
    if (!viewAs) return { role: "admin", clientId: null, viewer: null };
    if (!["GET", "HEAD"].includes(method)) fail(403, "read_only_view");
    if (typeof viewAs !== "string" || viewAs.length > 64 || !db.client(viewAs)) fail(404, "client_not_found");
    return { role: "client", clientId: viewAs, viewer: "admin" };
  }

  async function clientFiles(req, res, db, ctx, client, op, method, now) {
    if (method !== "GET") fail(405, "method_not_allowed");
    if (!client.driveFolderId) fail(404, "drive_folder_missing");
    const files = needDrive();
    const stamp = new Date(now).toISOString();
    const actor = ctx.viewer || "client";
    try {
      if (op === "/files") {
        const params = new URLSearchParams(req.url.split("?", 2)[1]);
        const folderId = params.get("folder") || client.driveFolderId;
        const folder = await files.within(folderId, client.driveFolderId);
        if (folder.mimeType !== "application/vnd.google-apps.folder") fail(404, "drive_not_found");
        const items = await files.list(folder.id);
        return send(res, 200, {
          folder: { id: folder.id, name: folder.id === client.driveFolderId ? null : folder.name,
            root: folder.id === client.driveFolderId },
          items,
        });
      }
      const match = /^\/files\/([A-Za-z0-9_-]{10,128})\/(download|view)$/.exec(op);
      if (!match) fail(404, "not_found");
      const [, id, action] = match;
      const item = await files.within(id, client.driveFolderId);
      if (item.mimeType === "application/vnd.google-apps.folder") fail(404, "drive_not_found");
      const transfer = await files.open(item, action);
      db.audit(actor, action === "view" ? "file_viewed" : "file_downloaded", client.id, { file: item.name }, stamp);
      const inline = action === "view";
      res.writeHead(200, {
        ...portalHeaders,
        "Content-Type": transfer.type.startsWith("text/") ? transfer.type.split(";")[0] + "; charset=utf-8" : transfer.type,
        ...(transfer.length && /^\d+$/.test(transfer.length) ? { "Content-Length": transfer.length } : {}),
        "Content-Disposition": attachment(transfer.filename, inline ? "inline" : "attachment"),
        "Content-Security-Policy": inline && previewPolicy[transfer.type]
          ? previewPolicy[transfer.type] : "sandbox; default-src 'none'; img-src 'self'; style-src 'unsafe-inline'",
      });
      await pipeline(Readable.fromWeb(transfer.body), res);
    } catch (error) {
      if (error instanceof DriveError) fail(error.status, error.code);
      throw error;
    }
  }

  async function clientRoutes(req, res, db, ctx, op, method, token, now) {
    const client = db.client(ctx.clientId);
    if (!client) fail(401, "login_required");
    const readOnly = Boolean(ctx.viewer);
    const actor = ctx.viewer || "client";
    if (op === "/session" && method === "GET") {
      return send(res, 200, { role: "client", username: client.username, name: client.name,
        features: client.features, ...(readOnly ? { viewAs: true } : {}) });
    }
    if (op === "/recovery/email" && method === "POST") return await updateRecoveryEmail(req, res, db, client, now);
    if (op === "/intelligence" || op === "/intelligence.csv") {
      if (!client.features.intelligence) fail(403, "forbidden");
      if (method !== "GET") fail(405, "method_not_allowed");
      if (!readIntelligence) fail(503, "intelligence_unavailable");
      const params = new URLSearchParams(req.url.split("?", 2)[1]);
      const allowed = op.endsWith(".csv") ? ["family", "tab", "revision", "ver"] : ["family", "ver"];
      if ([...params].some(([key, value]) => !allowed.includes(key) || value.length > 64 || params.getAll(key).length > 1)) {
        fail(422, "intelligence_invalid_filter");
      }
      try {
        const result = await readIntelligence({ now, family: params.get("family") || "" });
        // The session might have been revoked by a reset during the read.
        if (!db.session(digest(token), clock())) fail(401, "login_required");
        if (op === "/intelligence") return send(res, 200, result);
        const body = intelligenceCsv(result, params.get("tab"), params.get("revision"));
        res.writeHead(200, { ...portalHeaders, "Content-Type": "text/csv; charset=utf-8",
          "Content-Security-Policy": "sandbox; default-src 'none'",
          "Content-Disposition": attachment("confenge-extra-" + params.get("tab") + ".csv") });
        return res.end(body);
      } catch (err) {
        if (err instanceof PortalError) throw err;
        const status = [422, 409, 503].includes(err.status) ? err.status : 503;
        if (status === 503) logger("warn", "extra_intelligence_unavailable", {});
        fail(status, status === 503 ? "intelligence_unavailable" : err.code);
      }
    }
    if (op === "/dashboard" && method === "GET") {
      const data = {
        client: { name: client.name, username: client.username, features: client.features,
          files: Boolean(client.driveFolderId) },
        tickets: db.tickets("client", client.id), documents: db.documents(client.id),
        control: client.features.control ? JSON.parse(db.setting("control") || "null") : null,
      };
      if (readOnly) {
        data.viewAs = true;
        db.audit("admin", "portal_viewed", client.id, null, new Date(now).toISOString());
        logger("info", "portal_admin_view", {});
      } else {
        data.recovery = { available: Boolean(deliverRecovery), email: maskedRecovery(client) };
      }
      return send(res, 200, data);
    }
    if (op === "/files" || op.startsWith("/files/")) return await clientFiles(req, res, db, ctx, client, op, method, now);
    const documentMatch = /^\/documents\/([a-f0-9-]{36})$/.exec(op);
    if (documentMatch && method === "GET") {
      const document = db.document(documentMatch[1]);
      if (!document || document.clientId !== client.id) fail(404, "document_not_found");
      db.audit(actor, "document_downloaded", client.id, { file: document.filename }, new Date(now).toISOString());
      return sendDocument(res, document);
    }
    const timestamp = new Date(now).toISOString();
    if (op === "/tickets" && method === "POST") {
      const { category, subject, body, opportunityId } = await readJson(req, 32 * 1024);
      if (!categories.has(category)) fail(422, "invalid_category");
      const id = randomUUID();
      const linked = optionalId(opportunityId);
      if (linked && !client.features.control) fail(422, "unknown_opportunity");
      validateOpportunity(db, linked);
      db.createTicket(id, client.id, category, cleanText(subject, 200), cleanText(body, 5000), linked, timestamp);
      return send(res, 201, { id });
    }
    const ticketMatch = /^\/tickets\/([a-f0-9-]{36})(\/messages)?$/.exec(op);
    if (ticketMatch) {
      const [, id, messages] = ticketMatch;
      const ticket = db.ticket(id);
      if (!ticket || ticket.clientId !== client.id) fail(404, "ticket_not_found");
      if (!messages && method === "GET") return send(res, 200, db.openTicket(id, "client", !readOnly));
      if (!messages && method === "PATCH") fail(403, "forbidden");
      if (messages && method === "POST") {
        const data = await readJson(req, 32 * 1024);
        db.addMessage(id, "client", cleanText(data.body, 5000), timestamp);
        return send(res, 201, { ok: true, createdAt: timestamp });
      }
    }
    if (["/control", "/documents", "/clients"].includes(op) || op.startsWith("/clients/") || op.startsWith("/drive/")) {
      fail(403, "forbidden");
    }
    fail(404, "not_found");
  }

  function sendDocument(res, document) {
    res.writeHead(200, { ...portalHeaders, "Content-Type": fileTypes[extension(document.filename)],
      "Content-Length": document.size, "Content-Disposition": attachment(document.filename),
      "Content-Security-Policy": "sandbox; default-src 'none'" });
    return res.end(document.content);
  }

  async function clientInput(data, files, partial = false) {
    const result = {};
    if (!partial || data.name !== undefined) result.name = cleanText(data.name, 120);
    if (!partial || data.email !== undefined) {
      const email = recoveryEmail(data.email);
      if (!email) fail(422, "invalid_recovery_email");
      result.email = email;
    }
    if (!partial || data.folder !== undefined) {
      if (data.folder == null || data.folder === "") {
        result.driveFolderId = null;
        result.driveFolderName = null;
      } else {
        const id = driveFolderId(data.folder);
        if (!id) fail(422, "invalid_drive_folder");
        try {
          const folder = await (files || needDrive()).folder(id);
          result.driveFolderId = folder.id;
          result.driveFolderName = folder.name;
        } catch (error) {
          if (error instanceof DriveError) fail(error.status === 503 ? 503 : 422, error.status === 503 ? error.code : "drive_folder_inaccessible");
          throw error;
        }
      }
    }
    return result;
  }

  async function adminRoutes(req, res, db, op, method, now) {
    const stamp = new Date(now).toISOString();
    if (op === "/session" && method === "GET") return send(res, 200, { role: "admin", username: adminUsername });
    if (op === "/dashboard" && method === "GET") {
      return send(res, 200, {
        tickets: db.tickets("admin", null), documents: db.documents(null),
        control: JSON.parse(db.setting("control") || "null"),
        clients: db.clients().map((client) => clientSummary(client, db, now)),
        drive: { configured: Boolean(drive?.configured), serviceAccount: drive?.serviceAccount || null },
        invites: Boolean(deliverRecovery),
        tools: { twenty: "https://gestao.confenge.com.br", postiz: "https://postiz.confenge.com.br" },
      });
    }
    if (op === "/clients" && method === "GET") {
      return send(res, 200, { clients: db.clients().map((client) => clientSummary(client, db, now)) });
    }
    if (op === "/clients" && method === "POST") {
      const data = await readJson(req, 8 * 1024);
      const username = typeof data.username === "string" ? data.username.trim() : "";
      if (!usernamePattern.test(username) || username.toLowerCase() === adminUsername.toLowerCase()) fail(422, "invalid_username");
      const input = await clientInput(data, null);
      const id = username.toLowerCase();
      if (!db.createClient({ id, username, features: {}, now: stamp, ...input })) fail(409, "username_taken");
      db.audit("admin", "client_created", id, null, stamp);
      const invite = data.sendInvite === false ? "skipped" : await sendInvite(db, id, now);
      return send(res, 201, { client: clientSummary(db.client(id), db, now), invite });
    }
    if (op === "/drive/folders" && method === "GET") {
      const files = needDrive();
      try {
        const linked = new Map(db.clients().filter((client) => client.driveFolderId)
          .map((client) => [client.driveFolderId, client.name]));
        const folders = await files.shareableFolders();
        return send(res, 200, { folders: folders.map((folder) => ({ ...folder, linkedTo: linked.get(folder.id) || null })) });
      } catch (error) {
        if (error instanceof DriveError) fail(error.status, error.code);
        throw error;
      }
    }
    const clientMatch = /^\/clients\/([a-z0-9._-]{1,64})(\/invite)?$/.exec(op);
    if (clientMatch) {
      const [, id, invite] = clientMatch;
      const client = db.client(id);
      if (!client) fail(404, "client_not_found");
      if (!invite && method === "GET") {
        return send(res, 200, { client: clientSummary(client, db, now), activity: db.auditEvents(id) });
      }
      if (!invite && method === "PATCH") {
        const data = await readJson(req, 8 * 1024);
        const input = await clientInput(data, null, true);
        if (data.disabled !== undefined) {
          if (typeof data.disabled !== "boolean") fail(422, "invalid_field");
          input.disabled = data.disabled;
        }
        db.updateClient(id, { ...input, now: stamp });
        db.audit("admin", input.disabled === true ? "client_disabled" : input.disabled === false ? "client_enabled" : "client_updated",
          id, null, stamp);
        return send(res, 200, { client: clientSummary(db.client(id), db, now) });
      }
      if (invite && method === "POST") {
        if (client.activated) fail(409, "client_already_active");
        if (client.disabledAt) fail(409, "client_disabled");
        const result = await sendInvite(db, id, now);
        if (result === "cooldown") fail(429, "recovery_cooldown");
        if (result !== "sent") fail(503, "recovery_unavailable");
        return send(res, 200, { invite: result, client: clientSummary(db.client(id), db, now) });
      }
    }
    if (op === "/control" && method === "POST") return await importControl(req, res, db, now);
    if (op === "/documents" && method === "POST") return await upload(req, res, db, now);
    const documentMatch = /^\/documents\/([a-f0-9-]{36})$/.exec(op);
    if (documentMatch && method === "GET") {
      const document = db.document(documentMatch[1]);
      if (!document) fail(404, "document_not_found");
      return sendDocument(res, document);
    }
    const ticketMatch = /^\/tickets\/([a-f0-9-]{36})(\/messages)?$/.exec(op);
    if (ticketMatch) {
      const [, id, messages] = ticketMatch;
      if (!db.ticket(id)) fail(404, "ticket_not_found");
      if (!messages && method === "GET") return send(res, 200, db.openTicket(id, "admin"));
      if (!messages && method === "PATCH") {
        const data = await readJson(req);
        const current = db.ticket(id);
        const category = data.category ?? current.category;
        const status = data.status ?? current.status;
        if (!categories.has(category) || !statuses.has(status)) fail(422, "invalid_status");
        db.updateTicket(id, category, status, stamp);
        return send(res, 200, { ok: true });
      }
      if (messages && method === "POST") {
        const data = await readJson(req, 32 * 1024);
        db.addMessage(id, "admin", cleanText(data.body, 5000), stamp);
        return send(res, 201, { ok: true, createdAt: stamp });
      }
    }
    if (op === "/tickets" && method === "POST") fail(403, "forbidden");
    if (op === "/recovery/email" || op.startsWith("/intelligence") || op.startsWith("/files")) fail(403, "forbidden");
    fail(404, "not_found");
  }

  async function sendInvite(db, id, now) {
    if (!deliverRecovery) return "unavailable";
    const client = db.client(id);
    if (!client.email || client.activated || client.disabledAt) return "unavailable";
    const deliver = prepareLink(db, id, "invite", client.email, null, now);
    if (!deliver) return "cooldown";
    const sent = await deliver();
    db.audit("admin", sent ? "invite_sent" : "invite_failed", id, null, new Date(now).toISOString());
    return sent ? "sent" : "failed";
  }

  async function importControl(req, res, db, now) {
    const snapshot = controlSnapshot(await readJson(req, 2 * 1024 * 1024), now);
    const previous = JSON.parse(db.setting("control") || "null");
    if (previous?.sourceUpdatedAt && snapshot.sourceUpdatedAt && snapshot.sourceUpdatedAt < previous.sourceUpdatedAt) {
      fail(409, "stale_control");
    }
    db.setSetting("control", JSON.stringify(snapshot));
    return send(res, 200, { updatedAt: snapshot.updatedAt, count: snapshot.rows.length });
  }

  const handle = async (req, res) => {
    try {
      const path = req.url.split("?", 1)[0];
      const { method } = req;
      if (pages.has(path)) {
        if (!["GET", "HEAD"].includes(method)) fail(405, "method_not_allowed");
        shell ||= readFileSync(new URL("./shell.html.template", import.meta.url), "utf8");
        res.writeHead(200, pageHeaders);
        return res.end(method === "HEAD" ? undefined : shell.replaceAll(
          "{{PORTAL_TITLE}}", path === "/portal-interno/" ? "Intranet" : "Área do cliente",
        ));
      }
      const op = path.slice(api.length);
      if (op === "/interface.css" && ["GET", "HEAD"].includes(method)) {
        interfaceStyle ||= readFileSync(new URL("./interface.css.template", import.meta.url), "utf8");
        res.writeHead(200, { ...portalHeaders, "Content-Type": "text/css; charset=utf-8" });
        return res.end(method === "HEAD" ? undefined : interfaceStyle);
      }
      if (!["GET", "HEAD"].includes(method) && req.headers.origin !== origin) fail(403, "invalid_origin");
      const now = clock();
      if (op === "/login" && method === "POST") return await login(req, res, now);

      const db = getStore();
      if (method === "POST") {
        if (op === "/recovery/request") return await requestRecovery(req, res, db, now);
        if (op === "/recovery/confirm") return await redeemLink(req, res, db, "verify", now);
        if (op === "/recovery/reset") return await redeemLink(req, res, db, "reset", now);
        if (op === "/recovery/admin/reset") return await redeemAdminReset(req, res, db, now);
        if (op === "/invite") return await inviteDetails(req, res, db, now);
        if (op === "/invite/accept") return await redeemLink(req, res, db, "invite", now);
      }
      const token = getSessionToken(req);
      const importAction = method === "POST" && ["/control", "/documents", "/finish-import"].includes(op);
      const authorization = req.headers.authorization || "";
      const setup = authorization.startsWith("Bearer ") && importAction ? getSetup() : {};
      const seed = importAction && !db.setting("import_closed") && now < Date.parse(setup.importExpiresAt)
        && equalDigest(authorization.slice(7), setup.importToken);
      if (seed) {
        if (op === "/control") return await importControl(req, res, db, now);
        if (op === "/documents") return await upload(req, res, db, now, true);
        db.setSetting("import_closed", new Date(now).toISOString());
        return send(res, 200, { ok: true, documents: db.documents(null).length,
          rows: JSON.parse(db.setting("control") || "null")?.rows.length || 0 });
      }
      if (op === "/logout" && method === "POST") {
        if (!token || !db.session(digest(token), now)) fail(401, "login_required");
        db.logout(digest(token));
        return send(res, 200, { ok: true }, { "Set-Cookie": sessionCookie("", 0) });
      }
      const ctx = context(req, db, token, now, method);
      if (!ctx) fail(401, "login_required");
      if (ctx.role === "client") return await clientRoutes(req, res, db, ctx, op, method, token, now);
      return await adminRoutes(req, res, db, op, method, now);
    } catch (error) {
      if (!(error instanceof PortalError)) {
        logger("error", "portal_failed", { error_code: error.code || error.name });
      }
      if (!res.headersSent) return send(res, error.status || 500, { error: error.status ? error.message : "portal_unavailable" });
      res.destroy();
    }
  };
  return { handle, close: () => store?.close() };
}
