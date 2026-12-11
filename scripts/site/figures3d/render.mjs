// Renders the technical figures to assets/figures3d. Run by hand when a figure changes:
//   THREE_DIR=<folder with three.module.js> SHARP_DIR=<node_modules with sharp> node scripts/site/figures3d/render.mjs [name...]
// Not part of the site build: production needs neither three.js nor sharp nor WebGL.
import { createServer } from "node:http";
import { createRequire } from "node:module";
import { existsSync, mkdirSync, readFileSync } from "node:fs";
import { basename, dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright";

const HERE = dirname(fileURLToPath(import.meta.url));
const OUT = process.env.OUT || join(HERE, "../../../assets/figures3d");
const { THREE_DIR, SHARP_DIR } = process.env;
if (!THREE_DIR || !existsSync(join(THREE_DIR, "three.module.js"))) throw new Error("set THREE_DIR to a folder with three.module.js");
if (!SHARP_DIR) throw new Error("set SHARP_DIR to a node_modules folder with sharp");
const sharp = createRequire(join(SHARP_DIR, "x.js"))("sharp");
const WIDTHS = [560, 840, 1120], MASTER = 2240;

mkdirSync(OUT, { recursive: true });
const page0 = '<!doctype html><script type="module" src="/scenes.js"></script>';
const server = createServer((q, r) => {
  const p = q.url.split("?")[0];
  if (p === "/") return r.setHeader("content-type", "text/html").end(page0);
  const f = p.startsWith("/three/") ? join(THREE_DIR, basename(p)) : join(HERE, basename(p));
  if (!f.endsWith(".js") || !existsSync(f)) return r.writeHead(404).end();
  r.setHeader("content-type", "text/javascript").end(readFileSync(f));
}).listen(0, "127.0.0.1");
const browser = await chromium.launch({ executablePath: process.env.CHROME || "/usr/bin/google-chrome", args: ["--ignore-gpu-blocklist", "--use-angle=vulkan", "--enable-features=Vulkan", "--enable-unsafe-swiftshader"] });
try {
  const page = await browser.newPage();
  page.on("pageerror", (e) => console.error(e.message));
  await page.goto(`http://127.0.0.1:${server.address().port}/`);
  await page.waitForFunction("window.ready", null, { timeout: 60000 });
  const names = process.argv.length > 2 ? process.argv.slice(2) : await page.evaluate("window.names");
  for (const n of names) {
    const master = Buffer.from(await page.evaluate(([a, w]) => window.draw(a, w), [n, MASTER]), "base64");
    // Opaque on the panel colour: smaller files and cheaper to raster while scrolling than alpha.
    const background = await page.evaluate((a) => window.background(a), n);
    for (const w of WIDTHS) {
      const img = sharp(master).resize(w).flatten({ background }).sharpen({ sigma: 0.6 });
      const a = await img.clone().avif({ quality: 60, effort: 8 }).toFile(join(OUT, `${n}-${w}.avif`));
      const b = await img.clone().webp({ quality: 72, effort: 6 }).toFile(join(OUT, `${n}-${w}.webp`));
      console.log(n, `${a.width}x${a.height}`, "avif", a.size, "webp", b.size);
    }
    if (process.env.PREVIEW) await sharp(master).resize(1120).flatten({ background }).png().toFile(join(process.env.PREVIEW, `${n}.png`));
  }
} finally { await browser.close(); server.close(); }
