/** Build the same-origin Firebase Auth surface for browser tools. */
import { build } from 'esbuild';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const output = resolve(root, 'assets/tools-commerce/firebase-auth.mjs');
const authScriptUrls = [
  'https://apis.google.com/js/api.js',
  'https://www.google.com/recaptcha/api.js',
  'https://www.google.com/recaptcha/enterprise.js',
];

// Firebase Auth uses App's shared Trusted Types policy. Keep the policy and
// its URL checks intact, but do not let this authentication-only bundle
// authorize an analytics loader. Continuing requires an upstream policy we
// know how to scope instead of silently accepting a changed package layout.
let scopedAuthPolicy = false;
const restrictFirebaseAuthPolicy = {
  name: 'restrict-firebase-auth-script-policy',
  setup({ onLoad }) {
    onLoad({ filter: /[\\/]@firebase[\\/]app[\\/]dist[\\/]esm[\\/]index\.esm\.js$/ }, async ({ path }) => {
      const source = await readFile(path, 'utf8');
      const policies = [...source.matchAll(/\bconst ALLOWED_SCRIPT_URLS\s*=\s*\[([^\]]*)\];/g)];
      if (policies.length !== 1 || !authScriptUrls.every((url) =>
        policies[0][1].includes("'" + url + "'") || policies[0][1].includes(JSON.stringify(url))
      )) {
        throw new Error('Review the changed Firebase App Trusted Types allowlist before bundling Auth.');
      }
      scopedAuthPolicy = true;
      return {
        contents: source.replace(policies[0][0], 'const ALLOWED_SCRIPT_URLS = ' + JSON.stringify(authScriptUrls) + ';'),
        loader: 'js',
        resolveDir: dirname(path),
      };
    });
  },
};

const result = await build({
  absWorkingDir: root, entryPoints: ['scripts/tools-commerce/firebase-auth-entry.mjs'],
  outfile: output, bundle: true, format: 'esm', platform: 'browser', target: ['es2022'],
  legalComments: 'eof', minify: true, sourcemap: false, logLevel: 'warning', write: false,
  plugins: [restrictFirebaseAuthPolicy],
});
if (!scopedAuthPolicy) throw new Error('The Firebase Auth script policy was not found in the browser bundle.');
await mkdir(dirname(output), { recursive: true });
await writeFile(output, result.outputFiles[0].contents);
