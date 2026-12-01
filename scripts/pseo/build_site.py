#!/usr/bin/env python3
"""Single site build entry for CI, the Netcup release, and legacy previews.

Order (fail-closed on critical):
  1. validate snapshot schema + checksums + provenance
  2. generate pSEO + editorial pages and sitemaps
  3. build the approved contract-analysis family from its versioned snapshot
  4. write public build manifest (/.well-known/pseo-build.json)
  5. assemble the public artifact
  6. validate canonical/robots/links and required gates
  7. abort on critical failure
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from argparse import Namespace
from contextlib import contextmanager
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.pseo.build import build  # noqa: E402
from scripts.pseo.public_artifact import (  # noqa: E402
    PUBLIC_DIR_NAME,
    assemble_public_artifact,
    audit_public_artifact,
)
from scripts.pseo.reproducible import (  # noqa: E402
    VERSIONED_TIMESTAMP_FIELDS,
    allowlist_public_build_info,
    build_timestamp,
    collect_input_shas,
    collect_tool_versions,
    present_env_names,
    stamp_publish_identity,
    wipe_generated_identity,
)
from scripts.pseo.schema import SnapshotError, validate_snapshot  # noqa: E402
from scripts.pseo.validate import validate_all  # noqa: E402
from scripts.site.csp_contract import (  # noqa: E402
    MENU_LOAD_RECOVERY_BODY,
    NO_JS_BOOTSTRAP_BODY,
)
from scripts.site.responsive_text import mark_opaque_tokens_in_html_text  # noqa: E402


CONTRACT_ANALYSIS_SNAPSHOT = Path(
    "scripts/contract_analysis/fixtures/official-live-01"
)
CONTRACT_ANALYSIS_DECISIONS = Path(
    "data/editorial/contract-analysis/public-route-decisions.json"
)


@contextmanager
def _contract_analysis_root(root: Path):
    """Bind contract-analysis writes to this build root, then restore the env."""
    key = "CONFENGE_CONTRACT_ANALYSIS_ROOT"
    previous = os.environ.get(key)
    os.environ[key] = str(root)
    try:
        yield
    finally:
        if previous is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = previous


def build_contract_analysis_family(root: Path | None = None) -> dict[str, object]:
    """Build the approved contract-analysis family from its versioned snapshot.

    This is deliberately offline: the build consumes the checked-in official
    evidence pack and its checked-in editorial approval. Runtime discovery or
    a fresh network response cannot silently change the release candidate.
    """
    build_root = (root or ROOT).resolve()
    live_snapshot = build_root / CONTRACT_ANALYSIS_SNAPSHOT
    route_decisions_path = build_root / CONTRACT_ANALYSIS_DECISIONS
    if not live_snapshot.is_dir():
        raise RuntimeError(f"contract_analysis_snapshot_missing:{live_snapshot}")
    if not route_decisions_path.is_file():
        raise RuntimeError(
            f"contract_analysis_route_decisions_missing:{route_decisions_path}"
        )

    from scripts.contract_analysis import (
        AUTHORIZED_CANONICAL_PATH,
        MAX_CANARY,
    )
    from scripts.contract_analysis.__main__ import cmd_build
    from scripts.contract_analysis.render import FAMILY_PATH, SITEMAP_NAME

    with _contract_analysis_root(build_root):
        result = cmd_build(
            Namespace(
                live=str(live_snapshot),
                fixture=None,
                limit=MAX_CANARY,
                report_only=False,
            )
        )
    if result != 0:
        raise RuntimeError(f"contract_analysis_build_failed:{result}")

    approved_rel = AUTHORIZED_CANONICAL_PATH.strip("/") + "/index.html"
    approved_page = build_root / approved_rel
    hub_page = build_root / FAMILY_PATH.strip("/") / "index.html"
    family_sitemap = build_root / SITEMAP_NAME
    sitemap_index = build_root / "sitemap-index.xml"
    required = (approved_page, hub_page, family_sitemap, sitemap_index)
    missing = [path.relative_to(build_root).as_posix() for path in required if not path.is_file()]
    if missing:
        raise RuntimeError("contract_analysis_build_missing:" + ",".join(missing))

    decisions = json.loads(route_decisions_path.read_text(encoding="utf-8"))
    withdrawn = []
    for item in decisions.get("records") or []:
        public_source = str(item.get("public_source") or "")
        if not public_source:
            raise RuntimeError("contract_analysis_withdrawal_missing_public_source")
        if (build_root / public_source).exists():
            withdrawn.append(public_source)
    if withdrawn:
        raise RuntimeError(
            "contract_analysis_withdrawn_route_rendered:" + ",".join(withdrawn)
        )

    approved_url = f"https://confenge.com.br{AUTHORIZED_CANONICAL_PATH}"
    if approved_url not in family_sitemap.read_text(encoding="utf-8"):
        raise RuntimeError("contract_analysis_approved_route_absent_from_sitemap")
    if SITEMAP_NAME not in sitemap_index.read_text(encoding="utf-8"):
        raise RuntimeError("contract_analysis_family_absent_from_sitemap_index")

    public_pages = sorted(
        path.relative_to(build_root).as_posix()
        for path in (build_root / FAMILY_PATH.strip("/")).rglob("index.html")
    )
    expected_pages = sorted(
        [
            f"{FAMILY_PATH.strip('/')}/index.html",
            approved_rel,
        ]
    )
    if public_pages != expected_pages:
        raise RuntimeError(
            "contract_analysis_public_page_set_mismatch:"
            + json.dumps(public_pages, ensure_ascii=False)
        )
    return {
        "snapshot": CONTRACT_ANALYSIS_SNAPSHOT.as_posix(),
        "approved_route": AUTHORIZED_CANONICAL_PATH,
        "public_pages": public_pages,
        "withdrawn_routes": len(decisions.get("records") or []),
        "sitemap": SITEMAP_NAME,
    }


def _deploy_commit() -> str:
    """Commit identity from deploy/CI env first; git HEAD only as local fallback.

    Prefer legacy preview COMMIT_REF / CACHED_COMMIT_REF, then GITHUB_SHA, then git.
    Never mutates the working tree or requires git clean/smudge filters.
    """
    for key in ("COMMIT_REF", "CACHED_COMMIT_REF", "GITHUB_SHA", "CF_PAGES_COMMIT_SHA"):
        val = (os.environ.get(key) or "").strip()
        if val and re.fullmatch(r"[0-9a-fA-F]{7,40}", val):
            return val.lower()
    try:
        return subprocess.check_output(
            ["git", "-C", str(ROOT), "rev-parse", "HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
            timeout=10,
        ).strip()
    except (subprocess.SubprocessError, OSError, FileNotFoundError):
        return "unknown"


# Back-compat alias used by older call sites / tests
def _git_sha() -> str:
    return _deploy_commit()


def write_public_manifest(summary: dict, snap: dict) -> Path:
    """Safe public manifest — no DSN, scores, commercial notes, or PII."""
    manifest = snap.get("manifest") or {}
    dataset_hash = (manifest.get("dataset_hash") or summary.get("dataset_hash") or "")
    pubs = summary.get("publishable") or []
    commit = _deploy_commit()
    generated_at = build_timestamp()
    env_name = (
        os.environ.get("CONTEXT")
        or os.environ.get("NETLIFY_CONTEXT")
        or os.environ.get("NODE_ENV")
        or "local"
    )
    payload = {
        "schema_version": manifest.get("schema_version"),
        "export_version": manifest.get("export_version") or manifest.get("exporter_version"),
        "web_cfg_sha": commit,
        "snapshot_hash_short": dataset_hash[:16] if dataset_hash else None,
        "source_run_id": manifest.get("source_run_id"),
        "generated_at": generated_at,
        "data_as_of": manifest.get("data_as_of"),
        "published_page_count": len(pubs),
        "public_directory": PUBLIC_DIR_NAME,
        "sitemap_urls": [
            "https://confenge.com.br/sitemap-index.xml",
            "https://confenge.com.br/sitemap.xml",
            "https://confenge.com.br/sitemap-inteligencia.xml",
            "https://confenge.com.br/sitemap-planilhas.xml",
        ],
        "note": (
            "Public build marker only. Does not imply Google indexation. "
            "Stages: GENERATED_LOCAL→…→CRAWLABLE_PRODUCTION require separate proof."
        ),
    }
    well_known = ROOT / ".well-known"
    well_known.mkdir(parents=True, exist_ok=True)
    out = well_known / "pseo-build.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    # Simple public build identity — no git filters, no working-tree SHA chase
    write_build_info(commit, generated_at, env_name, payload.get("schema_version"))
    return out


def write_build_info(
    commit: str,
    generated_at: str,
    environment: str,
    schema_version: str | None,
    *,
    deploy_id: str | None = None,
    artifact_hash: str | None = None,
    manifest_hash: str | None = None,
    root: Path | None = None,
) -> Path:
    """Emit /.well-known/build-info.json from deploy env / git HEAD only.

    Public identity binds a deploy to commit + artifact/manifest hash.
    Secrets and local filesystem paths are rejected.
    """
    dest_root = root or ROOT
    # DEPLOY_URL is intentionally not used: it is a host URL, not a deploy id,
    # and must not become a public identity field.
    deploy_id = deploy_id or (
        os.environ.get("DEPLOY_ID") or os.environ.get("NETLIFY_DEPLOY_ID") or None
    )
    payload = allowlist_public_build_info(
        {
            "schema_version": "1.2.0",
            "commit": commit,
            "build_time": generated_at,
            "environment": environment,
            "site_schema_version": schema_version,
            "deploy_id": deploy_id,
            "artifact_hash": artifact_hash,
            "manifest_hash": manifest_hash,
            "source": "build_site.write_build_info",
            "versioned_timestamp_fields": sorted(VERSIONED_TIMESTAMP_FIELDS),
        }
    )
    path = dest_root / ".well-known" / "build-info.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    release = dest_root / ".well-known" / "release-result.json"
    release.write_text(
        json.dumps(
            {
                "commit": commit,
                "web_cfg_sha": commit,
                "build_time": generated_at,
                "deploy_id": deploy_id,
                "artifact_hash": artifact_hash,
                "manifest_hash": manifest_hash,
                "status": "BUILT",
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return path


# --- prototype isolation (#507, pre-condition P4 of #494) -------------------
# Versioned design prototypes are working material, not a public surface. They
# live here and nowhere else, so "is this a prototype?" is a path question with
# one answer instead of a judgement call per file.
PROTOTYPE_SOURCE_DIR = "docs/design-audit/prototypes"
# The two path segments that identify a prototype inside the built artifact.
# Matching on the segment pair catches both a straight `docs/` copy and a
# prototype promoted one level up during assembly.
PROTOTYPE_PATH_SEGMENTS = ("design-audit", "prototypes")


def prototype_source_root(root: Path | None = None) -> Path:
    """The single directory that may hold design prototypes."""
    return (root or ROOT) / PROTOTYPE_SOURCE_DIR


def is_prototype_public_path(relative_path: str) -> bool:
    """True when a path inside the public artifact belongs to a prototype."""
    parts = relative_path.replace("\\", "/").strip("/").split("/")
    head, tail = PROTOTYPE_PATH_SEGMENTS
    return any(
        parts[index] == head and parts[index + 1] == tail
        for index in range(len(parts) - 1)
    )


def iter_prototype_leaks(public_root: Path) -> list[str]:
    """Relative paths under the public artifact that belong to a prototype."""
    if not public_root.is_dir():
        return []
    leaks: list[str] = []
    for path in public_root.rglob("*"):
        relative = path.relative_to(public_root).as_posix()
        if is_prototype_public_path(relative):
            leaks.append(relative)
    return sorted(leaks)


def enforce_prototype_isolation(public_root: Path) -> dict:
    """Keep every prototype path out of the built `_site`, fail-closed.

    A leak is removed so the artifact that ships is safe, and reported so the
    build still fails: a prototype reaching the artifact means the source
    allowlist regressed, and an unregistered route is a conversion-gate failure
    that would otherwise be found late and as the wrong error.
    """
    leaks = iter_prototype_leaks(public_root)
    removed: list[str] = []
    for relative in leaks:
        target = public_root / relative
        if not target.exists() and not target.is_symlink():
            continue
        if target.is_dir() and not target.is_symlink():
            shutil.rmtree(target)
        else:
            target.unlink()
        removed.append(relative)
    remaining = iter_prototype_leaks(public_root)
    if remaining:
        raise RuntimeError(
            "prototype_isolation_failed: "
            + ",".join(remaining[:5])
        )
    return {
        "source": PROTOTYPE_SOURCE_DIR,
        "public_directory": public_root.name,
        "leaked": bool(removed),
        "removed": removed,
    }


def run_node_gate(script: str) -> dict:
    r = subprocess.run(
        ["node", script],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        timeout=120,
    )
    return {
        "script": script,
        "returncode": r.returncode,
        "stdout": (r.stdout or "")[-2000:],
        "stderr": (r.stderr or "")[-2000:],
        "ok": r.returncode == 0,
    }


TURNSTILE_SLOT = (
    '<div class="field turnstile-slot" id="turnstile-slot" hidden '
    'data-turnstile-sitekey="">'
    '<div class="cf-turnstile" data-theme="light" data-size="compact"></div>'
    "</div>"
)
_CAPTURE_FORM_RE = re.compile(
    r'(?is)<form\b(?=[^>]*\b(?:'
    r'action\s*=\s*["\'](?:/\.netlify/functions/lead|/api/web/lead)["\']'
    r'|id\s*=\s*["\']formulario-contato["\']'
    r'|data-turnstile-required\s*=\s*["\']true["\']'
    r'))[^>]*>'
)
_CLOSE_FORM_RE = re.compile(r"(?is)</form>")
_TURNSTILE_MARKER_RE = re.compile(
    r"(?i)\bdata-turnstile-sitekey\s*=\s*(?P<quote>[\"'])\s*(?P=quote)"
)
_TURNSTILE_SLOT_ID_RE = re.compile(
    r"(?i)\bid\s*=\s*[\"']turnstile-slot[\"']"
)
_TURNSTILE_WIDGET_RE = re.compile(
    r"(?i)\bclass\s*=\s*[\"'][^\"']*\bcf-turnstile\b[^\"']*[\"']"
)
_CURRENCY_BREAKABLE_GAP_RE = re.compile(r"R\$[\t\r\n ]+(?=\d)")
_NO_JS_BOOTSTRAP = f"<script>{NO_JS_BOOTSTRAP_BODY}</script>"
_MENU_LOAD_RECOVERY = f"<script>{MENU_LOAD_RECOVERY_BODY}</script>"
_MAIN_SCRIPT_SRC_RE = re.compile(
    r'(?is)(<script\b[^>]*\bsrc=["\'])/script\.js(?:\?[^"\']*)?(["\'])'
)
_MARKETPLACE_MODULE = "/assets/marketplace/marketplace.mjs"
_MARKETPLACE_MODULE_SRC_RE = re.compile(
    r'(?is)(<script\b[^>]*\bsrc=["\'])' + re.escape(_MARKETPLACE_MODULE) + r'(?:\?[^"\']*)?(["\'])'
)


def _has_behaviour_script(html: str) -> bool:
    """True when the page loads /script.js, which is what binds the menu toggle."""
    return re.search(r'(?is)<script\b[^>]*\bsrc=["\']/script\.js(?:\?[^"\']*)?["\']', html) is not None


def _html_tag_end(html: str, start: int) -> int:
    """Return the byte-preserving end of one HTML tag, respecting quotes."""
    quote = ""
    cursor = start + 1
    while cursor < len(html):
        char = html[cursor]
        if quote:
            if char == quote:
                quote = ""
        elif char in ("'", '"'):
            quote = char
        elif char == ">":
            return cursor + 1
        cursor += 1
    return len(html)


def _map_visible_html_text(html: str, transform, *, skip_opaque: bool = False) -> str:
    """Transform text nodes while preserving tags and raw script/style bytes."""
    output: list[str] = []
    lower = html.lower()
    cursor = 0
    element_stack: list[tuple[str, bool]] = []
    opaque_depth = 0
    void_elements = {
        "area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "param", "source", "track", "wbr",
    }

    def mapped(text: str) -> str:
        return text if skip_opaque and opaque_depth else transform(text)

    while cursor < len(html):
        tag_start = html.find("<", cursor)
        if tag_start < 0:
            output.append(mapped(html[cursor:]))
            break
        output.append(mapped(html[cursor:tag_start]))
        if lower.startswith("<!--", tag_start):
            comment_end = html.find("-->", tag_start + 4)
            tag_end = len(html) if comment_end < 0 else comment_end + 3
            output.append(html[tag_start:tag_end])
            cursor = tag_end
            continue
        tag_end = _html_tag_end(html, tag_start)
        tag = html[tag_start:tag_end]
        # <textarea> e <title> carregam texto literal (valor copiado pelo visitante /
        # titulo da aba): marcar tokens ali entregava marcacao crua em
        # /parcerias-engenharia/ (2026-09-17). Tratados como blocos brutos.
        raw_match = re.match(r"(?is)<\s*(script|style|textarea|title)\b", tag)
        if raw_match:
            raw_name = raw_match.group(1).lower()
            close_start = lower.find(f"</{raw_name}", tag_end)
            if close_start < 0:
                output.append(html[tag_start:])
                break
            close_end = _html_tag_end(html, close_start)
            output.append(html[tag_start:close_end])
            cursor = close_end
            continue
        output.append(tag)
        if skip_opaque:
            closing = re.match(r"(?is)<\s*/\s*([a-z][\w:-]*)", tag)
            opening = re.match(r"(?is)<\s*([a-z][\w:-]*)", tag)
            if closing:
                closing_name = closing.group(1).lower()
                while element_stack:
                    name, was_opaque = element_stack.pop()
                    if was_opaque:
                        opaque_depth -= 1
                    if name == closing_name:
                        break
            elif opening:
                opening_name = opening.group(1).lower()
                is_void = opening_name in void_elements or bool(re.search(r"/\s*>$", tag))
                if not is_void:
                    is_opaque = (
                        opening_name in {"code", "pre", "kbd", "samp"}
                        or bool(re.search(r"(?is)\bdata-opaque-token(?:\s*=|\s|>)", tag))
                        or bool(re.search(r"(?is)\bclass\s*=\s*([\"'])[^\"']*\bopaque-token\b", tag))
                    )
                    element_stack.append((opening_name, is_opaque))
                    if is_opaque:
                        opaque_depth += 1
        cursor = tag_end
    return "".join(output)


def atomize_visible_currency(html: str) -> str:
    """Bind `R$` to its number in visible copy without changing source data."""
    return _map_visible_html_text(
        html,
        lambda text: _CURRENCY_BREAKABLE_GAP_RE.sub("R$&nbsp;", text),
    )


def mark_visible_opaque_tokens(html: str) -> str:
    """Opt machine-like visible tokens into safe mid-token wrapping."""
    return _map_visible_html_text(
        html,
        mark_opaque_tokens_in_html_text,
        skip_opaque=True,
    )


def ensure_progressive_enhancement_marker(html: str, *, navigation_recovery: bool = True) -> str:
    """Give every shell a deterministic JS-on and useful JS-off state."""
    html_match = re.search(r"(?is)<html\b[^>]*>", html)
    if html_match is None:
        raise RuntimeError("responsive_html_missing_html_element")
    html_tag = html_match.group(0)
    class_match = re.search(r"(?is)\bclass\s*=\s*([\"'])(.*?)\1", html_tag)
    if class_match:
        classes = class_match.group(2).split()
        if "no-js" not in classes:
            classes.append("no-js")
            replacement = (
                html_tag[:class_match.start(2)]
                + " ".join(classes)
                + html_tag[class_match.end(2):]
            )
            html = html[:html_match.start()] + replacement + html[html_match.end():]
    else:
        replacement = html_tag[:-1] + ' class="no-js">'
        html = html[:html_match.start()] + replacement + html[html_match.end():]
    # Only claim "js" when the behaviour script is actually on the page. The swap
    # used to run unconditionally, so three pages that ship no <script src> at all
    # (/privacidade/, /termos-de-uso/, 404.html) still ended up with class="js":
    # `.no-js .menu-toggle{display:none}` never applied, the hamburger rendered at
    # 44x44 and was tappable, and nothing was bound to it -- a dead control, and the
    # static `.no-js` navigation that exists precisely for this case stayed hidden.
    # Leaving the class honest lets the existing fallback CSS do its job.
    if _NO_JS_BOOTSTRAP not in html and _has_behaviour_script(html):
        head_match = re.search(r"(?is)<head\b[^>]*>", html)
        if head_match is None:
            raise RuntimeError("responsive_html_missing_head_element")
        html = html[:head_match.end()] + "\n" + _NO_JS_BOOTSTRAP + html[head_match.end():]
    # A successful inline bootstrap does not mean the deferred menu bundle ran.
    # Check after all DOMContentLoaded listeners so a failed bundle leaves the
    # native, inline disclosures available instead of an inert Menu button.
    if navigation_recovery and _MENU_LOAD_RECOVERY not in html and _NO_JS_BOOTSTRAP in html and 'menu-toggle' in html:
        html = html.replace(_NO_JS_BOOTSTRAP, _NO_JS_BOOTSTRAP + _MENU_LOAD_RECOVERY, 1)
    return html


def normalize_responsive_public_html(public_root: Path) -> dict[str, int]:
    """Apply reversible, text-only responsive invariants before artifact hash."""
    files = 0
    currency_files = 0
    opaque_token_files = 0
    marker_files = 0
    for path in sorted(public_root.rglob("*.html")):
        raw = path.read_text(encoding="utf-8")
        with_currency = atomize_visible_currency(raw)
        with_opaque_tokens = mark_visible_opaque_tokens(with_currency)
        relative = path.relative_to(public_root).as_posix()
        normalized = ensure_progressive_enhancement_marker(
            with_opaque_tokens,
            navigation_recovery=not relative.startswith("analises-contratos-publicos/"),
        )
        files += 1
        if with_currency != raw:
            currency_files += 1
        if with_opaque_tokens != with_currency:
            opaque_token_files += 1
        if normalized != with_opaque_tokens:
            marker_files += 1
        if normalized != raw:
            path.write_text(normalized, encoding="utf-8")
    return {
        "files": files,
        "currency_files": currency_files,
        "opaque_token_files": opaque_token_files,
        "marker_files": marker_files,
    }


def refresh_final_public_csp(public_root: Path) -> bool:
    """Rehash the final HTML, after progressive enhancement adds inline code.

    The initial assembly hashes HTML before the no-JS bootstrap is injected.
    Recalculate the published _site/_headers itself, not only the source
    _headers, before reproducible artifact identity is stamped.
    """
    from scripts.site.csp_contract import apply_artifact_csp_hashes

    headers = public_root / "_headers"
    if not headers.is_file():
        raise RuntimeError("final_public_csp_headers_missing")
    previous = headers.read_text(encoding="utf-8")
    updated = apply_artifact_csp_hashes(previous, public_root)
    if updated != previous:
        headers.write_text(updated, encoding="utf-8", newline="\n")
    return updated != previous


def fingerprint_main_script(public_root: Path) -> dict[str, str | int]:
    """Bind every artifact HTML reference to the exact /script.js bytes."""
    script_path = public_root / "script.js"
    if not script_path.is_file():
        raise RuntimeError("main_script_missing_from_public_artifact")
    fingerprint = hashlib.sha256(script_path.read_bytes()).hexdigest()[:16]
    versioned_src = f"/script.js?v={fingerprint}"
    files = 0
    references = 0
    for path in sorted(public_root.rglob("*.html")):
        raw = path.read_text(encoding="utf-8")
        rewritten, count = _MAIN_SCRIPT_SRC_RE.subn(
            lambda match: f"{match.group(1)}{versioned_src}{match.group(2)}",
            raw,
        )
        if count:
            references += count
            files += 1
            if rewritten != raw:
                path.write_text(rewritten, encoding="utf-8")
    if references == 0:
        raise RuntimeError("main_script_unreferenced_in_public_artifact")
    return {
        "algorithm": "sha256-16",
        "fingerprint": fingerprint,
        "src": versioned_src,
        "files": files,
        "references": references,
    }


def fingerprint_marketplace_module(public_root: Path) -> str | None:
    """Prevent a newly loaded marketplace page from using the cached old module."""
    page = public_root / "profissionais/index.html"
    if not page.is_file():
        return None
    module = public_root / _MARKETPLACE_MODULE.lstrip("/")
    fingerprint = hashlib.sha256(module.read_bytes()).hexdigest()[:16]
    src = f"{_MARKETPLACE_MODULE}?v={fingerprint}"
    html = page.read_text(encoding="utf-8")
    rewritten, count = _MARKETPLACE_MODULE_SRC_RE.subn(
        lambda match: f"{match.group(1)}{src}{match.group(2)}", html
    )
    if count != 1:
        raise RuntimeError(f"marketplace_module_reference_count:{count}")
    if rewritten != html:
        page.write_text(rewritten, encoding="utf-8")
    return src


def is_lead_capture_html(html: str) -> bool:
    """True for a public lead form or an explicitly protected intake action."""
    return bool(_CAPTURE_FORM_RE.search(html))


def _capture_form_bounds(html: str) -> tuple[int, int, int]:
    openings = list(_CAPTURE_FORM_RE.finditer(html))
    if not openings:
        raise RuntimeError("turnstile_slot_insert_failed: capture form not found")
    if len(openings) != 1:
        raise RuntimeError("turnstile_slot_insert_failed: multiple capture forms")
    opening = openings[0]
    closing = _CLOSE_FORM_RE.search(html, opening.end())
    if closing is None:
        raise RuntimeError("turnstile_slot_insert_failed: missing </form>")
    return opening.end(), closing.start(), closing.end()


_SUBMIT_CONTROL_RE = re.compile(
    r'(?is)<(?:button|input)\b(?=[^>]*\btype\s*=\s*["\']?submit\b)[^>]*>'
)


def _last_submit_control_start(html: str, form_start: int, form_end: int) -> int:
    """Offset of the last submit control inside the form, or the form end."""
    controls = list(_SUBMIT_CONTROL_RE.finditer(html, form_start, form_end))
    return controls[-1].start() if controls else form_end


def _ensure_turnstile_slot(html: str) -> str:
    form_start, form_end, _ = _capture_form_bounds(html)
    marker_matches = list(_TURNSTILE_MARKER_RE.finditer(html))
    slot_matches = list(_TURNSTILE_SLOT_ID_RE.finditer(html))
    widget_matches = list(_TURNSTILE_WIDGET_RE.finditer(html))

    def inside_form(match: re.Match[str]) -> bool:
        return form_start <= match.start() < form_end

    marker_inside = [match for match in marker_matches if inside_form(match)]
    slot_inside = [match for match in slot_matches if inside_form(match)]
    widget_inside = [match for match in widget_matches if inside_form(match)]

    if marker_matches and len(marker_inside) != len(marker_matches):
        raise RuntimeError("turnstile_slot_outside_capture_form")
    if slot_matches and len(slot_inside) != len(slot_matches):
        raise RuntimeError("turnstile_slot_outside_capture_form")
    if widget_matches and len(widget_inside) != len(widget_matches):
        raise RuntimeError("turnstile_slot_outside_capture_form")

    counts = (len(marker_inside), len(slot_inside), len(widget_inside))
    if counts == (0, 0, 0):
        # The challenge must sit above the button that sends the form. Placed
        # after it, an interactive challenge stays out of sight and a tap on
        # the button posts without a token (403 anti_abuse).
        insert_at = _last_submit_control_start(html, form_start, form_end)
        return html[:insert_at] + TURNSTILE_SLOT + html[insert_at:]
    if counts != (1, 1, 1):
        raise RuntimeError(
            "turnstile_slot_insert_failed: expected exactly one marker, slot and widget "
            "inside the capture form"
        )
    return html


def _inject_turnstile_site_key(html: str, site_key: str) -> str:
    matches = list(_TURNSTILE_MARKER_RE.finditer(html))
    if len(matches) != 1:
        raise RuntimeError("Turnstile site-key marker must occur exactly once")
    escaped = escape(site_key, quote=True)

    def keyed_marker(match: re.Match[str]) -> str:
        quote = match.group("quote")
        return f"data-turnstile-sitekey={quote}{escaped}{quote}"

    return _TURNSTILE_MARKER_RE.sub(keyed_marker, html, count=1)


def configure_turnstile_site_key(public_root: Path, env: dict[str, str] | None = None) -> dict:
    """Ensure every capture form in the publish artifact has a Turnstile widget.

    Source HTML may omit the slot. The assembled tree receives one shared slot
    per capture document, then the public site key. Production fails closed
    without that key so a form cannot ship without a widget the backend requires.
    """
    resolved_env = os.environ if env is None else env
    context = (resolved_env.get("CONTEXT") or resolved_env.get("NETLIFY_CONTEXT") or "").strip().lower()
    site_key = (resolved_env.get("TURNSTILE_SITE_KEY") or "").strip()
    if not site_key:
        if context == "production":
            raise RuntimeError("TURNSTILE_SITE_KEY is required for the production publish artifact")
    elif (
        len(site_key) < 16
        or len(site_key) > 200
        or re.search(r"[\x00-\x1f\x7f]", site_key)
        or re.search(r"fixture|placeholder|replace|example", site_key, re.IGNORECASE)
    ):
        raise RuntimeError("TURNSTILE_SITE_KEY is malformed")

    capture_files = 0
    injected_files = 0
    html_files = sorted(path for path in public_root.rglob("*.html") if path.is_file())

    for path in html_files:
        raw = path.read_text(encoding="utf-8")
        html = raw
        capture = is_lead_capture_html(html)
        if capture:
            capture_files += 1
            html = _ensure_turnstile_slot(html)
        elif (
            _TURNSTILE_MARKER_RE.search(html)
            or _TURNSTILE_SLOT_ID_RE.search(html)
            or _TURNSTILE_WIDGET_RE.search(html)
        ):
            raise RuntimeError("turnstile_slot_without_capture_form")
        if site_key and capture:
            html = _inject_turnstile_site_key(html, site_key)
            injected_files += 1
        if html != raw:
            path.write_text(html, encoding="utf-8")

    if site_key and capture_files == 0:
        raise RuntimeError("turnstile_capture_form_missing: production artifact has no lead form")
    if site_key and injected_files != capture_files:
        raise RuntimeError("turnstile_injection_incomplete")
    configured = bool(site_key) and capture_files > 0 and injected_files == capture_files
    return {
        "configured": configured,
        "context": context or "local",
        "target": "index.html",
        "capture_files": capture_files,
        "injected_files": injected_files,
    }


def main(argv: list[str] | None = None) -> int:
    data_dir = ROOT / "data" / "pseo"
    errors: list[str] = []
    # Drop leftover generated identity so assemble cannot copy a prior run.
    wipe_generated_identity(ROOT)
    # Inputs that affect the public artifact — captured before generators write.
    input_shas = collect_input_shas(ROOT)
    tool_versions = collect_tool_versions()
    env_names = present_env_names()

    try:
        snap = validate_snapshot(data_dir)
    except SnapshotError as exc:
        print(f"FAIL-CLOSED snapshot: {exc}", file=sys.stderr)
        return 2

    try:
        summary = build(data_dir, dry_run=False)
    except SystemExit as exc:
        code = int(exc.code) if isinstance(exc.code, int) else 2
        print("FAIL-CLOSED build", file=sys.stderr)
        return code
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL-CLOSED build exception: {exc}", file=sys.stderr)
        return 2

    # Wave 1+ editorial engine - automated max status EDITORIAL_REVIEWED (no auto HUMAN_APPROVED)
    editorial_report: dict = {}
    try:
        from scripts.editorial.build import build as editorial_build

        editorial_report = editorial_build()
        from scripts.site.sync_content_directory_schema import sync as sync_directory_schema

        sync_directory_schema(ROOT)
        if editorial_report.get("sitemap_issues"):
            errors.append(
                "editorial_sitemap_issues:" + ",".join(editorial_report["sitemap_issues"][:5])
            )
        # Material package must match the registry after editorial_build recalculates
        # hashes. This prevents a changed page from carrying an old human decision.
        from scripts.editorial.truth import assert_truth_consistent

        truth_failures = assert_truth_consistent()
        if truth_failures:
            errors.extend(f"editorial_truth:{failure}" for failure in truth_failures)
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL-CLOSED editorial build: {exc}", file=sys.stderr)
        return 2

    # Contract analyses have a separate, fail-closed approval chain. Build the
    # family from the versioned official snapshot after the other sitemap
    # generators and before artifact assembly, then verify the exact public
    # page set (one approved analysis + hub; withdrawn fixtures remain internal).
    try:
        contract_analysis = build_contract_analysis_family(ROOT)
        print(
            "contract-analysis build: "
            + json.dumps(contract_analysis, ensure_ascii=False, sort_keys=True)
        )
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL-CLOSED contract-analysis build: {exc}", file=sys.stderr)
        return 2

    # Public copy: strip AI-tell em-dashes from visitor HTML after generators run.
    # Official source titles (Planalto/TCU/Lei…) may keep —.
    try:
        from scripts.site.scrub_em_dashes import iter_public_html, scrub_html

        scrubbed = 0
        for path in iter_public_html(ROOT):
            raw = path.read_text(encoding="utf-8")
            cleaned = scrub_html(raw)
            if cleaned != raw:
                path.write_text(cleaned, encoding="utf-8")
                scrubbed += 1
        print(f"public copy scrub: rewrote {scrubbed} html file(s)")
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL-CLOSED public copy scrub: {exc}", file=sys.stderr)
        return 2

    man_path = write_public_manifest(summary, snap)

    live_intel_publish: dict = {}
    try:
        from scripts.live_intelligence.publish import publish as publish_live_intelligence

        live_intel_publish = publish_live_intelligence(ROOT)
        if live_intel_publish.get("ok") is False:
            errors.append(
                "live_intelligence_official_rejected:"
                + str(live_intel_publish.get("reason") or "unknown")
            )
        else:
            print(
                "live-intelligence publish: "
                + json.dumps(
                    {
                        k: live_intel_publish.get(k)
                        for k in ("skipped", "reason", "pages", "indexable", "index_ready_url")
                    },
                    ensure_ascii=False,
                )
            )
    except Exception as exc:  # noqa: BLE001
        errors.append(f"live_intelligence_publish_failed:{exc}")

    # Assemble _site BEFORE validate/editorial so audits see the public artifact
    from scripts.site.sync_article_word_counts import sync as sync_article_word_counts

    sync_article_word_counts(ROOT)
    artifact = assemble_public_artifact(ROOT)
    if not artifact.get("ok"):
        errors.extend(artifact.get("errors") or ["assemble_public_artifact failed"])

    # Prototypes must not reach the artifact. Checked right after assembly so a
    # leak cannot be hashed, normalized or published downstream.
    prototype_isolation: dict = {}
    try:
        prototype_isolation = enforce_prototype_isolation(ROOT / PUBLIC_DIR_NAME)
        if prototype_isolation.get("leaked"):
            errors.append(
                "prototype_leak:" + ",".join(prototype_isolation.get("removed") or [])
            )
    except Exception as exc:  # noqa: BLE001
        errors.append(f"prototype_isolation_failed:{exc}")

    responsive_html: dict[str, int] = {}
    try:
        responsive_html = normalize_responsive_public_html(ROOT / PUBLIC_DIR_NAME)
    except Exception as exc:  # noqa: BLE001
        errors.append(f"responsive_public_html_failed:{exc}")

    turnstile_config: dict = {}
    try:
        turnstile_config = configure_turnstile_site_key(ROOT / PUBLIC_DIR_NAME)
    except Exception as exc:  # noqa: BLE001
        errors.append(f"turnstile_publish_config_failed:{exc}")

    main_script_fingerprint: dict[str, str | int] = {}
    try:
        main_script_fingerprint = fingerprint_main_script(ROOT / PUBLIC_DIR_NAME)
    except Exception as exc:  # noqa: BLE001
        errors.append(f"main_script_fingerprint_failed:{exc}")

    marketplace_module_src: str | None = None
    try:
        marketplace_module_src = fingerprint_marketplace_module(ROOT / PUBLIC_DIR_NAME)
    except Exception as exc:  # noqa: BLE001
        errors.append(f"marketplace_module_fingerprint_failed:{exc}")

    # Minify the PUBLIC copies of the tool scripts (_site/assets/js/*.js only;
    # source assets/js/ stays readable and untouched) before the publish tree
    # is hashed below. Fail-closed like the em-dash scrub: an unminified
    # artifact would ship over the Lighthouse critical-payload budget.
    try:
        gate = run_node_gate("scripts/site/minify_public_js.mjs")
        if not gate["ok"]:
            print("FAIL-CLOSED minify_public_js", file=sys.stderr)
            return 2
        print("minify_public_js: public assets/js copies minified")
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL-CLOSED minify_public_js exception: {exc}", file=sys.stderr)
        return 2

    # Verify the exact rendered metadata and local preview assets before hashing.
    # Page owners supply title/description; this gate never rewrites the artifact.
    from scripts.site.search_metadata import synchronize as verify_search_metadata

    search_metadata = verify_search_metadata(ROOT / PUBLIC_DIR_NAME, artifact=True)
    if not search_metadata["ok"]:
        errors.append("search_metadata_artifact:" + json.dumps(search_metadata, ensure_ascii=False))

    # Responsive token wrappers affect extracted word boundaries. Derive the
    # final Article metadata after every HTML transform and before tree hashing.
    final_word_counts = sync_article_word_counts(ROOT / PUBLIC_DIR_NAME)

    # Assembly hashes the initial HTML. Responsive normalization later injects
    # the exact no-JS bootstrap; the final artifact CSP must hash those bytes.
    try:
        refresh_final_public_csp(ROOT / PUBLIC_DIR_NAME)
    except Exception as exc:  # noqa: BLE001
        errors.append(f"final_public_csp_failed:{exc}")

    # Write identity, then hash the final publish tree, then stamp those hashes.
    repro_manifest: dict = {}
    try:
        man = json.loads(man_path.read_text(encoding="utf-8"))
        env_name = (
            os.environ.get("CONTEXT")
            or os.environ.get("NETLIFY_CONTEXT")
            or os.environ.get("NODE_ENV")
            or "local"
        )
        stamped = stamp_publish_identity(
            ROOT,
            commit=_deploy_commit(),
            inputs=input_shas,
            tools=tool_versions,
            env_names=env_names,
            generated_at=man.get("generated_at") or build_timestamp(),
            environment=env_name,
            schema_version=man.get("schema_version"),
            deploy_id=os.environ.get("DEPLOY_ID") or os.environ.get("NETLIFY_DEPLOY_ID"),
            public_dir_name=PUBLIC_DIR_NAME,
        )
        repro_manifest = stamped.get("manifest") or {}
        artifact["public_artifact_hash"] = stamped.get("artifact_hash")
    except Exception as exc:  # noqa: BLE001
        errors.append(f"build_info_enrich_failed:{exc}")

    v = validate_all()
    if not v.get("ok"):
        errors.extend(v.get("errors") or ["validate_all failed"])

    # attribution / analytics no-PII
    for script in (
        "seo/scripts/test_analytics_pii.mjs",
        "seo/scripts/test_pseo_attribution.mjs",
    ):
        sp = ROOT / script
        if not sp.exists():
            continue
        # node scripts may use paths relative to cwd
        gate = run_node_gate(script)
        if not gate["ok"]:
            errors.append(f"gate failed: {script} rc={gate['returncode']}")

    audit = audit_public_artifact(ROOT)
    if not audit.get("ok"):
        errors.extend(audit.get("errors") or ["audit_public_artifact failed"])

    # Visible parity on the final `_site` artifact (not templates).
    parity_summary: dict = {}
    try:
        from scripts.site.visible_parity import dump_report, scan_site_artifact

        site_dir = ROOT / PUBLIC_DIR_NAME
        parity = scan_site_artifact(site_dir, only_index_intent=True)
        dump_report(
            parity,
            ROOT / "seo" / "visible-parity.json",
            ROOT / "seo" / "visible-parity.md",
        )
        parity_summary = {
            "ok": parity.get("ok"),
            "page_count": parity.get("page_count"),
            "defect_count": parity.get("defect_count"),
        }
        if not parity.get("ok"):
            for page in parity.get("pages") or []:
                if page.get("ok"):
                    continue
                codes = ",".join(d.get("code") or "" for d in (page.get("defects") or []))
                errors.append(f"visible_parity:{page.get('url')}:{codes}")
    except Exception as exc:  # noqa: BLE001
        errors.append(f"visible_parity_scan_failed:{exc}")

    report = {
        "ok": len(errors) == 0,
        "web_cfg_sha": _git_sha(),
        "manifest_public": str(man_path.relative_to(ROOT)),
        "public_directory": PUBLIC_DIR_NAME,
        "public_artifact_hash": artifact.get("public_artifact_hash") or audit.get("public_artifact_hash"),
        "manifest_hash": repro_manifest.get("manifest_hash"),
        "reproducible_manifest": ".well-known/build-manifest.json",
        "build_summary": {
            "dataset_hash": summary.get("dataset_hash"),
            "counts": summary.get("counts"),
            "publishable": summary.get("publishable"),
            "pages_written": summary.get("pages_written"),
        },
        "editorial_wave": {
            "ok": editorial_report.get("ok"),
            "indexable_count": editorial_report.get("indexable_count"),
            "indexable_urls": editorial_report.get("indexable_urls"),
            "sitemap_counts": editorial_report.get("sitemap_counts"),
        },
        "validate": {"ok": v.get("ok"), "error_count": len(v.get("errors") or [])},
        "visible_parity": parity_summary,
        "prototype_isolation": prototype_isolation,
        "turnstile": turnstile_config,
        "main_script_fingerprint": main_script_fingerprint,
        "marketplace_module_src": marketplace_module_src,
        "responsive_html": responsive_html,
        "search_metadata": search_metadata,
        "article_word_counts": {"final_metadata_updated": len(final_word_counts)},
        "public_artifact": {
            "assembled": True,
            "audit_ok": audit.get("ok"),
            "file_count": audit.get("file_count"),
            "finding_count": len(audit.get("findings") or []),
        },
        "errors": errors,
    }
    out = ROOT / "seo" / "pseo-site-build-report.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if errors:
        for e in errors:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
