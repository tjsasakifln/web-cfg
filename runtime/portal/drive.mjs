import { createSign } from "node:crypto";
import { readFileSync } from "node:fs";

// Read-only Google Drive access for the customer portal. The portal reaches
// Drive with its own service account; clients never receive Drive access.
const scope = "https://www.googleapis.com/auth/drive.readonly";
const filesApi = "https://www.googleapis.com/drive/v3/files";
const folderType = "application/vnd.google-apps.folder";
const fileFields = "id,name,mimeType,size,modifiedTime,parents,trashed";
const idPattern = /^[A-Za-z0-9_-]{10,128}$/;
const maxItems = 2000;
const maxDepth = 16;
const cacheLifetime = 60_000;

// Google editor files have no binary content; they are exported instead.
const exports = {
  "application/vnd.google-apps.document": {
    download: ["application/vnd.openxmlformats-officedocument.wordprocessingml.document", "docx"],
    view: ["application/pdf", "pdf"],
  },
  "application/vnd.google-apps.spreadsheet": {
    download: ["application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "xlsx"],
    view: ["application/pdf", "pdf"],
  },
  "application/vnd.google-apps.presentation": {
    download: ["application/vnd.openxmlformats-officedocument.presentationml.presentation", "pptx"],
    view: ["application/pdf", "pdf"],
  },
  "application/vnd.google-apps.drawing": {
    download: ["application/pdf", "pdf"],
    view: ["application/pdf", "pdf"],
  },
};
const previewable = new Set([
  "application/pdf", "image/png", "image/jpeg", "image/gif", "image/webp", "text/plain",
]);

export class DriveError extends Error {
  constructor(status, code) {
    super(code);
    this.status = status;
    this.code = code;
  }
}

export const isDriveId = (value) => typeof value === "string" && idPattern.test(value);

// Accepts a folder link copied from Drive or a bare folder id.
export function driveFolderId(value) {
  if (typeof value !== "string") return null;
  const text = value.trim();
  if (isDriveId(text)) return text;
  try {
    const url = new URL(text);
    if (url.protocol !== "https:" || !/^(drive|docs)\.google\.com$/.test(url.hostname)) return null;
    const match = /\/folders\/([A-Za-z0-9_-]+)/.exec(url.pathname);
    const id = match?.[1] || url.searchParams.get("id");
    return isDriveId(id) ? id : null;
  } catch {
    return null;
  }
}

export function describeFile(file) {
  const exported = exports[file.mimeType];
  const folder = file.mimeType === folderType;
  const viewType = exported ? exported.view[0] : file.mimeType;
  return {
    id: file.id,
    name: file.name,
    folder,
    mimeType: file.mimeType,
    size: file.size == null ? null : Number(file.size),
    modifiedAt: file.modifiedTime || null,
    downloadable: !folder && (Boolean(exported) || !file.mimeType.startsWith("application/vnd.google-apps.")),
    previewable: !folder && previewable.has(viewType),
  };
}

// Picks the bytes Drive must send for a download or an in-browser view.
export function transferPlan(file, mode) {
  const exported = exports[file.mimeType];
  if (exported) {
    const [type, ext] = exported[mode];
    const base = file.name.replace(/\.[A-Za-z0-9]{1,5}$/, "");
    return { exportType: type, type, filename: base + "." + ext };
  }
  if (file.mimeType.startsWith("application/vnd.google-apps.")) return null;
  if (mode === "view" && !previewable.has(file.mimeType)) return null;
  return { exportType: null, type: file.mimeType || "application/octet-stream", filename: file.name };
}

function loadCredentials(source) {
  if (!source) return null;
  const data = typeof source === "string" ? JSON.parse(readFileSync(source, "utf8")) : source;
  if (data?.type !== "service_account" || typeof data.client_email !== "string"
    || typeof data.private_key !== "string") {
    throw new Error("invalid_drive_credentials");
  }
  return { email: data.client_email, key: data.private_key, tokenUri: data.token_uri || "https://oauth2.googleapis.com/token" };
}

const base64url = (value) => Buffer.from(typeof value === "string" ? value : JSON.stringify(value)).toString("base64url");

export function createDrive({ credentials, fetchImpl = fetch, clock = Date.now, logger = () => {} } = {}) {
  let account = null;
  let loadError = null;
  try { account = loadCredentials(credentials); } catch (error) {
    loadError = error;
    logger("error", "portal_drive_credentials_invalid", { error_code: error.code || error.message });
  }
  let token = null;
  let tokenExpires = 0;
  let pendingToken = null;
  const metadata = new Map();

  const ensureAccount = () => {
    if (!account) throw new DriveError(503, loadError ? "drive_misconfigured" : "drive_unavailable");
  };

  async function accessToken() {
    if (token && clock() < tokenExpires - 60_000) return token;
    pendingToken ||= (async () => {
      const now = Math.floor(clock() / 1000);
      const unsigned = base64url({ alg: "RS256", typ: "JWT" }) + "." + base64url({
        iss: account.email, scope, aud: account.tokenUri, iat: now, exp: now + 3600,
      });
      const signature = createSign("RSA-SHA256").update(unsigned).sign(account.key).toString("base64url");
      const response = await fetchImpl(account.tokenUri, {
        method: "POST", signal: AbortSignal.timeout(8000),
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: new URLSearchParams({
          grant_type: "urn:ietf:params:oauth:grant-type:jwt-bearer", assertion: unsigned + "." + signature,
        }),
      });
      const body = await response.json().catch(() => ({}));
      if (!response.ok || typeof body.access_token !== "string") {
        logger("error", "portal_drive_token_failed", { status: response.status });
        throw new DriveError(503, "drive_unavailable");
      }
      token = body.access_token;
      tokenExpires = clock() + Number(body.expires_in || 3600) * 1000;
      return token;
    })().finally(() => { pendingToken = null; });
    return pendingToken;
  }

  async function request(path, params = {}, { raw = false, timeout = 10_000 } = {}) {
    ensureAccount();
    const url = new URL(filesApi + path);
    Object.entries({ supportsAllDrives: "true", ...params }).forEach(([key, value]) => url.searchParams.set(key, value));
    // The deadline covers the response headers only, so long transfers are not cut.
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeout);
    let response;
    try {
      response = await fetchImpl(url, {
        headers: { Authorization: "Bearer " + await accessToken() },
        signal: controller.signal,
      });
      if (!raw) return await handle(response, raw);
    } catch (error) {
      if (error instanceof DriveError) throw error;
      throw new DriveError(503, "drive_unavailable");
    } finally {
      clearTimeout(timer);
    }
    return handle(response, raw);
  }

  async function handle(response, raw) {
    if (response.status === 404 || response.status === 403) {
      await response.body?.cancel();
      throw new DriveError(404, "drive_not_found");
    }
    if (!response.ok) {
      await response.body?.cancel();
      logger("warn", "portal_drive_request_failed", { status: response.status });
      throw new DriveError(503, "drive_unavailable");
    }
    return raw ? response : response.json();
  }

  async function file(id) {
    if (!isDriveId(id)) throw new DriveError(404, "drive_not_found");
    const cached = metadata.get(id);
    if (cached && clock() < cached.expires) return cached.value;
    const value = await request("/" + encodeURIComponent(id), { fields: fileFields });
    if (value.trashed) throw new DriveError(404, "drive_not_found");
    metadata.set(id, { value, expires: clock() + cacheLifetime });
    if (metadata.size > 5000) metadata.delete(metadata.keys().next().value);
    return value;
  }

  // Confirms that an item lives inside the client's folder before serving it.
  async function within(id, rootId) {
    if (!isDriveId(id) || !isDriveId(rootId)) throw new DriveError(404, "drive_not_found");
    if (id === rootId) return file(id);
    const target = await file(id);
    let frontier = target.parents || [];
    for (let depth = 0; depth < maxDepth && frontier.length; depth++) {
      if (frontier.includes(rootId)) return target;
      const parents = await Promise.all(frontier.slice(0, 4).map((parent) => file(parent).catch(() => null)));
      frontier = [...new Set(parents.flatMap((parent) => parent?.parents || []))];
    }
    throw new DriveError(404, "drive_not_found");
  }

  async function list(folderId, { foldersOnly = false } = {}) {
    const items = [];
    let pageToken = "";
    do {
      const query = `'${folderId}' in parents and trashed = false` + (foldersOnly ? ` and mimeType = '${folderType}'` : "");
      const page = await request("", {
        q: query, includeItemsFromAllDrives: "true", pageSize: "1000", orderBy: "folder,name_natural",
        fields: `nextPageToken,files(${fileFields})`, ...(pageToken ? { pageToken } : {}),
      });
      items.push(...(page.files || []));
      pageToken = page.nextPageToken || "";
    } while (pageToken && items.length < maxItems);
    return items.slice(0, maxItems);
  }

  return {
    get configured() { return Boolean(account); },
    get serviceAccount() { return account?.email || null; },
    file,
    within,
    async folder(id) {
      const value = await file(id);
      if (value.mimeType !== folderType) throw new DriveError(422, "drive_not_folder");
      return value;
    },
    async list(folderId) {
      return (await list(folderId)).map(describeFile);
    },
    // Folders shared with the service account, and their direct subfolders,
    // so the Intranet can offer them when a client is configured.
    async shareableFolders() {
      const roots = await request("", {
        q: `sharedWithMe = true and mimeType = '${folderType}' and trashed = false`,
        includeItemsFromAllDrives: "true", pageSize: "50", fields: `files(${fileFields})`,
      });
      const result = [];
      for (const root of (roots.files || []).slice(0, 20)) {
        result.push({ id: root.id, name: root.name, parent: null });
        for (const child of await list(root.id, { foldersOnly: true })) {
          result.push({ id: child.id, name: child.name, parent: root.name });
        }
      }
      return result.slice(0, 500);
    },
    async open(item, mode) {
      const plan = transferPlan(item, mode);
      if (!plan) throw new DriveError(415, "drive_unsupported");
      const response = plan.exportType
        ? await request("/" + encodeURIComponent(item.id) + "/export", { mimeType: plan.exportType }, { raw: true, timeout: 60_000 })
        : await request("/" + encodeURIComponent(item.id), { alt: "media" }, { raw: true, timeout: 60_000 });
      return { ...plan, length: response.headers.get("content-length"), body: response.body };
    },
  };
}
