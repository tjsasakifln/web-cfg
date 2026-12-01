import { statSync } from "node:fs";
import { isAbsolute, join } from "node:path";
import { digest, randomToken } from "./security.mjs";
import { openPortalStore } from "./store.mjs";

const directory = process.argv[2];
if (process.argv.length !== 3 || !isAbsolute(directory) || !statSync(join(directory, "portal.sqlite"), { throwIfNoEntry: false })?.isFile()) {
  process.stderr.write("Usage: node issue-admin-reset.mjs /absolute/path/to/existing/portal-directory\n");
  process.exitCode = 2;
} else {
  const db = openPortalStore(directory);
  const token = randomToken();
  const now = Date.now();
  try {
    db.issueAdminReset(digest(token), now, now + 60 * 60 * 1000);
    const link = new URL("https://confenge.com.br/portal-interno/");
    link.hash = "redefinir-admin=" + token;
    process.stdout.write(link.href + "\n");
  } finally {
    db.close();
  }
}
