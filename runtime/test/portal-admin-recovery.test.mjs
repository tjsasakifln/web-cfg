import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import http from "node:http";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { DatabaseSync } from "node:sqlite";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { digest, passwordHash } from "../portal/security.mjs";
import { createPortal } from "../portal/server.mjs";

test("operator-issued Intranet reset is expiring, single-use and isolated from client accounts", async (t) => {
  const directory = mkdtempSync(join(tmpdir(), "cfg-admin-reset-"));
  const initial = "Fixture temporary password";
  const original = "Fixture original password";
  const next = "Fixture replacement password";
  const activationCode = "Fixture admin activation";
  const initialHash = await passwordHash(initial);
  writeFileSync(join(directory, "setup.json"), JSON.stringify({
    client: initialHash, admin: initialHash, adminActivation: digest(activationCode),
  }));
  let portal;
  let time = Date.now();
  const server = http.createServer((req, res) => portal.handle(req, res));
  t.after(async () => {
    await new Promise((resolve) => server.close(resolve));
    portal?.close();
    rmSync(directory, { recursive: true, force: true });
  });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const origin = "http://127.0.0.1:" + server.address().port;
  portal = createPortal({ origin, directory, clock: () => time });
  const call = (path, json, cookie, requestOrigin = origin) => fetch(origin + "/api/portal" + path, {
    method: json ? "POST" : "GET",
    headers: { Origin: requestOrigin, ...(json ? { "Content-Type": "application/json" } : {}), ...(cookie ? { Cookie: cookie } : {}) },
    ...(json ? { body: JSON.stringify(json) } : {}),
  });
  async function login(role, username, password, fields = {}) {
    const result = await call("/login", { role, username, password, ...fields });
    assert.equal(result.status, 200);
    return result.headers.get("set-cookie").split(";")[0];
  }
  const client = await login("client", "extra", initial, { newPassword: original });
  const admin = await login("admin", "admincfg", initial, { newPassword: original, activationCode });
  const db = new DatabaseSync(join(directory, "portal.sqlite"));
  t.after(() => db.close());
  db.prepare("INSERT INTO sessions (token, role, expires_at) VALUES (?, ?, ?)").run("legacy-admin", "admin", time + 86_400_000);
  db.prepare("INSERT INTO sessions (token, role, expires_at) VALUES (?, ?, ?)").run("legacy-client", "client", time + 86_400_000);

  const cli = fileURLToPath(new URL("../portal/issue-admin-reset.mjs", import.meta.url));
  const issue = () => {
    const url = new URL(execFileSync(process.execPath, [cli, directory], { encoding: "utf8" }).trim());
    assert.equal(url.origin, "https://confenge.com.br");
    assert.equal(url.pathname, "/portal-interno/");
    assert.match(url.hash, /^#redefinir-admin=[A-Za-z0-9_-]{43}$/);
    return url.hash.slice("#redefinir-admin=".length);
  };
  const resetPath = "/recovery/admin/reset";
  const old = issue();
  time = Date.now() + 60 * 60 * 1000;
  assert.equal((await call(resetPath, { token: old, newPassword: next })).status, 410);
  time = Date.now();
  const superseded = issue();
  const token = issue();
  assert.equal(db.prepare("SELECT token_hash FROM admin_reset").get().token_hash, digest(token));
  assert.equal((await call(resetPath, { token: superseded, newPassword: next })).status, 410);
  assert.equal((await call(resetPath, { token, newPassword: next }, null, "https://other.example")).status, 403);
  assert.equal((await call("/recovery/reset", { token, newPassword: next })).status, 410);
  assert.equal((await call(resetPath, { token, newPassword: "too short" })).status, 422);
  assert.equal((await call("/session", null, admin)).status, 200);
  assert.ok(await login("admin", "admincfg", original));

  const results = await Promise.all([
    call(resetPath, { token, newPassword: next }),
    call(resetPath, { token, newPassword: next }),
  ]);
  assert.deepEqual(results.map((result) => result.status).sort(), [200, 410]);
  assert.equal((await call(resetPath, { token, newPassword: next })).status, 410);
  assert.equal((await call("/session", null, admin)).status, 401);
  assert.equal((await call("/session", null, client)).status, 200);
  assert.equal((await call("/login", { role: "admin", username: "admincfg", password: original })).status, 401);
  assert.ok(await login("admin", "admincfg", next));
  assert.ok(await login("client", "extra", original));
  assert.equal(db.prepare("SELECT COUNT(*) AS count FROM admin_reset").get().count, 0);
  assert.deepEqual(db.prepare("SELECT role FROM sessions").all().map((row) => row.role), ["client"]);
  const events = db.prepare("SELECT action, detail FROM audit_events WHERE action LIKE 'admin_reset_%' ORDER BY id").all();
  assert.deepEqual(events.map((row) => row.action), Array(3).fill("admin_reset_issued").concat("admin_reset_completed"));
  assert.ok(events.every((row) => row.detail === null));
});
