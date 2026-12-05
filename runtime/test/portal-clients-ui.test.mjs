import assert from "node:assert/strict";
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import http from "node:http";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { createDrive } from "../portal/drive.mjs";
import { createPortal } from "../portal/server.mjs";
import { digest, passwordHash } from "../portal/security.mjs";
import { fakeGoogle } from "./fixtures/fake-drive.mjs";

const assets = new Map([
  ["/assets/portal/portal.js", "text/javascript; charset=utf-8"],
  ["/assets/portal/intelligence.js", "text/javascript; charset=utf-8"],
  ["/assets/archivo-var-latin-b19be0f7.woff2", "font/woff2"],
  ["/assets/logo-confenge-white-500-1677038e.png", "image/png"],
  ["/styles-tokens.css", "text/css; charset=utf-8"],
]);
const visible = { state: "visible", timeout: 5000 };

test("Intranet registers a client, the invite opens the Drive folder, and the admin views it read-only", { timeout: 60_000 }, async (t) => {
  const { chromium } = await import(process.env.PORTAL_PLAYWRIGHT_PACKAGE || "playwright");
  const directory = mkdtempSync(join(tmpdir(), "cfg-clients-ui-"));
  const initial = "Fixture temporary password";
  writeFileSync(join(directory, "setup.json"), JSON.stringify({
    admin: await passwordHash(initial), adminActivation: digest("fixture activation"),
  }));
  const google = fakeGoogle();
  const mail = [];
  let portal;
  const server = http.createServer((req, res) => {
    const path = req.url.split("?")[0];
    if (assets.has(path)) {
      res.writeHead(200, { "Content-Type": assets.get(path) });
      return res.end(readFileSync(new URL("../.." + path, import.meta.url)));
    }
    if (path === "/favicon.ico") {
      res.writeHead(204);
      return res.end();
    }
    return portal.handle(req, res);
  });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const origin = "http://127.0.0.1:" + server.address().port;
  portal = createPortal({ directory, origin, drive: createDrive({ credentials: google.credentials, fetchImpl: google.fetchImpl }),
    deliverRecovery: async (message) => { mail.push(message); } });
  const browser = await chromium.launch({
    ...(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {}),
    args: ["--no-sandbox"],
  });
  t.after(async () => {
    await browser.close();
    await new Promise((resolve) => server.close(resolve));
    portal.close();
    rmSync(directory, { recursive: true, force: true });
  });
  const errors = [];
  const adminContext = await browser.newContext({ viewport: { width: 1280, height: 860 } });
  const admin = await adminContext.newPage();
  admin.on("pageerror", (error) => errors.push(error.message));
  await admin.goto(origin + "/portal-interno/");
  await admin.getByLabel("Usuário").fill("admincfg");
  await admin.getByLabel("Senha", { exact: true }).fill(initial);
  await admin.getByLabel("Código de ativação (primeiro acesso)").fill("fixture activation");
  await admin.getByRole("button", { name: "Entrar", exact: true }).click();
  await admin.getByLabel("Nova senha", { exact: true }).fill("Fixture admin password");
  await admin.getByLabel("Confirme a nova senha", { exact: true }).fill("Fixture admin password");
  await admin.getByRole("button", { name: "Criar senha e entrar" }).click();
  const nav = admin.getByRole("navigation", { name: "Navegação do portal" });
  await nav.getByRole("link", { name: "Clientes" }).click();
  await admin.getByText("portal@fixture.iam.gserviceaccount.com").waitFor(visible);

  await admin.getByRole("button", { name: "Novo cliente" }).first().click();
  const form = admin.getByRole("dialog", { name: "Novo cliente" });
  await form.getByLabel("Nome do cliente").fill("Construtora Alfa");
  await form.getByLabel("Usuário de acesso").fill("alfa");
  await form.getByLabel("E-mail do cliente").fill("alfa@example.test");
  const folders = form.getByLabel("Pasta do Google Drive");
  await admin.waitForFunction(() => !document.querySelector("[role=dialog] select").disabled);
  await folders.selectOption("ROOT_ALFA_001");
  await form.getByRole("button", { name: "Cadastrar e enviar convite" }).click();
  await admin.getByText("Convite enviado para alfa@example.test.", { exact: false }).waitFor(visible);
  await admin.getByText("Convite pendente", { exact: true }).waitFor(visible);
  assert.equal(mail.length, 1);
  assert.equal(mail[0].purpose, "invite");

  const client = await browser.newPage({ viewport: { width: 390, height: 844 } });
  client.on("pageerror", (error) => errors.push(error.message));
  await client.goto(mail[0].url.replace(/^https?:\/\/[^/]+/, origin));
  await client.getByRole("heading", { name: "Olá, Construtora Alfa" }).waitFor(visible);
  assert.equal(new URL(client.url()).hash, "");
  await client.getByLabel("Crie sua senha", { exact: true }).fill("Fixture client password");
  await client.getByLabel("Confirme a senha", { exact: true }).fill("Fixture client password");
  await client.getByRole("button", { name: "Criar senha e entrar" }).click();
  await client.getByRole("heading", { name: "O que você quer fazer?" }).waitFor(visible);
  await client.getByRole("navigation", { name: "Navegação do portal" }).getByRole("link", { name: "Documentos" }).click();
  await client.getByText("Laudo.pdf", { exact: true }).waitFor(visible);
  assert.equal(await client.getByRole("link", { name: "Visualizar Laudo.pdf (nova aba)" }).getAttribute("href"),
    "/api/portal/files/PDF_ALFA_0001/view");
  await client.getByRole("button", { name: /Projeto 2026/ }).click();
  await client.getByText("Memorial", { exact: true }).waitFor(visible);
  const [download] = await Promise.all([client.waitForEvent("download"),
    client.getByRole("link", { name: "Baixar Pranchas.zip" }).click()]);
  assert.equal(download.suggestedFilename(), "Pranchas.zip");
  await client.getByRole("button", { name: "Pasta do atendimento" }).click();
  await client.getByText("Laudo.pdf", { exact: true }).waitFor(visible);
  assert.ok(await client.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth));

  await admin.getByRole("button", { name: "Atualizar dados" }).click();
  await admin.getByText("Ativo · último acesso", { exact: false }).waitFor(visible);
  const [view] = await Promise.all([adminContext.waitForEvent("page"),
    admin.getByRole("link", { name: "Ver o portal de Construtora Alfa (nova aba)" }).click()]);
  view.on("pageerror", (error) => errors.push(error.message));
  await view.getByText("Visualizando como Construtora Alfa", { exact: false }).waitFor(visible);
  assert.equal(await view.getByRole("button", { name: "Nova solicitação" }).count(), 0);
  assert.equal(await view.getByRole("button", { name: "Sair" }).count(), 0);
  await view.getByRole("navigation", { name: "Navegação do portal" }).getByRole("link", { name: "Documentos" }).click();
  await view.getByText("Laudo.pdf", { exact: true }).waitFor(visible);
  assert.equal(await view.getByRole("link", { name: "Visualizar Laudo.pdf (nova aba)" }).getAttribute("href"),
    "/api/portal/files/PDF_ALFA_0001/view?ver=alfa");
  await view.getByRole("link", { name: "Voltar à Intranet" }).click();
  await view.getByRole("heading", { name: "Clientes" }).waitFor(visible);
  assert.deepEqual(errors, []);
});
