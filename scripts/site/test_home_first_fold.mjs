import { createServer } from "node:http";
import { existsSync, readFileSync, statSync } from "node:fs";
import { extname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import puppeteer from "puppeteer-core";
import { resolveChromePath } from "./resolve_chrome.mjs";

const REPO_ROOT = resolve(fileURLToPath(new URL("../..", import.meta.url)));
// HOME_FIRST_FOLD_ROOT exists so the gate can be pointed at a throwaway copy of the
// site (adversarial run: break the fold on purpose and prove the gate reproves).
// CI and `npm run test:ui` never set it, so the default stays the repository itself.
const ROOT = resolve(process.env.HOME_FIRST_FOLD_ROOT || REPO_ROOT);
const PORT = Number(process.env.HOME_FIRST_FOLD_PORT || 8794);
const CLEARANCE_PX = 8;
const MIN_TAP_TARGET_PX = 44;
const MIN_CTA_CONTRAST = 4.5;
const PRIMARY_CTA_PATH_PREFIX = "#contato";
// The institutional fold names the company, public/private scope, seven
// authorized fronts and a concrete delivery before specialization.
const CONTENT_CONCEPTS = [
  {
    id: "amplitude_institucional",
    label: "projetos, orçamento, inspeção, perícia, avaliação, SST e obras públicas",
    terms: ["projetos", "orçamento", "inspeção", "perícia", "avaliação", "sst", "obras públicas"],
    minMatches: 7,
  },
  {
    id: "categoria_corporativa",
    label: "categoria corporativa",
    terms: ["engenharia"],
    minMatches: 1,
  },
  {
    id: "amplitude_publica_privada",
    label: "necessidades públicas e privadas",
    terms: ["públicas", "privadas"],
    minMatches: 2,
  },
  {
    id: "trabalho_assumido",
    label: "trabalho de engenharia assumido",
    terms: [
      "elabora", "coordena", "projetamos", "coordenamos",
    ],
    minMatches: 2,
  },
  {
    id: "entrega_definida",
    label: "entregas concretas para construir, contratar ou decidir",
    terms: ["projetos", "planilhas", "laudos"],
    minMatches: 3,
  },
  {
    id: "acao_comercial",
    label: "solicitação de proposta",
    terms: ["solicitar proposta"],
    minMatches: 1,
  },
];

// Casamento no INICIO de palavra: "art" nao pode ser satisfeito por "partes",
// "quarta" ou "cartorio", senao o conceito de confianca vira atalho lexical.
// So a borda inicial e exigida porque varios termos sao radicais de proposito
// ("públic" cobre pública/públicas/público).
function termPresent(text, term) {
  const escaped = String(term).toLowerCase().replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  return new RegExp(`(^|[^\\p{L}\\p{N}])${escaped}`, "iu").test(text);
}

function conceptResults(text, concepts = CONTENT_CONCEPTS) {
  const normalized = String(text || "").toLowerCase();
  return concepts.map((concept) => {
    const matched = concept.terms.filter((term) => termPresent(normalized, term));
    return { ...concept, matched, ok: matched.length >= concept.minMatches };
  });
}

const counterproof = {
  generic_hero_is_rejected: conceptResults(
    "Engenharia com solução personalizada. Solicite uma proposta.",
  ).some((concept) => !concept.ok),
  // A slogan still fails because it omits scope, fronts and a defined delivery.
  generic_hero_transforma_is_rejected: conceptResults(
    "Engenharia que transforma o seu projeto. Fale com a gente. CNPJ publicado.",
  ).filter((concept) => !concept.ok).length >= 3,
  // A service inventory alone also fails the public/private and delivery proposition.
  enumeration_alone_is_rejected: conceptResults(
    "Projetos e serviços de engenharia. Estruturas, instalações e infraestrutura. "
    + "Quantitativos, orçamentos e perícias. Solicite uma proposta.",
  ).some((concept) => !concept.ok),
  obsolete_triage_is_not_the_primary_destination: !"/triagem-tecnica/".startsWith(PRIMARY_CTA_PATH_PREFIX),
};
const VIEWPORTS = [
  { width: 390, height: 844 },
  { width: 1366, height: 768 },
];
const MIME = {
  ".css": "text/css",
  ".html": "text/html; charset=utf-8",
  ".js": "application/javascript",
  ".png": "image/png",
  ".svg": "image/svg+xml",
  ".webp": "image/webp",
  ".avif": "image/avif",
};

// The build adds the portal script to every page (navigation_discovery.py), and
// that script loads the home stage after `load`. The source page is measured
// with the same script and stylesheet, otherwise the stage would never start here.
const PORTAL_SCRIPT = '<script defer src="/assets/portal/public-nav.js"></script>';
const PORTAL_STYLE = '<link rel="stylesheet" href="/assets/portal/public-nav.css">';
const asPublished = (html) => (html.includes(PORTAL_SCRIPT)
  ? html
  : html.replace(/<head\b[^>]*>/i, (tag) => tag + PORTAL_STYLE).replace(/<\/head>/i, `${PORTAL_SCRIPT}</head>`));

const server = createServer((req, res) => {
  let pathname = decodeURIComponent((req.url || "/").split("?")[0]);
  if (pathname.endsWith("/")) pathname += "index.html";
  const file = join(ROOT, pathname);
  if (!file.startsWith(ROOT) || !existsSync(file) || statSync(file).isDirectory()) {
    res.writeHead(404);
    res.end("not found");
    return;
  }
  res.writeHead(200, { "Content-Type": MIME[extname(file)] || "application/octet-stream" });
  res.end(extname(file) === ".html" ? asPublished(readFileSync(file, "utf8")) : readFileSync(file));
});
await new Promise((resolveReady) => server.listen(PORT, "127.0.0.1", resolveReady));

const browser = await puppeteer.launch({
  executablePath: resolveChromePath(),
  headless: true,
  args: ["--no-sandbox", "--disable-gpu"],
});
const page = await browser.newPage();
const failures = [];
const reports = [];
const panelReports = [];
function inspectPanel() {
  // Régua de áreas: a gama inteira visível de uma vez, legível, tocável e com destino próprio.
  const inspectAreas = (copy, overlap) => {
    const found = [];
    const links = [...document.querySelectorAll(".areas__regua a[data-area]")];
    if (links.length < 18) found.push("areas_missing:" + links.length);
    const ids = new Set(links.map((link) => link.dataset.ctaId));
    if (ids.size !== links.length) found.push("areas_duplicate_cta");
    for (const link of links) {
      const box = link.getBoundingClientRect();
      const label = link.innerText.trim();
      if (!label || !link.getAttribute("href")?.startsWith("/") || link.dataset.eventName !== "cta_click") found.push("area_link_incomplete:" + link.dataset.area);
      if (box.height < 44 || box.width < 44 || box.left < 0 || box.right > innerWidth + 1) found.push("area_target:" + link.dataset.area);
      if (Number.parseFloat(getComputedStyle(link).fontSize) < 14) found.push("area_font:" + link.dataset.area);
    }
    const stage = document.querySelector(".areas__palco")?.getBoundingClientRect();
    if (!stage || stage.height < 160) found.push("areas_stage_missing");
    else if (overlap(copy, stage)) found.push("areas_stage_copy_overlap");
    return found;
  };
  const sheet = document.querySelector(".home-opening__sheet");
  const figure = sheet?.closest("figure");
  const portrait = document.querySelector(".home-company__portrait picture");
  if (!sheet || !figure || !portrait) return { ok: false, problems: ["panel_or_portrait_missing"] };
  const problems = [];
  const leaves = [...sheet.querySelectorAll("p,h2,dt,dd,small")];
  const fonts = leaves.map((node) => Number.parseFloat(getComputedStyle(node).fontSize));
  if (!sheet.querySelector("h2") || sheet.querySelectorAll("dd").length !== 3 || Math.min(...fonts) < 16) problems.push("panel_text_below_16px_or_missing");
  const scopeRows = [...sheet.querySelectorAll(".home-scope__criteria > div")];
  if (figure.dataset.contentKind !== "service-scope" || scopeRows.length !== 3
      || scopeRows.some((row) => !row.querySelector("dt")?.textContent.trim() || !row.querySelector("dd")?.textContent.trim())) {
    problems.push("technical_scope_missing");
  }
  const decisionPaths = [
    ["home-hero-project-scope", "/projetos/"],
    ["home-decisao-conferir", "/servicos/#servico-orcamento"],
    ["home-decisao-inspecionar", "/inspecao-diagnostico-edificacoes/"],
  ];
  const decisions = scopeRows.map((row) => row.querySelector("dt a"));
  for (const [index, [id, route]] of decisionPaths.entries()) {
    const link = decisions[index];
    if (!link || link.getAttribute("href") !== route || link.dataset.ctaId !== id
      || link.dataset.eventName !== "cta_click" || link.getBoundingClientRect().height < 44) {
      problems.push("decision_route_missing_or_small:" + id);
    }
  }
  if (!figure.querySelector('a[href="/entregas/#service-deliveries-title"]')) {
    problems.push("delivery_evidence_missing");
  }
  if (sheet.querySelector("img") || /banheiro|6,84|10 cm|exemplo demonstrativo/i.test(sheet.textContent)) problems.push("elementary_example_as_commercial_proof");
  const scopeLink = figure.querySelector('a[href="/projetos/"]');
  if (!scopeLink || scopeLink.getBoundingClientRect().height < 44) problems.push("scope_link_missing_or_small");
  const box = sheet.getBoundingClientRect();
  if (box.left < 0 || box.right > innerWidth || sheet.scrollWidth > sheet.clientWidth + 1) problems.push("panel_overflow");
  const frame = getComputedStyle(figure, "::before");
  if (frame.content !== "none" && frame.content !== "normal" && frame.display !== "none") problems.push("displaced_decorative_frame");
  if (Number.parseFloat(getComputedStyle(portrait).borderBottomWidth) !== 0) problems.push("portrait_bottom_border");
  const copy = document.querySelector(".home-opening__copy").getBoundingClientRect();
  const figureBox = figure.getBoundingClientRect();
  // O painel de decisão fica numa faixa abaixo do texto: vale a sobreposição real, nos dois eixos.
  const overlap = (a, b) => Math.min(a.right, b.right) - Math.max(a.left, b.left) > 1
    && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 1;
  if (overlap(copy, figureBox)) problems.push("panel_copy_overlap");
  problems.push(...inspectAreas(copy, overlap));
  return { ok: problems.length === 0, min_font_px: Math.min(...fonts), text_nodes: leaves.length, problems };
}

try {
  for (const viewport of VIEWPORTS) {
    await page.setViewport({ ...viewport, deviceScaleFactor: 1 });
    await page.goto(`http://127.0.0.1:${PORT}/`, {
      waitUntil: "networkidle0",
      timeout: 30000,
    });
    const arrival = await page.evaluate(() => ({
      scrollY: Math.round(window.scrollY),
      hash: window.location.hash,
      origem: (() => {
        try {
          const raw = sessionStorage.getItem("confenge_pseo_attribution");
          return raw ? JSON.parse(raw).origem || null : null;
        } catch {
          return null;
        }
      })(),
    }));
    const report = await page.evaluate((clearance) => {
      const selectors = {
        category: ".hero-eyebrow",
        h1: "#hero-title",
        promise: ".hero-lead",
        proof: ".home-opening__scope",
        chooserPath: ".hero-secondary",
        primaryCta: ".hero .button-primary",
      };
      const boxes = Object.fromEntries(
        Object.entries(selectors).map(([name, selector]) => {
          const element = document.querySelector(selector);
          if (!element) return [name, null];
          const rect = element.getBoundingClientRect();
          return [name, {
            top: Math.round(rect.top),
            bottom: Math.round(rect.bottom),
            left: Math.round(rect.left),
            right: Math.round(rect.right),
            width: Math.round(rect.width),
            height: Math.round(rect.height),
          }];
        }),
      );
      const required = Object.entries(boxes);
      const fullyVisible = required.every(([, box]) =>
        box && box.width > 0 && box.height > 0 && box.top >= 0 && box.bottom <= innerHeight - clearance
      );
      return {
        viewport: `${innerWidth}x${innerHeight}`,
        clearance,
        boxes,
        fullyVisible: Boolean(fullyVisible),
        horizontalOverflow: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1,
      };
    }, CLEARANCE_PX);

    // ---- THREE_SECOND_FOLD -------------------------------------------------
    // Presence, visibility and hierarchy only. No aesthetic or persuasion score:
    // message quality stays with adversarial human/agentic review.
    const threeSecond = await page.evaluate((config) => {
      const inFold = (rect) => rect.width > 0 && rect.height > 0
        && rect.top >= 0 && rect.bottom <= innerHeight;
      const isRendered = (element) => {
        const style = getComputedStyle(element);
        return style.display !== "none"
          && style.visibility !== "hidden"
          && Number(style.opacity) !== 0;
      };
      const boxOf = (element) => {
        const rect = element.getBoundingClientRect();
        return {
          top: Math.round(rect.top),
          bottom: Math.round(rect.bottom),
          left: Math.round(rect.left),
          right: Math.round(rect.right),
          width: Math.round(rect.width),
          height: Math.round(rect.height),
        };
      };
      const parseColor = (value) => {
        const match = String(value || "").match(/rgba?\(([^)]+)\)/);
        if (!match) return null;
        const parts = match[1].split(/[,/\s]+/).filter(Boolean).map(Number);
        if (parts.length < 3 || parts.some((n) => Number.isNaN(n))) return null;
        return { r: parts[0], g: parts[1], b: parts[2], a: parts.length > 3 ? parts[3] : 1 };
      };
      const composite = (fg, bg) => ({
        r: fg.r * fg.a + bg.r * (1 - fg.a),
        g: fg.g * fg.a + bg.g * (1 - fg.a),
        b: fg.b * fg.a + bg.b * (1 - fg.a),
        a: 1,
      });
      const relativeLuminance = ({ r, g, b }) => {
        const channel = (raw) => {
          const c = raw / 255;
          return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
        };
        return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b);
      };
      const contrastRatio = (a, b) => {
        const la = relativeLuminance(a);
        const lb = relativeLuminance(b);
        const light = Math.max(la, lb);
        const dark = Math.min(la, lb);
        return (light + 0.05) / (dark + 0.05);
      };
      const resolveBackground = (element) => {
        let node = element;
        while (node) {
          const parsed = parseColor(getComputedStyle(node).backgroundColor);
          if (parsed && parsed.a > 0) {
            if (parsed.a >= 1) return parsed;
            const behind = node.parentElement ? resolveBackground(node.parentElement) : { r: 255, g: 255, b: 255, a: 1 };
            return composite(parsed, behind);
          }
          node = node.parentElement;
        }
        return { r: 255, g: 255, b: 255, a: 1 };
      };

      const problems = [];

      // 1. Brand mark rendered inside the fold.
      const brandImage = document.querySelector(".site-header .brand img");
      const brand = brandImage && isRendered(brandImage)
        ? { present: true, box: boxOf(brandImage), inFold: inFold(brandImage.getBoundingClientRect()) }
        : { present: false, box: null, inFold: false };
      if (!brand.present) problems.push("brand: .site-header .brand img is missing or not rendered");
      else if (!(brand.box.width > 0 && brand.box.height > 0)) problems.push("brand: logo has a zero-sized box");
      else if (!brand.inFold) problems.push(`brand: logo is outside the fold (top=${brand.box.top} bottom=${brand.box.bottom} innerHeight=${innerHeight})`);

      // 2. Exactly one primary action visible in the fold, inside <main>.
      const candidates = Array.from(
        document.querySelectorAll("main a.button-primary, main button.button-primary"),
      );
      const visiblePrimary = candidates.filter((element) =>
        isRendered(element) && inFold(element.getBoundingClientRect()),
      );
      const primaryActions = {
        candidates_in_main: candidates.length,
        visible_in_fold: visiblePrimary.length,
        items: visiblePrimary.map((element) => ({
          tag: element.tagName.toLowerCase(),
          text: (element.innerText || "").trim().replace(/\s+/g, " "),
          href: element.getAttribute("href"),
          box: boxOf(element),
        })),
      };
      if (visiblePrimary.length !== 1) {
        problems.push(
          `primary_action: expected exactly 1 visible primary action inside <main> in the fold, found ${visiblePrimary.length}`
          + (visiblePrimary.length ? ` (${primaryActions.items.map((i) => `"${i.text}"`).join(", ")})` : ""),
        );
      }

      // 3. Primary CTA target and tap-target height.
      const cta = visiblePrimary[0] || null;
      let ctaReport = null;
      if (cta) {
        const href = cta.getAttribute("href") || "";
        const box = boxOf(cta);
        ctaReport = {
          href,
          text: (cta.innerText || "").trim().replace(/\s+/g, " "),
          box,
          href_ok: href.startsWith(config.hrefPrefix),
          height_ok: box.height >= config.minTapTarget,
        };
        if (!ctaReport.href_ok) problems.push(`primary_cta: href "${href}" does not lead to a service explanation under "${config.hrefPrefix}"`);
        if (!ctaReport.height_ok) problems.push(`primary_cta: height ${box.height}px is below the ${config.minTapTarget}px tap target`);
      } else {
        problems.push("primary_cta: no primary action visible in the fold to inspect");
      }

      // 4. Typographic hierarchy.
      const h1 = document.querySelector("#hero-title");
      const lead = document.querySelector(".hero-lead");
      const eyebrow = document.querySelector(".hero-eyebrow");
      const sizeOf = (element) => (element ? parseFloat(getComputedStyle(element).fontSize) : null);
      const hierarchy = {
        h1_px: sizeOf(h1),
        lead_px: sizeOf(lead),
        eyebrow_px: sizeOf(eyebrow),
        h1_is_largest_in_fold: null,
        larger_than_h1: [],
      };
      if (hierarchy.h1_px === null || hierarchy.lead_px === null || hierarchy.eyebrow_px === null) {
        problems.push("hierarchy: #hero-title, .hero-lead or .hero-eyebrow is missing");
      } else {
        if (!(hierarchy.h1_px > hierarchy.lead_px)) {
          problems.push(`hierarchy: #hero-title (${hierarchy.h1_px}px) must be larger than .hero-lead (${hierarchy.lead_px}px)`);
        }
        if (!(hierarchy.lead_px >= hierarchy.eyebrow_px)) {
          problems.push(`hierarchy: .hero-lead (${hierarchy.lead_px}px) must not be smaller than .hero-eyebrow (${hierarchy.eyebrow_px}px)`);
        }
      }
      if (h1) {
        const hasOwnText = (element) => Array.from(element.childNodes).some(
          (node) => node.nodeType === Node.TEXT_NODE && node.textContent.trim().length > 0,
        );
        const offenders = [];
        for (const element of document.body.querySelectorAll("*")) {
          if (element === h1 || h1.contains(element) || element.contains(h1)) continue;
          if (!hasOwnText(element) || !isRendered(element)) continue;
          if (!inFold(element.getBoundingClientRect())) continue;
          const size = parseFloat(getComputedStyle(element).fontSize);
          if (size > hierarchy.h1_px) {
            offenders.push({
              selector: element.tagName.toLowerCase() + (element.className && typeof element.className === "string" ? `.${element.className.trim().split(/\s+/).join(".")}` : ""),
              font_size_px: size,
              text: (element.innerText || "").trim().replace(/\s+/g, " ").slice(0, 60),
            });
          }
        }
        hierarchy.larger_than_h1 = offenders;
        hierarchy.h1_is_largest_in_fold = offenders.length === 0;
        if (offenders.length) {
          problems.push(
            `hierarchy: #hero-title (${hierarchy.h1_px}px) is not the largest text in the fold; larger: `
            + offenders.map((o) => `${o.selector} @ ${o.font_size_px}px`).join(", "),
          );
        }
      }

      // 5. Content tokens present in the text actually rendered inside the fold.
      const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
      const chunks = [];
      for (let node = walker.nextNode(); node; node = walker.nextNode()) {
        if (!node.textContent.trim()) continue;
        const parent = node.parentElement;
        if (!parent || !isRendered(parent)) continue;
        if (parent.closest("script, style, template, [hidden], [aria-hidden='true']")) continue;
        const range = document.createRange();
        range.selectNodeContents(node);
        const rects = Array.from(range.getClientRects());
        const visibleHere = rects.some((rect) => inFold(rect));
        if (visibleHere) chunks.push(node.textContent);
      }
      const foldText = chunks.join(" ").replace(/\s+/g, " ").trim().toLowerCase();
      // Mesma regra de palavra inteira do lado do Node (termPresent); este
      // bloco roda no navegador e nao enxerga o modulo, por isso e repetida.
      const termPresentHere = (text, term) => {
        const escaped = String(term).toLowerCase().replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
        return new RegExp(`(^|[^\\p{L}\\p{N}])${escaped}`, "iu").test(text);
      };
      const concepts = config.concepts.map((concept) => {
        const matched = concept.terms.filter((term) => termPresentHere(foldText, term));
        return {
          id: concept.id,
          label: concept.label,
          terms: concept.terms,
          min_matches: concept.minMatches,
          matched,
          ok: matched.length >= concept.minMatches,
        };
      });
      for (const concept of concepts) {
        if (!concept.ok) {
          problems.push(
            `content_concept: ${concept.label} matched ${concept.matched.length}/${concept.min_matches}`
            + ` concepts (candidates: ${concept.terms.join(" | ")})`,
          );
        }
      }

      // 6. WCAG contrast of the primary CTA.
      let contrast = null;
      if (cta) {
        const style = getComputedStyle(cta);
        const fg = parseColor(style.color);
        const bg = resolveBackground(cta);
        if (!fg) {
          problems.push(`cta_contrast: unable to parse computed color "${style.color}"`);
        } else {
          const foreground = fg.a >= 1 ? fg : composite(fg, bg);
          const ratio = Math.round(contrastRatio(foreground, bg) * 100) / 100;
          contrast = {
            color: style.color,
            background_color: style.backgroundColor,
            resolved_background: `rgb(${Math.round(bg.r)}, ${Math.round(bg.g)}, ${Math.round(bg.b)})`,
            ratio,
            min: config.minContrast,
            ok: ratio >= config.minContrast,
          };
          if (!contrast.ok) {
            problems.push(`cta_contrast: ratio ${ratio}:1 is below the required ${config.minContrast}:1`);
          }
        }
      }

      return {
        viewport: `${innerWidth}x${innerHeight}`,
        brand,
        primary_actions: primaryActions,
        primary_cta: ctaReport,
        hierarchy,
        fold_text_chars: foldText.length,
        content_concepts: concepts,
        cta_contrast: contrast,
        ok: problems.length === 0,
        problems,
      };
    }, {
      hrefPrefix: PRIMARY_CTA_PATH_PREFIX,
      minTapTarget: MIN_TAP_TARGET_PX,
      minContrast: MIN_CTA_CONTRAST,
      concepts: CONTENT_CONCEPTS,
    });

    report.arrival = arrival;
    report.three_second = threeSecond;
    if (Math.abs(arrival.scrollY) > 8) {
      failures.push(
        `${report.viewport}: home arrived scrolled (scrollY=${arrival.scrollY}, hash=${JSON.stringify(arrival.hash)}, stored_origem=${JSON.stringify(arrival.origem)}); first-touch origem must not jump to the form`
      );
    }
    const destinationHref = threeSecond.primary_cta?.href || "";
    let destination = {
      href: destinationHref,
      http_ok: false,
      engineering_heading: false,
      context: false,
      channels: false,
      next_step: false,
      ok: false,
    };
    if (destinationHref === PRIMARY_CTA_PATH_PREFIX) {
      const renderedDestination = await page.evaluate(() => {
        const main = document.querySelector("#contato");
        const heading = (main?.querySelector("h2")?.textContent || "").toLowerCase();
        return {
          engineering_heading: heading.includes("proposta") || heading.includes("próximo passo"),
          context: Boolean(main?.querySelector('select[name="estagio"], textarea[name="mensagem"]')),
          channels: Boolean(document.querySelector('a[href^="https://wa.me/"], a[href^="mailto:"], a[href^="tel:"]')),
          next_step: /o que acontece depois|proposta|retorno/i.test(main?.innerText || ""),
        };
      });
      destination = {
        href: destinationHref,
        http_ok: true,
        ...renderedDestination,
        ok: Boolean(
          renderedDestination.engineering_heading
          && renderedDestination.context
          && renderedDestination.channels
          && renderedDestination.next_step
        ),
      };
    }
    report.primary_destination = destination;
    reports.push(report);
    if (!report.fullyVisible) failures.push(`${report.viewport}: first-fold elements are not fully visible`);
    if (report.horizontalOverflow) failures.push(`${report.viewport}: horizontal overflow`);
    for (const problem of threeSecond.problems) {
      failures.push(`${report.viewport}: THREE_SECOND_FOLD ${problem}`);
    }
    if (!destination.ok) {
      failures.push(
        `${report.viewport}: PRIMARY_DESTINATION does not prove context, channels, and next step: `
        + JSON.stringify(destination),
      );
    }
  }
  for (const width of [320, 390, 901, 1240, 1440]) {
    await page.setViewport({ width, height: width > 900 ? 1000 : 844, deviceScaleFactor: 1 });
    await page.goto(`http://127.0.0.1:${PORT}/`, { waitUntil: "networkidle0" });
    const panel = await page.evaluate(inspectPanel);
    panelReports.push({ width, ...panel });
    if (!panel.ok) failures.push(`HOME_PANEL ${width}: ${panel.problems.join(",")}`);
  }
  // Trocar a área troca foto, título e destino juntos, e o uso manual pausa a troca automática.
  await page.setViewport({ width: 1366, height: 768, deviceScaleFactor: 1 });
  await page.goto(`http://127.0.0.1:${PORT}/`, { waitUntil: "networkidle0" });
  await page.click("[data-areas-proxima]");
  const areaChange = await page.waitForFunction(() => {
    const current = document.querySelector(".areas__regua [data-atual]");
    const photo = document.querySelector("[data-areas-stage] > img");
    const caption = document.querySelector("[data-areas-legenda]");
    return current.dataset.area !== "pontes" && photo?.currentSrc.includes(`/${current.dataset.area}-`)
      && caption.querySelector("strong").textContent === current.textContent && caption.href === current.href
      && document.querySelector("[data-areas-alternar]").dataset.tocando === "false";
  }, { timeout: 8000 }).then(() => true, () => false);
  if (!areaChange) failures.push("HOME_AREAS next_area_did_not_update_photo_title_and_link");
  // Deliberate visual regressions must make the rendered gate fail.
  const smallText = await page.addStyleTag({ content: ".home-opening__sheet dd{font-size:8px!important}" });
  if (!(await page.evaluate(inspectPanel)).problems.includes("panel_text_below_16px_or_missing")) failures.push("PANEL_COUNTERPROOF small_text_did_not_fail");
  await smallText.evaluate((node) => node.remove());
  const shiftedFrame = await page.addStyleTag({ content: ".home-opening__figure::before{content:'';position:absolute;inset:-24px 24px 24px -24px;background:#061a33}" });
  if (!(await page.evaluate(inspectPanel)).problems.includes("displaced_decorative_frame")) failures.push("PANEL_COUNTERPROOF displaced_frame_did_not_fail");
  await shiftedFrame.evaluate((node) => node.remove());
  const photoLine = await page.addStyleTag({ content: ".home-company__portrait picture{border-bottom:6px solid green!important}" });
  if (!(await page.evaluate(inspectPanel)).problems.includes("portrait_bottom_border")) failures.push("PANEL_COUNTERPROOF portrait_line_did_not_fail");
  await photoLine.evaluate((node) => node.remove());
} finally {
  await browser.close();
  server.close();
}

for (const [name, bites] of Object.entries(counterproof)) {
  if (!bites) failures.push(`COUNTERPROOF ${name} did not make the gate bite`);
}

console.log(JSON.stringify({
  gate: "HOME_FIRST_FOLD",
  root: ROOT,
  clearance_px: CLEARANCE_PX,
  three_second_rules: {
    scope: "presence, visibility and hierarchy only — never message quality",
    min_tap_target_px: MIN_TAP_TARGET_PX,
    min_cta_contrast: MIN_CTA_CONTRAST,
    primary_cta_path_prefix: PRIMARY_CTA_PATH_PREFIX,
    content_concepts: CONTENT_CONCEPTS,
    destination_contract: {
      context_required: true,
      channels_required: true,
      next_step_required: true,
    },
  },
  counterproof,
  reports,
  panel_reports: panelReports,
}, null, 2));
if (failures.length) {
  console.error(failures.join("\n"));
  process.exit(1);
}
console.log("HOME_FIRST_FOLD_OK");
