/**
 * Rendered sitewide layout audit for the public CONFENGE artifact.
 *
 * Default: every route in seo/PUBLIC-ARTIFACT-MANIFEST.json at the seven
 * production acceptance widths. Set LAYOUT_AUDIT_SCOPE=critical for the
 * shared-component regression set, or LAYOUT_AUDIT_ROUTES=/a/,/b/ for an
 * explicit cohort. An optional base URL is the first CLI argument.
 */
import puppeteer from "puppeteer-core";
import { createServer } from "http";
import { existsSync, readFileSync, statSync, writeFileSync } from "fs";
import { dirname, extname, join, resolve } from "path";
import { fileURLToPath } from "url";
import { mkdirSync } from "fs";
import { resolveChromePath } from "./resolve_chrome.mjs";
import {
  hasCaptureForm,
  loadBofuServiceRoutes,
  loadManifestRoutes,
  loadPublicFamilyRegistry,
  publicFamilyForRoute,
  resolveSiteRoot,
  routeToFile,
} from "./interface_coverage.mjs";
import { renderedLayoutFindings } from "./rendered_layout_truth.mjs";

const LATE_STYLESHEET_WINDOW_MS = 15000;

// Link and resource-timing state of every stylesheet, recorded only when a
// sheet stays unparsed, so a CI-only failure says whether the request was
// never issued, never finished, failed or finished but did not parse.
function stylesheetDiagnostics(page) {
  return page.evaluate(() => [...document.querySelectorAll('link[rel="stylesheet"]')].map((link) => {
    let rules = null;
    try {
      rules = link.sheet ? link.sheet.cssRules.length : null;
    } catch {
      rules = "unreadable";
    }
    const entry = performance.getEntriesByName(link.href).at(-1);
    return {
      href: link.getAttribute("href"),
      has_sheet: Boolean(link.sheet),
      rules,
      chunk_loading: link.hasAttribute("data-webpack") || [...link.attributes].some((attr) => attr.name.startsWith("data-") && attr.value === "1"),
      resource: entry
        ? {
            response_status: entry.responseStatus ?? null,
            transfer_size: entry.transferSize,
            duration_ms: Math.round(entry.duration),
            response_end_ms: Math.round(entry.responseEnd),
          }
        : null,
    };
  })).catch((error) => ({ error: String(error && error.message || error).slice(0, 120) }));
}

const ROOT = resolve(fileURLToPath(new URL("../..", import.meta.url)));
const PORT = Number(process.env.LAYOUT_AUDIT_PORT || 8796);
const CHROME = resolveChromePath();
const SITE_ROOT = resolveSiteRoot();
const DEFAULT_VIEWPORTS = [360, 390, 768, 1024, 1366, 1440, 1920];
const viewportOverride = String(process.env.LAYOUT_AUDIT_VIEWPORTS || "").trim();
const viewportTokens = viewportOverride ? viewportOverride.split(",").map((value) => value.trim()) : [];
if (viewportTokens.some((value) => !/^[1-9]\d*$/.test(value))) {
  throw new Error(`invalid LAYOUT_AUDIT_VIEWPORTS: ${viewportOverride}`);
}
const configuredViewports = viewportTokens.map(Number);
if (new Set(configuredViewports).size !== configuredViewports.length) {
  throw new Error(`duplicate LAYOUT_AUDIT_VIEWPORTS: ${viewportOverride}`);
}
const VIEWPORTS = configuredViewports.length ? configuredViewports : DEFAULT_VIEWPORTS;
const CRITICAL_ROUTES = [
  "/",
  "/acompanhamento-contratos-obras/",
  "/atrasos-prorrogacao-obras-publicas/",
  "/bid-room-licitacoes-obras/",
  "/defesa-margem-contratos-publicos/",
  "/defesa-tecnica-contratos-publicos/",
  "/diagnostico-b2g-360/",
  "/diagnostico-b2g-expansao/",
  "/diretoria-b2g/",
  "/ferramentas/",
  "/ferramentas/diagnostico-defesa-margem/",
  "/conteudos/documentos-reequilibrio-obra-publica/",
  "/conteudos/",
  "/inteligencia/",
  "/analises-contratos-publicos/reajuste-incc-coluna-35-paralelepipedo-sao-goncalo-piaui-2026/",
  // The unapproved panorama fixture is retired from publication. Exercise the
  // approved historical market answer as the public data-analysis composition.
  "/inteligencia/valor-tipico-contratos-pavimentacao/",
  "/entregas/",
  "/casos/",
  "/especialista/tiago-jun-sasaki/",
  "/projetos/",
  "/projeto-estrutura-metalica/",
];

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".mjs": "application/javascript",
  ".wasm": "application/wasm",
  ".webp": "image/webp",
  ".css": "text/css; charset=utf-8",
  ".js": "application/javascript; charset=utf-8",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".svg": "image/svg+xml",
  ".json": "application/json",
  ".webmanifest": "application/manifest+json",
  ".xml": "application/xml",
  ".txt": "text/plain; charset=utf-8",
};

function startStaticServer(siteRoot) {
  const server = createServer((req, res) => {
    try {
      let urlPath = decodeURIComponent((req.url || "/").split("?")[0]);
      if (urlPath.endsWith("/")) urlPath += "index.html";
      if (!urlPath) urlPath = "/index.html";
      const filePath = join(siteRoot, urlPath);
      if (!filePath.startsWith(siteRoot) || !existsSync(filePath) || statSync(filePath).isDirectory()) {
        res.writeHead(404);
        res.end("not found");
        return;
      }
      res.writeHead(200, { "Content-Type": MIME[extname(filePath)] || "application/octet-stream" });
      res.end(readFileSync(filePath));
    } catch {
      res.writeHead(500);
      res.end("internal server error");
    }
  });
  return new Promise((done) => server.listen(PORT, "127.0.0.1", () => done(server)));
}

function publicRoutes() {
  const explicit = String(process.env.LAYOUT_AUDIT_ROUTES || "")
    .split(",")
    .map((value) => value.trim())
    .filter(Boolean);
  if (explicit.length) return explicit;
  if (process.env.LAYOUT_AUDIT_SCOPE === "critical") return CRITICAL_ROUTES;
  return loadManifestRoutes();
}

// This function is deliberately self-contained so the rendered-route audit
// and its browser fixture exercise exactly the same DOM detection logic.
function headingTextClippingFindings() {
  return [...document.querySelectorAll("h1")]
    .flatMap((heading) => {
      const style = getComputedStyle(heading);
      const box = heading.getBoundingClientRect();
      if (style.display === "none" || style.visibility === "hidden" || !box.width || !box.height) return [];
      const clipBoxes = [{ left: 0, right: window.innerWidth }];
      for (let ancestor = heading; ancestor && ancestor !== document.documentElement; ancestor = ancestor.parentElement) {
        const ancestorStyle = getComputedStyle(ancestor);
        if (["hidden", "clip"].includes(ancestorStyle.overflowX)) {
          const ancestorBox = ancestor.getBoundingClientRect();
          clipBoxes.push({ left: ancestorBox.left, right: ancestorBox.right });
        }
      }
      const walker = document.createTreeWalker(heading, NodeFilter.SHOW_TEXT);
      let textNode;
      let rangeOverflowRect = false;
      while ((textNode = walker.nextNode())) {
        if (!textNode.nodeValue.trim()) continue;
        const range = document.createRange();
        range.selectNodeContents(textNode);
        for (const rect of range.getClientRects()) {
          if (rect.width > 0 && clipBoxes.some((clipBox) => (
            rect.left < clipBox.left - 1 || rect.right > clipBox.right + 1
          ))) {
            rangeOverflowRect = true;
            break;
          }
        }
        if (rangeOverflowRect) break;
      }
      return rangeOverflowRect ? [{
        text: (heading.innerText || heading.textContent || "").replace(/\s+/g, " ").trim().slice(0, 120),
        scrollWidth: Math.round(heading.scrollWidth),
        clientWidth: Math.round(heading.clientWidth),
        headingRight: Math.round(box.right),
        viewportWidth: window.innerWidth,
        rangeOverflow: rangeOverflowRect,
      }] : [];
    })
    .slice(0, 5);
}

function authorityGatedCaptureFor(family) {
  const spec = family?.capture_availability;
  if (!spec) return null;
  const allowedEndpoint = /^\/\.netlify\/functions\/adaptive-intake-config(?:\?intake_context=[a-z0-9_]+)?$/;
  if (!allowedEndpoint.test(String(spec.config_endpoint || ""))) {
    throw new Error(`capture availability is not declared for ${family.id}`);
  }
  const expected = {
    mode: "external_authority_fail_closed",
    runtime_profile: "adaptive_intake_standalone_v1",
    config_endpoint: spec.config_endpoint,
    client_script: "/assets/js/adaptive-intake.js",
    authority_manifest: "netlify/functions/data/adaptive-intake-authority.json",
  }
  for (const [key, value] of Object.entries(expected)) {
    if (spec[key] !== value) throw new Error(`capture availability ${key} is not authoritative for ${family.id}`);
  }
  if (family.terminal_action !== "capture_form_or_whatsapp") {
    throw new Error(`authority-gated capture requires capture_form_or_whatsapp for ${family.id}`);
  }
  if (JSON.stringify(spec.withheld_fallback) !== JSON.stringify(["whatsapp", "email", "telephone"])) {
    throw new Error(`authority-gated capture requires all three safe fallbacks for ${family.id}`);
  }
  const manifest = JSON.parse(readFileSync(join(ROOT, spec.authority_manifest), "utf8"));
  if (manifest.status !== "WITHHELD" || manifest.pin !== null || manifest.contract_hashes !== null) {
    throw new Error(`authority-gated capture requires a WITHHELD manifest without runtime pins for ${family.id}`);
  }
  return {
    runtimeProfile: spec.runtime_profile,
    configEndpoint: spec.config_endpoint,
    clientScript: spec.client_script,
  };
}

const baseArg = process.argv[2];
const reportArg = process.env.LAYOUT_AUDIT_REPORT || process.argv[3] || "";
const server = baseArg ? null : await startStaticServer(SITE_ROOT);
const BASE = (baseArg || `http://127.0.0.1:${PORT}`).replace(/\/$/, "");
const routes = publicRoutes();
const registry = loadPublicFamilyRegistry();
const bofuRoutes = loadBofuServiceRoutes();
// Public contracts are route invariants. Resolve them before expanding the
// census across viewports so registry/BOFU/HTML are each read only once.
const routeContracts = new Map(routes.map((route) => {
  try {
    const html = readFileSync(routeToFile(SITE_ROOT, route), "utf8");
    return [route, {
      family: publicFamilyForRoute(route, registry, bofuRoutes),
      hasCapture: hasCaptureForm(html),
      authorityGatedCapture: null,
      error: null,
    }];
  } catch (error) {
    return [route, {
      family: null,
      hasCapture: false,
      error: String(error?.message || error),
    }];
  }
}));
for (const contract of routeContracts.values()) {
  if (contract.family) contract.authorityGatedCapture = authorityGatedCaptureFor(contract.family);
}
const report = {
  generated_at: new Date().toISOString(),
  base_url: BASE,
  site_root: SITE_ROOT === ROOT ? "." : "_site",
  scope: process.env.LAYOUT_AUDIT_SCOPE || (process.env.LAYOUT_AUDIT_ROUTES ? "explicit" : "sitewide"),
  route_count: routes.length,
  widths: VIEWPORTS,
  checks: routes.length * VIEWPORTS.length,
  failures: [],
};

const browser = await puppeteer.launch({
  executablePath: CHROME,
  headless: true,
  args: ["--no-sandbox", "--disable-gpu", "--font-render-hinting=none"],
});

const headingDetectorProbe = await browser.newPage();
await headingDetectorProbe.setViewport({ width: 320, height: 200, deviceScaleFactor: 1 });
await headingDetectorProbe.setContent(`
  <main style="width:120px;overflow:hidden"><h1 style="white-space:nowrap">Título deliberadamente longo para a sonda</h1></main>
`);
const clippedProbe = await headingDetectorProbe.evaluate(headingTextClippingFindings);
const clippedProbeHasNoDocumentOverflow = await headingDetectorProbe.evaluate(
  () => document.documentElement.scrollWidth === document.documentElement.clientWidth,
);
await headingDetectorProbe.setContent(`<main style="width:120px;overflow:hidden"><h1>Título curto</h1></main>`);
const safeProbe = await headingDetectorProbe.evaluate(headingTextClippingFindings);
await headingDetectorProbe.close();
if (!clippedProbe.length || !clippedProbeHasNoDocumentOverflow || safeProbe.length) {
  await browser.close();
  if (server) server.close();
  throw new Error(`heading clipping detector fixture failed: clipped=${clippedProbe.length} documentOverflow=${!clippedProbeHasNoDocumentOverflow} safe=${safeProbe.length}`);
}

const tasks = [];
for (const width of VIEWPORTS) {
  for (const route of routes) tasks.push({ route, width });
}
let cursor = 0;
let completed = 0;
const workerCount = Math.min(Number(process.env.LAYOUT_AUDIT_WORKERS || 4), tasks.length);

async function auditWorker() {
  const page = await browser.newPage();
  while (cursor < tasks.length) {
    const task = tasks[cursor++];
    const { route, width } = task;
    const height = width <= 390 ? 844 : width <= 768 ? 1024 : width <= 1024 ? 768 : 1080;
    const issues = [];
    try {
      await page.setViewport({ width, height, deviceScaleFactor: 1 });
      const response = await page.goto(`${BASE}${route}`, {
        waitUntil: "domcontentloaded",
        timeout: Number(process.env.LAYOUT_AUDIT_TIMEOUT || 30000),
      });
      // DOMContentLoaded does not guarantee that linked stylesheets have been
      // parsed. A lazy app may also insert new links after the initial CSSOM
      // check. Leave a single bounded window to sample the styled document.
      // A link inserted late by a lazy chunk loader (e.g. the 3D modeler's
      // 778.css) gets its own bounded window from the moment it is first
      // seen unloaded, so a busy CI worker cannot fail it merely because the
      // initial window was spent before the chunk was requested.
      let styleDeadline = Date.now() + 5000;
      const waitForStyles = () => page.waitForFunction(
        () => [...document.querySelectorAll('link[rel="stylesheet"]')].every((link) => {
          if (!link.sheet) return false;
          try {
            return link.sheet.cssRules.length > 0;
          } catch {
            return false;
          }
        }),
        { timeout: Math.max(1, styleDeadline - Date.now()) },
      ).then(() => true, () => false);
      const settleLayout = () => new Promise((done) => setTimeout(done, 50));
      await waitForStyles();
      // CSSOM availability can precede the first styled layout on a newly
      // opened concurrent page. A process-clock pause avoids raw-HTML
      // geometry without relying on requestAnimationFrame, which Chromium
      // may indefinitely throttle in background worker tabs.
      await settleLayout();
      const status = response?.status() || 0;
      if (!status || status >= 400) issues.push({ code: "http_status", detail: status });
      const measureLayout = () => page.evaluate((viewportWidth) => {
        const problems = [];
        const root = document.documentElement;
        if (root.scrollWidth > root.clientWidth + 1) {
          const offenders = [...document.body.querySelectorAll("*")]
            .filter((element) => {
              const style = getComputedStyle(element);
              if (style.display === "none" || style.visibility === "hidden") return false;
              const box = element.getBoundingClientRect();
              return box.width > 0 && (
                box.right > root.clientWidth + 1 ||
                box.left < -1 ||
                element.scrollWidth > element.clientWidth + 1
              );
            })
            .slice(0, 5)
            .map((element) => ({
              tag: element.tagName.toLowerCase(),
              class: String(element.className || "").slice(0, 100),
              right: Math.round(element.getBoundingClientRect().right),
              scrollWidth: element.scrollWidth,
              clientWidth: element.clientWidth,
            }));
          problems.push({
            code: "horizontal_overflow",
            detail: `${root.scrollWidth}>${root.clientWidth}`,
            offenders,
          });
        }

        const unloaded = [...document.querySelectorAll('link[rel="stylesheet"]')]
          .filter((link) => {
            if (!link.sheet) return true;
            try {
              return link.sheet.cssRules.length === 0;
            } catch {
              return true;
            }
          })
          .map((link) => link.getAttribute("href"));
        if (unloaded.length) problems.push({ code: "stylesheet_unloaded", detail: unloaded });

        const primitiveRules = [
          [".content-editorial-layout", "grid", 0],
          [".content-trails", "grid", 0],
          [".content-trails > a", "grid", 12],
          [".content-feature", null, 16],
          [".content-reads", "grid", 16],
          [".compare-split", "grid", 0],
          [".compare-side", null, 16],
          [".decision-map", null, 16],
          [".decision-map-rail", "grid", 0],
          [".dm-node", null, 12],
          [".faq-layout", "grid", 0],
          [".offer-context", "grid", 0],
          [".stage-meta", "grid", 0],
          [".ca-list", "grid", 0],
          [".ca-kind", "inline-flex", 4],
          [".n-grid", "grid", 0],
          [".n-card", null, 16],
          // Home: the dark public-works row keeps ≥16px of lateral padding at every viewport
          // (2026-09-19 regression: a same-specificity mobile rule zeroed it below 700px).
          [".situation-row.area--b2g", "grid", 16],
        ];
        for (const [selector, display, minPadding] of primitiveRules) {
          for (const element of document.querySelectorAll(selector)) {
            const box = element.getBoundingClientRect();
            if (!box.width || !box.height) continue;
            const style = getComputedStyle(element);
            if (display && style.display !== display) {
              problems.push({ code: "primitive_display", selector, detail: style.display });
              break;
            }
            if (minPadding && parseFloat(style.paddingLeft) < minPadding) {
              problems.push({ code: "primitive_spacing", selector, detail: style.paddingLeft });
              break;
            }
          }
        }

        const pairs = [
          [".content-trails > a", ".type-mono", "strong"],
          [".dm-node", ".type-mono", "strong"],
          [".offer-context-item", "dt", "dd"],
        ];
        for (const [parentSelector, labelSelector, valueSelector] of pairs) {
          for (const parent of document.querySelectorAll(parentSelector)) {
            const label = parent.querySelector(labelSelector);
            const value = parent.querySelector(valueSelector);
            if (!label || !value) continue;
            const a = label.getBoundingClientRect();
            const b = value.getBoundingClientRect();
            if (!a.width || !a.height || !b.width || !b.height) continue;
            const overlapX = Math.min(a.right, b.right) - Math.max(a.left, b.left);
            const overlapY = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
            if (overlapX > 1 && overlapY > 1) {
              problems.push({ code: "label_value_overlap", selector: parentSelector });
              break;
            }
            const sameLine = Math.abs(a.top - b.top) < Math.min(a.height, b.height) * 0.6;
            const horizontalGap = b.left - a.right;
            const verticalGap = b.top - a.bottom;
            if ((sameLine && horizontalGap < 6) || (!sameLine && verticalGap < 2)) {
              problems.push({
                code: "label_value_concatenated",
                selector: parentSelector,
                detail: sameLine ? `horizontal-gap:${horizontalGap}` : `vertical-gap:${verticalGap}`,
              });
              break;
            }
          }
        }

        for (const body of document.querySelectorAll(".content-directory-item > .dir-body")) {
          const parent = body.parentElement;
          const bodyBox = body.getBoundingClientRect();
          const parentBox = parent.getBoundingClientRect();
          if (bodyBox.width < parentBox.width * 0.75) {
            problems.push({
              code: "compressed_grid_child",
              selector: ".content-directory-item > .dir-body",
              detail: `${Math.round(bodyBox.width)}/${Math.round(parentBox.width)}`,
            });
            break;
          }
        }

        const clippedText = [...document.querySelectorAll("h1,h2,h3,p:not(.honeypot),li,dd,strong")]
          .filter((element) => {
            const style = getComputedStyle(element);
            // The current mobile breadcrumb is still available to assistive
            // technology, but this exact 1px clipped box paints no text.
            if (element.matches(".breadcrumbs li[aria-current='page']")
                && style.position === "absolute" && style.width === "1px"
                && style.height === "1px" && style.overflow === "hidden"
                && style.clipPath === "inset(50%)") return false;
            const visible = style.display !== "none" && style.visibility !== "hidden";
            const clips = ["hidden", "clip"].includes(style.overflowX);
            return visible && clips && element.scrollWidth > element.clientWidth + 1;
          })
          .slice(0, 5)
          .map((element) => `${element.tagName.toLowerCase()}.${String(element.className || "")}`);
        if (clippedText.length) problems.push({ code: "text_clipping", detail: clippedText });

        if (viewportWidth <= 390) {
          const undersized = [...document.querySelectorAll(
            ".button,button,summary,label.consent,input:not([type='hidden']):not([type='checkbox']):not([type='radio']):not([tabindex='-1']),select,textarea",
          )]
            .filter((element) => {
              const style = getComputedStyle(element);
              const box = element.getBoundingClientRect();
              return style.display !== "none" && style.visibility !== "hidden" && box.width > 0 && box.height > 0 && (box.width < 44 || box.height < 44);
            })
            .slice(0, 5)
            .map((element) => ({
              tag: element.tagName.toLowerCase(),
              id: element.id,
              type: element.getAttribute("type") || "",
              class: String(element.className || "").slice(0, 80),
              width: Math.round(element.getBoundingClientRect().width),
              height: Math.round(element.getBoundingClientRect().height),
            }));
          if (undersized.length) problems.push({ code: "touch_target_size", detail: undersized });
        }

        const typeSelectors = [
          "body",
          ".hero-lead",
          ".hero-proof li",
          ".hero-proof strong",
          ".hero-micro",
          ".form-hint",
          ".form-note",
          ".field label",
          ".consent",
          "figcaption",
          "thead th",
          ".table-note",
          ".article-meta",
          ".evidence-heading > span",
        ];
        let minBody = Infinity;
        let minCritical = Infinity;
        let minCriticalSel = "";
        for (const selector of typeSelectors) {
          for (const element of document.querySelectorAll(selector)) {
            const style = getComputedStyle(element);
            const box = element.getBoundingClientRect();
            if (style.display === "none" || style.visibility === "hidden" || box.width === 0 || box.height === 0) continue;
            const fs = parseFloat(style.fontSize);
            if (!fs) continue;
            if (selector === "body" || selector === ".hero-lead") {
              if (fs < minBody) minBody = fs;
            } else if (fs < minCritical) {
              minCritical = fs;
              minCriticalSel = selector;
            }
          }
        }
        if (Number.isFinite(minBody) && minBody < 16) {
          problems.push({ code: "body_type_below_16px", detail: minBody });
        }
        if (Number.isFinite(minCritical) && minCritical < 12.8) {
          problems.push({ code: "critical_type_below_12_8px", selector: minCriticalSel, detail: minCritical });
        }

        const compressed = [...document.querySelectorAll("p, li, h2, h3, label, dd")]
          .filter((element) => {
            const text = (element.innerText || "").replace(/\s+/g, " ").trim();
            if (text.length < 48) return false;
            if (element.closest(".honeypot, .table-wrap, .case-badge")) return false;
            if (/(badge|eyebrow|kicker)/i.test(String(element.className || ""))) return false;
            const style = getComputedStyle(element);
            if (style.display === "none" || style.visibility === "hidden") return false;
            const box = element.getBoundingClientRect();
            const fs = parseFloat(style.fontSize) || 16;
            return box.width > 0 && box.width < 80 && box.height > fs * 4;
          })
          .slice(0, 3)
          .map((element) => ({
            tag: element.tagName.toLowerCase(),
            class: String(element.className || "").slice(0, 60),
            width: Math.round(element.getBoundingClientRect().width),
            text: (element.innerText || "").replace(/\s+/g, " ").trim().slice(0, 80),
          }));
        if (compressed.length) problems.push({ code: "compressed_useful_content", detail: compressed });

        const offViewport = [...document.querySelectorAll("h1, h2, .button-primary, .hero-lead, .hero-proof, form")]
          .filter((element) => {
            const style = getComputedStyle(element);
            if (style.display === "none" || style.visibility === "hidden" || style.position === "fixed") return false;
            if (element.closest(".table-wrap")) return false;
            const box = element.getBoundingClientRect();
            return box.width > 0 && (box.right > window.innerWidth + 2 || box.left < -2);
          })
          .slice(0, 3)
          .map((element) => element.tagName.toLowerCase());
        if (offViewport.length) problems.push({ code: "useful_element_outside_viewport", detail: offViewport });

        return problems;
      }, width);
      let rendered = await measureLayout();
      if (rendered.some(({ code }) => code === "stylesheet_unloaded")) {
        // 15 s, not 5 s: on a loaded CI runner the 3D modeler's WebGL start
        // keeps the main thread busy and its late 45 KB 778.css was seen
        // unparsed after 5 s twice at 1440 px (PR #1016). A missing or empty
        // sheet still fails closed, only later.
        styleDeadline = Math.max(styleDeadline, Date.now() + LATE_STYLESHEET_WINDOW_MS);
      }
      while (rendered.some(({ code }) => code === "stylesheet_unloaded") && Date.now() < styleDeadline) {
        if (!await waitForStyles()) break;
        await settleLayout();
        rendered = await measureLayout();
      }
      if (rendered.some(({ code }) => code === "stylesheet_unloaded")) {
        // One reload, then a fresh window. Under the CI census load a lazy CSS
        // chunk request was occasionally lost (never parsed after 15 s, not
        // reproducible locally in 48 loads). A genuinely broken or empty sheet
        // fails the second load too, and its link/resource state is recorded.
        const firstLoad = await stylesheetDiagnostics(page);
        await page.reload({ waitUntil: "domcontentloaded", timeout: Number(process.env.LAYOUT_AUDIT_TIMEOUT || 30000) });
        styleDeadline = Date.now() + LATE_STYLESHEET_WINDOW_MS;
        await waitForStyles();
        await settleLayout();
        rendered = await measureLayout();
        while (rendered.some(({ code }) => code === "stylesheet_unloaded") && Date.now() < styleDeadline) {
          if (!await waitForStyles()) break;
          await settleLayout();
          rendered = await measureLayout();
        }
        const unloaded = rendered.find(({ code }) => code === "stylesheet_unloaded");
        if (unloaded) {
          unloaded.reloaded = true;
          unloaded.first_load = firstLoad;
          unloaded.second_load = await stylesheetDiagnostics(page);
        }
      }
      issues.push(...rendered);
      const clippedHeadings = await page.evaluate(headingTextClippingFindings);
      if (clippedHeadings.length) issues.push({ code: "heading_text_clipping", detail: clippedHeadings });
      const contract = routeContracts.get(route);
      if (!contract || contract.error) {
        throw new Error(`public contract unavailable for ${route}: ${contract?.error || "missing census entry"}`);
      }
      const truthful = await renderedLayoutFindings(page, {
        // The family contract requires a terminal action, not a floating one.
        // Conversion gates validate inline form/WhatsApp/service transitions;
        // here we measure sticky CTA geometry when present without inventing a
        // second, stricter commercial contract.
        requireStickyCta: false,
        // Priced offers are unconditionally fail-closed except PILOT_STAGING
        // (dated DEFER). Those pages stay in the public family for ownership
        // and noindex; capture lives on the gated contratar route and must
        // not be invented on hub/faq/detail. Service pillars retain their
        // explicit frozen/debt handling in inbound_gates.py; an existing
        // capture form is still checked here for rendered integrity.
        // A family that declares capture_form_or_whatsapp closes by a direct
        // contextual channel (founder 2026-09-09: a price alone does not
        // require a form); gate_conversion validates that channel.
        requireCaptureForm: contract.hasCapture
          || (contract.family?.profile === "priced_offer"
            && contract.family?.classification !== "PILOT_STAGING"
            && contract.family?.terminal_action !== "capture_form_or_whatsapp"),
        authorityGatedCapture: contract.authorityGatedCapture,
      });
      issues.push(...truthful.map((detail) => ({ code: "layout_truth", detail })));
    } catch (error) {
      issues.push({ code: "navigation_or_evaluation", detail: String(error?.message || error) });
    }
    if (issues.length) report.failures.push({ route, width, issues });
    completed += 1;
    if (completed % 100 === 0 || completed === tasks.length) {
      console.log(`layout audit ${completed}/${tasks.length}; failures=${report.failures.length}`);
    }
  }
  await page.close();
}

await Promise.all(Array.from({ length: workerCount }, () => auditWorker()));
await browser.close();
if (server) server.close();

report.ok = report.failures.length === 0;
if (reportArg) {
  const reportPath = resolve(reportArg);
  mkdirSync(dirname(reportPath), { recursive: true });
  writeFileSync(reportPath, `${JSON.stringify(report, null, 2)}\n`);
  console.log(`wrote ${reportPath}`);
}
if (!report.ok) {
  console.error(JSON.stringify(report.failures.slice(0, 20), null, 2));
  console.error(`FAIL layout audit: ${report.failures.length}/${report.checks} rendered route-width checks`);
  process.exit(1);
}
console.log(`OK layout audit: ${report.route_count} routes × ${report.widths.length} widths (${report.checks} checks)`);
