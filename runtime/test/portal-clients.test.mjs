import assert from "node:assert/strict";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import http from "node:http";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { DatabaseSync } from "node:sqlite";
import { createPortal } from "../portal/server.mjs";
import { createDrive, driveFolderId } from "../portal/drive.mjs";
import { digest, passwordHash } from "../portal/security.mjs";
import { fakeGoogle } from "./fixtures/fake-drive.mjs";

async function harness(t, { directory = mkdtempSync(join(tmpdir(), "cfg-clients-")), setup } = {}) {
  const initial = "Initial fixture password";
  writeFileSync(join(directory, "setup.json"), JSON.stringify(setup || {
    admin: await passwordHash(initial), adminActivation: digest("activation"),
  }));
  const google = fakeGoogle();
  const delivery = [];
  let portal;
  const server = http.createServer((req, res) => portal.handle(req, res));
  t.after(async () => {
    await new Promise((resolve) => server.close(resolve));
    portal?.close();
    rmSync(directory, { recursive: true, force: true });
  });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const origin = "http://127.0.0.1:" + server.address().port;
  const drive = createDrive({ credentials: google.credentials, fetchImpl: google.fetchImpl });
  portal = createPortal({ origin, directory, drive, deliverRecovery: async (mail) => { delivery.push(mail); } });
  const call = (path, { method = "GET", cookie, json, headers = {} } = {}) => fetch(origin + "/api/portal" + path, {
    method, headers: { Origin: origin, ...headers, ...(cookie ? { Cookie: cookie } : {}),
      ...(json ? { "Content-Type": "application/json" } : {}) },
    body: json ? JSON.stringify(json) : undefined,
  });
  const cookieFor = (response) => response.headers.get("set-cookie").split(";")[0];
  return { call, cookieFor, delivery, google, initial, directory };
}

test("folder links and bare ids resolve to a Drive folder id", () => {
  assert.equal(driveFolderId("https://drive.google.com/drive/folders/ROOT_ALFA_001?usp=sharing"), "ROOT_ALFA_001");
  assert.equal(driveFolderId("https://drive.google.com/drive/u/0/folders/ROOT_ALFA_001"), "ROOT_ALFA_001");
  assert.equal(driveFolderId(" ROOT_ALFA_001 "), "ROOT_ALFA_001");
  assert.equal(driveFolderId("https://evil.example/drive/folders/ROOT_ALFA_001"), null);
  assert.equal(driveFolderId("../etc"), null);
});

test("admin creates clients without a deploy; each client sees only its own Drive folder", async (t) => {
  const { call, cookieFor, delivery, initial } = await harness(t);
  const admin = cookieFor(await call("/login", { method: "POST", json: {
    role: "admin", username: "admincfg", password: initial, activationCode: "activation", newPassword: "Admin password fixture",
  } }));
  const dashboard = await (await call("/dashboard", { cookie: admin })).json();
  assert.deepEqual(dashboard.drive, { configured: true, serviceAccount: "portal@fixture.iam.gserviceaccount.com" });
  const folders = await (await call("/drive/folders", { cookie: admin })).json();
  assert.deepEqual(folders.folders.map((item) => item.id), ["SHARED_ROOT_1", "ROOT_ALFA_001", "ROOT_BETA_001"]);

  const create = (json) => call("/clients", { method: "POST", cookie: admin, json });
  assert.equal((await create({ name: "Alfa", username: "admincfg", email: "a@example.test", folder: "ROOT_ALFA_001" })).status, 422);
  assert.equal((await create({ name: "Alfa", username: "x", email: "a@example.test", folder: "ROOT_ALFA_001" })).status, 422);
  assert.equal((await create({ name: "Alfa", username: "alfa", email: "a@example.test", folder: "MISSING_FOLDER1" })).status, 422);
  assert.equal((await create({ name: "Alfa", username: "alfa", email: "a@example.test", folder: "PDF_ALFA_0001" })).status, 422);
  const created = await create({ name: "Construtora Alfa", username: "Alfa", email: "a@example.test",
    folder: "https://drive.google.com/drive/folders/ROOT_ALFA_001?usp=sharing" });
  assert.equal(created.status, 201);
  const alfa = await created.json();
  assert.equal(alfa.invite, "sent");
  assert.equal(alfa.client.driveFolderName, "Cliente Alfa");
  assert.equal(alfa.client.activated, false);
  assert.equal((await create({ name: "Outra", username: "ALFA", email: "b@example.test", folder: "" })).status, 409);
  assert.equal((await create({ name: "Beta", username: "beta", email: "b@example.test", folder: "ROOT_BETA_001" })).status, 201);
  assert.equal(delivery.length, 2);
  assert.equal(delivery[0].purpose, "invite");
  assert.equal(delivery[0].username, "Alfa");
  assert.match(delivery[0].url, /\/area-do-cliente\/#convite=[\w-]{43}$/);

  // The pending client cannot log in before accepting the invite.
  assert.equal((await call("/login", { method: "POST", json: { role: "client", username: "alfa", password: "anything at all" } })).status, 401);
  const token = new URL(delivery[0].url).hash.split("=")[1];
  assert.deepEqual(await (await call("/invite", { method: "POST", json: { token } })).json(), { name: "Construtora Alfa", username: "Alfa" });
  assert.equal((await call("/invite/accept", { method: "POST", json: { token, newPassword: "short" } })).status, 422);
  const accepted = await call("/invite/accept", { method: "POST", json: { token, newPassword: "Alfa password fixture" } });
  assert.equal(accepted.status, 200);
  const alfaCookie = cookieFor(accepted);
  assert.equal((await call("/invite/accept", { method: "POST", json: { token, newPassword: "Alfa password fixture" } })).status, 410);
  const relogin = await call("/login", { method: "POST", json: { role: "client", username: "alfa", password: "Alfa password fixture" } });
  assert.equal(relogin.status, 200);
  assert.equal((await relogin.json()).name, "Construtora Alfa");
  const session = await (await call("/session", { cookie: alfaCookie })).json();
  assert.equal(session.username, "Alfa");

  const files = await (await call("/files", { cookie: alfaCookie })).json();
  assert.equal(files.folder.root, true);
  assert.deepEqual(files.items.map((item) => [item.id, item.folder, item.previewable]),
    [["SUB_ALFA_0001", true, false], ["PDF_ALFA_0001", false, true]]);
  const sub = await (await call("/files?folder=SUB_ALFA_0001", { cookie: alfaCookie })).json();
  assert.equal(sub.folder.name, "Projeto 2026");
  const doc = sub.items.find((item) => item.id === "DOC_ALFA_0001");
  assert.deepEqual([doc.downloadable, doc.previewable], [true, true]);
  assert.equal((await call("/files?folder=ROOT_BETA_001", { cookie: alfaCookie })).status, 404);
  assert.equal((await call("/files?folder=SHARED_ROOT_1", { cookie: alfaCookie })).status, 404);
  assert.equal((await call("/files/PDF_BETA_0001/download", { cookie: alfaCookie })).status, 404);

  const download = await call("/files/PDF_ALFA_0001/download", { cookie: alfaCookie });
  assert.equal(download.status, 200);
  assert.match(download.headers.get("content-disposition"), /^attachment; filename="Laudo.pdf"/);
  assert.equal(await download.text(), "%PDF-1.4 laudo");
  const view = await call("/files/PDF_ALFA_0001/view", { cookie: alfaCookie });
  assert.match(view.headers.get("content-disposition"), /^inline;/);
  assert.equal(view.headers.get("content-type"), "application/pdf");
  await view.text();
  const exported = await call("/files/DOC_ALFA_0001/download", { cookie: alfaCookie });
  assert.match(exported.headers.get("content-disposition"), /Memorial\.docx/);
  assert.match(await exported.text(), /wordprocessingml/);
  assert.equal((await call("/files/ZIP_ALFA_0001/view", { cookie: alfaCookie })).status, 415);
  assert.equal((await call("/clients", { cookie: alfaCookie })).status, 403);
  assert.equal((await call("/drive/folders", { cookie: alfaCookie })).status, 403);

  // Tickets stay with the client that opened them.
  const opened = await call("/tickets", { method: "POST", cookie: alfaCookie, json: {
    category: "documentos", subject: "Revisão", body: "Preciso da revisão." } });
  const ticketId = (await opened.json()).id;
  const betaToken = new URL(delivery[1].url).hash.split("=")[1];
  const beta = cookieFor(await call("/invite/accept", { method: "POST", json: { token: betaToken, newPassword: "Beta password fixture" } }));
  assert.deepEqual((await (await call("/dashboard", { cookie: beta })).json()).tickets, []);
  assert.equal((await call("/tickets/" + ticketId, { cookie: beta })).status, 404);
  assert.equal((await call("/tickets/" + ticketId + "/messages", { method: "POST", cookie: beta, json: { body: "x" } })).status, 404);
  const adminTickets = (await (await call("/dashboard", { cookie: admin })).json()).tickets;
  assert.equal(adminTickets[0].clientName, "Construtora Alfa");

  // The administrator sees the client's portal as the client sees it, read-only.
  const asAlfa = { "X-Portal-View-As": "alfa" };
  const viewed = await (await call("/dashboard", { cookie: admin, headers: asAlfa })).json();
  assert.equal(viewed.viewAs, true);
  assert.equal(viewed.recovery, undefined);
  assert.equal(viewed.client.name, "Construtora Alfa");
  assert.equal(viewed.tickets.length, 1);
  assert.equal((await (await call("/session", { cookie: admin, headers: asAlfa })).json()).viewAs, true);
  assert.equal((await call("/files", { cookie: admin, headers: asAlfa })).status, 200);
  assert.equal((await call("/files/PDF_ALFA_0001/view?ver=alfa", { cookie: admin })).status, 200);
  assert.equal((await call("/files/PDF_BETA_0001/view?ver=alfa", { cookie: admin })).status, 404);
  assert.equal((await call("/files", { cookie: admin })).status, 403);
  assert.equal((await call("/tickets", { method: "POST", cookie: admin, headers: asAlfa, json: {
    category: "outro", subject: "x", body: "x" } })).status, 403);
  assert.equal((await call("/recovery/email", { method: "POST", cookie: admin, headers: asAlfa, json: {} })).status, 403);
  assert.equal((await call("/dashboard", { cookie: admin, headers: { "X-Portal-View-As": "nobody" } })).status, 404);
  await call("/tickets/" + ticketId + "/messages", { method: "POST", cookie: admin, json: { body: "Em andamento." } });
  const peek = await (await call("/tickets/" + ticketId, { cookie: admin, headers: asAlfa })).json();
  assert.equal(peek.ticket.unread, true);
  assert.equal((await (await call("/dashboard", { cookie: alfaCookie })).json()).tickets[0].unread, true);
  const detail = await (await call("/clients/alfa", { cookie: admin })).json();
  assert.ok(detail.activity.some((event) => event.action === "portal_viewed" && event.actor === "admin"));
  assert.ok(detail.activity.some((event) => event.action === "file_downloaded" && event.actor === "client"));
  assert.equal((await call("/logout", { method: "POST", cookie: admin, headers: asAlfa })).status, 200);
  const adminAgain = cookieFor(await call("/login", { method: "POST", json: {
    role: "admin", username: "admincfg", password: "Admin password fixture" } }));

  // Editing and disabling take effect immediately.
  const moved = await call("/clients/beta", { method: "PATCH", cookie: adminAgain, json: { folder: "SUB_ALFA_0001", name: "Beta S.A." } });
  assert.equal((await moved.json()).client.driveFolderName, "Projeto 2026");
  assert.equal((await call("/clients/alfa/invite", { method: "POST", cookie: adminAgain })).status, 409);
  assert.equal((await call("/clients/alfa", { method: "PATCH", cookie: adminAgain, json: { disabled: true } })).status, 200);
  assert.equal((await call("/session", { cookie: alfaCookie })).status, 401);
  assert.equal((await call("/login", { method: "POST", json: { role: "client", username: "alfa", password: "Alfa password fixture" } })).status, 401);
  assert.equal((await call("/clients/alfa", { method: "PATCH", cookie: adminAgain, json: { disabled: false } })).status, 200);
  assert.equal((await call("/login", { method: "POST", json: { role: "client", username: "alfa", password: "Alfa password fixture" } })).status, 200);
});

test("the single-client database migrates into the first client without losing sessions or history", async (t) => {
  const directory = mkdtempSync(join(tmpdir(), "cfg-legacy-"));
  const password = await passwordHash("Legacy client password");
  const legacy = new DatabaseSync(join(directory, "portal.sqlite"));
  legacy.exec(`
    CREATE TABLE accounts (role TEXT PRIMARY KEY CHECK(role IN ('client','admin')), password TEXT NOT NULL);
    CREATE TABLE sessions (token TEXT PRIMARY KEY, role TEXT NOT NULL REFERENCES accounts(role), expires_at INTEGER NOT NULL);
    CREATE TABLE tickets (id TEXT PRIMARY KEY, category TEXT NOT NULL, status TEXT NOT NULL, subject TEXT NOT NULL,
      opportunity_id TEXT, updated_at TEXT NOT NULL, max_message INTEGER NOT NULL DEFAULT 0,
      read_client INTEGER NOT NULL DEFAULT 0, read_admin INTEGER NOT NULL DEFAULT 0);
    CREATE TABLE recovery_addresses (role TEXT PRIMARY KEY REFERENCES accounts(role), email TEXT NOT NULL, verified_at INTEGER NOT NULL);
  `);
  legacy.prepare("INSERT INTO accounts VALUES ('client', ?)").run(password);
  legacy.prepare("INSERT INTO sessions VALUES (?, 'client', ?)").run(digest("A".repeat(43)), Date.now() + 3600_000);
  legacy.prepare("INSERT INTO tickets (id, category, status, subject, updated_at) VALUES (?, 'outro', 'aberto', 'Antigo', ?)")
    .run("00000000-0000-0000-0000-000000000001", new Date().toISOString());
  legacy.prepare("INSERT INTO recovery_addresses VALUES ('client', 'extra@example.test', 1)").run();
  legacy.close();
  const { call } = await harness(t, { directory, setup: {} });
  const cookie = "__Secure-cfg_portal=" + "A".repeat(43);
  const session = await (await call("/session", { cookie })).json();
  assert.equal(session.username, "EXTRA");
  assert.deepEqual(session.features, { control: true, intelligence: true });
  const dashboard = await (await call("/dashboard", { cookie })).json();
  assert.equal(dashboard.tickets[0].subject, "Antigo");
  assert.equal(dashboard.recovery.email, "e•••@example.test");
  assert.equal(dashboard.client.files, false);
  assert.equal((await call("/files", { cookie })).status, 404);
  assert.equal((await call("/login", { method: "POST", json: { role: "client", username: "extra", password: "Legacy client password" } })).status, 200);
});

test("preloaded documents and control stay scoped to the legacy customer before its first login", async (t) => {
  const directory = mkdtempSync(join(tmpdir(), "cfg-pending-extra-"));
  const initial = "Fixture temporary access";
  const activationCode = "Fixture first admin access";
  const id = "00000000-0000-0000-0000-000000000020";
  const content = Buffer.from("%PDF-1.7\nFixture legacy document\n");
  const legacy = new DatabaseSync(join(directory, "portal.sqlite"));
  legacy.exec(`
    CREATE TABLE documents (
      id TEXT PRIMARY KEY, filename TEXT NOT NULL, title TEXT NOT NULL, ticket_id TEXT, opportunity_id TEXT,
      created_at TEXT NOT NULL, size INTEGER NOT NULL, checksum TEXT NOT NULL, content BLOB NOT NULL
    );
    CREATE TABLE settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
  `);
  legacy.prepare("INSERT INTO documents VALUES (?, 'Legado.pdf', 'Documento importado', NULL, NULL, ?, ?, ?, ?)")
    .run(id, new Date().toISOString(), content.length, "fixture-checksum", content);
  const control = { rows: [{ id: "fixture", object: "Opportunity fixture" }] };
  legacy.prepare("INSERT INTO settings VALUES ('control', ?)").run(JSON.stringify(control));
  legacy.close();

  const hash = await passwordHash(initial);
  const { call, cookieFor } = await harness(t, { directory, setup: {
    client: hash, admin: hash, adminActivation: digest(activationCode),
  } });
  const admin = cookieFor(await call("/login", { method: "POST", json: {
    role: "admin", username: "admincfg", password: initial, activationCode, newPassword: "Fixture active admin password",
  } }));
  const pending = (await (await call("/clients", { cookie: admin })).json()).clients[0];
  assert.equal(pending.id, "extra");
  assert.equal(pending.activated, false);
  const headers = { "X-Portal-View-As": "extra" };
  const view = await (await call("/dashboard", { cookie: admin, headers })).json();
  assert.deepEqual(view.documents.map(({ id }) => id), [id]);
  assert.deepEqual(view.control, control);
  assert.equal((await call("/documents/" + id, { cookie: admin, headers })).status, 200);
  assert.equal((await call("/dashboard?ver=extra")).status, 401);

  const signin = (password, newPassword) => call("/login", { method: "POST", json: {
    role: "client", username: "EXTRA", password, newPassword,
  } });
  await call("/clients/extra", { method: "PATCH", cookie: admin, json: { disabled: true } });
  assert.equal((await signin(initial)).status, 401);
  await call("/clients/extra", { method: "PATCH", cookie: admin, json: { disabled: false } });
  assert.equal((await signin(initial)).status, 409);
  const active = await signin(initial, "Fixture active client password");
  assert.equal(active.status, 200);
  const client = cookieFor(active);
  const dashboard = await (await call("/dashboard", { cookie: client })).json();
  assert.deepEqual(dashboard.documents, view.documents);
  assert.deepEqual(dashboard.control, view.control);
  assert.equal((await signin(initial)).status, 401);
});
