"""Deterministic public-artifact navigation canonicalization.

Source HTML for the six BOFU pillars remains frozen through 2026-09-16. The
public build canonicalizes every other top navigation from ``brand.json``
without a global runtime mutation, so protected routes keep their approved
HTML and JavaScript rendering.
"""

from __future__ import annotations

import json
import re
from html import escape, unescape
from pathlib import Path

from scripts.bofu_dominance.frozen_specs.constants import PILLARS
from scripts.site.public_ia import active_header_href
from scripts.site.navigation_discovery import render_navigation, sync_discovery_bar
from scripts.site.shell_nav import FROZEN_SHELL_FILES, value_first_cta_contract


ROOT = Path(__file__).resolve().parents[2]
BRAND_PATH = ROOT / "data/site/brand.json"
# The shell of these pillars stayed frozen until the founder authorized their
# on-page capture (2026-09-16); shell_nav derives the same release from the
# unlock plan, so the two contracts cannot diverge.
FROZEN_NAV_HTML_PATHS = frozenset(item["html_rel"] for item in PILLARS) & FROZEN_SHELL_FILES
PORTAL_NAV_ASSETS = (
    "assets/portal/public-nav.css",
    "assets/portal/public-nav.js",
)

_NAV_RE = re.compile(
    r'(<nav\b[^>]*\bclass="[^"]*(?<![\w-])(?:desktop-nav|mobile-nav)(?![\w-])[^"]*"[^>]*>)'
    r'(.*?)'
    r'(</nav>)',
    flags=re.IGNORECASE | re.DOTALL,
)
_ANY_TOP_NAV_OPEN_RE = re.compile(
    r"<nav\b[^>]*\bclass\s*=\s*(['\"])[^'\"]*(?<![\w-])(?:desktop-nav|mobile-nav)(?![\w-])"
    r"[^'\"]*\1[^>]*>",
    flags=re.IGNORECASE,
)
_ANCHOR_RE = re.compile(r"<a\b[^>]*>.*?</a>", flags=re.IGNORECASE | re.DOTALL)
_HEADER_CTA_RE = re.compile(
    r'<a\b(?=[^>]*\bheader-cta\b)[^>]*>.*?</a>',
    flags=re.IGNORECASE | re.DOTALL,
)
_BUTTON_RE = re.compile(r"<button\b[^>]*>.*?</button>", flags=re.IGNORECASE | re.DOTALL)
_ATTRIBUTE_RE = re.compile(
    r"\b(?P<name>[a-z_:][-a-z0-9_:.]*)\s*=\s*(?P<quote>['\"])(?P<value>.*?)"
    r"(?P=quote)",
    flags=re.IGNORECASE | re.DOTALL,
)
_TAG_RE = re.compile(r"<[^>]+>")
_MENU_LABEL = '<span class="menu-toggle__label">Menu</span>'
_SHEET_HEADER_RE = re.compile(r'<header class="site-header ps-topbar">(.*?)</header>', re.DOTALL)


def _brand_contract() -> dict:
    return json.loads(BRAND_PATH.read_text(encoding="utf-8"))


def _canonical_navigation_items() -> tuple[tuple[str, str], ...]:
    brand = _brand_contract()
    raw_items = (brand.get("navigation") or {}).get("desktop") or []
    items = tuple(
        (str(item.get("label", "")), str(item.get("href", "")))
        for item in raw_items
    )
    if not items or any(
        not label or not href.startswith("/") for label, href in items
    ):
        raise ValueError(
            "data/site/brand.json has an invalid desktop navigation contract"
        )
    if len({href for _, href in items}) != len(items):
        raise ValueError(
            "data/site/brand.json has duplicate desktop navigation hrefs"
        )
    return items


CANONICAL_NAV_ITEMS = _canonical_navigation_items()


def _canonical_cta() -> tuple[str, str]:
    brand = _brand_contract()
    raw = (brand.get("navigation") or {}).get("cta") or {}
    label = str(raw.get("label", ""))
    href = str(raw.get("href", ""))
    if not label or not href.startswith("/"):
        raise ValueError("data/site/brand.json has an invalid navigation CTA")
    return label, href


CANONICAL_CTA = _canonical_cta()


def _attribute(anchor: str, name: str) -> str:
    wanted = name.casefold()
    for match in _ATTRIBUTE_RE.finditer(anchor):
        if match.group("name").casefold() == wanted:
            return unescape(match.group("value"))
    return ""


def _anchor_text(anchor: str) -> str:
    return " ".join(unescape(_TAG_RE.sub(" ", anchor)).split())


def _is_button(anchor: str) -> bool:
    return "button" in _attribute(anchor, "class").split()


def _canonicalize_menu_toggle(html: str, *, relative_path: str) -> str:
    """Give every legacy mobile toggle the same visible, semantic label.

    The existing button, its ARIA state and both SVG state icons are preserved.
    Project-practice pages use native ``details/summary`` and already carry the
    same visible label, so they deliberately do not match this transform.
    """

    toggles = [
        match
        for match in _BUTTON_RE.finditer(html)
        if "menu-toggle" in _attribute(match.group(0), "class").split()
    ]
    if not toggles:
        return html
    if len(toggles) != 1:
        raise ValueError(
            f"{relative_path}: expected one legacy menu toggle; found {len(toggles)}"
        )
    match = toggles[0]
    button = match.group(0)
    labels = re.findall(
        r'<span\b[^>]*\bclass\s*=\s*(["\'])[^"\']*\bmenu-toggle__label\b[^"\']*\1[^>]*>'
        r"(.*?)</span>",
        button,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if labels:
        if len(labels) != 1 or _anchor_text(labels[0][1]) != "Menu":
            raise ValueError(f"{relative_path}: invalid legacy menu label")
        return html
    closing = button.lower().rfind("</button>")
    if closing < 0:
        raise ValueError(f"{relative_path}: legacy menu toggle is not closed")
    rendered = button[:closing].rstrip() + _MENU_LABEL + button[closing:]
    return html[: match.start()] + rendered + html[match.end() :]


def _nav_kind(opening: str) -> str:
    classes = _attribute(opening, "class").casefold().split()
    if "desktop-nav" in classes:
        return "desktop"
    if "mobile-nav" in classes:
        return "mobile"
    raise ValueError("top navigation has no supported class")


def _current_hrefs(anchors: list[str], relative_path: str) -> set[str]:
    current = {
        _attribute(anchor, "href")
        for anchor in anchors
        if _attribute(anchor, "aria-current").casefold() == "page"
    }
    public_path = "/" if relative_path == "index.html" else f"/{relative_path}"
    if public_path.endswith("index.html"):
        public_path = public_path[: -len("index.html")]
    canonical_hrefs = {href for _, href in CANONICAL_NAV_ITEMS}
    mapped = active_header_href(public_path)
    # The route map owns the active destination. A formerly secondary
    # link can become primary without turning stale markup into two states.
    if mapped in canonical_hrefs:
        return {mapped}
    if public_path in canonical_hrefs:
        return {public_path}
    return current & canonical_hrefs


def _canonical_anchor(
    label: str,
    href: str,
    *,
    current: bool,
    kind: str,
) -> str:
    aria = ' aria-current="page"' if current else ""
    position = "header_nav" if kind == "desktop" else "mobile_nav"
    return (
        f'<a data-cta-position="{position}"{aria} '
        f'href="{escape(href, quote=True)}" style="min-height:44px">'
        f"{escape(label)}</a>"
    )


def _canonical_cta_anchor(*, kind: str) -> str:
    label, href = CANONICAL_CTA
    classes = (
        "button button-primary header-cta"
        if kind == "desktop"
        else "button button-primary"
    )
    position = "header_cta" if kind == "desktop" else "mobile_nav"
    return (
        f'<a class="{classes}" data-cta-position="{position}" '
        f'data-event-name="cta_click" href="{escape(href, quote=True)}">'
        f"{escape(label)}</a>"
    )


def _public_path(relative_path: str) -> str:
    normalized = Path(relative_path).as_posix().lstrip("/")
    if normalized == "index.html":
        return "/"
    if normalized.endswith("index.html"):
        return f"/{normalized[:-len('index.html')]}"
    return f"/{normalized}"


def _value_first_cta_anchor(relative_path: str, *, kind: str) -> str | None:
    spec = value_first_cta_contract(_public_path(relative_path))
    if spec is None:
        return None
    label = str(spec.get("label") or "")
    href = str(spec.get("href") or "")
    if spec.get("mode") != "local_fragment_before_contact" or not re.fullmatch(
        r"#[A-Za-z][\w:.-]*", href
    ) or not label:
        raise ValueError(f"{relative_path}: invalid value-first CTA contract")
    classes = (
        "button button-primary header-cta"
        if kind == "desktop"
        else "button button-primary"
    )
    return (
        f'<a class="{classes}" data-value-first-cta="true" '
        f'href="{escape(href, quote=True)}">{escape(label)}</a>'
    )


_PILLAR_CAPTURE_ID_RE = re.compile(
    r'<(?:section|form)\b[^>]*\sid\s*=\s*["\']captura-pilar["\']', re.IGNORECASE,
)


def _pillar_capture_cta_anchor(page_html: str, *, kind: str) -> str | None:
    """Header CTA for a page that carries its own capture form.

    CONVERSAO-20261128 (P1-2): the generic header CTA sent the visitor of a
    B2G pillar to /triagem-tecnica/, a page without a form, leaving the form
    of the pillar (and its context) behind. When the page has the capture
    section and its hero names the action that leads there, the header repeats
    that same label and destination, so the label says what the click does.
    """
    if not page_html or not _PILLAR_CAPTURE_ID_RE.search(page_html):
        return None
    label = ""
    for anchor in _ANCHOR_RE.findall(page_html):
        opening = anchor.split(">", 1)[0]
        if _attribute(opening, "href") != "#captura-pilar":
            continue
        if "button-primary" not in _attribute(opening, "class").split():
            continue
        # The legacy pillar hero uses its CTA ID alone. Its inline action
        # may share the same ID, so a declared non-hero position takes precedence.
        position = _attribute(opening, "data-cta-position")
        if position not in {"pillar_hero", "offer_hero"} and (
            position or _attribute(opening, "data-cta-id") != "pillar_hero"
        ):
            continue
        label = _anchor_text(anchor)
        if label:
            break
    if not label:
        return None
    classes = (
        "button button-primary header-cta"
        if kind == "desktop"
        else "button button-primary"
    )
    position = "header_cta" if kind == "desktop" else "mobile_nav"
    return (
        f'<a class="{classes}" data-cta-position="{position}" '
        f'data-event-name="cta_click" data-value-first-cta="true" '
        f'href="#captura-pilar">{escape(label)}</a>'
    )


def _page_cta_anchor(relative_path: str, page_html: str, *, kind: str) -> str | None:
    return (
        _value_first_cta_anchor(relative_path, kind=kind)
        or _pillar_capture_cta_anchor(page_html, kind=kind)
    )


def _canonicalize_nav_block(
    inner: str,
    *,
    opening: str,
    relative_path: str,
    page_html: str = "",
) -> str:
    anchors = [match.group(0) for match in _ANCHOR_RE.finditer(inner)]
    residual = _ANCHOR_RE.sub("", inner)
    if residual.strip() and 'data-nav-group="' not in inner:
        raise ValueError(
            f"{relative_path}: unsupported content inside top navigation"
        )
    if not anchors:
        raise ValueError(f"{relative_path}: top navigation has no anchors")

    kind = _nav_kind(opening)
    utility = [anchor for anchor in anchors if _is_button(anchor)]
    if utility and kind != "mobile":
        raise ValueError(
            f"{relative_path}: desktop navigation contains a button anchor"
        )
    if len(utility) > 1:
        raise ValueError(
            f"{relative_path}: mobile navigation has multiple utility buttons"
        )
    if utility:
        utility_href = _attribute(utility[0], "href")
        if (
            not utility_href.startswith(("#", "/"))
            or _attribute(utility[0], "aria-current")
        ):
            raise ValueError(
                f"{relative_path}: mobile utility must be a same-site, non-current CTA"
            )

    current = _current_hrefs(anchors, relative_path)
    rendered = [render_navigation(
        kind=kind, current=_public_path(relative_path), active=next(iter(current), "")
    )]
    if kind == "mobile":
        rendered.append(
            _page_cta_anchor(relative_path, page_html, kind="mobile")
            or _canonical_cta_anchor(kind="mobile")
        )
    return "\n" + "\n".join(rendered) + "\n"


def _validate_canonical_block(
    inner: str, *, opening: str, relative_path: str, page_html: str = ""
) -> None:
    anchors = [match.group(0) for match in _ANCHOR_RE.finditer(inner)]
    navigation = [anchor for anchor in anchors if _attribute(anchor, "data-nav-primary") == "true"]
    signature = tuple(
        (_attribute(anchor, "data-nav-label"), _attribute(anchor, "href"))
        for anchor in navigation
    )
    if signature != CANONICAL_NAV_ITEMS:
        raise ValueError(f"{relative_path}: public navigation differs from brand contract")
    if sum(_attribute(anchor, "aria-current") == "page" for anchor in navigation) > 1:
        raise ValueError(f"{relative_path}: multiple current pages in top navigation")
    kind = _nav_kind(opening)
    expected_menu = render_navigation(kind=kind, current=_public_path(relative_path),
        active=next(iter(_current_hrefs(navigation, relative_path)), ""))
    without_cta = _ANCHOR_RE.sub(lambda m: "" if _is_button(m.group(0)) else m.group(0), inner).strip()
    if without_cta != expected_menu:
        raise ValueError(f"{relative_path}: discovery groups or destinations differ from public IA contract")

    utility = [anchor for anchor in anchors if _is_button(anchor)]
    if _nav_kind(opening) == "mobile":
        value_first = _page_cta_anchor(relative_path, page_html, kind="mobile")
        expected = (
            (_anchor_text(value_first), _attribute(value_first, "href"))
            if value_first
            else CANONICAL_CTA
        )
        actual = tuple(
            (_anchor_text(anchor), _attribute(anchor, "href"))
            for anchor in utility
        )
        if actual != (expected,):
            raise ValueError(
                f"{relative_path}: mobile CTA differs from brand contract; "
                f"expected={expected!r}, actual={actual!r}"
            )
    elif utility:
        raise ValueError(f"{relative_path}: desktop nav contains a utility CTA")


def _canonicalize_header_cta(
    anchor: str, *, relative_path: str, page_html: str = ""
) -> str:
    """Preserve versioned offer actions; normalize the generic shell CTA."""

    value_first = _value_first_cta_anchor(relative_path, kind="desktop")
    if value_first:
        return value_first
    if (
        _attribute(anchor, "data-cta-kind") == "offer"
        and _attribute(anchor, "data-next-action-id")
        and _attribute(anchor, "data-offer-id")
    ):
        return anchor
    return _pillar_capture_cta_anchor(
        page_html, kind="desktop"
    ) or _canonical_cta_anchor(kind="desktop")


def _promote_sheet_header(html: str, relative_path: str) -> str:
    """Use the normal shell in the spreadsheet library and all its calculators."""
    if not relative_path.startswith("ferramentas/planilhas/"):
        return html
    match = _SHEET_HEADER_RE.search(html)
    if not match:
        return html
    brand = next(
        (anchor for anchor in _ANCHOR_RE.findall(match[1]) if "brand" in _attribute(anchor, "class").split()),
        None,
    )
    if brand is None:
        raise ValueError(f"{relative_path}: spreadsheet header has no brand link")
    current = _public_path(relative_path)
    desktop = render_navigation(kind="desktop", current=current)
    mobile = render_navigation(kind="mobile", current=current)
    header = (
        '<header class="site-header"><div class="container header-inner">\n'
        f'{brand}\n<nav class="desktop-nav" aria-label="Navegação principal">\n{desktop}\n</nav>\n'
        f'{_canonical_cta_anchor(kind="desktop")}\n'
        '<button class="menu-toggle" type="button" aria-controls="mobile-menu" '
        'aria-expanded="false" aria-label="Abrir menu">'
        '<svg class="icon menu-open" aria-hidden="true" viewBox="0 0 24 24"><path d="M4 6h16M4 12h16M4 18h16"/></svg>'
        '<svg class="icon menu-close" aria-hidden="true" viewBox="0 0 24 24"><path d="m6 6 12 12M6 18 18 6"/></svg>'
        f'{_MENU_LABEL}</button></div>\n'
        f'<nav class="mobile-nav" id="mobile-menu" aria-label="Navegação móvel">\n{mobile}\n'
        f'{_canonical_cta_anchor(kind="mobile")}\n</nav></header>'
    )
    html = html[:match.start()] + header + html[match.end():]
    if not re.search(r'<script\b[^>]*\bsrc=["\']/script\.js(?:\?[^"\']*)?["\']', html, re.IGNORECASE):
        html = html.replace("</head>", '<script defer src="/script.js"></script></head>', 1)
    return html


def promote_public_navigation(
    html: str, *, relative_path: str, include_portals: bool = True,
) -> str:
    """Canonicalize each mutable top nav; leave frozen BOFU pages intact."""

    normalized_path = Path(relative_path).as_posix()
    while normalized_path.startswith("./"):
        normalized_path = normalized_path[2:]
    normalized_path = normalized_path.lstrip("/")
    # Published contract analyses bind editorial approval to the complete
    # rendered HTML, including its navigation.
    include_portals = include_portals and not normalized_path.startswith("analises-contratos-publicos/")
    html = _promote_sheet_header(html, normalized_path)
    html = _canonicalize_menu_toggle(html, relative_path=normalized_path)
    if normalized_path in FROZEN_NAV_HTML_PATHS:
        return html

    blocks = list(_NAV_RE.finditer(html))
    nav_openings = list(_ANY_TOP_NAV_OPEN_RE.finditer(html))
    if len(nav_openings) != len(blocks):
        raise ValueError(
            f"{normalized_path}: unsupported top-navigation markup; "
            f"openings={len(nav_openings)}, parsed={len(blocks)}"
        )
    if not blocks:
        return sync_discovery_bar(html, include_portals=include_portals)
    nav_kinds = [_nav_kind(block.group(1)) for block in blocks]
    if len(blocks) > 2 or len(set(nav_kinds)) != len(nav_kinds):
        raise ValueError(
            f"{normalized_path}: expected at most one desktop and one mobile "
            f"navigation; found {nav_kinds}"
        )

    pieces: list[str] = []
    cursor = 0
    for block in blocks:
        pieces.append(html[cursor : block.start()])
        pieces.append(block.group(1))
        pieces.append(
            _canonicalize_nav_block(
                block.group(2),
                opening=block.group(1),
                relative_path=normalized_path,
                page_html=html,
            )
        )
        pieces.append(block.group(3))
        cursor = block.end()
    pieces.append(html[cursor:])
    result = sync_discovery_bar("".join(pieces), include_portals=include_portals)

    header_ctas = list(_HEADER_CTA_RE.finditer(result))
    if len(header_ctas) > 1:
        raise ValueError(
            f"{normalized_path}: expected at most one desktop header CTA; "
            f"found {len(header_ctas)}"
        )
    if header_ctas:
        result = _HEADER_CTA_RE.sub(
            lambda match: _canonicalize_header_cta(
                match.group(0), relative_path=normalized_path, page_html=html
            ),
            result,
            count=1,
        )

    result_blocks = list(_NAV_RE.finditer(result))
    if len(result_blocks) != len(blocks):
        raise ValueError(f"{normalized_path}: navigation block count changed")
    for block in result_blocks:
        _validate_canonical_block(
            block.group(2),
            opening=block.group(1),
            relative_path=normalized_path,
            page_html=result,
        )
    return result


def promote_public_navigation_tree(site_root: Path) -> int:
    """Rewrite mutable public HTML in-place and return the number changed."""

    changed = 0
    include_portals = all((site_root / asset).is_file() for asset in PORTAL_NAV_ASSETS)
    for html_path in sorted(site_root.rglob("*.html")):
        relative_path = html_path.relative_to(site_root).as_posix()
        before = html_path.read_text(encoding="utf-8")
        after = promote_public_navigation(
            before, relative_path=relative_path, include_portals=include_portals,
        )
        if after == before:
            continue
        html_path.write_text(after, encoding="utf-8", newline="\n")
        changed += 1
    return changed


def audit_public_navigation_tree(site_root: Path) -> dict[str, int]:
    """Fail if any mutable artifact top nav differs from ``brand.json``."""

    audited_files = 0
    audited_blocks = 0
    frozen_files = 0
    include_portals = all((site_root / asset).is_file() for asset in PORTAL_NAV_ASSETS)
    for html_path in sorted(site_root.rglob("*.html")):
        relative_path = html_path.relative_to(site_root).as_posix()
        html = html_path.read_text(encoding="utf-8")
        if relative_path in FROZEN_NAV_HTML_PATHS:
            frozen_files += 1
            continue
        blocks = list(_NAV_RE.finditer(html))
        if not blocks:
            continue
        if promote_public_navigation(
            html, relative_path=relative_path, include_portals=include_portals,
        ) != html:
            raise ValueError(
                f"{relative_path}: mutable artifact navigation is not canonical"
            )
        audited_files += 1
        audited_blocks += len(blocks)
    return {
        "audited_files": audited_files,
        "audited_blocks": audited_blocks,
        "frozen_files": frozen_files,
    }
