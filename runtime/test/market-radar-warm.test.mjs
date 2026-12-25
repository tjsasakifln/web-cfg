import assert from "node:assert/strict";
import test from "node:test";
import { warmMarketRadar } from "../server.mjs";

function fakeClient() {
  const calls = [];
  return {
    calls, DEFAULT_ROOT: "/radar",
    keepWarm: (root) => { calls.push(["warm", root]); return () => calls.push(["cool"]); },
    stop: async () => { calls.push(["stop"]); },
  };
}

test("production prepares the radar at start and releases it on shutdown", async () => {
  const client = fakeClient();
  const stop = warmMarketRadar({ production: true, identity: { profile: "netcup-production" } }, client);
  assert.deepEqual(client.calls, [["warm", "/radar"]]);
  await stop();
  assert.deepEqual(client.calls, [["warm", "/radar"], ["cool"], ["stop"]]);
});

test("other profiles never load the snapshot on their own", async () => {
  for (const config of [
    { production: false, identity: { profile: "local" } },
    { production: true, identity: { profile: "portable-production" } },
  ]) {
    const client = fakeClient();
    await warmMarketRadar(config, client)();
    assert.deepEqual(client.calls, []);
  }
});
