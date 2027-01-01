#!/usr/bin/env python3
"""Read-only acceptance of the exact artifact served by the canonical host."""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import http.client
import json
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from fnmatch import fnmatchcase
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.site.public_surface_coverage import (  # noqa: E402
    _CanonicalRedirects,
    _fetch_one,
    coverage_report,
    fetch_server_mirror,
    run_mutation_contracts,
)
from scripts.site import robots_policy  # noqa: E402
from scripts.site import contract_news_runtime  # noqa: E402
from scripts.site.cache_contract import (  # noqa: E402
    HTML_SERVING_CACHE_OVERRIDES,
    cache_directives,
)

CANONICAL_BASE = "https://confenge.com.br"
INVENTORY_SCHEMA = "confenge.served-html-inventory/v1"
REPORT_SCHEMA = "confenge.public-server-acceptance/v1"
CACHE_TRANSITION_SCHEMA = "confenge.cache-transition-assets/v1"
FULL_SHA = re.compile(r"^[0-9a-f]{40}$")
HEX256 = re.compile(r"^[0-9a-f]{64}$")
SAFE_HTML = re.compile(r"^[A-Za-z0-9._/-]+\.html$")
SAFE_ASSET = re.compile(r"^[A-Za-z0-9._@/-]+$")
CACHE_TRANSITION_ASSET = re.compile(
    r"^_site/assets(?:/[A-Za-z0-9._-]+)*/[A-Za-z0-9._-]+[.-][0-9a-f]{8,64}\.(?:avif|css|gif|ico|jpeg|jpg|js|mjs|png|svg|webp|woff|woff2)$"
)
CACHE_TRANSITION_MAX_FILES = 512
CACHE_TRANSITION_MAX_BYTES = 64 * 1024 * 1024
NONPUBLIC_CONFIG_FILES = frozenset({"_headers", "_redirects"})
EXACT_ASSET_CONTENT_TYPES = {
    "favicon.ico": frozenset({"image/x-icon", "image/vnd.microsoft.icon"}),
    "manifest.webmanifest": frozenset({"application/manifest+json"}),
}
EXECUTABLE_ASSET_CONTENT_TYPES = {
    ".mjs": frozenset({"application/javascript", "text/javascript"}),
    ".wasm": frozenset({"application/wasm"}),
}
OVERLAY_NON_HTML_FILES = frozenset({
    "sitemap-index.xml", "sitemap-oportunidades.xml",
    ".well-known/live-intelligence-overlay.json",
})
FIRST_HOP_LIMIT = 5 * 1024 * 1024
IDENTITY_LIMIT = 1024 * 1024
CACHE_PROPAGATION_SECONDS = 310.0
CACHE_RETRY_MAX_SLEEP = 15.0
CACHE_TRANSIENT_STATES = {"HIT", "STALE", "UPDATING"}
# Transport/read blips get their own small budget: reusing the cache-propagation
# budget would let a network blip spend the time reserved for edge propagation.
TRANSPORT_RETRY_MAX_ATTEMPTS = 3
TRANSPORT_RETRY_SLEEP = 2.0
# Non-HTML bytes get at most one extra GET, sharing the original URL timeout.
# Generic OSError/URLError also cover configuration and TLS failures, so only
# explicit interrupted-transport exceptions qualify.
ASSET_TRANSIENT_EXCEPTIONS = frozenset({
    "ConnectionResetError", "ConnectionAbortedError", "BrokenPipeError",
    "TimeoutError", "IncompleteRead", "RemoteDisconnected",
})
NON_RETRYABLE_STATUS = {401, 403, 407}
_EVIDENCE_HEADERS = (
    "Age",
    "Cache-Control",
    "CF-Cache-Status",
    "Content-Length",
    "Content-Encoding",
    "Content-Type",
    "ETag",
    "Last-Modified",
    "Location",
    "Server",
    "X-Build-Sha",
    "X-Confenge-Host-Architecture-Version",
    "X-Confenge-Build-Sha",
    "X-Confenge-Release-Id",
    "X-Release-Id",
    "Content-Security-Policy",
    "X-Robots-Tag",
    "Retry-After",
    "X-Confenge-Contract-News",
    "X-Confenge-News-State",
    "X-Confenge-News-Snapshot",
)
EXPECTED_SERVER_HEADER = "cloudflare"
EXPECTED_HOST_ARCHITECTURE_VERSION = "confenge-nginx-node/v2"
EXPECTED_STORAGE_BACKEND = "filesystem"


class _Title(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.inside = False
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, _attrs) -> None:  # noqa: ANN001
        if tag.lower() == "title":
            self.inside = True

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "title":
            self.inside = False

    def handle_data(self, data: str) -> None:
        if self.inside:
            self.parts.append(data)


def _title(path: Path) -> str:
    parser = _Title()
    parser.feed(path.read_text(encoding="utf-8", errors="replace"))
    return " ".join(" ".join(parser.parts).split())


def _normalized_html_path(raw: str) -> str | None:
    item = raw.strip().replace("\\", "/")
    item = item.removeprefix("/_site/").removeprefix("_site/").lstrip("/")
    if (
        not item
        or ".." in Path(item).parts
        or not SAFE_HTML.fullmatch(item)
    ):
        return None
    return item


def _request_path_for_html(rel: str) -> str:
    if rel == "index.html":
        return "/"
    if rel.endswith("/index.html"):
        return "/" + rel.removesuffix("index.html")
    return "/" + rel


def _cache_transition(raw: Any, release_sha: str, assets: dict[str, str]) -> tuple[dict[str, Any] | None, list[str]]:
    """Parse the controller's narrow cache-compatibility exception fail-closed."""
    if raw is None:
        return None, []
    errors: list[str] = []
    required = {"schema", "state", "release_sha", "predecessor_sha", "predecessor_artifact_sha256", "files", "total_bytes"}
    if not isinstance(raw, dict) or set(raw) != required:
        return None, ["served_inventory_cache_transition_shape_invalid"]
    if raw.get("schema") != CACHE_TRANSITION_SCHEMA or raw.get("state") != "READY":
        errors.append("served_inventory_cache_transition_state_invalid")
    predecessor = raw.get("predecessor_sha")
    if raw.get("release_sha") != release_sha or not FULL_SHA.fullmatch(str(predecessor or "")) or predecessor == release_sha:
        errors.append("served_inventory_cache_transition_identity_invalid")
    if not HEX256.fullmatch(str(raw.get("predecessor_artifact_sha256") or "")):
        errors.append("served_inventory_cache_transition_predecessor_digest_invalid")
    files = raw.get("files")
    if not isinstance(files, dict) or not 1 <= len(files) <= CACHE_TRANSITION_MAX_FILES:
        errors.append("served_inventory_cache_transition_files_invalid")
        files = {}
    normalized: dict[str, str] = {}
    for raw_rel, digest in files.items():
        rel = str(raw_rel)
        public_rel = rel.removeprefix("_site/")
        if (not isinstance(raw_rel, str) or not CACHE_TRANSITION_ASSET.fullmatch(rel)
                or not HEX256.fullmatch(str(digest)) or assets.get(public_rel) != digest):
            errors.append(f"served_inventory_cache_transition_entry_invalid:{rel[:100]}")
            continue
        normalized[public_rel] = str(digest)
    total = raw.get("total_bytes")
    if isinstance(total, bool) or not isinstance(total, int) or not 0 <= total <= CACHE_TRANSITION_MAX_BYTES:
        errors.append("served_inventory_cache_transition_total_bytes_invalid")
    if len(normalized) != len(files):
        errors.append("served_inventory_cache_transition_accounting_mismatch")
    return ({"files": normalized, "total_bytes": total, "predecessor_sha": predecessor,
             "predecessor_artifact_sha256": raw.get("predecessor_artifact_sha256")}, errors)


def load_served_inventory(path: Path) -> tuple[dict[str, Any], list[str]]:
    errors: list[str] = []
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {}, [f"served_inventory_invalid:{exc}"]
    if not isinstance(payload, dict) or payload.get("schema") != INVENTORY_SCHEMA:
        return {}, ["served_inventory_schema_invalid"]
    release_sha = str(payload.get("release_sha") or "")
    if not FULL_SHA.fullmatch(release_sha):
        errors.append("served_inventory_release_sha_invalid")
    raw_hashes = payload.get("html_sha256")
    if not isinstance(raw_hashes, dict) or not raw_hashes:
        errors.append("served_inventory_html_sha256_empty")
        return {"payload": payload, "release_sha": release_sha, "html_sha256": {}}, errors
    normalized: dict[str, str] = {}
    for raw, digest in raw_hashes.items():
        rel = _normalized_html_path(str(raw))
        if rel is None or not HEX256.fullmatch(str(digest)):
            errors.append(f"served_inventory_html_entry_invalid:{str(raw)[:100]}")
            continue
        if rel in normalized:
            errors.append(f"served_inventory_html_entry_duplicate:{rel}")
            continue
        normalized[rel] = str(digest)
    if len(normalized) != len(raw_hashes):
        errors.append("served_inventory_html_accounting_mismatch")
    assets: dict[str, str] = {}
    raw_assets = payload.get("non_html_sha256")
    if not isinstance(raw_assets, dict) or not raw_assets:
        errors.append("served_inventory_non_html_sha256_empty")
    else:
        for rel, digest in raw_assets.items():
            if (
                not isinstance(rel, str) or not SAFE_ASSET.fullmatch(rel)
                or rel.startswith("/") or rel.endswith(".html")
                or any(part in {"", ".", ".."} for part in rel.split("/"))
                or not HEX256.fullmatch(str(digest))
            ):
                errors.append(f"served_inventory_non_html_entry_invalid:{str(rel)[:100]}")
            else:
                assets[rel] = str(digest)
    cache_transition, cache_transition_errors = _cache_transition(
        payload.get("cache_transition"), release_sha, assets,
    )
    errors.extend(cache_transition_errors)
    if not isinstance(payload.get("overlay"), dict):
        errors.append("served_inventory_overlay_invalid")
    if not isinstance(payload.get("build_info"), dict):
        errors.append("served_inventory_build_info_invalid")
    if not isinstance(payload.get("runtime_info"), dict):
        errors.append("served_inventory_runtime_info_invalid")
    raw_dispositions = payload.get("http_dispositions")
    dispositions: dict[str, dict[str, Any]] = {}
    if not isinstance(raw_dispositions, dict):
        errors.append("served_inventory_http_dispositions_invalid")
    else:
        for raw, disposition in raw_dispositions.items():
            rel = _normalized_html_path(str(raw))
            if rel is None or not isinstance(disposition, dict):
                errors.append(f"served_inventory_http_disposition_invalid:{str(raw)[:100]}")
                continue
            required = {
                "request_path", "status", "location", "final_status",
                "effective_html_path", "sha256",
            }
            effective = _normalized_html_path(str(disposition.get("effective_html_path") or ""))
            status = disposition.get("status")
            final_status = disposition.get("final_status")
            location = disposition.get("location")
            valid = (
                set(disposition) == required
                and disposition.get("request_path") == _request_path_for_html(rel)
                and status in {200, 301, 302, 410}
                and final_status in {200, 410}
                and effective is not None
                and HEX256.fullmatch(str(disposition.get("sha256") or ""))
                and effective in normalized
                and disposition.get("sha256") == normalized.get(effective)
            )
            if status == 200:
                valid = valid and location is None and final_status == 200
            elif status in {301, 302}:
                valid = (
                    valid
                    and isinstance(location, str)
                    and location.startswith("/")
                    and not location.startswith("//")
                    and final_status == 200
                )
            else:
                valid = (
                    valid
                    and location is None
                    and final_status == 410
                    and effective == "404.html"
                )
            if not valid:
                errors.append(f"served_inventory_http_disposition_invalid:{rel}")
                continue
            dispositions[rel] = {**disposition, "effective_html_path": effective}
        if set(dispositions) != set(normalized):
            errors.append("served_inventory_http_dispositions_accounting_mismatch")
    raw_probes = payload.get("contract_probes")
    contract_probes: dict[str, dict[str, Any]] = {}
    if not isinstance(raw_probes, dict):
        errors.append("served_inventory_contract_probes_invalid")
    else:
        error_digest = normalized.get("404.html")
        required_probe = {
            "request_path",
            "status",
            "location",
            "final_status",
            "effective_html_path",
            "sha256",
            "rule_order",
            "match",
        }
        for raw_path, probe in raw_probes.items():
            request_path = str(raw_path)
            safe_path = urllib.parse.urlsplit(request_path)
            valid = (
                isinstance(probe, dict)
                and set(probe) == required_probe
                and probe.get("request_path") == request_path
                and safe_path.scheme == ""
                and safe_path.netloc == ""
                and safe_path.query == ""
                and safe_path.fragment == ""
                and request_path.startswith("/")
                and not request_path.startswith("//")
                and "\\" not in request_path
                and ".." not in Path(urllib.parse.unquote(request_path)).parts
                and probe.get("status") == 410
                and probe.get("location") is None
                and probe.get("final_status") == 410
                and probe.get("effective_html_path") == "404.html"
                and probe.get("sha256") == error_digest
                and isinstance(probe.get("rule_order"), int)
                and probe.get("rule_order") >= 0
                and probe.get("match") in {"exact", "prefix"}
            )
            if not valid:
                errors.append(
                    f"served_inventory_contract_probe_invalid:{request_path[:100]}"
                )
                continue
            contract_probes[request_path] = dict(probe)
    contract_news, news_errors = contract_news_runtime.validate_inventory(
        payload.get("contract_news"), release_sha, normalized, assets,
    )
    errors.extend(news_errors)
    return {
        "payload": payload,
        "release_sha": release_sha,
        "html_sha256": normalized,
        "non_html_sha256": assets,
        "cache_transition": cache_transition,
        "http_dispositions": dispositions,
        "contract_probes": contract_probes,
        "contract_news": contract_news,
        "overlay": payload.get("overlay"),
        "build_info": payload.get("build_info"),
        "runtime_info": payload.get("runtime_info"),
    }, errors


def _fetch_public_json(url: str, timeout: float) -> dict[str, Any]:
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "Cache-Control": "no-cache",
            "User-Agent": "CONFENGE-Public-Server-Acceptance/1.0",
        },
    )
    try:
        opener = urllib.request.build_opener(_CanonicalRedirects())
        with opener.open(request, timeout=timeout) as response:
            body = response.read(IDENTITY_LIMIT + 1)
            final_url = response.geturl()
            status = int(response.status)
            content_type = str(response.headers.get("Content-Type") or "")
            if len(body) > IDENTITY_LIMIT:
                raise ValueError("identity_body_too_large")
            parsed = urllib.parse.urlsplit(final_url)
            if parsed.scheme != "https" or parsed.netloc != "confenge.com.br":
                raise ValueError("identity_redirect_outside_canonical_origin")
            if status != 200 or "json" not in content_type.lower():
                raise ValueError(f"identity_response_invalid:{status}:{content_type}")
            payload = json.loads(body)
            if not isinstance(payload, dict):
                raise ValueError("identity_payload_not_object")
            headers = {
                name.lower(): response.headers.get(name)
                for name in _EVIDENCE_HEADERS
                if response.headers.get(name) is not None
            }
            return {
                "ok": True,
                "url": url,
                "final_url": final_url,
                "status": status,
                "content_type": content_type,
                "sha256": hashlib.sha256(body).hexdigest(),
                "payload": payload,
                "headers": headers,
                "error": None,
            }
    except (OSError, TimeoutError, urllib.error.URLError, json.JSONDecodeError, ValueError) as exc:
        return {
            "ok": False,
            "url": url,
            "final_url": None,
            "status": None,
            "content_type": None,
            "sha256": None,
            "payload": {},
            "headers": {},
            "error": f"{type(exc).__name__}:{exc}",
        }


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: ANN001
        return None


def _read_first_hop_body(response: Any, status: int, limit: int = FIRST_HOP_LIMIT) -> dict[str, Any]:
    """Read one first-hop body and keep the read outcome explicit and distinct.

    Never collapse "empty body, read finished" into "body never read": the first
    keeps its digest (the sha256 of zero bytes) and the second has no digest at
    all. Content-Length absent alone never proves truncation.
    """
    declared_raw = response.headers.get("Content-Length") if response.headers else None
    record: dict[str, Any] = {
        "body": b"",
        "read_completed": False,
        "bytes_read": 0,
        "declared_length": None,
        "declared_length_raw": declared_raw,
        "read_phase": "body_read",
        "exception_type": None,
        "error": None,
    }
    try:
        body = response.read(limit + 1)
    except http.client.IncompleteRead as exc:
        record["body"] = exc.partial
        record["bytes_read"] = len(exc.partial)
        record["exception_type"] = "IncompleteRead"
        if exc.expected is not None:
            record["declared_length"] = record["bytes_read"] + int(exc.expected)
        record["error"] = f"first_hop_read_failed:IncompleteRead:{exc}"
        return record
    except (OSError, http.client.HTTPException, EOFError, ValueError) as exc:
        record["exception_type"] = type(exc).__name__
        record["error"] = f"first_hop_read_failed:{type(exc).__name__}:{exc}"
        return record
    record["body"] = body
    record["bytes_read"] = len(body)
    record["read_completed"] = True
    record["read_phase"] = "read_complete"
    if len(body) > limit:
        record["error"] = "first_hop_body_too_large"
        return record
    if declared_raw is not None:
        try:
            expected_length = int(declared_raw)
        except ValueError:
            record["error"] = "first_hop_invalid_content_length"
            return record
        record["declared_length"] = expected_length
        if expected_length < 0 or expected_length != len(body):
            record["error"] = f"first_hop_content_length_mismatch:{expected_length}:{len(body)}"
            return record
    if status == 410 and not body:
        record["error"] = "first_hop_empty_410_body"
    return record


def _first_hop_entry(url: str, status: int, headers: Any, record: dict[str, Any]) -> dict[str, Any]:
    """Build the evidence row. A digest exists only for bytes actually read."""
    evidence = {
        name.lower(): headers.get(name)
        for name in _EVIDENCE_HEADERS
        if headers is not None and headers.get(name) is not None
    }
    body = record["body"]
    return {
        "url": url,
        "status": status,
        "location": headers.get("Location") if headers is not None else None,
        "content_type": headers.get("Content-Type") if headers is not None else None,
        "headers": evidence,
        "sha256": hashlib.sha256(body).hexdigest() if record["read_completed"] else None,
        "bytes_received": record["bytes_read"],
        "read_completed": record["read_completed"],
        "read_phase": record["read_phase"],
        "exception_type": record["exception_type"],
        "declared_length": record["declared_length"],
        "error": record["error"],
    }


def _probe_first_hop(url: str, timeout: float, *, limit: int = FIRST_HOP_LIMIT) -> tuple[dict[str, Any], bytes | None]:
    """GET one normal URL without following its first HTTP disposition."""
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "*/*",
            "Accept-Encoding": "identity",
            "Cache-Control": "no-cache",
            "User-Agent": "CONFENGE-Public-Server-Acceptance/1.0",
        },
    )
    try:
        opener = urllib.request.build_opener(_NoRedirect())
        with opener.open(request, timeout=timeout) as response:
            record = _read_first_hop_body(response, int(response.status), limit)
            entry = _first_hop_entry(url, int(response.status), response.headers, record)
    except urllib.error.HTTPError as exc:
        try:
            record = _read_first_hop_body(exc, int(exc.code))
        finally:
            exc.close()
        entry = _first_hop_entry(url, int(exc.code), exc.headers, record)
    except (OSError, TimeoutError, urllib.error.URLError, http.client.HTTPException, ValueError) as exc:
        return {
            "url": url,
            "status": None,
            "location": None,
            "content_type": None,
            "headers": {},
            "sha256": None,
            "bytes_received": 0,
            "read_completed": False,
            "read_phase": "connect",
            "exception_type": type(exc).__name__,
            "declared_length": None,
            "error": f"first_hop_transport_failed:{type(exc).__name__}:{exc}",
        }, None
    return entry, None if entry["error"] else record["body"]


def _identity_snapshot(
    base: str,
    expected_sha: str,
    artifact_build: dict[str, Any],
    inventory_runtime: dict[str, Any],
    fetcher: Callable[[str, float], dict[str, Any]],
    timeout: float,
) -> tuple[dict[str, Any], list[str]]:
    build = fetcher(f"{base}/.well-known/build-info.json", timeout)
    runtime = fetcher(f"{base}/.well-known/runtime-info.json", timeout)
    errors: list[str] = []
    if not build.get("ok"):
        errors.append("public_build_identity_fetch_failed")
    if not runtime.get("ok"):
        errors.append("public_runtime_identity_fetch_failed")
    build_payload = build.get("payload") if isinstance(build.get("payload"), dict) else {}
    runtime_payload = runtime.get("payload") if isinstance(runtime.get("payload"), dict) else {}
    if build_payload.get("commit") != expected_sha:
        errors.append("public_build_sha_mismatch")
    if runtime_payload.get("release_sha") != expected_sha:
        errors.append("public_runtime_sha_mismatch")
    if build_payload.get("environment") != "production":
        errors.append("public_build_environment_mismatch")
    if runtime_payload.get("environment") != "production":
        errors.append("public_runtime_environment_mismatch")

    for field in ("artifact_hash", "manifest_hash"):
        expected = artifact_build.get(field)
        if not HEX256.fullmatch(str(expected or "")):
            errors.append(f"artifact_build_{field}_invalid")
        if build_payload.get(field) != expected:
            errors.append(f"public_build_{field}_mismatch")

    runtime_fields = (
        "public_artifact_hash",
        "release_bundle_hash",
        "host_architecture_version",
        "storage_backend",
    )
    for field in runtime_fields:
        if runtime_payload.get(field) != inventory_runtime.get(field):
            errors.append(f"public_runtime_{field}_mismatch")
    for field in ("public_artifact_hash", "release_bundle_hash"):
        if not HEX256.fullmatch(str(inventory_runtime.get(field) or "")):
            errors.append(f"served_inventory_runtime_{field}_invalid")
    if inventory_runtime.get("public_artifact_hash") != artifact_build.get("artifact_hash"):
        errors.append("served_inventory_runtime_public_artifact_hash_mismatch")
    if (
        inventory_runtime.get("host_architecture_version")
        != EXPECTED_HOST_ARCHITECTURE_VERSION
    ):
        errors.append("served_inventory_runtime_host_architecture_version_mismatch")
    if inventory_runtime.get("storage_backend") != EXPECTED_STORAGE_BACKEND:
        errors.append("served_inventory_runtime_storage_backend_mismatch")

    for name, response in (("build", build), ("runtime", runtime)):
        headers = response.get("headers") if isinstance(response.get("headers"), dict) else {}
        if str(headers.get("server") or "").lower() != EXPECTED_SERVER_HEADER:
            errors.append(f"public_{name}_server_header_mismatch")
        if (
            headers.get("x-confenge-host-architecture-version")
            != EXPECTED_HOST_ARCHITECTURE_VERSION
        ):
            errors.append(f"public_{name}_host_architecture_header_mismatch")
    return {"build": build, "runtime": runtime}, errors


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


class CachePropagationFetcher:
    """Retry only a byte mismatch explicitly attributable to edge HTML cache."""

    def __init__(
        self,
        expected: dict[str, str],
        *,
        fetcher=_fetch_one,  # noqa: ANN001
        deadline_seconds: float = CACHE_PROPAGATION_SECONDS,
        started_at: float | None = None,
        deadline_at: float | None = None,
        clock: Callable[[], float] = time.monotonic,
        sleeper: Callable[[float], None] = time.sleep,
    ) -> None:
        self.expected = expected
        self.fetcher = fetcher
        self.clock = clock
        self.sleeper = sleeper
        self.started = clock() if started_at is None else started_at
        self.deadline = (
            self.started + deadline_seconds if deadline_at is None else deadline_at
        )
        self.attempts: dict[str, list[dict[str, Any]]] = {}
        self._lock = threading.Lock()

    def _record(self, rel: str, entry: dict[str, Any], decision: str) -> None:
        headers = entry.get("headers") if isinstance(entry.get("headers"), dict) else {}
        row = {
            "attempt": 0,
            "at_offset_seconds": round(max(0.0, self.clock() - self.started), 3),
            "status": entry.get("status"),
            "sha256": entry.get("sha256"),
            "cf_cache_status": str(headers.get("cf-cache-status") or "").upper() or None,
            "age": headers.get("age"),
            "error": entry.get("error"),
            "decision": decision,
        }
        with self._lock:
            history = self.attempts.setdefault(rel, [])
            row["attempt"] = len(history) + 1
            history.append(row)

    def __call__(self, rel: str, timeout: float):
        expected = self.expected.get(rel)
        if expected is None:
            entry = {
                "path": rel,
                "url": None,
                "status": None,
                "final_url": None,
                "sha256": None,
                "bytes": None,
                "headers": {},
                "error": "host_inventory_digest_absent",
            }
            self._record(rel, entry, "inventory_digest_absent")
            return entry, None
        while True:
            entry, body = self.fetcher(rel, timeout)
            entry = dict(entry)
            if entry.get("error") or entry.get("status") != 200 or body is None:
                self._record(rel, entry, "fetch_failure_no_retry")
                return entry, body
            if entry.get("sha256") == expected:
                self._record(rel, entry, "host_digest_matched")
                return entry, body
            headers = entry.get("headers") if isinstance(entry.get("headers"), dict) else {}
            cache_state = str(headers.get("cf-cache-status") or "").upper()
            if cache_state not in CACHE_TRANSIENT_STATES:
                entry["error"] = f"host_digest_mismatch_nontransient_cache:{cache_state or 'ABSENT'}"
                self._record(rel, entry, "digest_mismatch_no_retry")
                return entry, None
            remaining = self.deadline - self.clock()
            if remaining <= 0:
                entry["error"] = "host_digest_mismatch_cache_deadline_exhausted"
                self._record(rel, entry, "cache_deadline_exhausted")
                return entry, None
            self._record(rel, entry, "retry_cache_propagation")
            self.sleeper(min(CACHE_RETRY_MAX_SLEEP, remaining))


def verify_contract_probes(
    probes: dict[str, dict[str, Any]],
    *,
    base: str,
    fetcher: Callable[[str, float], tuple[dict[str, Any], bytes | None]],
    concurrency: int,
    timeout: float,
    started_at: float,
    deadline_at: float,
    clock: Callable[[], float],
    sleeper: Callable[[float], None],
) -> dict[str, Any]:
    """Prove withdrawn contract paths return the exact 410 error response."""
    history: dict[str, list[dict[str, Any]]] = {}
    history_lock = threading.Lock()

    def verify_one(item: tuple[str, dict[str, Any]]) -> dict[str, Any]:
        request_path, expected = item
        url = base + request_path
        attempts: list[dict[str, Any]] = []
        transport_retries = 0
        while True:
            entry, body = fetcher(url, timeout)
            entry = dict(entry)
            headers = entry.get("headers") if isinstance(entry.get("headers"), dict) else {}
            cache_state = str(headers.get("cf-cache-status") or "").upper()
            encoding = str(headers.get("content-encoding") or "identity").lower()
            read_completed = bool(entry.get("read_completed"))
            exact = (
                entry.get("error") is None
                and read_completed
                and encoding == "identity"
                and entry.get("status") == expected["status"]
                and entry.get("location") == expected["location"]
                and body is not None
                and entry.get("sha256") == expected["sha256"]
                and "text/html" in str(entry.get("content_type") or "").lower()
            )
            attempt = {
                "attempt": len(attempts) + 1,
                "at_offset_seconds": round(max(0.0, clock() - started_at), 3),
                "status": entry.get("status"),
                "location": entry.get("location"),
                "sha256": entry.get("sha256"),
                "cf_cache_status": cache_state or None,
                "age": headers.get("age"),
                "headers": headers,
                "bytes_received": entry.get("bytes_received"),
                "read_completed": read_completed,
                "read_phase": entry.get("read_phase"),
                "exception_type": entry.get("exception_type"),
                "declared_length": entry.get("declared_length"),
                "content_encoding": encoding,
                "error": entry.get("error"),
                "decision": None,
            }
            if exact:
                attempt["decision"] = "exact_410_contract_matched"
                attempts.append(attempt)
                outcome = {
                    "request_path": request_path,
                    "url": url,
                    "expected": expected,
                    "actual_status": entry.get("status"),
                    "actual_location": entry.get("location"),
                    "actual_sha256": entry.get("sha256"),
                    "read_completed": True,
                    "bytes_received": entry.get("bytes_received"),
                    "error_page_digest_matched": True,
                    "withdrawn_source_body_absent": True,
                    "attempts": len(attempts),
                    "ok": True,
                    "error": None,
                }
                break
            remaining = deadline_at - clock()
            retryable_old_html = (
                entry.get("error") is None
                and entry.get("status") == 200
                and cache_state in CACHE_TRANSIENT_STATES
                and remaining > 0
            )
            if retryable_old_html:
                attempt["decision"] = "retry_cached_pre_release_200"
                attempts.append(attempt)
                sleeper(min(CACHE_RETRY_MAX_SLEEP, remaining))
                continue
            # A read that never finished proves nothing about the served body:
            # it is NOT VERIFIED, never "empty" and never approved.
            read_failure = not read_completed and bool(entry.get("exception_type"))
            retryable_read = read_failure and entry.get("status") not in NON_RETRYABLE_STATUS
            # Orçamento PRÓPRIO da falha de transporte. Enquanto o teto olhava
            # len(attempts), as retentativas de propagação de cache consumiam o
            # orçamento de leitura: um transitório recuperável virava
            # read_not_verified_budget_exhausted e provocava reprovação por
            # diagnóstico ruim, não por defeito material.
            if retryable_read and transport_retries + 1 < TRANSPORT_RETRY_MAX_ATTEMPTS and remaining > 0:
                attempt["decision"] = "retry_transport_read_failure"
                attempts.append(attempt)
                transport_retries += 1
                sleeper(min(TRANSPORT_RETRY_SLEEP, remaining))
                continue
            if read_failure:
                failure = "contract_probe_read_not_verified"
                if not retryable_read:
                    attempt["decision"] = "read_not_verified_no_retry"
                elif remaining > 0:
                    attempt["decision"] = "read_not_verified_budget_exhausted"
                else:
                    attempt["decision"] = "read_not_verified_deadline_exhausted"
            elif (
                entry.get("status") == 200
                and cache_state in CACHE_TRANSIENT_STATES
                and remaining <= 0
            ):
                failure = "contract_probe_cache_deadline_exhausted"
                attempt["decision"] = "cache_deadline_exhausted"
            elif encoding != "identity":
                failure = "contract_probe_non_identity_encoding"
                attempt["decision"] = "non_identity_encoding_no_retry"
            elif str(entry.get("error") or "").startswith("first_hop_content_length_mismatch"):
                failure = "contract_probe_partial_body"
                attempt["decision"] = "partial_body_no_retry"
            else:
                failure = "contract_probe_response_mismatch"
                attempt["decision"] = "response_mismatch_no_retry"
            attempts.append(attempt)
            outcome = {
                "request_path": request_path,
                "url": url,
                "expected": expected,
                "actual_status": entry.get("status"),
                "actual_location": entry.get("location"),
                "actual_sha256": entry.get("sha256"),
                "read_completed": read_completed,
                "bytes_received": entry.get("bytes_received"),
                "error_page_digest_matched": False,
                "withdrawn_source_body_absent": False,
                "attempts": len(attempts),
                "ok": False,
                "error": failure,
            }
            break
        with history_lock:
            history[request_path] = attempts
        return outcome

    rows: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as pool:
        jobs = [pool.submit(verify_one, item) for item in sorted(probes.items())]
        for job in concurrent.futures.as_completed(jobs):
            rows.append(job.result())
    rows.sort(key=lambda row: row["request_path"])
    failures = [row for row in rows if not row["ok"]]
    return {
        "schema": "confenge.withdrawn-contract-probes/v1",
        "planned": len(probes),
        "executed": len(rows),
        "passed": len(rows) - len(failures),
        "failures": failures,
        "results": rows,
        "attempts": history,
        "ok": not failures and len(rows) == len(probes),
    }


EDGE_MANAGED_ROBOTS = "robots.txt"
_ROBOTS_MANAGED_BEGIN = b"# BEGIN Cloudflare Managed content"
_ROBOTS_MANAGED_END = b"# END Cloudflare Managed Content"
_ROBOTS_MAX_SEPARATOR = 4


def robots_edge_contract(body: bytes, expected: bytes) -> tuple[bool, dict[str, Any]]:
    """Contrato especifico do robots.txt aumentado na borda.

    O Cloudflare "Managed robots.txt" ANTEPOE um aviso de Content Signals e um
    bloco delimitado por marcadores. Medido em producao: cabecalho de 1834
    bytes seguido dos nossos 507 bytes, com 2 bytes de separador -- nenhuma
    diretiva nossa alterada. Isto NAO e permissao para aceitar qualquer corpo:
    a representacao esperada continua sendo os bytes do pacote, derivados
    independentemente, e o unico prefixo tolerado e o bloco gerenciado
    delimitado pelos dois marcadores, sem nenhuma diretiva ativa antes dele.
    Qualquer alteracao no NOSSO conteudo, qualquer byte apos ele e qualquer
    prefixo sem marcador continuam reprovando.
    """
    if body == expected:
        return True, {"edge_managed": False, "managed_prefix_bytes": 0}
    begin = body.find(_ROBOTS_MANAGED_BEGIN)
    end = body.find(_ROBOTS_MANAGED_END)
    if begin == -1 or end == -1 or end < begin:
        return False, {"edge_managed": False, "reason": "robots_differs_without_managed_markers"}
    for line in body[:begin].splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith(b"#"):
            return False, {"edge_managed": True, "reason": "robots_active_directive_before_managed_block"}
    tail = body[end + len(_ROBOTS_MANAGED_END):]
    origin = tail.lstrip(b"\r\n")
    separator = len(tail) - len(origin)
    if origin != expected:
        return False, {
            "edge_managed": True,
            "reason": "robots_origin_bytes_not_preserved",
            "origin_sha256": hashlib.sha256(origin).hexdigest(),
        }
    if separator > _ROBOTS_MAX_SEPARATOR:
        return False, {"edge_managed": True, "reason": "robots_unexpected_bytes_before_origin"}
    return True, {
        "edge_managed": True,
        "managed_prefix_bytes": end + len(_ROBOTS_MANAGED_END),
        "separator_bytes": separator,
        "origin_sha256": hashlib.sha256(origin).hexdigest(),
    }


ROBOTS_POLICY_BASELINE = ROOT / "data" / "organic" / "robots-policy-baseline.v1.json"


def verify_robots_policy(
    body: bytes | None, *, published: bool = True,
    baseline_path: Path = ROBOTS_POLICY_BASELINE,
) -> dict[str, Any]:
    """Confere as REGRAS EFETIVAS do robots.txt realmente servido.

    O contrato de bytes prova que a borda nao adulterou o arquivo; nao prova que
    o arquivo continua exprimindo a politica vigente. Uma restricao pode sumir da
    origem sem que um unico byte seja adulterado no caminho, e o gate de bytes
    aprovaria. Aqui a expectativa vem da politica aprovada e versionada, derivada
    independentemente -- nunca copiada da resposta que se deseja validar.
    """
    # A aplicabilidade vem do inventario do proprio host: so nao se aplica
    # quando o robots.txt nao faz parte da superficie publicada. Enquanto ele
    # existir, a ausencia do corpo reprova em vez de dispensar a verificacao.
    if not published:
        return {"ok": True, "errors": [], "checked": 0, "applicable": False}
    if not baseline_path.is_file():
        return {"ok": False, "errors": ["robots_policy_baseline_missing"], "checked": 0}
    baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
    expected = baseline.get("expected_effective") or []
    if not expected:
        return {"ok": False, "errors": ["robots_policy_baseline_empty"], "checked": 0}
    if body is None:
        return {"ok": False, "errors": ["robots_policy_body_absent"], "checked": 0}

    parsed = robots_policy.parse_robots(body)
    divergences = []
    for row in expected:
        allowed, rule = robots_policy.is_allowed(parsed, row["agent"], row["path"])
        if allowed != row["allowed"]:
            divergences.append({
                "agent": row["agent"], "path": row["path"],
                "expected_allowed": row["allowed"], "served_allowed": allowed,
                "served_rule": rule, "baseline_rule": row.get("rule"),
            })

    # A amostra de caminhos da linha de base nao cobre um "Allow" injetado em
    # qualquer ponto do corpo servido (inclusive dentro do bloco gerenciado,
    # que o contrato de bytes nao inspeciona). Toda regra Allow de qualquer
    # grupo que caia sob uma superficie privada declarada reprova, e um filho
    # sentinela de cada superficie e sondado para todos os agentes conhecidos.
    private_prefixes = [
        robots_policy._normalize_path(prefix)
        for prefix in baseline.get("private_surfaces_denied_to_every_agent", [])
    ]
    injected_allows = []
    for token, rules in parsed.groups.items():
        for kind, pattern in rules:
            if kind != "allow" or not pattern:
                continue
            normalized = robots_policy._normalize_path(pattern).rstrip("*").rstrip("$")
            # Um Allow amplo ("/") e legitimo: o casamento mais longo mantem o
            # Disallow. So um Allow que desce ate a superficie privada e injecao.
            if any(normalized.startswith(prefix) for prefix in private_prefixes):
                injected_allows.append({"agent": token, "rule": f"allow:{pattern}"})
    sentinel_agents = sorted({row["agent"] for row in expected})
    for prefix in private_prefixes:
        sentinel = prefix.rstrip("/") + "/__gate_probe"
        for agent in sentinel_agents:
            allowed, rule = robots_policy.is_allowed(parsed, agent, sentinel)
            if allowed:
                divergences.append({
                    "agent": agent, "path": sentinel,
                    "expected_allowed": False, "served_allowed": True,
                    "served_rule": rule, "baseline_rule": "private_surface_sentinel",
                })

    # As diretivas que nao controlam allow/disallow tambem exprimem politica.
    # Desde 2026-09-16 a origem versionada as carrega; a borda pode antepor o
    # bloco gerenciado com o mesmo valor (grupos "*" combinados, RFC 9309
    # 2.2.1). Um valor DIFERENTE para a mesma diretiva no grupo "*" -- por
    # exemplo ai-train=yes vindo de uma composicao futura -- e divergencia
    # material de politica e reprova, em vez de passar porque o valor aprovado
    # tambem esta presente.
    missing_policy = []
    conflicting_policy = []
    star_policy = parsed.group_policy.get("*", {})
    for declared in baseline.get("robots_policy_directives", []) or baseline.get(
        "managed_composition", {}
    ).get("carries_policy", []):
        field, _, value = declared.partition(":")
        field = field.strip().lower()
        value = value.strip()
        if value not in (star_policy.get(field) or []):
            missing_policy.append(declared)
        # O conflito e procurado em TODO o corpo: um valor diferente no grupo de
        # outro agente (ex.: ai-train=yes para um buscador) ou fora de qualquer
        # grupo tambem exprime politica que ninguem aprovou.
        seen = [("*", v) for v in star_policy.get(field) or []]
        seen += [
            (agent, v)
            for agent, directives in parsed.group_policy.items()
            if agent != "*"
            for v in directives.get(field) or []
        ]
        seen += [(None, v) for v in parsed.policy.get(field) or []]
        for agent, other in seen:
            if other != value:
                conflicting_policy.append(
                    {"directive": field, "expected": value, "served": other, "agent": agent}
                )

    # A negacao a um rastreador de IA e estrutural, nao so amostral: qualquer
    # Allow no grupo que o atende (o proprio ou, combinado, o do prefixo da
    # borda) e injecao, porque um Allow mais longo venceria o Disallow: / em
    # caminhos que a amostra nao sonda (RFC 9309 2.2.2).
    denied_allows = []
    for agent in baseline.get("ai_crawlers_denied_everywhere", []):
        for kind, pattern in parsed.groups.get(agent.lower(), []):
            if kind == "allow" and pattern:
                denied_allows.append({"agent": agent, "rule": f"allow:{pattern}"})

    errors: list[str] = []
    if divergences:
        errors.append(f"robots_effective_rules_diverged:{len(divergences)}")
    if injected_allows:
        errors.append(f"robots_private_surface_allow_injected:{len(injected_allows)}")
    if missing_policy:
        errors.append(f"robots_policy_directive_absent:{len(missing_policy)}")
    if conflicting_policy:
        errors.append(f"robots_policy_directive_conflict:{len(conflicting_policy)}")
    if denied_allows:
        errors.append(f"robots_denied_crawler_allow_injected:{len(denied_allows)}")
    return {
        "schema": "confenge.robots-policy-acceptance/v1",
        "baseline": baseline_path.name,
        "checked": len(expected),
        "divergences": divergences,
        "injected_allows": injected_allows,
        "missing_policy_directives": missing_policy,
        "conflicting_policy_directives": conflicting_policy,
        "denied_crawler_allows": denied_allows,
        "errors": errors,
        "ok": not errors,
    }


def asset_named_by_site(site: Path, rel: str) -> bool:
    """True when any served page, script or stylesheet names this file."""
    own = site / rel
    # A quoted or url() reference, with or without a folder in front. A mention
    # in a comment loads nothing.
    loads = re.compile(
        rb"[\"'(](?:[^\"'()\s<>]*/)?" + re.escape(Path(rel).name.encode()) + rb"[\"')?#]"
    )
    for path in site.rglob("*"):
        if path == own or path.suffix not in {".html", ".js", ".mjs", ".cjs", ".css"}:
            continue
        if path.is_file():
            body = path.read_bytes()
            if path.suffix == ".css":
                body = re.sub(rb"/\*.*?\*/", b"", body, flags=re.S)
            if loads.search(body):
                return True
    return False


def has_fingerprinted_copy(site: Path, rel: str) -> bool:
    """True when the build published this stylesheet under a content-hashed name,
    the one pages load. An application that builds the name at run time has none."""
    source = Path(rel)
    return any(
        re.fullmatch(re.escape(source.stem) + r"\.[0-9a-f]{12}\.css", path.name)
        for path in (site / "assets/css" / source.parent).glob("*.css")
    )


def verify_non_html_assets(
    *, site: Path, inventory: dict[str, Any], overlay: dict[str, Any],
    base: str, fetcher: Callable | None, concurrency: int, timeout: float,
    clock: Callable[[], float] = time.monotonic,
) -> dict[str, Any]:
    """Reconcile physical assets independently, then verify exact public bytes."""
    host = inventory.get("non_html_sha256") or {}
    artifact = {
        path.relative_to(site).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in site.rglob("*")
        if path.is_file() and not path.is_symlink() and path.suffix != ".html"
    }
    errors: list[str] = []
    transition = inventory.get("cache_transition")
    compatibility: dict[str, Any] = {
        "applicable": transition is not None, "expected_files": 0,
        "verified_files": 0, "total_bytes": 0, "errors": [], "ok": True,
    }
    transition_files = (transition or {}).get("files") or {}
    if transition is not None:
        # These are intentionally absent from the candidate artifact: the host
        # temporarily carries verified predecessor bytes while edge HTML drains.
        # Their proof is therefore exact inventory + public HTTP, never a local
        # candidate-file requirement.
        compatibility["expected_files"] = len(transition_files)
        overlap = sorted(set(transition_files) & set(artifact))
        if overlap:
            compatibility["errors"].extend(
                f"cache_transition_candidate_overlap:{rel}" for rel in overlap
            )
    overlay_allowed = OVERLAY_NON_HTML_FILES if overlay.get("source_kind") == "official_live" else frozenset()
    # The public overlay receipt exists for both official and withheld states.
    receipt = ".well-known/live-intelligence-overlay.json"
    if overlay.get("schema") == "confenge.live-intelligence-overlay/v1":
        overlay_allowed = overlay_allowed | {receipt}
    for rel in sorted(set(artifact) - set(host)):
        errors.append(f"server_non_html_missing:{rel}")
    for rel in sorted(set(host) - set(artifact) - overlay_allowed - set(transition_files)):
        errors.append(f"server_non_html_unlisted:{rel}")
    for rel in sorted(set(host) & set(artifact)):
        if host[rel] != artifact[rel] and rel not in overlay_allowed:
            errors.append(f"server_non_html_artifact_digest_mismatch:{rel}")
    if receipt in host:
        # Bind receipt semantics to the independently verified inventory; HTTP
        # still has to match the exact bytes, without JSON normalization.
        if not overlay or overlay.get("release_sha") != inventory.get("release_sha"):
            errors.append("server_non_html_overlay_identity_invalid")
    # Their physical shell hashes above still reconcile with the artifact.
    # Only the three exact XML documents have separate runtime HTTP evidence.
    runtime_documents = set(contract_news_runtime.DOCUMENTS) - {contract_news_runtime.HTML} if inventory.get("contract_news") else set()
    requests = [("/" + rel, rel) for rel in sorted(host) if rel not in runtime_documents]
    for rel in sorted(NONPUBLIC_CONFIG_FILES & set(host)):
        requests.extend([("/" + rel + "?download=1", rel), ("/%5F" + rel[1:], rel)])

    served_robots: dict[str, bytes] = {}

    def verify_attempt(item: tuple[str, str], request_timeout: float) -> dict[str, Any]:
        request_path, rel = item
        protected = rel in NONPUBLIC_CONFIG_FILES
        status = 404 if protected else 200
        expected = (inventory.get("html_sha256") or {}).get("404.html") if protected else host[rel]
        if fetcher is None:
            # Only a known release file may raise the response budget. A server
            # cannot ask for a larger read through its own Content-Length.
            limit = FIRST_HOP_LIMIT
            if rel in artifact and not protected:
                limit = max(limit, (site / rel).stat().st_size)
            entry, body = _probe_first_hop(base + request_path, request_timeout, limit=limit)
        else:
            entry, body = fetcher(base + request_path, request_timeout)
        headers = entry.get("headers") or {}
        digest = hashlib.sha256(body).hexdigest() if body is not None else None
        expected_content_types = EXACT_ASSET_CONTENT_TYPES.get(rel) or EXECUTABLE_ASSET_CONTENT_TYPES.get(
            Path(rel).suffix
        )
        observed_content_type = str(headers.get("content-type") or "").split(";", 1)[0].strip().lower()
        content_type_ok = (
            expected_content_types is None
            or observed_content_type in expected_content_types
        )
        transport_ok = (
            entry.get("error") is None and entry.get("status") == status
            and entry.get("location") is None and body is not None
            and str(headers.get("content-encoding") or "identity").lower() == "identity"
            and (body is None or entry.get("sha256") == digest)
            and content_type_ok
        )
        edge: dict[str, Any] = {}
        if transport_ok and rel == EDGE_MANAGED_ROBOTS and not protected:
            served_robots[rel] = body
            body_ok, edge = robots_edge_contract(body, site.joinpath(rel).read_bytes())
        else:
            body_ok = digest == expected
        ok = transport_ok and body_ok
        return {
            "path": rel, "request_path": request_path,
            "expected_status": status, "status": entry.get("status"),
            "expected_sha256": expected, "http_sha256": digest,
            "bytes": len(body) if body is not None else None,
            "headers": headers, "location": entry.get("location"),
            "expected_content_types": sorted(expected_content_types or []),
            "content_type": observed_content_type or None,
            "content_type_ok": content_type_ok,
            "config_body_withheld": protected and ok,
            "edge_contract": edge or None,
            "ok": ok, "error": entry.get("error"),
            "read_completed": entry.get("read_completed"),
            "read_phase": entry.get("read_phase"),
            "exception_type": entry.get("exception_type"),
            "bytes_received": entry.get("bytes_received"),
        }

    def verify_one(item: tuple[str, str]) -> dict[str, Any]:
        started = clock()
        deadline = started + timeout
        request_timeout = timeout
        attempts: list[dict[str, Any]] = []
        while True:
            row = verify_attempt(item, request_timeout)
            attempts.append({
                **{key: row[key] for key in (
                    "status", "http_sha256", "headers", "location", "ok", "error",
                    "read_completed", "read_phase", "exception_type", "bytes_received",
                )},
                "attempt": len(attempts) + 1,
                "timeout_seconds": request_timeout,
                "at_offset_seconds": round(max(0.0, clock() - started), 3),
                "decision": "verified" if row["ok"] else "rejected",
            })
            retryable = (
                row["error"] is not None and row["read_completed"] is False
                and row["http_sha256"] is None
                and row["exception_type"] in ASSET_TRANSIENT_EXCEPTIONS
                and row["location"] is None
                and str(row["headers"].get("content-encoding") or "identity").lower() == "identity"
                and (
                    (row["status"] is None and row["read_phase"] == "connect")
                    or (row["status"] == row["expected_status"] and row["content_type_ok"])
                )
            )
            if not retryable:
                break
            if len(attempts) == 2:
                attempts[-1]["decision"] = "transport_retry_exhausted"
                break
            remaining = deadline - clock()
            if remaining <= 0:
                attempts[-1]["decision"] = "transport_retry_deadline_exhausted"
                break
            attempts[-1]["decision"] = "retry_transport_failure"
            request_timeout = remaining
        return {**row, "attempts": attempts}

    with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as pool:
        rows = list(pool.map(verify_one, requests))
    # 2026-12-31: a release was rolled back because the CDN still held the old
    # copy of a stylesheet source that no page loads (pages load the
    # fingerprinted copy). An old edge copy is accepted only when no served
    # document names the file, the build published its fingerprinted copy AND the origin
    # already answers the exact bytes.
    release = str(inventory.get("release_sha") or "")
    for index, (item, row) in enumerate(zip(requests, rows)):
        request_path, rel = item
        if (
            row["ok"] or not release or Path(rel).suffix != ".css"
            or "?" in request_path or row["status"] != 200 or row["error"] is not None
            or row["location"] is not None or not row["content_type_ok"]
            or str((row["headers"] or {}).get("cf-cache-status") or "").upper() != "HIT"
            or not has_fingerprinted_copy(site, rel)
            or asset_named_by_site(site, rel)
        ):
            continue
        origin = verify_attempt((f"{request_path}?release={release}", rel), timeout)
        if origin["ok"]:
            rows[index] = {
                **row, "ok": True, "edge_stale_unreferenced": True,
                "origin_sha256": origin["http_sha256"],
            }
    failures = [row for row in rows if not row["ok"]]
    if failures:
        errors.append(f"public_non_html_response_failures:{len(failures)}")
    if not artifact or not host or not rows:
        errors.append("public_non_html_empty_selection")
    # Bytes integros nao provam politica integra: as duas coisas reprovam por
    # motivos diferentes e nenhuma substitui a outra.
    policy = verify_robots_policy(
        served_robots.get(EDGE_MANAGED_ROBOTS),
        published=EDGE_MANAGED_ROBOTS in host,
    )
    errors.extend(policy["errors"])
    if transition is not None:
        transition_rows = {row["path"]: row for row in rows if row["path"] in transition_files}
        compatibility["verified_files"] = sum(
            row.get("ok") and row.get("http_sha256") == transition_files.get(rel)
            for rel, row in transition_rows.items()
        )
        compatibility["total_bytes"] = sum(
            int(row.get("bytes") or 0) for row in transition_rows.values()
            if row.get("ok") and row.get("http_sha256") == transition_files.get(row["path"])
        )
        if set(transition_rows) != set(transition_files):
            compatibility["errors"].append("cache_transition_public_selection_incomplete")
        if compatibility["verified_files"] != compatibility["expected_files"]:
            compatibility["errors"].append("cache_transition_public_digest_mismatch")
        if compatibility["total_bytes"] != transition.get("total_bytes"):
            compatibility["errors"].append("cache_transition_public_total_bytes_mismatch")
        compatibility["ok"] = not compatibility["errors"]
        errors.extend(compatibility["errors"])
    return {
        "artifact_files": len(artifact), "server_files": len(host),
        "planned": len(requests), "executed": len(rows),
        "passed": len(rows) - len(failures), "failures": failures,
        "results": rows, "robots_policy": policy, "errors": errors, "ok": not errors,
        "cache_transition": compatibility,
        "runtime_documents": sorted(runtime_documents),
    }


def run_acceptance(
    *,
    site: Path,
    expected_sha: str,
    base: str,
    server_inventory: Path,
    server_overlay_manifest: Path | None,
    report_dir: Path,
    concurrency: int = 8,
    timeout: float = 20.0,
    identity_fetcher: Callable[[str, float], dict[str, Any]] = _fetch_public_json,
    html_fetcher=None,  # noqa: ANN001
    disposition_fetcher: Callable[
        [str, float], tuple[dict[str, Any], bytes | None]
    ] = _probe_first_hop,
    asset_fetcher: Callable | None = None,
    news_fetcher: Callable | None = None,
    run_mutations: bool = True,
    cache_deadline_seconds: float = CACHE_PROPAGATION_SECONDS,
    clock: Callable[[], float] = time.monotonic,
    sleeper: Callable[[float], None] = time.sleep,
) -> dict[str, Any]:
    errors: list[str] = []
    site = site.resolve()
    report_dir = report_dir.resolve()
    report_dir.mkdir(parents=True, exist_ok=True)
    if base.rstrip("/") != CANONICAL_BASE:
        errors.append("base_must_be_canonical_confenge_https")
    base = CANONICAL_BASE
    if not FULL_SHA.fullmatch(expected_sha):
        errors.append("expected_sha_invalid")
    if not site.is_dir() or site.name != "_site":
        errors.append("site_must_be_exact_artifact_directory")

    inventory, inventory_errors = load_served_inventory(server_inventory)
    errors.extend(inventory_errors)
    if inventory.get("release_sha") != expected_sha:
        errors.append("served_inventory_release_sha_mismatch")
    if (inventory.get("build_info") or {}).get("commit") != expected_sha:
        errors.append("served_inventory_build_sha_mismatch")
    inline_overlay = inventory.get("overlay") or {}
    overlay_payload = inline_overlay
    if server_overlay_manifest is not None:
        try:
            supplied_overlay = json.loads(
                server_overlay_manifest.read_text(encoding="utf-8")
            )
        except (OSError, json.JSONDecodeError) as exc:
            supplied_overlay = {}
            errors.append(f"server_overlay_manifest_invalid:{exc}")
        if supplied_overlay != inline_overlay:
            errors.append("served_inventory_overlay_mismatch")
        else:
            overlay_payload = supplied_overlay
    effective_overlay_manifest = report_dir / "server-overlay-manifest.json"
    _write_json(effective_overlay_manifest, overlay_payload)
    if overlay_payload.get("release_sha") != expected_sha:
        errors.append("server_overlay_release_sha_mismatch")

    try:
        artifact_build = json.loads(
            (site / ".well-known" / "build-info.json").read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        artifact_build = {}
        errors.append(f"artifact_build_info_invalid:{exc}")
    if artifact_build.get("commit") != expected_sha:
        errors.append("artifact_build_sha_mismatch")
    inventory_build = inventory.get("build_info") or {}
    for field in ("artifact_hash", "manifest_hash"):
        if inventory_build.get(field) != artifact_build.get(field):
            errors.append(f"served_inventory_build_{field}_mismatch")
    inventory_runtime = inventory.get("runtime_info") or {}
    if inventory_runtime.get("release_sha") != expected_sha:
        errors.append("served_inventory_runtime_sha_mismatch")
    if inventory_runtime.get("environment") != "production":
        errors.append("served_inventory_runtime_environment_mismatch")

    before, before_errors = _identity_snapshot(
        base,
        expected_sha,
        artifact_build,
        inventory_runtime,
        identity_fetcher,
        timeout,
    )
    errors.extend(f"before:{item}" for item in before_errors)
    _write_json(report_dir / "identity-before.json", before)

    derived_inventory = report_dir / "server-inventory-derived.txt"
    fetch_inventory = report_dir / "server-inventory-fetch.txt"
    hashes = inventory.get("html_sha256") or {}
    dispositions = inventory.get("http_dispositions") or {}
    news_proof = inventory.get("contract_news")
    news_html = {contract_news_runtime.HTML} if news_proof else set()
    derived_inventory.write_text(
        "".join(f"{rel}\n" for rel in sorted(hashes)), encoding="utf-8"
    )
    fetch_rels = sorted(
        rel
        for rel, disposition in dispositions.items()
        if disposition.get("status") != 410 and rel not in news_html
    )
    fetch_inventory.write_text(
        "".join(f"{rel}\n" for rel in fetch_rels), encoding="utf-8"
    )
    mirror = report_dir / "server-html-mirror"
    mirror_report_path = report_dir / "server-html-fetch.json"
    cache_started_at = clock()
    cache_deadline_at = cache_started_at + cache_deadline_seconds
    propagation_fetcher = CachePropagationFetcher(
        {rel: str(dispositions[rel]["sha256"]) for rel in fetch_rels},
        fetcher=html_fetcher or _fetch_one,
        deadline_seconds=cache_deadline_seconds,
        started_at=cache_started_at,
        deadline_at=cache_deadline_at,
        clock=clock,
        sleeper=sleeper,
    )
    try:
        kwargs: dict[str, Any] = {
            "concurrency": concurrency,
            "timeout": timeout,
            "fetcher": propagation_fetcher,
        }
        mirror_report = fetch_server_mirror(
            fetch_inventory, mirror, mirror_report_path, **kwargs
        )
    except ValueError as exc:
        mirror_report = {"ok": False, "responses": [], "errors": [str(exc)]}
        errors.append(f"server_html_fetch_setup_failed:{exc}")
        _write_json(mirror_report_path, mirror_report)
    if not mirror_report.get("ok"):
        errors.append("server_html_fetch_incomplete")
    news_report, news_bodies = contract_news_runtime.verify_public(
        news_proof, site=site, base=base, timeout=timeout,
        fetcher=news_fetcher or (lambda url, seconds: _probe_first_hop(url, seconds, limit=contract_news_runtime.MAX_RESPONSE)),
        deadline_at=cache_deadline_at, clock=clock, sleeper=sleeper,
    )
    news_path = report_dir / "contract-news-runtime.json"
    _write_json(news_path, news_report)
    if not news_report["ok"]:
        errors.append("contract_news_runtime_acceptance_failed")
    for rel in news_html:
        if rel in news_bodies:
            target = mirror / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(news_bodies[rel])
    propagation_path = report_dir / "cache-propagation-attempts.json"
    _write_json(
        propagation_path,
        {
            "schema": "confenge.public-html-cache-propagation/v1",
            "global_deadline_seconds": cache_deadline_seconds,
            "retryable_cf_cache_status": sorted(CACHE_TRANSIENT_STATES),
            "attempts": propagation_fetcher.attempts,
        },
    )

    http_rows: list[dict[str, Any]] = []
    responses = {
        str(row.get("path")): row
        for row in mirror_report.get("responses", [])
        if isinstance(row, dict)
    }
    for rel, physical_digest in sorted(hashes.items()):
        if rel in news_html:
            observed = next(row for row in news_report["responses"] if row["path"] == rel)
            expected = news_proof["documents"][rel]
            target = mirror / rel
            http_rows.append({
                "path": rel, "url": base + expected["request_path"], "status": observed["status"],
                "final_url": base + expected["request_path"], "title": _title(target) if target.is_file() else None,
                "content_type": observed["headers"].get("content-type"), "headers": observed["headers"],
                "bytes": len(news_bodies[rel]) if rel in news_bodies else None,
                "physical_sha256": physical_digest, "host_sha256": expected["sha256"],
                "http_sha256": observed["sha256"], "digest_matches": observed["ok"],
                "expected_first_hop_status": expected["status"], "expected_first_hop_location": None,
                "expected_final_status": expected["status"], "expected_effective_html_path": rel,
                "runtime_document": True, "first_hop": None,
                "error": observed["errors"] or None,
            })
            continue
        disposition = dispositions.get(rel) or {}
        expected_status = disposition.get("status")
        expected_location = disposition.get("location")
        expected_digest = disposition.get("sha256")
        effective_rel = str(disposition.get("effective_html_path") or "")
        request_url = base + str(disposition.get("request_path") or "")
        first_hop: dict[str, Any] | None = None
        row = responses.get(rel) or {}

        if expected_status in {301, 302, 410}:
            first_hop, first_body = disposition_fetcher(request_url, timeout)
            if first_hop.get("status") != expected_status:
                errors.append(f"http_first_hop_status_mismatch:{rel}")
            if first_hop.get("location") != expected_location:
                errors.append(f"http_first_hop_location_mismatch:{rel}")
            if first_hop.get("error"):
                errors.append(f"http_first_hop_fetch_failed:{rel}")
        else:
            first_body = None

        if expected_status == 410:
            actual_digest = first_hop.get("sha256") if first_hop else None
            target = mirror / rel
            digest_matches = (
                first_body is not None
                and actual_digest == expected_digest
                and "text/html"
                in str((first_hop or {}).get("content_type") or "").lower()
            )
            if first_body is not None:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(first_body)
            final_url = request_url
            actual_status = (first_hop or {}).get("status")
            content_type = (first_hop or {}).get("content_type")
            byte_count = len(first_body) if first_body is not None else None
            row_error = (first_hop or {}).get("error")
        else:
            actual_digest = row.get("sha256")
            target = mirror / rel
            expected_final_url = base + _request_path_for_html(effective_rel)
            final_url = row.get("final_url")
            actual_status = row.get("status")
            content_type = (row.get("headers") or {}).get("content-type")
            byte_count = row.get("bytes")
            row_error = row.get("error")
            digest_matches = (
                actual_status == disposition.get("final_status")
                and final_url == expected_final_url
                and actual_digest == expected_digest
                and target.is_file()
            )
            if actual_status != disposition.get("final_status"):
                errors.append(f"http_final_status_mismatch:{rel}")
            if final_url != expected_final_url:
                errors.append(f"http_final_url_mismatch:{rel}")

        if not digest_matches:
            errors.append(f"http_host_html_digest_mismatch:{rel}")
        response_headers = ((first_hop or {}) if expected_status == 410 else row).get("headers") or {}
        no_transform_required = any(
            fnmatchcase("/" + effective_rel, pattern)
            for pattern in HTML_SERVING_CACHE_OVERRIDES
        )
        no_transform_present = "no-transform" in cache_directives(
            str(response_headers.get("cache-control") or "")
        )
        if no_transform_required and not no_transform_present:
            errors.append(f"http_html_cache_no_transform_missing:{rel}")
        http_rows.append(
            {
                "path": rel,
                "url": request_url,
                "status": actual_status,
                "final_url": final_url,
                "title": _title(target) if target.is_file() else None,
                "content_type": content_type,
                "headers": response_headers,
                "no_transform_required": no_transform_required,
                "no_transform_present": no_transform_present,
                "bytes": byte_count,
                "physical_sha256": physical_digest,
                "expected_first_hop_status": expected_status,
                "expected_first_hop_location": expected_location,
                "expected_final_status": disposition.get("final_status"),
                "expected_effective_html_path": effective_rel,
                "host_sha256": expected_digest,
                "http_sha256": actual_digest,
                "digest_matches": digest_matches,
                "first_hop": first_hop,
                "error": row_error,
            }
        )

    contract_probes = verify_contract_probes(
        inventory.get("contract_probes") or {},
        base=base,
        fetcher=disposition_fetcher,
        concurrency=concurrency,
        timeout=timeout,
        started_at=cache_started_at,
        deadline_at=cache_deadline_at,
        clock=clock,
        sleeper=sleeper,
    )
    contract_probes_path = report_dir / "contract-probes.json"
    _write_json(contract_probes_path, contract_probes)
    if not contract_probes["ok"]:
        errors.append("withdrawn_contract_probes_failed")
    non_html_assets = verify_non_html_assets(
        site=site, inventory=inventory, overlay=overlay_payload, base=base,
        fetcher=asset_fetcher, concurrency=concurrency, timeout=timeout, clock=clock,
    )
    assets_path = report_dir / "non-html-assets.json"
    _write_json(assets_path, non_html_assets)
    if not non_html_assets["ok"]:
        errors.append("public_non_html_acceptance_failed")

    manifest = site.parent / "seo" / "PUBLIC-ARTIFACT-MANIFEST.json"
    try:
        mutations = run_mutation_contracts() if run_mutations else []
        surface = coverage_report(
            site,
            manifest,
            server_inventory=derived_inventory,
            server_mirror=mirror,
            server_overlay_manifest=effective_overlay_manifest,
        )
    except (AssertionError, ValueError) as exc:
        mutations = []
        surface = {"ok": False, "errors": [f"coverage_execution_failed:{exc}"]}
    _write_json(report_dir / "public-surface-coverage.json", surface)
    if not surface.get("ok"):
        errors.append("public_surface_coverage_failed")

    after, after_errors = _identity_snapshot(
        base,
        expected_sha,
        artifact_build,
        inventory_runtime,
        identity_fetcher,
        timeout,
    )
    errors.extend(f"after:{item}" for item in after_errors)
    _write_json(report_dir / "identity-after.json", after)
    before_build = ((before.get("build") or {}).get("payload") or {}).get("commit")
    after_build = ((after.get("build") or {}).get("payload") or {}).get("commit")
    before_runtime = ((before.get("runtime") or {}).get("payload") or {}).get("release_sha")
    after_runtime = ((after.get("runtime") or {}).get("payload") or {}).get("release_sha")
    if (before_build, before_runtime) != (after_build, after_runtime):
        errors.append("public_identity_changed_during_acceptance")

    report = {
        "schema": REPORT_SCHEMA,
        "ok": not errors,
        "expected_sha": expected_sha,
        "base": base,
        "site": str(site),
        "server_inventory": str(server_inventory.resolve()),
        "server_overlay_manifest": str(effective_overlay_manifest),
        "server_overlay_manifest_input": (
            str(server_overlay_manifest.resolve()) if server_overlay_manifest else None
        ),
        "artifact_manifest": str(manifest),
        "server_html_expected": len(hashes),
        "server_html_fetched": sum(
            1
            for row in http_rows
            if row["digest_matches"]
            and (
                row["status"] == row["expected_first_hop_status"]
                or (
                    row["expected_first_hop_status"] in {301, 302}
                    and row["status"] == row["expected_final_status"]
                    and (row["first_hop"] or {}).get("status")
                    == row["expected_first_hop_status"]
                )
            )
        ),
        "server_html_digest_matched": sum(1 for row in http_rows if row["digest_matches"]),
        "http_responses": http_rows,
        "contract_news_runtime": news_report,
        "static_html_expected": len(hashes) - len(news_html),
        "runtime_html_expected": len(news_html),
        "contract_probes": {
            "planned": contract_probes["planned"],
            "executed": contract_probes["executed"],
            "passed": contract_probes["passed"],
            "failures": len(contract_probes["failures"]),
            "ok": contract_probes["ok"],
        },
        "non_html_assets": {key: non_html_assets[key] for key in (
            "artifact_files", "server_files", "planned", "executed", "passed", "errors", "ok"
        )},
        "cache_propagation_attempts": propagation_fetcher.attempts,
        "identity_before": before,
        "identity_after": after,
        "mutation_contracts_passed": mutations,
        "coverage": surface,
        "errors": errors,
        "evidence_files": {
            "identity_before": str(report_dir / "identity-before.json"),
            "identity_after": str(report_dir / "identity-after.json"),
            "derived_inventory": str(derived_inventory),
            "fetch_inventory": str(fetch_inventory),
            "overlay_manifest": str(effective_overlay_manifest),
            "fetch": str(mirror_report_path),
            "cache_propagation": str(propagation_path),
            "contract_probes": str(contract_probes_path),
            "non_html_assets": str(assets_path),
            "contract_news_runtime": str(news_path),
            "mirror": str(mirror),
            "coverage": str(report_dir / "public-surface-coverage.json"),
        },
    }
    _write_json(report_dir / "acceptance.json", report)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site", type=Path, required=True)
    parser.add_argument("--expected-sha", required=True)
    parser.add_argument("--base", required=True)
    parser.add_argument("--server-inventory", type=Path, required=True)
    parser.add_argument("--server-overlay-manifest", type=Path)
    parser.add_argument("--report-dir", type=Path, required=True)
    parser.add_argument("--concurrency", type=int, default=8)
    parser.add_argument("--timeout", type=float, default=20.0)
    args = parser.parse_args()
    report = run_acceptance(
        site=args.site,
        expected_sha=args.expected_sha,
        base=args.base,
        server_inventory=args.server_inventory,
        server_overlay_manifest=args.server_overlay_manifest,
        report_dir=args.report_dir,
        concurrency=args.concurrency,
        timeout=args.timeout,
    )
    print(
        json.dumps(
            {
                "ok": report["ok"],
                "expected_sha": report["expected_sha"],
                "server_html_expected": report["server_html_expected"],
                "server_html_fetched": report["server_html_fetched"],
                "server_html_digest_matched": report["server_html_digest_matched"],
                "errors": report["errors"],
                "report": str(args.report_dir / "acceptance.json"),
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
