#!/usr/bin/env python3
"""Situation-first shell navigation with an explicit staged rollout.

The header is replicated on ~200 shipped HTML files. `data/site/public-ia-map.json`
(corporate situations, protected B2G vertical, ≤5 destinations + CTA) is the IA contract;
`data/site/brand.json` (`navigation.desktop` + `navigation.cta`) mirrors the
header so existing generators keep a single write path. This module renders the
desktop nav, the mobile nav and the footer discovery columns and can rewrite
the shipped HTML deterministically.

Usage:
    python3 scripts/site/shell_nav.py --check    # CI: shipped HTML == source
    python3 scripts/site/shell_nav.py --write    # regenerate shipped HTML

Design notes (MV-04 / issue #582):
  * Header names services/problems, the B2G vertical and the evidence library.
    During the producer window, /#situacoes is the fail-closed corporate hub.
  * `aria-current="page"` marks the active branch on internal pages.
  * Desktop and mobile carry the same links in the same order; the footer is a
    short discovery set derived from the IA map, not a taxonomy dump.
  * Nav links carry `data-cta-position` so route choice is measurable through
    the existing click collector (no new event name, no PII).
"""

from __future__ import annotations

import argparse
import html as html_lib
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.pseo.html_shell import breadcrumbs_html  # noqa: E402
from scripts.site.navigation_discovery import render_navigation, sync_discovery_bar
from scripts.site.brand import footer_blurb  # noqa: E402
from scripts.site.svg_sprite import ensure_sprite  # noqa: E402
from scripts.site.public_ia import (  # noqa: E402
    active_header_href as ia_active_header_href,
    align_breadcrumb_trail,
    breadcrumb_trail,
    current_breadcrumb_label,
    footer_columns_html,
    header_cta as ia_header_cta,
    header_items as ia_header_items,
    load_ia_map,
    parse_jsonld_breadcrumb_trail,
    parse_visible_breadcrumb_trail,
    rewrite_breadcrumb_list_jsonld,
)

BRAND_PATH = ROOT / "data" / "site" / "brand.json"
PUBLIC_FAMILY_REGISTRY_PATH = ROOT / "data" / "organic" / "public-family-registry.json"
EDITORIAL_DECISIONS_PATH = ROOT / "data" / "editorial" / "striking-distance-noindex.v1.json"
CONTRACT_ANALYSIS_APPROVALS_PATH = ROOT / "data" / "editorial" / "contract-analysis" / "approvals.json"
ORIGIN_MAIN_PINNED_FILES = frozenset(
    {
        "aditivos-obras-publicas/index.html",
        "auditoria-orcamento-licitacao/index.html",
        "conteudos/custos-indiretos-atraso-administracao-obra/index.html",
        "conteudos/jogo-de-planilha-aditivo-obra-publica/index.html",
        "diagnostico-b2g-360/index.html",
        "diagnostico-pre-licitacao/index.html",
        "medicoes-glosas-obras-publicas/index.html",
        "reequilibrio-obras-publicas/index.html",
    }
)

# Directories that never ship a visitor shell.
SKIP_DIR_PARTS = frozenset(
    {
        ".git",
        ".claude",
        ".grok",
        ".worktrees",
        "_site",
        "node_modules",
        "docs",
        "scripts",
        "seo",
        "supabase",
        "netlify",
        "tests",
        "data",
        "ops",
    }
)

# BOFU pillar HTML frozen by campaign CONFENGE-WEB-BOFU-FROZEN-PILLAR-SPECS-01
# (issues #128/#226) until EARLIEST_SAFE_ACTION_AT = 2026-09-16 or evidential close.
# Their bytes are hash-pinned in data/bofu-dominance/frozen-specs/hashes.json. The
# navigation/body remain frozen, but a founder-authorized correction to a shared
# commercial footer must still propagate. `run()` therefore applies only the footer
# sync to these files; the pin records the resulting reviewed byte drift.
_FROZEN_FALLBACK = (
    "aditivos-obras-publicas/index.html",
    "medicoes-glosas-obras-publicas/index.html",
    "reequilibrio-obras-publicas/index.html",
    "auditoria-orcamento-licitacao/index.html",
    "diagnostico-b2g-360/index.html",
    "diagnostico-pre-licitacao/index.html",
)


_UNLOCK_PLAN = ROOT / "data" / "bofu-dominance" / "frozen-specs" / "unlock-plan.v1.json"


def _capture_unfrozen_pillars() -> frozenset[str]:
    """Pillars whose on-page capture the founder authorized (2026-09-16).

    The hash pin stays (every byte drift is still a reviewed recapture), but the
    shared shell no longer stays behind on these pages: a page that carries its
    own form must not keep a header that sends the visitor to the home form.
    """
    try:
        plan = json.loads(_UNLOCK_PLAN.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001 — absent plan means nothing is unfrozen
        return frozenset()
    authorization = (plan.get("capture") or {}).get("authorization") or {}
    if authorization.get("decision_state") != "EXECUTE_NOW":
        return frozenset()
    return frozenset(f"{slug}/index.html" for slug in plan.get("protected_pillars") or [])


def _frozen_shell_files() -> frozenset[str]:
    """Read the freeze from the campaign itself so the two can never diverge."""
    frozen: set[str] = set()
    try:
        from scripts.bofu_dominance.frozen_specs.constants import (  # noqa: PLC0415
            FORBIDDEN_RELATIVE_PATHS,
        )

        frozen = {rel for rel in FORBIDDEN_RELATIVE_PATHS if rel.endswith("/index.html")}
    except Exception:  # noqa: BLE001 — never let the sync depend on that package
        pass
    if not frozen:
        frozen = set(_FROZEN_FALLBACK)
    return frozenset(frozen - _capture_unfrozen_pillars())


FROZEN_SHELL_FILES = _frozen_shell_files()


def _hash_bound_editorial_files() -> frozenset[str]:
    """Keep approved editorial material byte-identical until reapproval."""
    protected: set[str] = set(ORIGIN_MAIN_PINNED_FILES)
    try:
        decisions = json.loads(EDITORIAL_DECISIONS_PATH.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001 - a missing register protects nothing here
        decisions = {}
    protected.update(
        row["html"]
        for row in decisions.get("urls") or []
        if row.get("approve_cli_indexable") is True
        and isinstance(row.get("approval"), dict)
        and str(row["approval"].get("material_hash") or "").startswith("sha256:")
    )
    try:
        contract_approvals = json.loads(CONTRACT_ANALYSIS_APPROVALS_PATH.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001 - a missing register protects nothing here
        contract_approvals = {}
    for approval in contract_approvals.get("approvals") or []:
        canonical_url = str(approval.get("canonical_url") or "")
        rendered_hash = str(approval.get("rendered_content_hash") or "")
        if (
            approval.get("state") == "PUBLISHABLE_INDEX"
            and approval.get("withdrawn") is not True
            and canonical_url.startswith("/")
            and re.fullmatch(r"[a-f0-9]{64}", rendered_hash)
        ):
            protected.add(f"{canonical_url.strip('/')}/index.html")
    for contract_path in (ROOT / "docs" / "evidence").glob("**/canary-contract.json"):
        try:
            contract = json.loads(contract_path.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001 - malformed evidence protects no extra path here
            continue
        canary = contract.get("canary") or {}
        canary_hash = str(canary.get("after_sha256") or contract.get("after_sha256") or "")
        if canary_hash.startswith("sha256:"):
            if canary.get("source"):
                protected.add(canary["source"])
        elif canary.get("source") and re.fullmatch(r"[a-f0-9]{64}", canary_hash):
            protected.add(canary["source"])
        for sibling in contract.get("frozen_siblings") or []:
            if sibling.get("path") and re.fullmatch(r"[a-f0-9]{64}", str(sibling.get("sha256") or "")):
                protected.add(sibling["path"])
    return frozenset(protected)


HASH_BOUND_EDITORIAL_FILES = _hash_bound_editorial_files()

DESKTOP_NAV_RE = re.compile(
    r'(<nav\b[^>]*\bclass="[^"]*\bdesktop-nav\b[^"]*"[^>]*>)(.*?)(</nav>)',
    re.S | re.I,
)
MOBILE_NAV_RE = re.compile(
    r'(<nav\b[^>]*\bclass="[^"]*\bmobile-nav\b[^"]*"[^>]*>)(.*?)(</nav>)',
    re.S | re.I,
)
HEADER_CTA_RE = re.compile(
    r'<a\b(?=[^>]*\bheader-cta\b)[^>]*>.*?</a>',
    re.S | re.I,
)
FOOTER_NAV_COL_RE = re.compile(
    r'(<div class="footer-links"><strong>Navegação</strong>)(.*?)(</div>)',
    re.S,
)
BREADCRUMB_NAV_RE = re.compile(
    r'<nav\b(?=[^>]*\bbreadcrumbs\b)[^>]*>.*?</nav>',
    re.S | re.I,
)
FOOTER_TOP_RE = re.compile(
    r'(<div class="container footer-top">\s*<div class="footer-brand">.*?</div>)'
    r'(.*?)'
    r'(\s*</div>\s*<div class="container footer-bottom">)',
    re.S,
)
FOOTER_BRAND_BLURB_RE = re.compile(
    r'(<div class="footer-brand">.*?<p>).*?(</p>\s*</div>)',
    re.S,
)
LEGACY_ANCHOR_HREFS = {
    "/#ofertas": "/servicos-obras-publicas/",
    "/#jornadas": "/problemas-que-resolvemos/",
}


def load_brand() -> dict[str, Any]:
    return json.loads(BRAND_PATH.read_text(encoding="utf-8"))


def nav_items(brand: dict[str, Any] | None = None) -> list[dict[str, str]]:
    ia_items = ia_header_items()
    if ia_items:
        return ia_items
    items = ((brand or load_brand()).get("navigation") or {}).get("desktop") or []
    return [{"label": i["label"], "href": i["href"]} for i in items]


def nav_cta(brand: dict[str, Any] | None = None) -> dict[str, str]:
    cta = ia_header_cta()
    if cta.get("label") and cta.get("href"):
        return cta
    return ((brand or load_brand()).get("navigation") or {}).get("cta") or {
        "label": "Solicitar proposta",
        "href": "/triagem-tecnica/",
    }


def hub(brand: dict[str, Any], key: str) -> dict[str, Any]:
    return ((brand.get("navigation") or {}).get("hubs") or {}).get(key) or {}


def problem_clusters(brand: dict[str, Any]) -> list[dict[str, str]]:
    return list(brand.get("problem_clusters") or [])


def problem_stages(brand: dict[str, Any]) -> list[dict[str, str]]:
    return list(brand.get("problem_stages") or [])


def _path(value: str | None) -> str:
    """Normalize one public path for exact and descendant comparisons."""
    if not value:
        return ""
    path = value.split("#", 1)[0].split("?", 1)[0]
    if not path.startswith("/"):
        return ""
    return path.rstrip("/") or "/"


def _within(current: str, target: str) -> bool:
    return current == target or (target != "/" and current.startswith(target + "/"))


def active_nav_href(brand: dict[str, Any], current: str | None) -> str | None:
    """Return the one task-first branch that owns the current route."""
    current_path = _path(current)
    if not current_path:
        return None

    mapped = ia_active_header_href(current_path)
    if mapped:
        return mapped

    for item in nav_items(brand):
        href = item["href"]
        target = _path(href)
        if target and not href.startswith("/#") and _within(current_path, target):
            return href
    return None


def _current_flag(href: str, active: str | None) -> str:
    return ' aria-current="page"' if active and href == active else ""


def _nav_anchor(position: str, href: str, label: str, current: bool) -> str:
    aria = ' aria-current="page"' if current else ""
    return (
        f'<a data-cta-position="{position}"{aria} '
        f'href="{html_lib.escape(href, quote=True)}" style="min-height:44px">'
        f"{html_lib.escape(label)}</a>"
    )


def desktop_links(brand: dict[str, Any], current: str | None = None) -> str:
    return render_navigation(kind="desktop", current=current, active=active_nav_href(brand, current))


def mobile_links(brand: dict[str, Any], current: str | None = None) -> str:
    return render_navigation(kind="mobile", current=current, active=active_nav_href(brand, current))


def footer_nav_links(brand: dict[str, Any], current: str | None = None) -> str:
    """Footer discovery columns from the IA map (not a taxonomy dump)."""
    del brand, current
    return footer_columns_html()


def desktop_cta(brand: dict[str, Any]) -> str:
    cta = nav_cta(brand)
    return (
        f'<a class="button button-primary header-cta" '
        f'href="{html_lib.escape(cta["href"], quote=True)}">'
        f'{html_lib.escape(cta["label"])}</a>'
    )


def mobile_cta(brand: dict[str, Any]) -> str:
    cta = nav_cta(brand)
    return (
        f'<a class="button button-primary" '
        f'href="{html_lib.escape(cta["href"], quote=True)}">'
        f'{html_lib.escape(cta["label"])}</a>'
    )


def page_path(path: Path) -> str:
    rel = path.relative_to(ROOT).as_posix()
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel[: -len("index.html")]
    return "/" + rel


def shipped_html_files() -> list[Path]:
    out: list[Path] = []
    for path in sorted(ROOT.rglob("*.html")):
        rel = path.relative_to(ROOT)
        if any(part in SKIP_DIR_PARTS for part in rel.parts):
            continue
        if rel.as_posix() in FROZEN_SHELL_FILES or rel.as_posix() in HASH_BOUND_EDITORIAL_FILES:
            continue
        out.append(path)
    return out


def _shell_sync_files() -> list[Path]:
    """Mutable pages plus BOFU pillars eligible for footer-only corrections."""
    paths = set(shipped_html_files())
    paths.update(ROOT / rel for rel in FROZEN_SHELL_FILES if (ROOT / rel).is_file())
    paths.difference_update(ROOT / rel for rel in HASH_BOUND_EDITORIAL_FILES)
    return sorted(paths)


def _replace_nav(text: str, regex: re.Pattern[str], inner: str) -> str:
    def sub(match: re.Match[str]) -> str:
        return f"{match.group(1)}\n{inner}\n{match.group(3)}"

    return regex.sub(sub, text, count=1)


def value_first_cta_contract(current: str | None) -> dict[str, str] | None:
    """Read an exact-route value-first utility from the public family contract."""
    if not current:
        return None
    registry = json.loads(PUBLIC_FAMILY_REGISTRY_PATH.read_text(encoding="utf-8"))
    matches: list[dict[str, str]] = []
    for family in registry.get("families") or []:
        routes = ((family.get("match") or {}).get("routes") or [])
        spec = family.get("value_first_header_cta")
        if current in routes and spec is not None:
            if not isinstance(spec, dict):
                raise ValueError(f"{current}: invalid value_first_header_cta")
            matches.append(spec)
    if len(matches) > 1:
        raise ValueError(f"{current}: multiple value_first_header_cta declarations")
    return matches[0] if matches else None


def declared_value_first_cta(
    text: str | None,
    current: str | None,
    *,
    mobile: bool,
) -> str | None:
    """Render the declared CTA for both source and the artifact navigation pass."""
    spec = value_first_cta_contract(current)
    if spec is None:
        return None
    if spec.get("mode") != "local_fragment_before_contact":
        raise ValueError(f"{current}: unsupported value-first CTA mode")
    href = str(spec.get("href") or "")
    label = str(spec.get("label") or "")
    cta_id = str((spec.get("mobile_cta_id") if mobile else spec.get("desktop_cta_id")) or "")
    journey = str(spec.get("journey") or "")
    tema = str(spec.get("tema") or "")
    if not re.fullmatch(r"#[A-Za-z][\w:.-]*", href) or not label:
        raise ValueError(f"{current}: invalid value-first CTA label or href")
    has_analytics_context = bool(cta_id or journey or tema)
    if has_analytics_context and (
        not re.fullmatch(r"[a-z0-9][a-z0-9-]*", cta_id) or not journey or not tema
    ):
        raise ValueError(f"{current}: incomplete value-first CTA analytics context")
    target = re.escape(href[1:])
    if text is not None and not re.search(rf'\bid=["\']{target}["\']', text):
        raise ValueError(f"{current}: value-first CTA target is absent")
    classes = "button button-primary" + ("" if mobile else " header-cta")
    analytics = ""
    if has_analytics_context:
        analytics = (
            f'data-cta-id="{html_lib.escape(cta_id, quote=True)}" '
            f'data-cta-position="{"mobile-menu" if mobile else "header"}" '
            f'data-event-name="cta_click" data-journey="{html_lib.escape(journey, quote=True)}" '
            f'data-tema="{html_lib.escape(tema, quote=True)}" '
        )
    return (
        f'<a class="{classes}" {analytics}data-value-first-cta="true" '
        f'href="{html_lib.escape(href, quote=True)}">'
        f"{html_lib.escape(label)}</a>"
    )


def _header_cta(
    match: re.Match[str],
    brand: dict[str, Any],
    declared: str | None,
) -> str:
    """Keep a versioned offer action; normalize only the generic shell CTA."""
    anchor = match.group(0)
    if declared is not None:
        return declared
    if (
        'data-cta-kind="offer"' in anchor
        and 'data-next-action-id="' in anchor
        and 'data-offer-id="' in anchor
    ):
        return anchor
    return desktop_cta(brand)


def _aligned_crumbs(
    text: str, current: str | None
) -> list[tuple[str, str | None]] | None:
    if not current:
        return None
    existing = parse_visible_breadcrumb_trail(text)
    if not existing and "BreadcrumbList" not in text:
        return None
    label = current_breadcrumb_label(text)
    trail = breadcrumb_trail(current, current_label=label)
    return align_breadcrumb_trail(existing, trail)


def _migrated_donor_canonicals() -> dict[str, str]:
    """Routes whose canonical names a different page, mapped to that canonical.

    A consolidation donor keeps the breadcrumb and the active header branch its
    canonical owner defines, so the editorial renderer owns both. Restamping
    them from the physical path would fight that renderer on every build and
    desync the shell.
    """
    out: dict[str, str] = {}
    pages = ROOT / "data" / "editorial" / "pages"
    if not pages.is_dir():
        return frozenset()
    for record in sorted(pages.glob("*.json")):
        try:
            doc = json.loads(record.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001 — a malformed record must not break the sync
            continue
        url = str(doc.get("url") or "")
        canonical = str(doc.get("canonical_path") or "")
        if url and canonical and url.rstrip("/") != canonical.rstrip("/"):
            out[url.rstrip("/") + "/"] = canonical.rstrip("/") + "/"
    return out


MIGRATED_DONOR_CANONICALS = _migrated_donor_canonicals()
MIGRATED_DONOR_ROUTES = frozenset(MIGRATED_DONOR_CANONICALS)


def sync_breadcrumbs(text: str, current: str | None) -> str:
    """Rewrite visible crumbs and BreadcrumbList from the IA parent chain."""
    if current and current.rstrip("/") + "/" in MIGRATED_DONOR_ROUTES:
        return text
    aligned = _aligned_crumbs(text, current)
    if not aligned or not current:
        return text
    if parse_visible_breadcrumb_trail(text) != aligned and BREADCRUMB_NAV_RE.search(text):
        text = BREADCRUMB_NAV_RE.sub(breadcrumbs_html(aligned), text, count=1)
    if parse_jsonld_breadcrumb_trail(text, current) != aligned:
        text = rewrite_breadcrumb_list_jsonld(text, aligned, current)
    return text


def sync_text(text: str, brand: dict[str, Any], current: str | None) -> str:
    """Idempotently align one page's header/footer/breadcrumbs with the IA map."""
    # The header this module writes draws the menu button from the inline SVG
    # sprite. A page that carries the button without the sprite renders an empty
    # control and no error, so the sprite belongs to the same writer as the
    # header -- and it runs before every scope guard below, because a missing
    # icon definition is a defect on any route, campaign or not.
    text = ensure_sprite(text)

    if 'class="desktop-nav"' not in text and 'class="mobile-nav"' not in text:
        return text

    # MV-04 owns the source contract but not hundreds of generated HTML files.
    # Until MV-09 integrates the family registry and shared-shell outputs, keep
    # untouched routes byte-stable. Removing this rollout scope and running
    # ``--write`` is the explicit, reversible activation step.
    rollout = load_ia_map().get("rollout") or {}
    if rollout.get("shell_scope") == "campaign_routes_only":
        campaign_routes = set(rollout.get("campaign_routes") or [])
        if current and current not in campaign_routes:
            return text

    # A migrated donor highlights the branch of its canonical owner, exactly as
    # the editorial renderer (page_shell syncs from canonical_path) writes it.
    nav_current = (
        MIGRATED_DONOR_CANONICALS.get(current.rstrip("/") + "/", current) if current else current
    )

    if DESKTOP_NAV_RE.search(text):
        text = _replace_nav(text, DESKTOP_NAV_RE, desktop_links(brand, nav_current))

    declared_header = declared_value_first_cta(text, current, mobile=False)
    if HEADER_CTA_RE.search(text):
        text = HEADER_CTA_RE.sub(
            lambda match: _header_cta(match, brand, declared_header), text, count=1
        )

    mobile = MOBILE_NAV_RE.search(text)
    if mobile:
        utility = declared_value_first_cta(text, current, mobile=True) or mobile_cta(brand)
        inner = f"{mobile_links(brand, nav_current)}\n{utility}"
        text = _replace_nav(text, MOBILE_NAV_RE, inner)

    text = sync_discovery_bar(text)
    text = sync_footer(text, brand)

    text = sync_breadcrumbs(text, current)

    # Any remaining home-anchor pointer (footer, inline links) follows the label.
    for legacy, target in LEGACY_ANCHOR_HREFS.items():
        text = text.replace(f'href="{legacy}"', f'href="{target}"')
    return text


def sync_footer(text: str, brand: dict[str, Any]) -> str:
    """Align only visitor-facing footer copy and discovery columns."""
    if FOOTER_TOP_RE.search(text):
        blurb = html_lib.escape(footer_blurb(brand))
        text = FOOTER_BRAND_BLURB_RE.sub(
            lambda m: f"{m.group(1)}{blurb}{m.group(2)}", text, count=1
        )
        columns = footer_nav_links(brand)
        return FOOTER_TOP_RE.sub(
            lambda m: f"{m.group(1)}\n{columns}{m.group(3)}", text, count=1
        )
    if FOOTER_NAV_COL_RE.search(text):
        links = footer_nav_links(brand)
        return FOOTER_NAV_COL_RE.sub(
            lambda m: f"{m.group(1)}{links}{m.group(3)}", text, count=1
        )
    return text


def run(write: bool) -> int:
    brand = load_brand()
    ia_labels = [item["label"] for item in ia_header_items()]
    brand_labels = [item["label"] for item in (brand.get("navigation") or {}).get("desktop") or []]
    if ia_labels != brand_labels:
        print(
            "FAIL brand.json navigation.desktop does not match "
            f"data/site/public-ia-map.json header: {brand_labels} != {ia_labels}"
        )
        return 1
    changed: list[str] = []
    for path in _shell_sync_files():
        original = path.read_text(encoding="utf-8")
        rel = path.relative_to(ROOT).as_posix()
        if rel in FROZEN_SHELL_FILES:
            updated = sync_footer(original, brand)
        else:
            updated = sync_text(original, brand, page_path(path))
        if updated == original:
            continue
        changed.append(path.relative_to(ROOT).as_posix())
        if write:
            path.write_text(updated, encoding="utf-8")
    if write:
        print(json.dumps({"synced": len(changed), "files": changed[:20]}, ensure_ascii=False))
        return 0
    if changed:
        print("FAIL shell nav out of sync with data/site/brand.json:")
        for rel in changed[:40]:
            print("  ", rel)
        print(f"  ({len(changed)} file(s)) — run: python3 scripts/site/shell_nav.py --write")
        return 1
    print("PASS shell nav in sync with data/site/brand.json")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true")
    group.add_argument("--write", action="store_true")
    args = parser.parse_args(argv)
    return run(write=bool(args.write))


if __name__ == "__main__":
    sys.exit(main())
