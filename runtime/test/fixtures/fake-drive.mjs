import assert from "node:assert/strict";
import { createVerify, generateKeyPairSync } from "node:crypto";

// In-memory Google Drive used by the customer portal tests.
const folder = "application/vnd.google-apps.folder";
export const tree = {
  ROOT_ALFA_001: { name: "Cliente Alfa", mimeType: folder, parents: ["SHARED_ROOT_1"] },
  SUB_ALFA_0001: { name: "Projeto 2026", mimeType: folder, parents: ["ROOT_ALFA_001"] },
  PDF_ALFA_0001: { name: "Laudo.pdf", mimeType: "application/pdf", parents: ["ROOT_ALFA_001"], content: "%PDF-1.4 laudo" },
  ZIP_ALFA_0001: { name: "Pranchas.zip", mimeType: "application/zip", parents: ["SUB_ALFA_0001"], content: "PK\u0003\u0004zip" },
  DOC_ALFA_0001: { name: "Memorial", mimeType: "application/vnd.google-apps.document", parents: ["SUB_ALFA_0001"], content: "exported" },
  ROOT_BETA_001: { name: "Cliente Beta", mimeType: folder, parents: ["SHARED_ROOT_1"] },
  PDF_BETA_0001: { name: "Outro.pdf", mimeType: "application/pdf", parents: ["ROOT_BETA_001"], content: "%PDF-1.4 beta" },
  SHARED_ROOT_1: { name: "Clientes CONFENGE", mimeType: folder, parents: [], shared: true },
};

export function fakeGoogle() {
  const { privateKey, publicKey } = generateKeyPairSync("rsa", { modulusLength: 2048 });
  const credentials = {
    type: "service_account", client_email: "portal@fixture.iam.gserviceaccount.com",
    private_key: privateKey.export({ type: "pkcs8", format: "pem" }), token_uri: "https://oauth2.example.test/token",
  };
  const calls = [];
  const fetchImpl = async (input, options = {}) => {
    const url = new URL(input);
    calls.push(url.pathname + url.search);
    if (url.href === credentials.token_uri) {
      const assertion = new URLSearchParams(options.body.toString()).get("assertion");
      const [head, claims, signature] = assertion.split(".");
      assert.ok(createVerify("RSA-SHA256").update(head + "." + claims).verify(publicKey, Buffer.from(signature, "base64url")));
      assert.equal(JSON.parse(Buffer.from(claims, "base64url")).scope, "https://www.googleapis.com/auth/drive.readonly");
      return Response.json({ access_token: "fixture-access", expires_in: 3600 });
    }
    assert.equal(options.headers.Authorization, "Bearer fixture-access");
    const match = /^\/drive\/v3\/files(?:\/([^/]+))?(\/export)?$/.exec(url.pathname);
    const meta = (id) => ({ id, name: tree[id].name, mimeType: tree[id].mimeType, parents: tree[id].parents,
      modifiedTime: "2026-11-01T10:00:00.000Z", ...(tree[id].content ? { size: String(tree[id].content.length) } : {}) });
    if (!match[1]) {
      const q = url.searchParams.get("q");
      const parent = /'([^']+)' in parents/.exec(q)?.[1];
      const ids = Object.keys(tree).filter((id) => q.includes("sharedWithMe") ? tree[id].shared
        : tree[id].parents.includes(parent) && (!q.includes("mimeType =") || tree[id].mimeType === folder));
      return Response.json({ files: ids.map(meta) });
    }
    const id = match[1];
    if (!tree[id]) return new Response("{}", { status: 404 });
    if (match[2]) return new Response(tree[id].content + ":" + url.searchParams.get("mimeType"));
    if (url.searchParams.get("alt") === "media") {
      return new Response(tree[id].content, { headers: { "content-length": String(tree[id].content.length) } });
    }
    return Response.json(meta(id));
  };
  return { credentials, fetchImpl, calls };
}

