"""CSP census, hash rewrite and security-header contract."""

from __future__ import annotations

import argparse
import base64
import hashlib
import re
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

DATA_TYPES = frozenset({"application/ld+json", "application/json"})
NO_JS_BOOTSTRAP_BODY = "document.documentElement.classList.replace('no-js','js');"
MENU_LOAD_RECOVERY_BODY = (
    "document.addEventListener('DOMContentLoaded',()=>setTimeout(()=>{"
    "if(document.querySelector('.site-header .menu-toggle:not([data-mobile-nav-ready])'))"
    "document.documentElement.classList.replace('js','no-js');"
    "},0),{once:true});"
)
RESPONSIVE_BOOTSTRAPS = frozenset({NO_JS_BOOTSTRAP_BODY, MENU_LOAD_RECOVERY_BODY})
ALLOWED_SCRIPT_HOSTS = frozenset(
    {
        "'self'",
        "https://challenges.cloudflare.com",
        "https://www.googletagmanager.com",
        "https://www.clarity.ms",
        "https://scripts.clarity.ms",
    }
)
ALLOWED_STYLE_HOSTS = frozenset({"'self'"})
ALLOWED_CONNECT_HOSTS = frozenset(
    {
        "'self'",
        "https://challenges.cloudflare.com",
        "https://www.google-analytics.com",
        "https://region1.google-analytics.com",
        # Clarity assigns a lettered collection host. c.bing.com (advertising
        # cookie sync) stays out on purpose.
        "https://*.clarity.ms",
    }
)
ALLOWED_FRAME_HOSTS = frozenset(
    {"'self'", "https://www.youtube-nocookie.com", "https://challenges.cloudflare.com"}
)
ALLOWED_IMG_SOURCES = frozenset(
    {
        "'self'",
        "data:",
        "https://i.ytimg.com",
        "https://www.google-analytics.com",
        "https://region1.google-analytics.com",
    }
)
DENIED_PERMISSIONS = frozenset(
    {"camera", "microphone", "geolocation", "payment", "usb", "interest-cohort"}
)

FIREBASE_AUTH_CONNECTIONS = (
    "https://identitytoolkit.googleapis.com",
    "https://securetoken.googleapis.com",
)
FIREBASE_POPUP_SCRIPT = "https://apis.google.com"
FIREBASE_POPUP_FRAMES = (
    "https://confenge-ferramentas-pj-prod.firebaseapp.com",
    "https://confenge-ferramentas-pj-hml.firebaseapp.com",
    "https://auth.confenge.com.br",
    "https://auth-hml.confenge.com.br",
)
PROJECT_ORDERS_DOCUMENT = "/projetos-prontos/pedidos/"
PROJECT_ORDERS_POLICY = {
    "default-src": ("'none'",),
    "script-src": ("'self'",),
    "script-src-attr": ("'none'",),
    "style-src": ("'self'",),
    "style-src-attr": ("'none'",),
    "img-src": ("'self'", "data:", "blob:"),
    "font-src": ("'self'",),
    "connect-src": ("'self'", *FIREBASE_AUTH_CONNECTIONS),
    "frame-src": ("'none'",),
    "frame-ancestors": ("'self'",),
    "object-src": ("'none'",),
    "form-action": ("'self'",),
    "base-uri": ("'self'",),
    "upgrade-insecure-requests": (),
}
WALLET_ISOLATED_DOCUMENT = "/bim/fotogrametria/"
FREECAD_RUNTIME_DOCUMENTS = ("/cad/freecad/", "/cad/freecad/index.html")
WALLET_ISOLATED_DOCUMENTS = (WALLET_ISOLATED_DOCUMENT, *FREECAD_RUNTIME_DOCUMENTS)
STEP_VIEWER_DOCUMENT = "/ferramentas/visualizador-step-iges/"
LOCAL_MEDIA_DOCUMENTS = (
    "/ferramentas/criador-tour-360/",
    "/ferramentas/relatorio-fotografico-vistoria/",
)
WALLET_DOCUMENTS = (
    "/analise-cnpj/",
    "/analise-cnpj/r/",
    "/avaliacao-imoveis-urbanos/inferencia/",
    "/bim/web/cad.html",
    "/bim/web/chapas.html",
    "/bim/web/comparar.html",
    "/bim/web/digitalizar.html",
    "/bim/web/ifc-excel.html",
    "/bim/web/modelagem.html",
    "/bim/web/oficina.html",
    "/bim/web/regua.html",
    "/bim/web/visualizador.html",
    WALLET_ISOLATED_DOCUMENT,
    *FREECAD_RUNTIME_DOCUMENTS,
    "/ferramentas/editor-ifc/",
    "/ferramentas/modelador-parametrico-3d/",
    "/cad/",
    "/cad/aplicativos/",
    "/ferramentas/",
    "/ferramentas/analise-de-viga-continua/",
    "/ferramentas/calculadora-bdi/",
    "/ferramentas/calculadora-de-beiral/",
    "/ferramentas/calculadora-psicrometrica/",
    "/ferramentas/caminho-critico-obra/",
    "/ferramentas/checklist-reequilibrio/",
    "/ferramentas/conversor-utm-sirgas-2000/",
    "/ferramentas/converter-shp-geojson/",
    "/ferramentas/diagnostico-defesa-margem/",
    "/ferramentas/diagrama-unifilar/",
    "/ferramentas/gerador-etp/",
    "/ferramentas/limite-acrescimos-supressoes/",
    "/ferramentas/matriz-atraso-obra/",
    "/ferramentas/orcamento-de-obras/",
    "/ferramentas/prontidao-tecnica-obra-privada/",
    "/ferramentas/radar-mercado-publico/",
    "/ferramentas/rede-de-agua/",
    "/ferramentas/planilhas/viga-bi-apoiada/",
    "/ferramentas/planilhas/viga-carga-pontual/",
    "/ferramentas/planilhas/secao-retangular/",
    "/ferramentas/planilhas/secao-t/",
    "/ferramentas/planilhas/laje-faixa/",
    "/ferramentas/planilhas/sapata-pressao/",
    "/ferramentas/planilhas/muro-empuxo-ativo/",
    "/ferramentas/planilhas/aco-armaduras/",
    "/ferramentas/planilhas/concreto-volume/",
    "/ferramentas/planilhas/pilar-tensao-media/",
    "/ferramentas/planilhas/pressao-hidrostatica/",
    "/ferramentas/planilhas/velocidade-tubulacao/",
    "/ferramentas/planilhas/perda-hazen-williams/",
    "/ferramentas/planilhas/perda-darcy-weisbach/",
    "/ferramentas/planilhas/galeria-manning/",
    "/ferramentas/planilhas/canal-retangular/",
    "/ferramentas/planilhas/drenagem-metodo-racional/",
    "/ferramentas/planilhas/potencia-bombeamento/",
    "/ferramentas/planilhas/reservatorio-consumo/",
    "/ferramentas/planilhas/esgoto-vazao-contribuicao/",
    "/ferramentas/planilhas/perda-singular/",
    "/ferramentas/planilhas/eletrica-queda-tensao-monofasica/",
    "/ferramentas/planilhas/eletrica-queda-tensao-trifasica/",
    "/ferramentas/planilhas/eletrica-corrente-trifasica/",
    "/ferramentas/planilhas/eletrica-correcao-fator-potencia/",
    "/ferramentas/planilhas/eletrica-potencia-motor/",
    "/ferramentas/planilhas/eletrica-curto-teorico/",
    "/ferramentas/planilhas/iluminacao-metodo-lumens/",
    "/ferramentas/planilhas/hvac-vazao-ar-sensivel/",
    "/ferramentas/planilhas/hvac-carga-estimativa/",
    "/ferramentas/planilhas/transmitancia-multicamadas/",
    "/ferramentas/planilhas/aquecimento-agua-potencia/",
    "/ferramentas/planilhas/fotovoltaico-dimensionamento/",
    "/ferramentas/planilhas/fotovoltaico-geracao/",
    "/ferramentas/planilhas/energia-payback-simples/",
    "/ferramentas/planilhas/corte-aterro-secoes/",
    "/ferramentas/planilhas/aterro-compactado/",
    "/ferramentas/planilhas/pavimento-asfalto/",
    "/ferramentas/planilhas/obra-valor-agregado/",
    "/ferramentas/planilhas/obra-reajuste-indice/",
    "/ferramentas/planilhas/obra-lucro-contribuicao/",
    "/ferramentas/planilhas/viabilidade-valor-presente/",
    "/ferramentas/planilhas/obra-indice-produtividade/",
    "/ferramentas/planilhas/topografia-declividade/",
    "/ferramentas/planilhas/escada-geometria/",
)


class ScriptParser(HTMLParser):
    """Collect script bodies with exact attribute names and body bytes."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.blocks: list[tuple[list[tuple[str, str | None]], str]] = []
        self._attrs: list[tuple[str, str | None]] | None = None
        self._body: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() == "script":
            if self._attrs is not None:
                raise AssertionError("nested script start tag")
            self._attrs = [(name.lower(), value) for name, value in attrs]
            self._body = []

    def handle_data(self, data: str) -> None:
        if self._attrs is not None:
            self._body.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "script" and self._attrs is not None:
            self.blocks.append((self._attrs, "".join(self._body)))
            self._attrs = None
            self._body = []

    def finish(self) -> list[tuple[list[tuple[str, str | None]], str]]:
        self.close()
        if self._attrs is not None:
            raise AssertionError("unclosed script tag")
        return self.blocks


class StyleParser(HTMLParser):
    """Collect exact inline style blocks and decoded style-attribute values."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.attributes: list[str] = []
        self.blocks: list[str] = []
        self._body: list[str] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for name, value in attrs:
            if name.lower() == "style" and value is not None:
                self.attributes.append(value)
        if tag.lower() == "style":
            if self._body is not None:
                raise AssertionError("nested style start tag")
            self._body = []

    def handle_data(self, data: str) -> None:
        if self._body is not None:
            self._body.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "style" and self._body is not None:
            self.blocks.append("".join(self._body))
            self._body = None

    def finish(self) -> tuple[list[str], list[str]]:
        self.close()
        if self._body is not None:
            raise AssertionError("unclosed style tag")
        return self.blocks, self.attributes


def parse_scripts(html: str) -> list[tuple[list[tuple[str, str | None]], str]]:
    parser = ScriptParser()
    parser.feed(html)
    return parser.finish()


def parse_styles(html: str) -> tuple[list[str], list[str]]:
    parser = StyleParser()
    parser.feed(html)
    return parser.finish()


def sha256_source(value: str) -> str:
    digest = base64.b64encode(hashlib.sha256(value.encode("utf-8")).digest()).decode("ascii")
    return f"'sha256-{digest}'"


def verify_parser_is_fail_closed() -> None:
    blocks = parse_scripts(
        '<script data-note=">" data-src="ignored.js" '
        'data-type="application/json">window.executed = true;</script>'
        '<script src="real.js">ignored()</script>'
    )
    attrs, body = blocks[0]
    assert not any(name == "src" for name, _ in attrs)
    assert next((value for name, value in attrs if name == "type"), None) is None
    assert body == "window.executed = true;"
    assert any(name == "src" for name, _ in blocks[1][0])


def csp_directives_from_text(text: str) -> dict[str, list[str]]:
    for raw in text.splitlines():
        line = raw.strip()
        if not line.lower().startswith("content-security-policy:"):
            continue
        value = line.split(":", 1)[1].strip()
        directives: dict[str, list[str]] = {}
        for part in value.split(";"):
            tokens = part.strip().split()
            if tokens:
                directives[tokens[0].lower()] = tokens[1:]
        return directives
    raise AssertionError("headers have no Content-Security-Policy")


def _uses_global_policy(root: Path, page: Path) -> bool:
    # These documents have dedicated CSPs. Their inline scripts and styles
    # must not grant authority to unrelated pages through the global policy.
    relative = page.relative_to(root)
    return relative.as_posix() not in {
        "projetos-prontos/pedidos/index.html",
        "ferramentas/editor-ifc/index.html",
        "ferramentas/diagrama-fluxo-de-obra/runtime/index.html",
        "ferramentas/medir-planta-pdf/workbench/app/index.html",
        "ferramentas/modelador-parametrico-3d/ambiente-leve/app/index.html",
        "ferramentas/geoportal/runtime/index.html",
        "ferramentas/geoportal/runtime/views/both/index.html",
        "ferramentas/geoportal/runtime/views/florianopolis/index.html",
        "ferramentas/geoportal/runtime/views/none/index.html",
        "ferramentas/geoportal/runtime/views/sao-jose/index.html",
    } and relative.parts[:2] not in {
        ("bim", "web"), ("bim", "fotogrametria"), ("cad", "freecad")
    }


def executable_inline_hashes(root: Path) -> Counter[str]:
    if not (root / "index.html").is_file():
        raise AssertionError("_site is missing; run npm run build:site before the CSP gate")
    hashes: Counter[str] = Counter()
    for path in sorted(root.rglob("*.html")):
        if not _uses_global_policy(root, path):
            continue
        html = path.read_text(encoding="utf-8")
        for attrs, body in parse_scripts(html):
            if any(name == "src" for name, _ in attrs):
                continue
            script_type = next((value or "" for name, value in attrs if name == "type"), "")
            script_type = script_type.strip().lower()
            if script_type in DATA_TYPES:
                continue
            hashes[sha256_source(body)] += 1
    return hashes


def inline_style_hashes(root: Path) -> tuple[Counter[str], Counter[str]]:
    """Return unique-authority counters for style blocks and attributes."""
    if not (root / "index.html").is_file():
        raise AssertionError("_site is missing; run npm run build:site before the CSP gate")
    blocks: Counter[str] = Counter()
    attributes: Counter[str] = Counter()
    for path in sorted(root.rglob("*.html")):
        if not _uses_global_policy(root, path):
            continue
        parsed_blocks, parsed_attributes = parse_styles(path.read_text(encoding="utf-8"))
        blocks.update(sha256_source(body) for body in parsed_blocks)
        attributes.update(sha256_source(value) for value in parsed_attributes)
    return blocks, attributes


def apply_source_hashes(headers_text: str, directive: str, hashes: list[str]) -> str:
    """Replace sha256 tokens in one source-list directive; keep other tokens intact."""
    ordered = sorted(set(hashes))
    lines: list[str] = []
    replaced = False
    global_rule = False
    for raw in headers_text.splitlines(keepends=True):
        stripped = raw.strip()
        if stripped.startswith("/"):
            global_rule = stripped == "/*"
        if not global_rule or not stripped.lower().startswith("content-security-policy:"):
            lines.append(raw)
            continue
        prefix, value = raw.split(":", 1)
        parts = [part.strip() for part in value.strip().split(";")]
        rebuilt: list[str] = []
        for part in parts:
            tokens = part.split()
            if not tokens or tokens[0].lower() != directive:
                rebuilt.append(part)
                continue
            hosts = [token for token in tokens[1:] if not token.startswith("'sha256-")]
            rebuilt.append(" ".join([directive, *hosts, *ordered]))
            replaced = True
        newline = "\n" if raw.endswith("\n") else ""
        lines.append(f"  {prefix.strip()}: {'; '.join(rebuilt)}{newline}")
    if not replaced:
        # Minimal assemble fixtures may omit CSP; production `_headers` always has it.
        return headers_text
    return "".join(lines)


def apply_script_src_hashes(headers_text: str, hashes: list[str]) -> str:
    """Replace executable-inline sha256 tokens in script-src; keep hosts intact."""
    return apply_source_hashes(headers_text, "script-src", hashes)


def apply_style_src_hashes(headers_text: str, hashes: list[str]) -> str:
    """Replace inline-style sha256 tokens in style-src; keep hosts and unsafe-hashes."""
    return apply_source_hashes(headers_text, "style-src", hashes)


def apply_artifact_csp_hashes(headers_text: str, root: Path) -> str:
    scripts = executable_inline_hashes(root)
    style_blocks, style_attributes = inline_style_hashes(root)
    updated = apply_script_src_hashes(headers_text, list(scripts))
    updated = apply_style_src_hashes(updated, list(style_blocks + style_attributes))
    updated = apply_wallet_document_policies(updated, root)
    return apply_project_order_document_policy(updated, root)


def apply_project_order_document_policy(headers_text: str, root: Path) -> str:
    """Keep password-only project authentication separate from wallet OAuth."""
    if not (root / "projetos-prontos/pedidos/index.html").is_file():
        return headers_text
    value = "; ".join(" ".join([name, *sources]) for name, sources in PROJECT_ORDERS_POLICY.items())
    header = f"  Content-Security-Policy: {value}\n"
    lines = headers_text.splitlines(keepends=True)
    route = ""
    block = None
    for index, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("/"):
            route = stripped
            if route == PROJECT_ORDERS_DOCUMENT:
                block = index
        elif route == PROJECT_ORDERS_DOCUMENT and stripped.lower().startswith("content-security-policy:"):
            lines[index] = header
            return "".join(lines)
    if block is not None:
        lines.insert(block + 1, header)
    else:
        lines.append(f"\n{PROJECT_ORDERS_DOCUMENT}\n{header}")
    return "".join(lines)


def evaluate_project_order_policy(directives: dict[str, list[str]]) -> list[str]:
    expected = {name: list(sources) for name, sources in PROJECT_ORDERS_POLICY.items()}
    return [] if directives == expected else ["Project orders CSP must match the exact password-only policy"]


def apply_wallet_document_policies(headers_text: str, root: Path) -> str:
    """Scope Firebase, local preview media and the STEP engine to their tools."""
    lines = headers_text.splitlines(keepends=True)
    route = ""
    blocks: dict[str, int] = {}
    policies: dict[str, int] = {}
    for index, line in enumerate(lines):
        stripped = line.strip()
        if stripped.startswith("/"):
            route = stripped
            blocks[route] = index
        if stripped.lower().startswith("content-security-policy:"):
            policies[route] = index
    if "/*" not in policies:
        return headers_text

    insertions: dict[int, str] = {}
    appended: list[str] = []
    # All wallet-capable pages are listed explicitly above so the security
    # gate can reject unrecognized pages that request Firebase origins.
    for route in (*WALLET_DOCUMENTS, *LOCAL_MEDIA_DOCUMENTS, STEP_VIEWER_DOCUMENT):
        path = route.lstrip("/") + ("index.html" if route.endswith("/") else "")
        if not (root / path).is_file():
            continue
        # BIM keeps its application policy. The ordinary pages inherit the
        # artifact's inline hashes. WebSfM keeps its isolated worker policy.
        parent = "/*"
        if route.startswith("/bim/web/") or route == "/ferramentas/editor-ifc/":
            parent = "/bim/web/*"
        elif route == WALLET_ISOLATED_DOCUMENT:
            parent = "/bim/fotogrametria/*"
        elif route in FREECAD_RUNTIME_DOCUMENTS:
            parent = "/cad/freecad/*"
        directives = csp_directives_from_text(lines[policies[parent]])
        if route == "/ferramentas/editor-ifc/":
            # The IFC editor inherits BIM's isolated WASM policy. Its exact
            # inline metadata blocks must be authorized in this document
            # alone, never by widening the site's global script policy.
            page = (root / path).read_text(encoding="utf-8")
            # build_site.py prepends one exact, required no-JS class bootstrap
            # when /script.js is present. The BIM policy must authorize that
            # immutable statement on this route, without granting arbitrary
            # inline execution or loosening the shared CSP.
            directives["script-src"].extend(
                sha256_source(body)
                for attrs, body in parse_scripts(page)
                if body
                and not any(name == "src" for name, _ in attrs)
                and (
                    next((value or "" for name, value in attrs if name == "type"), "").strip().lower() in DATA_TYPES
                    or body in RESPONSIVE_BOOTSTRAPS
                )
            )
        if route in FREECAD_RUNTIME_DOCUMENTS:
            # The pinned Emscripten build creates Embind invokers with
            # new Function. wasm-unsafe-eval alone cannot authorize that.
            # Grant this only to the runtime document and its explicit alias,
            # never to the launcher, license page or whole CAD directory.
            directives["script-src"].append("'unsafe-eval'")
        if route in WALLET_DOCUMENTS:
            directives["connect-src"].extend(FIREBASE_AUTH_CONNECTIONS)
            if route not in WALLET_ISOLATED_DOCUMENTS:
                directives["script-src"].append(FIREBASE_POPUP_SCRIPT)
                directives["frame-src"].extend(FIREBASE_POPUP_FRAMES)
        if route in (*LOCAL_MEDIA_DOCUMENTS, "/avaliacao-imoveis-urbanos/inferencia/"):
            directives["img-src"].append("blob:")
        if route == "/ferramentas/criador-tour-360/":
            # Pannellum reads the panorama from the local Blob URL.
            directives["connect-src"].append("blob:")
        if route == STEP_VIEWER_DOCUMENT:
            # OCCT runs in a dedicated worker with its own asset-level CSP.
            directives["worker-src"] = ["'self'"]
            # The Rhino 3DM reader instantiates its pinned WebAssembly in this document.
            directives["script-src"].append("'wasm-unsafe-eval'")
        value = "; ".join(
            " ".join([name, *dict.fromkeys(sources)]) for name, sources in directives.items()
        )
        header = f"  Content-Security-Policy: {value}\n"
        if route in policies:
            lines[policies[route]] = header
        elif route in blocks:
            insertions[blocks[route] + 1] = header
        else:
            appended.append(f"\n{route}\n{header}")

    for index, header in sorted(insertions.items(), reverse=True):
        lines.insert(index, header)
    return "".join(lines + appended)


def extra_hosts(tokens: list[str], allowed: set[str]) -> set[str]:
    found = set()
    for token in tokens:
        if token.startswith("'"):
            continue
        if token.startswith("https://") or token.startswith("http://"):
            found.add(token)
    return found - {host for host in allowed if host.startswith("http")}


def evaluate_security_headers(directives: dict[str, list[str]], headers_map: dict[str, dict[str, str]]) -> list[str]:
    errors: list[str] = []
    global_headers = headers_map.get("/*", {})
    script_src = directives.get("script-src", [])
    if "'unsafe-inline'" in script_src:
        errors.append("script-src must not contain 'unsafe-inline'")
    if "'unsafe-eval'" in script_src or "'wasm-unsafe-eval'" in script_src or "*" in script_src:
        errors.append("script-src must not contain eval or wildcard controls")
    script_controls = {token for token in script_src if not token.startswith("'sha256-")}
    if script_controls != ALLOWED_SCRIPT_HOSTS:
        errors.append(f"script-src controls must remain exact: {sorted(ALLOWED_SCRIPT_HOSTS)}")
    style_src = directives.get("style-src", [])
    if "'unsafe-inline'" in style_src:
        errors.append("style-src must not contain 'unsafe-inline'")
    if "'unsafe-eval'" in style_src or "*" in style_src:
        errors.append("style-src must not contain eval or wildcard controls")
    style_controls = {token for token in style_src if not token.startswith("'sha256-")}
    if style_controls != {"'self'", "'unsafe-hashes'"}:
        errors.append("style-src controls must remain exactly 'self' and 'unsafe-hashes'")
    if set(directives.get("img-src", [])) != ALLOWED_IMG_SOURCES:
        errors.append(f"img-src controls must remain exact: {sorted(ALLOWED_IMG_SOURCES)}")
    if set(directives.get("script-src-attr", [])) != {"'none'"}:
        errors.append("script-src-attr must remain 'none'")
    if set(directives.get("form-action", [])) != {"'self'"}:
        errors.append("form-action must remain 'self'")
    if set(directives.get("frame-ancestors", [])) != {"'self'"}:
        errors.append("frame-ancestors must remain exactly 'self'")
    if set(directives.get("object-src", [])) != {"'none'"}:
        errors.append("object-src must remain 'none'")
    if set(directives.get("base-uri", [])) != {"'self'"}:
        errors.append("base-uri must remain 'self'")
    if set(directives.get("default-src", [])) != {"'self'"}:
        errors.append("default-src must remain exactly 'self'")
    if "upgrade-insecure-requests" not in directives:
        errors.append("upgrade-insecure-requests is missing")

    if set(directives.get("connect-src", [])) != ALLOWED_CONNECT_HOSTS:
        errors.append(f"connect-src controls must remain exact: {sorted(ALLOWED_CONNECT_HOSTS)}")
    if set(directives.get("frame-src", [])) != ALLOWED_FRAME_HOSTS:
        errors.append(f"frame-src controls must remain exact: {sorted(ALLOWED_FRAME_HOSTS)}")

    unexpected_script = extra_hosts(script_src, ALLOWED_SCRIPT_HOSTS)
    if unexpected_script:
        errors.append(f"script-src has unexpected third-party host(s): {sorted(unexpected_script)}")
    unexpected_style = extra_hosts(style_src, ALLOWED_STYLE_HOSTS)
    if unexpected_style:
        errors.append(f"style-src has unexpected third-party host(s): {sorted(unexpected_style)}")
    unexpected_connect = extra_hosts(directives.get("connect-src", []), ALLOWED_CONNECT_HOSTS)
    if unexpected_connect:
        errors.append(f"connect-src has unexpected third-party host(s): {sorted(unexpected_connect)}")
    unexpected_frame = extra_hosts(directives.get("frame-src", []), ALLOWED_FRAME_HOSTS)
    if unexpected_frame:
        errors.append(f"frame-src has unexpected third-party host(s): {sorted(unexpected_frame)}")

    hsts = global_headers.get("strict-transport-security", "")
    hsts_age = re.search(r"(?:^|;)\s*max-age=(\d+)(?:;|$)", hsts, re.IGNORECASE)
    if (
        not hsts_age
        or int(hsts_age.group(1)) < 31536000
        or "includesubdomains" not in hsts.lower()
        or "preload" not in hsts.lower()
    ):
        errors.append("HSTS must set max-age>=31536000, includeSubDomains and preload")
    xfo = global_headers.get("x-frame-options", "")
    if xfo.upper() not in {"SAMEORIGIN", "DENY"}:
        errors.append("X-Frame-Options must be SAMEORIGIN or DENY")
    if global_headers.get("x-content-type-options", "").lower() != "nosniff":
        errors.append("X-Content-Type-Options must be nosniff")
    if global_headers.get("referrer-policy", "").lower() != "strict-origin-when-cross-origin":
        errors.append("Referrer-Policy must remain strict-origin-when-cross-origin")
    permissions = global_headers.get("permissions-policy", "").lower().replace(" ", "")
    missing_denials = sorted(
        feature for feature in DENIED_PERMISSIONS if f"{feature}=()" not in permissions
    )
    if missing_denials:
        errors.append(f"Permissions-Policy must deny: {missing_denials}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Refresh exact CSP hashes from a built artifact")
    parser.add_argument("--write", type=Path, required=True, help="header source to rewrite")
    parser.add_argument("--root", type=Path, default=Path("_site"), help="built public artifact")
    args = parser.parse_args()
    current = args.write.read_text(encoding="utf-8")
    updated = apply_artifact_csp_hashes(current, args.root)
    args.write.write_text(updated, encoding="utf-8")
    scripts = executable_inline_hashes(args.root)
    blocks, attributes = inline_style_hashes(args.root)
    print(
        "CSP_HASHES_REFRESHED "
        f"scripts={len(scripts)} style_blocks={len(blocks)} style_attributes={len(attributes)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
