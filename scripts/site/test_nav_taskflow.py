#!/usr/bin/env python3
"""Task-first navigation gates (issue #183).

A visitor who lands on an internal page from search must reach services,
problems and tools from the header, in one header interaction, without going
back to a home anchor first.

This is the repo-verifiable half of the tree test: a deterministic reachability
walk over the shipped HTML (header link -> destination page link). It does not
replace a moderated study with real users; it does guarantee the structure the
study would be run against, and it fails when the structure regresses.

Run: python3 scripts/site/test_nav_taskflow.py
"""

from __future__ import annotations

import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.site.public_ia import (  # noqa: E402
    HUB_ROLES,
    MAX_HEADER_DESTINATIONS,
    SERVICE_SITUATION_IDS,
    audit_orphans,
    audit_primary_nav_hygiene,
    breadcrumb_trail,
    first_viewport_names_journey,
    footer_problem_cluster_dump,
    hubs,
    load_ia_map,
    materialize_route_map,
    parent_of,
    parse_jsonld_breadcrumb_trail,
    parse_visible_breadcrumb_trail,
    validate_contract,
)
from scripts.site.shell_nav import (  # noqa: E402
    FROZEN_SHELL_FILES,
    HASH_BOUND_EDITORIAL_FILES,
    HEADER_CTA_RE,
    MOBILE_NAV_RE,
    ROOT as SHELL_ROOT,
    desktop_cta,
    declared_value_first_cta,
    hub,
    load_brand,
    mobile_cta,
    nav_items,
    nav_cta,
    page_path,
    shipped_html_files,
)

# Four visitor tasks: one header interaction, then at most one hub click.
TASKS = {
    "edital": "/bid-room-licitacoes-obras/",
    "glosa": "/medicoes-glosas-obras-publicas/",
    "reequilibrio": "/reequilibrio-obras-publicas/",
    "ferramenta": "/ferramentas/",
}
FROZEN_NAV_LABELS = [
    "Serviços",
    "Problemas que resolvemos",
    "Conteúdos",
    "Ferramentas",
    "Especialista",
]
HOME_SERVICE_DESTINATIONS = {
    "/avaliacao-imoveis-urbanos/",
    "/projetos/",
    "/quantitativos-orcamento-obras/",
    "/inspecao-diagnostico-edificacoes/",
    "/assistencia-tecnica-pericial-engenharia/",
    "/servicos/#servico-avaliacao",
    "/seguranca-trabalho-apoio-tecnico/",
    "/servicos-obras-publicas/",
    "/inteligencia/",
    "/conteudos/",
    "/ferramentas/radar-mercado-publico/",
    "/projeto-estrutural-concreto-armado/",
    "/projeto-estrutura-metalica/",
    "/projeto-eletrico/",
    "/projeto-hidrossanitario/",
    "/terceirizacao-projetos-engenharia/",
}


class _NavLinks(HTMLParser):
    """Collect (href, label) for one nav class, in document order."""

    def __init__(self, nav_class: str) -> None:
        super().__init__()
        self.nav_class = nav_class
        self.links: list[tuple[str, str]] = []
        self._depth = 0
        self._href: str | None = None
        self._cls: str = ""
        self._buf: list[str] = []
        self._grouped = False
        self._primary = False
        self._nav_label = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        ad = {k: (v or "") for k, v in attrs}
        if tag == "nav" and self.nav_class in ad.get("class", "").split():
            self._depth = 1
            return
        if not self._depth:
            return
        if tag == "details" and "nav-group" in ad.get("class", "").split():
            self._grouped = True
        if tag == "nav":
            self._depth += 1
        if tag == "a":
            self._href = ad.get("href", "")
            self._cls = ad.get("class", "")
            self._buf = []
            self._primary = ad.get("data-nav-primary") == "true"
            self._nav_label = ad.get("data-nav-label", "")

    def handle_endtag(self, tag: str) -> None:
        if self._depth and tag == "a" and self._href is not None:
            label = self._nav_label if self._primary else re.sub(r"\s+", " ", "".join(self._buf)).strip()
            # The trailing CTA button is not a taxonomy item.
            if label and "button" not in (self._cls or "").split() and (self._primary or not self._grouped):
                self.links.append((self._href, label))
            self._href = None
        if self._depth and tag == "nav":
            self._depth -= 1

    def handle_data(self, data: str) -> None:
        if self._href is not None:
            self._buf.append(data)


def nav_links(html: str, nav_class: str) -> list[tuple[str, str]]:
    parser = _NavLinks(nav_class)
    parser.feed(html)
    return parser.links


def internal_hrefs(html: str) -> set[str]:
    out = set()
    for href in re.findall(r'href="(/[^"#?]*)"', html):
        out.add(href if href.endswith("/") or "." in href.rsplit("/", 1)[-1] else href + "/")
    return out


def public_target_exists(href: str) -> bool:
    # Authenticated portals are served by the private runtime shell and are
    # intentionally excluded from the static public-artifact route census.
    if href in {"/area-do-cliente/", "/portal-interno/"}:
        return True
    path, _, fragment = href.partition("#")
    path = path.split("?", 1)[0]
    target = ROOT / "index.html" if path in ("", "/") else ROOT / path.strip("/") / "index.html"
    if not target.is_file():
        return False
    if not fragment:
        return True
    html = target.read_text(encoding="utf-8")
    return bool(re.search(rf'\bid=["\']{re.escape(fragment)}["\']', html))


def main() -> int:
    brand = load_brand()
    ia = load_ia_map()
    failures: list[str] = []

    # --- 1. Header labels point at destinations that match them -------------
    for item in nav_items(brand):
        href = item["href"]
        if not public_target_exists(href):
            failures.append(f"nav label {item['label']!r} target missing: {href}")
    discovery_items = [
        child
        for group in ia["header"]["destinations"]
        for child in group.get("children", [])
    ] + ia["header"].get("quick_links", []) + ia["header"].get("portal_links", []) + ia["header"].get("utility_links", [])
    for item in discovery_items:
        if not public_target_exists(item["href"]):
            failures.append(f"discovery target missing: {item['label']!r} -> {item['href']}")

    services = hub(brand, "services")
    problems = hub(brand, "problems")
    for meta, key in ((services, "services"), (problems, "problems")):
        if not meta.get("url"):
            failures.append(f"navigation.hubs.{key}.url missing in brand.json")

    # --- 2. Desktop / mobile / footer carry the same taxonomy ---------------
    expected = [(i["href"], i["label"]) for i in nav_items(brand)]
    expected_cta = nav_cta(brand)
    expected_desktop_cta = desktop_cta(brand)
    expected_mobile_cta = mobile_cta(brand)
    rollout = ia.get("rollout") or {}
    campaign_routes = set(rollout.get("campaign_routes") or [])
    staged_shell = rollout.get("shell_scope") == "campaign_routes_only"
    legacy = [
        (item["href"], item["label"])
        for item in (rollout.get("legacy_header") or [])
    ]
    checked = 0
    staged = 0
    legacy_count = 0
    for path in shipped_html_files():
        html = path.read_text(encoding="utf-8", errors="replace")
        if 'class="desktop-nav"' not in html:
            continue
        checked += 1
        rel = path.relative_to(ROOT).as_posix()
        route = page_path(path)
        route_expected = (
            expected if not staged_shell or route in campaign_routes else legacy
        )
        if route in campaign_routes:
            staged += 1
        else:
            legacy_count += 1
        desktop = nav_links(html, "desktop-nav")
        if desktop != route_expected:
            failures.append(f"{rel}: desktop nav {desktop} != {route_expected}")
        mobile = nav_links(html, "mobile-nav")
        if mobile and mobile != route_expected:
            failures.append(f"{rel}: mobile nav {mobile} != {route_expected}")
        header_cta = HEADER_CTA_RE.search(html)
        protected_offer_cta = bool(
            header_cta
            and 'data-cta-kind="offer"' in header_cta.group(0)
            and 'data-next-action-id="' in header_cta.group(0)
            and 'data-offer-id="' in header_cta.group(0)
            and 'data-cta-position="report_header"' in header_cta.group(0)
        )
        declared_header_value_first = declared_value_first_cta(
            html, page_path(path), mobile=False
        )
        campaign_cta = not staged_shell or route in campaign_routes
        generic_legacy_cta = bool(
            header_cta
            and "Analisar meu caso" in header_cta.group(0)
            and "/#formulario-contato" in header_cta.group(0)
        )
        if not any(
            (
                campaign_cta and expected_desktop_cta in html,
                protected_offer_cta,
                bool(header_cta and declared_header_value_first == header_cta.group(0)),
                not campaign_cta and generic_legacy_cta,
            )
        ):
            failures.append(
                f"{rel}: desktop CTA is not navigation.cta "
                f"{expected_cta['label']!r} -> {expected_cta['href']!r}"
            )
        mobile_block = MOBILE_NAV_RE.search(html)
        declared_mobile_value_first = declared_value_first_cta(
            html, page_path(path), mobile=True
        )
        mobile_inner = mobile_block.group(2) if mobile_block else ""
        generic_legacy_mobile = (
            "Analisar meu caso" in mobile_inner
            and "/#formulario-contato" in mobile_inner
        )
        if mobile_block and not any(
            (
                campaign_cta and expected_mobile_cta in mobile_inner,
                bool(
                    declared_mobile_value_first
                    and declared_mobile_value_first in mobile_inner
                ),
                not campaign_cta and generic_legacy_mobile,
            )
        ):
            failures.append(
                f"{rel}: mobile CTA is not navigation.cta "
                f"{expected_cta['label']!r} -> {expected_cta['href']!r}"
            )
        footer_top = re.search(
            r'<div class="container footer-top">(.*?)<div class="container footer-bottom">',
            html,
            re.S,
        )
        if footer_top and not campaign_cta:
            missing = [
                href
                for href, _ in route_expected
                if f'href="{href}"' not in footer_top.group(1)
            ]
            if missing:
                failures.append(f"{rel}: footer missing header hrefs {missing}")
        # Keyboard + touch: plain anchors plus a real button for the mobile menu.
        if "menu-toggle" in html:
            if not re.search(
                r'<button[^>]*\bclass="[^"]*menu-toggle[^"]*"[^>]*>', html
            ) or "aria-expanded" not in html:
                failures.append(f"{rel}: mobile menu toggle is not a button with aria-expanded")
        # Route choice must be measurable without PII.
        if 'data-cta-position="header_nav"' not in html:
            failures.append(f"{rel}: header nav links miss data-cta-position")
    if checked < 200:
        failures.append(f"expected the shell on ~200 pages, saw {checked}")
    if staged_shell and staged != len(campaign_routes):
        failures.append(
            f"expected {len(campaign_routes)} MV-04 route shells, saw {staged}"
        )
    if staged_shell and legacy_count < 190:
        failures.append(
            f"staged rollout covered too few untouched shells: {legacy_count}"
        )
    if declared_value_first_cta(
        '<main id="diagnostico"></main>',
        "/conteudos/",
        mobile=False,
    ) is not None:
        failures.append("undeclared route received a value-first CTA exception")

    # --- 2b. The freeze exception is declared, bounded and label-consistent --
    # The six BOFU pillars are byte-frozen by CONFENGE-WEB-BOFU-FROZEN-PILLAR-SPECS-01
    # until their evidence is reapproved. A capture release permits its local capture
    # flow, but does not authorize edits to a separately hash-bound editorial page.
    # Those pages are excluded from the shell corpus, whose canonical public header
    # is verified above; this gate must not demand a byte-pinned source be rewritten.
    from scripts.bofu_dominance.frozen_specs.constants import (  # noqa: PLC0415
        FORBIDDEN_RELATIVE_PATHS,
    )

    # 2026-09-16: the founder's capture decision (unlock-plan capture.authorization)
    # lifts the shell-freeze subset. It does not override a material hash pin: those
    # released-but-hash-bound pages retain their approved shell until reapproval.
    campaign_frozen = {r for r in FORBIDDEN_RELATIVE_PATHS if r.endswith("/index.html")}
    released = campaign_frozen - set(FROZEN_SHELL_FILES)
    if set(FROZEN_SHELL_FILES) != campaign_frozen - released:
        failures.append(
            f"shell sync skip list {sorted(FROZEN_SHELL_FILES)} "
            f"!= frozen campaign HTML {sorted(campaign_frozen)} minus released {sorted(released)}"
        )
    for rel in sorted(campaign_frozen):
        html = (SHELL_ROOT / rel).read_text(encoding="utf-8", errors="replace")
        labels = [label for _, label in nav_links(html, "desktop-nav")]
        if rel in HASH_BOUND_EDITORIAL_FILES:
            continue
        wanted = [label for _, label in expected] if rel in released else FROZEN_NAV_LABELS
        if labels != wanted:
            failures.append(
                f"{rel}: {'released' if rel in released else 'frozen'} page labels {labels} != {wanted}"
            )

    # --- 3. Active state is visible and inherited by descendant/task routes -
    active_cases = {
        problems["url"]: services["url"],
        "/avaliacao-imoveis-urbanos/": "/servicos/",
        "/assistencia-tecnica-pericia-trabalhista/": "/servicos/",
        "/bid-room-licitacoes-obras/": services["url"],
        "/diretoria-b2g/": services["url"],
        "/defesa-tecnica-contratos-publicos/": services["url"],
        "/conteudos/ata-reuniao-ordem-servico-obra-publica/": "/conteudos/",
        "/ferramentas/limite-acrescimos-supressoes/": "/ferramentas/",
    }
    for current, active in active_cases.items():
        path = ROOT / current.strip("/") / "index.html"
        html = path.read_text(encoding="utf-8")
        for nav_class in ("desktop-nav", "mobile-nav"):
            match = re.search(
                rf'<nav\b[^>]*\b{nav_class}\b[^>]*>(.*?)</nav>', html, re.S | re.I
            )
            current_hrefs = (
                re.findall(
                    r'<a\b(?=[^>]*\baria-current="page")[^>]*\bhref="([^"]+)"',
                    match.group(1),
                )
                if match
                else []
            )
            if current_hrefs != [active]:
                failures.append(
                    f"{current}: {nav_class} active branch {current_hrefs} != {[active]}"
                )

    css = (ROOT / "styles.css").read_text(encoding="utf-8")
    for selector in (
        '.desktop-nav a[aria-current="page"]',
        '.mobile-nav a[aria-current="page"]',
    ):
        if selector not in css:
            failures.append(f"styles.css misses visible active selector {selector}")

    # The generated hubs must switch no-js to js before CSS can expose JS-only states.
    for meta in (services, problems):
        html = (ROOT / meta["url"].strip("/") / "index.html").read_text(
            encoding="utf-8"
        )
        toggle = "document.documentElement.classList.replace('no-js','js')"
        if toggle not in html or html.index(toggle) > html.index('href="/styles.css"'):
            failures.append(f"{meta['url']}: no-js -> js toggle missing before stylesheet")

    # --- 4. Static reachability: each named task is <= 2 links from the header
    # This is a repository contract, not a participant study or conversion result.
    hub_targets: dict[str, set[str]] = {}
    for item in nav_items(brand):
        href = item["href"]
        public_path = href.split("#", 1)[0]
        target = (
            ROOT / "index.html"
            if public_path in ("", "/")
            else ROOT / public_path.strip("/") / "index.html"
        )
        if target.is_file():
            hub_targets[href] = internal_hrefs(target.read_text(encoding="utf-8"))

    header = {href for href, _ in expected} | {item["href"] for item in discovery_items}
    attempts = len(TASKS)
    successes = 0
    misses: list[str] = []
    for task, destination in TASKS.items():
        direct = destination in header
        via_hub = any(
            href in header and destination in reachable
            for href, reachable in hub_targets.items()
        )
        if direct or via_hub:
            successes += 1
        else:
            misses.append(task)

    if successes != attempts:
        failures.append(
            f"static reachability {successes}/{attempts}; unreachable tasks: {misses}"
        )

    # --- 5. CFG10X-11 IA contract on shipped HTML --------------------------------
    contract_errors = validate_contract()
    failures.extend(f"ia contract: {err}" for err in contract_errors)
    if len(expected) > MAX_HEADER_DESTINATIONS:
        failures.append(
            f"header has {len(expected)} destinations; max is {MAX_HEADER_DESTINATIONS}"
        )
    home = (ROOT / "index.html").read_text(encoding="utf-8")
    if not first_viewport_names_journey(home):
        failures.append("home header does not name a purchase situation without B2G")
    for hub_row in hubs():
        role = hub_row.get("role")
        if role not in HUB_ROLES:
            failures.append(f"hub {hub_row.get('route')} role {role!r} not in {sorted(HUB_ROLES)}")
    routes = materialize_route_map(ROOT)
    if not routes:
        failures.append("route map is empty")
    for route, rec in routes.items():
        if rec.get("parent") is None and route != "/":
            failures.append(f"route {route} has no parent")
        if "job" not in rec or "next_action" not in rec or "index_state" not in rec:
            failures.append(f"route {route} missing job/next_action/index_state")
        if rec.get("index_state") == "index" and rec.get("parent"):
            parent = rec["parent"]
            if parent not in routes and parent != "/":
                failures.append(f"indexable {route} parent {parent} is not a public route")
    for path in (
        ROOT / "problemas-que-resolvemos" / "index.html",
        ROOT / "servicos-obras-publicas" / "index.html",
        ROOT / "bid-room-licitacoes-obras" / "index.html",
        ROOT / "diretoria-b2g" / "index.html",
    ):
        html = path.read_text(encoding="utf-8")
        route = "/" + path.parent.relative_to(ROOT).as_posix() + "/"
        parent = parent_of(route)
        crumb = re.search(
            r'<nav aria-label="Navegação estrutural"[^>]*>(.*?)</nav>', html, re.S
        )
        schema = re.search(
            r'"@type":"BreadcrumbList".*?"itemListElement":(\[.*?\])', html, re.S
        )
        if not crumb:
            failures.append(f"{route}: missing visible breadcrumbs")
        elif parent == "/" and 'href="/"' not in crumb.group(1):
            failures.append(f"{route}: breadcrumbs missing Início")
        if not schema:
            failures.append(f"{route}: missing BreadcrumbList")
    hub_routes = {hub["route"] for hub in hubs()}
    for route in (
        "/defesa-margem-contratos-publicos/",
        "/atrasos-prorrogacao-obras-publicas/",
        "/acompanhamento-contratos-obras/",
        "/defesa-tecnica-contratos-publicos/",
    ):
        rec = routes.get(route)
        if not rec:
            failures.append(f"{route}: missing from route map")
            continue
        if rec.get("file") in FROZEN_SHELL_FILES:
            failures.append(f"{route}: probe is frozen; pick a live child")
            continue
        if route in hub_routes or rec.get("parent") in (None, "/"):
            failures.append(f"{route}: probe must be a non-hub child")
            continue
        html = (ROOT / rec["file"]).read_text(encoding="utf-8")
        visible = parse_visible_breadcrumb_trail(html)
        schema_trail = parse_jsonld_breadcrumb_trail(html, route)
        expected = breadcrumb_trail(
            route, current_label=visible[-1][0] if visible else None
        )
        if visible != expected:
            failures.append(f"{route}: visible crumbs {visible} != {expected}")
        if schema_trail != expected:
            failures.append(f"{route}: BreadcrumbList {schema_trail} != {expected}")
    clusters = [c["url"] for c in brand.get("problem_clusters") or [] if c.get("url")]
    if footer_problem_cluster_dump(home, clusters):
        failures.append("home footer dumps the full problem-cluster taxonomy")
    services_candidate = (ROOT / "servicos" / "index.html").read_text(
        encoding="utf-8"
    )
    if 'content="index,follow" name="robots"' not in services_candidate:
        failures.append("/servicos/ must be indexable after MV-09 integration")
    corporate_hub = next(
        (row for row in hubs() if row.get("route") == "/servicos/"),
        None,
    )
    if not corporate_hub or corporate_hub.get("index_state") != "index":
        failures.append("/servicos/ must be an active indexed corporate hub")
    if "/servicos/" not in {item["href"] for item in nav_items(brand)}:
        failures.append("header must expose the registered corporate services hub")

    situations = ia.get("service_situations") or []
    # VALOR-IMEDIATO-20260914: a contagem vem do contrato (public_ia.py), nao
    # de um numero magico; brand.json e o mapa de IA sao a mesma taxonomia.
    if {row.get("id") for row in situations} != set(SERVICE_SITUATION_IDS):
        failures.append(f"customer situations diverge from the contract: {[row.get('id') for row in situations]}")
    brand_rows = brand.get("service_situations") or []
    if [row.get("id") for row in brand_rows] != [row.get("id") for row in situations]:
        failures.append("brand.json and public-ia-map.json disagree on service situations")
    if len({row.get("href") for row in situations}) != len(situations):
        failures.append("service situations share a destination")
    for situation in situations:
        href = str(situation.get("href") or "")
        if not public_target_exists(href):
            failures.append(f"situation target missing: {situation.get('id')!r} -> {href!r}")
    discovery = re.findall(
        r'<a\b(?=[^>]*data-cta-position="home_services")[^>]*href="([^"]+)"',
        home,
    )
    if len(discovery) != len(HOME_SERVICE_DESTINATIONS) or set(discovery) != HOME_SERVICE_DESTINATIONS:
        failures.append(f"home institutional discovery differs: {discovery}")
    for href in discovery:
        if not public_target_exists(href):
            failures.append(f"home discovery target missing: {href!r}")
    services_at = home.find('id="servicos-complementares"')
    conduction_at = home.find('id="como-conduzimos"')
    if services_at < 0 or conduction_at < 0 or services_at > conduction_at:
        failures.append("home institutional discovery must precede transversal conduction")
    if 'href="/servicos-obras-publicas/"' not in home:
        failures.append("public-works vertical lost its canonical entry")

    public_works = (ROOT / "servicos-obras-publicas" / "index.html").read_text(encoding="utf-8")
    checklist = re.findall(
        r'<a\b(?=[^>]*data-cta-id="obras-publicas-resource-checklist")[^>]*href="([^"]+)"',
        public_works,
    )
    if checklist != ["/ferramentas/checklist-reequilibrio/"]:
        failures.append(f"public-works rebalancing checklist entry differs: {checklist}")

    failures.extend(
        f"nav hygiene: {err}" for err in audit_primary_nav_hygiene(ROOT, ia)
    )
    graph = audit_orphans(ROOT, ia)
    if graph["orphan_count"] != 0:
        failures.append(
            f"indexable orphans={graph['orphan_count']}: {graph['orphans'][:12]}"
        )

    if failures:
        print("FAIL nav taskflow:")
        for line in failures[:30]:
            print("  ", line)
        return 1
    print(
        "PASS nav taskflow",
        {
            "pages_with_shell": checked,
            "static_reachability": f"{successes}/{attempts}",
            "participant_study": "not run; issue #183 remains open",
            "tasks": sorted(TASKS),
        },
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
