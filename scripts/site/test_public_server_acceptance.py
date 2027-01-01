from __future__ import annotations

import hashlib
import http.client
import io
import json
import os
import re
import sys
import urllib.error
from email.message import Message
from pathlib import Path
from types import SimpleNamespace

import pytest

import scripts.site.public_server_acceptance as acceptance
from scripts.site.public_server_acceptance import (
    CANONICAL_BASE,
    CachePropagationFetcher,
    run_acceptance,
)

SHA = "a" * 40
ARTIFACT_HASH = "b" * 64
MANIFEST_HASH = "c" * 64
BUNDLE_HASH = "d" * 64
HOME = b"<html><head><title>CONFENGE</title></head><body><main><h1>Engenharia</h1></main></body></html>"


@pytest.mark.parametrize("mode,expected_error", [
    ("complete", None),
    ("empty", "first_hop_empty_410_body"),
    ("short", "first_hop_content_length_mismatch"),
    ("oserror", "first_hop_read_failed:OSError"),
    ("incomplete", "first_hop_read_failed:IncompleteRead"),
    ("protocol", "first_hop_read_failed:BadStatusLine"),
])
def test_first_hop_preserves_error_body_failures(monkeypatch, mode, expected_error):
    headers = Message()
    headers["Content-Type"] = "text/html"
    body = b"" if mode == "empty" else HOME
    headers["Content-Length"] = str(len(body) + (1 if mode == "short" else 0))
    failure = urllib.error.HTTPError(CANONICAL_BASE + "/retirada", 410, "Gone", headers, io.BytesIO(body))
    if mode in {"oserror", "incomplete", "protocol"}:
        def broken_read(_limit):
            if mode == "incomplete":
                raise http.client.IncompleteRead(HOME[:7], len(HOME) - 7)
            if mode == "protocol":
                raise http.client.BadStatusLine("truncated status line")
            raise OSError("controlled body read failure")
        failure.read = broken_read
    def open_failure(*_args, **_kwargs):
        raise failure
    monkeypatch.setattr(acceptance.urllib.request, "build_opener", lambda *_: SimpleNamespace(open=open_failure))
    entry, received = acceptance._probe_first_hop(CANONICAL_BASE + "/retirada", 1)
    assert entry["status"] == 410
    assert entry["headers"]["content-length"] == headers["Content-Length"]
    if expected_error:
        assert entry["error"].startswith(expected_error)
        assert received is None
    else:
        assert entry["error"] is None
        assert received == HOME
        assert entry["sha256"] == hashlib.sha256(HOME).hexdigest()
    if mode == "incomplete":
        assert entry["bytes_received"] == 7
        assert entry["read_completed"] is False
        assert entry["exception_type"] == "IncompleteRead"
        assert entry["sha256"] is None
    if mode in {"oserror", "protocol"}:
        # Read never finished: NOT VERIFIED, never reported as an empty body.
        assert entry["sha256"] is None
        assert entry["bytes_received"] == 0
        assert entry["read_completed"] is False
        assert entry["read_phase"] == "body_read"
    if mode == "empty":
        # Confirmed empty body: the digest of zero bytes exists and still fails.
        assert entry["sha256"] == hashlib.sha256(b"").hexdigest()
        assert entry["bytes_received"] == 0
        assert entry["read_completed"] is True
    if mode == "short":
        assert entry["read_completed"] is True
        assert entry["declared_length"] == len(HOME) + 1
        assert entry["bytes_received"] == len(HOME)


def test_successful_response_read_failure_is_not_verified(monkeypatch):
    """A read exception on a non-error response must not digest zero bytes."""
    headers = Message()
    headers["Content-Type"] = "text/html"

    def broken_read(_limit):
        raise OSError("controlled body read failure")

    class _Response:
        status = 200

        def __init__(self) -> None:
            self.headers = headers

        def read(self, limit):
            return broken_read(limit)

        def __enter__(self):
            return self

        def __exit__(self, *_exc):
            return False

    response = _Response()
    monkeypatch.setattr(
        acceptance.urllib.request,
        "build_opener",
        lambda *_: SimpleNamespace(open=lambda *_a, **_k: response),
    )
    entry, received = acceptance._probe_first_hop(CANONICAL_BASE + "/", 1)
    assert received is None
    assert entry["status"] == 200
    assert entry["sha256"] is None
    assert entry["read_completed"] is False
    assert entry["bytes_received"] == 0
    assert entry["exception_type"] == "OSError"
    assert entry["error"].startswith("first_hop_read_failed:OSError")


def test_connection_failure_records_phase_and_no_digest(monkeypatch):
    def open_failure(*_args, **_kwargs):
        raise urllib.error.URLError("connection refused")

    monkeypatch.setattr(
        acceptance.urllib.request, "build_opener", lambda *_: SimpleNamespace(open=open_failure)
    )
    entry, received = acceptance._probe_first_hop(CANONICAL_BASE + "/", 1)
    assert received is None
    assert entry["status"] is None
    assert entry["sha256"] is None
    assert entry["read_completed"] is False
    assert entry["read_phase"] == "connect"
    assert entry["error"].startswith("first_hop_transport_failed:URLError")


@pytest.mark.parametrize("mutation", ["exact", "corrupt", "oversized"])
def test_large_packaged_asset_requires_exact_served_bytes(tmp_path, monkeypatch, mutation):
    rel = "model.wasm"
    content = b"x" * (acceptance.FIRST_HOP_LIMIT + 1)
    expected = hashlib.sha256(content).hexdigest()
    (tmp_path / rel).write_bytes(content)
    served = {"exact": content, "corrupt": content[:-1] + b"y", "oversized": content + b"y"}[mutation]

    class Response(io.BytesIO):
        status = 200
        headers = {"Content-Length": str(len(served)), "Content-Type": "application/wasm"}

    opener = SimpleNamespace(open=lambda *_, **_kw: Response(served))
    monkeypatch.setattr(acceptance.urllib.request, "build_opener", lambda *_: opener)
    report = acceptance.verify_non_html_assets(
        site=tmp_path, inventory={"non_html_sha256": {rel: expected}}, overlay={},
        base=CANONICAL_BASE, fetcher=None, concurrency=1, timeout=1,
    )
    row, = report["results"]
    assert row["ok"] is (mutation == "exact")
    if mutation == "oversized":
        assert row["error"] == "first_hop_body_too_large"
    else:
        assert row["http_sha256"] == hashlib.sha256(served).hexdigest()
    assert acceptance._probe_first_hop(CANONICAL_BASE + "/unlisted", 1)[0]["error"] == "first_hop_body_too_large"


@pytest.mark.parametrize("outcome", ["recovered", "reset_again", "deadline_exhausted"])
def test_asset_connection_reset_has_one_retry_within_original_timeout(tmp_path, monkeypatch, outcome):
    rel = "rede-de-agua.jpg"
    body = b"exact packaged image bytes"
    expected = hashlib.sha256(body).hexdigest()
    (tmp_path / rel).write_bytes(body)
    now = [100.0]
    timeouts = []

    class Response(io.BytesIO):
        status = 200
        headers = {"Content-Length": str(len(body)), "Content-Type": "image/jpeg"}

        def read(self, limit):
            now[0] += 1.0 if outcome == "deadline_exhausted" else 0.25
            if len(timeouts) == 1 or outcome == "reset_again":
                raise ConnectionResetError("connection reset during asset body read")
            return super().read(limit)

    def open_response(_request, timeout):
        timeouts.append(timeout)
        return Response(body)

    monkeypatch.setattr(
        acceptance.urllib.request, "build_opener", lambda *_: SimpleNamespace(open=open_response),
    )
    report = acceptance.verify_non_html_assets(
        site=tmp_path, inventory={"non_html_sha256": {rel: expected}}, overlay={},
        base=CANONICAL_BASE, fetcher=None, concurrency=1, timeout=1,
        clock=lambda: now[0],
    )
    row, = report["results"]
    assert report["planned"] == report["executed"] == 1
    assert report["ok"] is (outcome == "recovered")
    first = row["attempts"][0]
    assert first["status"] == 200
    assert first["http_sha256"] is None
    assert first["exception_type"] == "ConnectionResetError"
    assert first["read_phase"] == "body_read"
    assert first["bytes_received"] == 0
    assert first["error"].startswith("first_hop_read_failed:ConnectionResetError:")
    if outcome == "deadline_exhausted":
        assert timeouts == [1]
        assert len(row["attempts"]) == 1
        assert first["decision"] == "transport_retry_deadline_exhausted"
    else:
        assert timeouts == [1, 0.75]
        assert len(row["attempts"]) == 2
        assert first["decision"] == "retry_transport_failure"
        last = row["attempts"][1]
        assert last["decision"] == ("verified" if outcome == "recovered" else "transport_retry_exhausted")
        assert last["http_sha256"] == (expected if outcome == "recovered" else None)


@pytest.mark.parametrize("mutation", [
    "http_status", "content_type", "digest", "content_length", "content_encoding", "redirect",
    "reset_wrong_http_status", "reset_wrong_content_type", "unclassified_read_error",
])
def test_asset_conclusive_failure_or_unclassified_error_is_never_retried(tmp_path, monkeypatch, mutation):
    rel = "script.mjs"
    body = b"export const valid = true;"
    expected = hashlib.sha256(body).hexdigest()
    (tmp_path / rel).write_bytes(body)
    served = b"different bytes" if mutation == "digest" else body
    headers = {"Content-Length": str(len(served)), "Content-Type": "application/javascript"}
    status = 503 if mutation in {"http_status", "reset_wrong_http_status"} else 200
    if mutation in {"content_type", "reset_wrong_content_type"}:
        headers["Content-Type"] = "text/html"
    if mutation == "content_length":
        headers["Content-Length"] = str(len(served) + 1)
    if mutation == "content_encoding":
        headers["Content-Encoding"] = "gzip"
    if mutation == "redirect":
        headers["Location"] = "/somewhere-else"
    calls = []

    class Response(io.BytesIO):
        def read(self, limit):
            if mutation.startswith("reset_"):
                raise ConnectionResetError("read failed after invalid response headers")
            if mutation == "unclassified_read_error":
                raise OSError("not classified as a transient interruption")
            return super().read(limit)

    def open_response(_request, timeout):
        calls.append(timeout)
        response = Response(served)
        response.status, response.headers = status, headers
        return response

    monkeypatch.setattr(
        acceptance.urllib.request, "build_opener", lambda *_: SimpleNamespace(open=open_response),
    )
    report = acceptance.verify_non_html_assets(
        site=tmp_path, inventory={"non_html_sha256": {rel: expected}}, overlay={},
        base=CANONICAL_BASE, fetcher=None, concurrency=1, timeout=1,
    )
    assert not report["ok"]
    row, = report["failures"]
    assert len(calls) == len(row["attempts"]) == 1
    assert row["attempts"][0]["decision"] == "rejected"


def test_empty_redirect_body_remains_legitimate():
    response = SimpleNamespace(read=lambda _limit: b"", headers={"Content-Length": "0"})
    record = acceptance._read_first_hop_body(response, 301)
    assert record["body"] == b""
    assert record["error"] is None
    assert record["read_completed"] is True
    assert record["bytes_read"] == 0


def test_missing_content_length_alone_does_not_prove_truncation():
    response = SimpleNamespace(read=lambda _limit: HOME, headers={})
    record = acceptance._read_first_hop_body(response, 410)
    assert record["error"] is None
    assert record["read_completed"] is True
    assert record["declared_length"] is None
    assert record["bytes_read"] == len(HOME)


def _fixture(tmp_path: Path, html: dict[str, bytes] | None = None) -> dict:
    html = html or {"index.html": HOME}
    site = tmp_path / "candidate" / "_site"
    (site / ".well-known").mkdir(parents=True)
    (site / ".well-known" / "build-info.json").write_text(
        json.dumps(
            {
                "commit": SHA,
                "environment": "production",
                "artifact_hash": ARTIFACT_HASH,
                "manifest_hash": MANIFEST_HASH,
            }
        ),
        encoding="utf-8",
    )
    for rel, body in html.items():
        target = site / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(body)
    manifest = site.parent / "seo" / "PUBLIC-ARTIFACT-MANIFEST.json"
    manifest.parent.mkdir()
    routes = [
        acceptance._request_path_for_html(rel)
        for rel in html
        if rel == "index.html" or rel.endswith("/index.html")
    ]
    manifest.write_text(
        json.dumps({"html_route_count": len(routes), "html_routes": routes}),
        encoding="utf-8",
    )
    overlay = {
        "schema": "confenge.live-intelligence-overlay/v1",
        "release_sha": SHA,
        "routes": [],
        "removed_html_paths": [],
        "static_html_paths": [],
        "static_html_sha256": {},
    }
    overlay_path = tmp_path / "overlay.json"
    overlay_path.write_text(json.dumps(overlay), encoding="utf-8")
    inventory_path = tmp_path / "server-inventory.json"
    hashes = {rel: hashlib.sha256(body).hexdigest() for rel, body in html.items()}
    inventory_path.write_text(
        json.dumps(
            {
                "schema": "confenge.served-html-inventory/v1",
                "release_sha": SHA,
                "html_sha256": hashes,
                "non_html_sha256": {
                    path.relative_to(site).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                    for path in site.rglob("*") if path.is_file() and path.suffix != ".html"
                },
                "http_dispositions": {
                    rel: {
                        "request_path": acceptance._request_path_for_html(rel),
                        "status": 200,
                        "location": None,
                        "final_status": 200,
                        "effective_html_path": rel,
                        "sha256": digest,
                    }
                    for rel, digest in hashes.items()
                },
                "contract_probes": {},
                "overlay": overlay,
                "build_info": {
                    "commit": SHA,
                    "environment": "production",
                    "artifact_hash": ARTIFACT_HASH,
                    "manifest_hash": MANIFEST_HASH,
                },
                "runtime_info": {
                    "release_sha": SHA,
                    "environment": "production",
                    "public_artifact_hash": ARTIFACT_HASH,
                    "release_bundle_hash": BUNDLE_HASH,
                    "host_architecture_version": acceptance.EXPECTED_HOST_ARCHITECTURE_VERSION,
                    "storage_backend": acceptance.EXPECTED_STORAGE_BACKEND,
                },
            }
        ),
        encoding="utf-8",
    )
    return {
        "site": site,
        "overlay": overlay_path,
        "inventory": inventory_path,
        "html": html,
    }


def _cache_transition_inventory(fixture: dict, *, rel: str = "assets/css/home.abcdef12.css") -> dict:
    """Add one controller-shaped, immutable compatibility asset to a fixture."""
    body = b".compat{display:block}"
    target = fixture["site"] / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(body)
    payload = json.loads(fixture["inventory"].read_text(encoding="utf-8"))
    digest = hashlib.sha256(body).hexdigest()
    payload["non_html_sha256"][rel] = digest
    payload["cache_transition"] = {
        "schema": "confenge.cache-transition-assets/v1", "state": "READY",
        "release_sha": SHA, "predecessor_sha": "e" * 40,
        "predecessor_artifact_sha256": "f" * 64,
        "files": {"_site/" + rel: digest}, "total_bytes": len(body),
    }
    fixture["inventory"].write_text(json.dumps(payload), encoding="utf-8")
    return payload


def test_cache_transition_is_strictly_bound_to_inventory_and_local_bytes(tmp_path):
    fixture = _fixture(tmp_path)
    _cache_transition_inventory(fixture)
    (fixture["site"] / "assets/css/home.abcdef12.css").unlink()
    inventory, errors = acceptance.load_served_inventory(fixture["inventory"])
    assert not errors
    assert inventory["cache_transition"]["files"] == {
        "assets/css/home.abcdef12.css": hashlib.sha256(b".compat{display:block}").hexdigest()
    }
    served = b".compat{display:block}"
    def fetch(url, _timeout):
        body = served if url.endswith("/assets/css/home.abcdef12.css") else b""
        return ({"status": 200, "location": None, "headers": {"content-encoding": "identity"}, "sha256": hashlib.sha256(body).hexdigest(), "error": None}, body)
    report = acceptance.verify_non_html_assets(
        site=fixture["site"], inventory=inventory, overlay=inventory["overlay"],
        base=CANONICAL_BASE, fetcher=fetch, concurrency=1, timeout=1,
    )
    # The asset is absent from the candidate artifact but present and exact on
    # the public host: it is a narrowly audited compatibility exception.
    assert report["cache_transition"]["ok"] is True
    assert report["cache_transition"]["verified_files"] == 1


@pytest.mark.parametrize("mutation", ["preparing", "traversal", "unlisted", "tamper"])
def test_cache_transition_rejects_any_non_exact_exception(tmp_path, mutation):
    fixture = _fixture(tmp_path)
    payload = _cache_transition_inventory(fixture)
    transition = payload["cache_transition"]
    if mutation == "preparing":
        transition["state"] = "PREPARING"
    elif mutation == "traversal":
        digest = next(iter(transition["files"].values()))
        transition["files"] = {"_site/assets/css/../escape.abcdef12.css": digest}
    elif mutation == "unlisted":
        transition["files"]["_site/assets/css/other.abcdef12.css"] = "0" * 64
    else:
        payload["cache_transition"]["files"]["_site/assets/css/home.abcdef12.css"] = "0" * 64
        payload["non_html_sha256"]["assets/css/home.abcdef12.css"] = "0" * 64
    fixture["inventory"].write_text(json.dumps(payload), encoding="utf-8")
    inventory, errors = acceptance.load_served_inventory(fixture["inventory"])
    if mutation != "tamper":
        assert any("cache_transition" in error for error in errors)
    else:
        assert not errors
        def stale_fetch(url, _timeout):
            body = b".compat{display:block}" if url.endswith("/assets/css/home.abcdef12.css") else b""
            return ({"status": 200, "location": None, "headers": {"content-encoding": "identity"}, "sha256": hashlib.sha256(body).hexdigest(), "error": None}, body)
        report = acceptance.verify_non_html_assets(
            site=fixture["site"], inventory=inventory, overlay=inventory["overlay"],
            base=CANONICAL_BASE, fetcher=stale_fetch, concurrency=1, timeout=1,
        )
        assert "cache_transition_public_digest_mismatch" in report["errors"]


def test_cache_transition_cannot_overlap_candidate_asset(tmp_path):
    fixture = _fixture(tmp_path)
    _cache_transition_inventory(fixture)  # deliberately remains in candidate _site
    inventory, errors = acceptance.load_served_inventory(fixture["inventory"])
    assert not errors
    body = b".compat{display:block}"
    def fetch(url, _timeout):
        response = body if url.endswith("/assets/css/home.abcdef12.css") else b""
        return ({"status": 200, "location": None, "headers": {"content-encoding": "identity"}, "sha256": hashlib.sha256(response).hexdigest(), "error": None}, response)
    report = acceptance.verify_non_html_assets(
        site=fixture["site"], inventory=inventory, overlay=inventory["overlay"],
        base=CANONICAL_BASE, fetcher=fetch, concurrency=1, timeout=1,
    )
    assert "cache_transition_candidate_overlap:assets/css/home.abcdef12.css" in report["errors"]


def _identity_fetcher(
    commit: str = SHA,
    *,
    build_overrides: dict | None = None,
    build_headers: dict | None = None,
    runtime_overrides: dict | None = None,
    runtime_headers: dict | None = None,
):
    def fetch(url: str, _timeout: float) -> dict:
        if url.endswith("build-info.json"):
            payload = {
                "commit": commit,
                "environment": "production",
                "artifact_hash": ARTIFACT_HASH,
                "manifest_hash": MANIFEST_HASH,
                **(build_overrides or {}),
            }
            headers = {
                "server": acceptance.EXPECTED_SERVER_HEADER,
                "x-confenge-host-architecture-version": acceptance.EXPECTED_HOST_ARCHITECTURE_VERSION,
                **(build_headers or {}),
            }
        else:
            payload = {
                "release_sha": commit,
                "environment": "production",
                "public_artifact_hash": ARTIFACT_HASH,
                "release_bundle_hash": BUNDLE_HASH,
                "host_architecture_version": acceptance.EXPECTED_HOST_ARCHITECTURE_VERSION,
                "storage_backend": acceptance.EXPECTED_STORAGE_BACKEND,
                **(runtime_overrides or {}),
            }
            headers = {
                "server": acceptance.EXPECTED_SERVER_HEADER,
                "x-confenge-host-architecture-version": acceptance.EXPECTED_HOST_ARCHITECTURE_VERSION,
                **(runtime_headers or {}),
            }
        return {
            "ok": True,
            "url": url,
            "final_url": url,
            "status": 200,
            "content_type": "application/json",
            "sha256": hashlib.sha256(json.dumps(payload).encode()).hexdigest(),
            "payload": payload,
            "headers": headers,
            "error": None,
        }

    return fetch


def _html_fetcher(
    bodies: dict[str, bytes],
    *,
    fail: set[str] | None = None,
    effective: dict[str, str] | None = None,
):
    fail = fail or set()
    effective = effective or {}

    def fetch(rel: str, _timeout: float):
        url = CANONICAL_BASE + acceptance._request_path_for_html(rel)
        if rel in fail:
            return ({
                "path": rel,
                "url": url,
                "status": 503,
                "final_url": url,
                "sha256": None,
                "bytes": None,
                "headers": {},
                "error": "unexpected_http_status:503",
            }, None)
        final_rel = effective.get(rel, rel)
        body = bodies[final_rel]
        final_url = CANONICAL_BASE + acceptance._request_path_for_html(final_rel)
        return ({
            "path": rel,
            "url": url,
            "status": 200,
            "final_url": final_url,
            "sha256": hashlib.sha256(body).hexdigest(),
            "bytes": len(body),
            "headers": {"content-type": "text/html; charset=utf-8"},
            "error": None,
        }, body)

    return fetch


class _FakeTime:
    def __init__(self):
        self.now = 0.0
        self.sleeps = []

    def clock(self):
        return self.now

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        self.now += seconds


def _cached_entry(rel: str, body: bytes, state: str, age: str = "0"):
    return ({
        "path": rel,
        "url": f"{CANONICAL_BASE}/{rel}",
        "status": 200,
        "final_url": f"{CANONICAL_BASE}/{rel}",
        "sha256": hashlib.sha256(body).hexdigest(),
        "bytes": len(body),
        "headers": {
            "content-type": "text/html; charset=utf-8",
            "cf-cache-status": state,
            "age": age,
        },
        "error": None,
    }, body)


def _asset_fetcher(fixture: dict):
    def fetch(url, _timeout):
        rel = acceptance.urllib.parse.unquote(acceptance.urllib.parse.urlsplit(url).path).lstrip("/")
        protected = rel in acceptance.NONPUBLIC_CONFIG_FILES
        path = fixture["site"] / ("404.html" if protected else rel)
        body = path.read_bytes()
        return _probe_entry(url, 404 if protected else 200, body)
    return fetch


def _run(tmp_path: Path, fixture: dict, **kwargs):
    return run_acceptance(
        site=fixture["site"],
        expected_sha=SHA,
        base=CANONICAL_BASE,
        server_inventory=fixture["inventory"],
        server_overlay_manifest=kwargs.get("server_overlay_manifest", fixture["overlay"]),
        report_dir=tmp_path / "report",
        identity_fetcher=kwargs.get("identity_fetcher", _identity_fetcher()),
        html_fetcher=kwargs.get("html_fetcher", _html_fetcher(fixture["html"])),
        disposition_fetcher=kwargs.get(
            "disposition_fetcher", acceptance._probe_first_hop
        ),
        asset_fetcher=kwargs.get("asset_fetcher", _asset_fetcher(fixture)),
        run_mutations=kwargs.get("run_mutations", False),
        cache_deadline_seconds=kwargs.get(
            "cache_deadline_seconds", acceptance.CACHE_PROPAGATION_SECONDS
        ),
        clock=kwargs.get("clock", acceptance.time.monotonic),
        sleeper=kwargs.get("sleeper", acceptance.time.sleep),
    )


@pytest.mark.parametrize("cache_control,accepted", [
    ("public, max-age=3600, must-revalidate, no-transform", True),
    ("public, max-age=3600, must-revalidate", False),
    ("public, x-no-transform", False),
    ("", False),
])
@pytest.mark.parametrize("rel", [
    "assets/data-desk/valor-tipico-contratos-pavimentacao-sc/v1/index.html",
    "bim/web/visualizador.html",
    "bim/fotogrametria/index.html",
])
def test_public_html_override_requires_actual_no_transform_header(tmp_path, cache_control, accepted, rel):
    fixture = _fixture(tmp_path, {"index.html": HOME, rel: HOME})
    delegate = _html_fetcher(fixture["html"])
    def fetch(path, timeout):
        entry, body = delegate(path, timeout)
        if path == rel:
            entry["headers"]["cache-control"] = cache_control
        return entry, body
    report = _run(tmp_path, fixture, html_fetcher=fetch)
    assert report["ok"] is accepted, report["errors"]
    if not accepted:
        assert f"http_html_cache_no_transform_missing:{rel}" in report["errors"]


def test_scoped_package_licenses_are_valid_inventory_paths(tmp_path):
    inventory = _fixture(tmp_path)["inventory"]
    payload = json.loads(inventory.read_text())
    digest = hashlib.sha256(b"license").hexdigest()
    valid = "bim/web/avisos/bim/@ifc-lite_wasm-12.2.0/LICENSE"
    traversal = "bim/@scope/../outside.txt"
    authority = "//other.example/@scope/file"
    payload["non_html_sha256"].update(dict.fromkeys([valid, traversal, authority], digest))
    inventory.write_text(json.dumps(payload))

    verified, errors = acceptance.load_served_inventory(inventory)
    assert verified["non_html_sha256"][valid] == digest
    assert set(errors) == {
        f"served_inventory_non_html_entry_invalid:{traversal}",
        f"served_inventory_non_html_entry_invalid:{authority}",
    }


def test_accepts_complete_exact_server_inventory(tmp_path):
    fixture = _fixture(tmp_path)
    report = _run(
        tmp_path,
        fixture,
        server_overlay_manifest=None,
        run_mutations=True,
    )
    assert report["ok"] is True, report["errors"]
    assert report["server_html_expected"] == 1
    assert report["server_html_fetched"] == 1
    assert report["server_html_digest_matched"] == 1
    assert report["http_responses"][0]["title"] == "CONFENGE"
    assert report["http_responses"][0]["content_type"].startswith("text/html")
    assert report["identity_before"]["build"]["payload"]["artifact_hash"] == ARTIFACT_HASH
    assert report["identity_before"]["build"]["payload"]["manifest_hash"] == MANIFEST_HASH
    assert report["identity_before"]["runtime"]["payload"]["release_bundle_hash"] == BUNDLE_HASH
    assert report["identity_before"]["runtime"]["headers"] == {
        "server": "cloudflare",
        "x-confenge-host-architecture-version": "confenge-nginx-node/v2",
    }
    assert report["mutation_contracts_passed"]
    assert (tmp_path / "report" / "acceptance.json").is_file()


@pytest.mark.parametrize("leak", [None, "direct", "query", "encoded", "empty"])
def test_public_control_files_are_denied_in_every_probed_variant(tmp_path, leak):
    fixture, not_found = _fixture_with_contract_probe(tmp_path)
    payload = json.loads(fixture["inventory"].read_text())
    payload["contract_probes"] = {}
    for rel in acceptance.NONPUBLIC_CONFIG_FILES:
        body = b"PRIVATE PUBLICATION CONTROL"
        (fixture["site"] / rel).write_bytes(body)
        payload["non_html_sha256"][rel] = hashlib.sha256(body).hexdigest()
    fixture["inventory"].write_text(json.dumps(payload))
    delegate = _asset_fetcher(fixture)
    def fetch(url, timeout):
        entry, body = delegate(url, timeout)
        config = "headers" in url or "redirects" in url
        leaking = config and (
            leak == "direct" or (leak == "query" and "?" in url)
            or (leak == "encoded" and "%5F" in url)
        )
        if leaking:
            return _probe_entry(url, 200, b"PRIVATE PUBLICATION CONTROL")
        if config and leak == "empty":
            return _probe_entry(url, 404, b"")
        return entry, body
    report = _run(tmp_path, fixture, asset_fetcher=fetch)
    assert report["ok"] is (leak is None), report["errors"]
    assert report["non_html_assets"]["planned"] == 7
    assert report["non_html_assets"]["executed"] == 7
    if leak is not None:
        assert "public_non_html_acceptance_failed" in report["errors"]


@pytest.mark.parametrize("mutation", ["missing", "unlisted", "changed", "empty"])
def test_non_html_inventory_reconciliation_fails_closed(tmp_path, mutation):
    fixture = _fixture(tmp_path)
    inventory = json.loads(fixture["inventory"].read_text())
    if mutation == "missing":
        (fixture["site"] / "citation.csv").write_bytes(b"public,data\n")
    elif mutation == "empty":
        inventory["non_html_sha256"] = {}
    elif mutation == "unlisted":
        inventory["non_html_sha256"]["new-download.csv"] = "f" * 64
    else:
        inventory["non_html_sha256"][".well-known/build-info.json"] = "f" * 64
    fixture["inventory"].write_text(json.dumps(inventory))
    def fetch(url, timeout):
        if url.endswith("new-download.csv"):
            return _probe_entry(url, 200, b"unexpected download")
        return _asset_fetcher(fixture)(url, timeout)
    report = _run(tmp_path, fixture, asset_fetcher=fetch)
    assert not report["ok"]
    assert "public_non_html_acceptance_failed" in report["errors"]


_MANAGED = (
    b"# As a condition of accessing this website...\n\n"
    b"# BEGIN Cloudflare Managed content\n\n"
    b"User-agent: *\nContent-Signal: search=yes,ai-train=no,use=reference\nAllow: /\n\n"
    b"User-agent: GPTBot\nDisallow: /\n\n"
    b"# END Cloudflare Managed Content"
)
_ROBOTS = b"User-agent: *\nAllow: /\n\nSitemap: https://confenge.com.br/sitemap-index.xml\n"


def test_robots_accepts_only_the_marked_edge_block_around_exact_origin_bytes():
    """O Cloudflare Managed robots.txt antepoe um bloco; o resto tem de ser exato."""
    ok, info = acceptance.robots_edge_contract(_ROBOTS, _ROBOTS)
    assert ok and info["edge_managed"] is False and info["managed_prefix_bytes"] == 0

    ok, info = acceptance.robots_edge_contract(_MANAGED + b"\n\n" + _ROBOTS, _ROBOTS)
    assert ok, info
    assert info["edge_managed"] is True and info["separator_bytes"] == 2


@pytest.mark.parametrize("body,reason", [
    # Uma diretiva nossa alterada continua reprovando.
    (_MANAGED + b"\n\n" + _ROBOTS.replace(b"Allow: /", b"Disallow: /"),
     "robots_origin_bytes_not_preserved"),
    # Conteudo acrescentado DEPOIS do nosso corpo continua reprovando.
    (_MANAGED + b"\n\n" + _ROBOTS + b"Disallow: /servicos/\n",
     "robots_origin_bytes_not_preserved"),
    # Corpo diferente sem marcador nenhum: e transformacao nao documentada.
    (b"User-agent: *\nDisallow: /\n", "robots_differs_without_managed_markers"),
    # Diretiva ativa injetada ANTES do bloco gerenciado.
    (b"Disallow: /\n" + _MANAGED + b"\n\n" + _ROBOTS,
     "robots_active_directive_before_managed_block"),
    # Bytes estranhos entre o marcador de fim e o nosso corpo.
    (_MANAGED + b"\n\n\n\n\n\n\n" + _ROBOTS, "robots_unexpected_bytes_before_origin"),
])
def test_robots_edge_contract_rejects_every_other_divergence(body, reason):
    ok, info = acceptance.robots_edge_contract(body, _ROBOTS)
    assert not ok
    assert info["reason"] == reason


def test_non_html_http_bytes_cannot_be_normalized_or_served_from_old_cache(tmp_path):
    fixture = _fixture(tmp_path)
    def changed(url, _timeout):
        body = (fixture["site"] / ".well-known/build-info.json").read_bytes() + b"\n"
        return _probe_entry(url, 200, body, "HIT")
    report = _run(tmp_path, fixture, asset_fetcher=changed)
    assert not report["ok"]
    assert report["non_html_assets"]["executed"] == 1
    assert report["non_html_assets"]["passed"] == 0


@pytest.mark.parametrize("named,hashed,origin_new,cache,accepted", [
    (False, True, True, "HIT", True),
    (True, True, True, "HIT", False),
    (False, False, True, "HIT", False),
    (False, True, False, "HIT", False),
    (False, True, True, "MISS", False),
])
def test_old_edge_copy_passes_only_for_a_stylesheet_no_page_loads(tmp_path, named, hashed, origin_new, cache, accepted):
    fixture = _fixture(tmp_path)
    css = b".novo{color:#000}"
    (fixture["site"] / "assets").mkdir(exist_ok=True)
    (fixture["site"] / "assets/fonte.css").write_bytes(css)
    (fixture["site"] / "assets/nota.css").write_text("/* origem: (assets/fonte.css) */", encoding="utf-8")
    copy = "assets/css/assets/fonte.0123456789ab.css"
    if hashed:
        (fixture["site"] / copy).parent.mkdir(parents=True, exist_ok=True)
        (fixture["site"] / copy).write_bytes(css)
    if named:
        (fixture["site"] / "assets/usa.js").write_text('load("/assets/fonte.css")', encoding="utf-8")
    inventory = json.loads(fixture["inventory"].read_text(encoding="utf-8"))
    for rel in ("assets/fonte.css", "assets/nota.css", *(["assets/usa.js"] if named else []), *([copy] if hashed else [])):
        inventory["non_html_sha256"][rel] = hashlib.sha256((fixture["site"] / rel).read_bytes()).hexdigest()
    fixture["inventory"].write_text(json.dumps(inventory), encoding="utf-8")
    delegate = _asset_fetcher(fixture)

    def fetch(url, timeout):
        if "/assets/fonte.css" in url:
            fresh = "?release=" in url and origin_new
            entry, body = _probe_entry(url, 200, css if fresh else b".velho{}", "MISS" if fresh else cache)
            entry["headers"]["content-type"] = "text/css; charset=utf-8"
            return entry, body
        return delegate(url, timeout)

    report = _run(tmp_path, fixture, asset_fetcher=fetch)
    assert report["ok"] is accepted, report["errors"]


@pytest.mark.parametrize(
    "content_type,accepted",
    [
        ("image/x-icon", True),
        ("image/vnd.microsoft.icon", True),
        ("image/x-icon; charset=binary", True),
        ("application/octet-stream", False),
        ("image/png", False),
        ("", False),
    ],
)
def test_favicon_requires_an_exact_ico_content_type(tmp_path, content_type, accepted):
    fixture = _fixture(tmp_path)
    favicon = b"\x00\x00\x01\x00fixture-ico"
    (fixture["site"] / "favicon.ico").write_bytes(favicon)
    inventory = json.loads(fixture["inventory"].read_text(encoding="utf-8"))
    inventory["non_html_sha256"]["favicon.ico"] = hashlib.sha256(favicon).hexdigest()
    fixture["inventory"].write_text(json.dumps(inventory), encoding="utf-8")
    delegate = _asset_fetcher(fixture)

    def fetch(url, timeout):
        entry, body = delegate(url, timeout)
        if url.endswith("/favicon.ico"):
            entry["headers"]["content-type"] = content_type
        return entry, body

    report = _run(tmp_path, fixture, asset_fetcher=fetch)
    assert report["ok"] is accepted, report["errors"]
    asset_report = json.loads(
        Path(report["evidence_files"]["non_html_assets"]).read_text(encoding="utf-8")
    )
    favicon_result = next(
        row
        for row in asset_report["results"]
        if row["path"] == "favicon.ico"
    )
    assert favicon_result["content_type_ok"] is accepted


@pytest.mark.parametrize("path,content_type,accepted", [
    ("manifest.webmanifest", "application/manifest+json", True),
    ("manifest.webmanifest", "application/manifest+json; charset=utf-8", True),
    ("manifest.webmanifest", "application/octet-stream", False),
    ("manifest.webmanifest", "application/json", False),
    ("assets/js/tab-draft.mjs", "application/javascript; charset=utf-8", True),
    ("assets/js/tab-draft.mjs", "text/javascript", True),
    ("assets/js/tab-draft.mjs", "application/octet-stream", False),
    ("engine/runtime.wasm", "application/wasm", True),
    ("engine/runtime.wasm", "application/octet-stream", False),
])
def test_served_assets_require_their_public_media_type(tmp_path, path, content_type, accepted):
    fixture = _fixture(tmp_path)
    data = b"exact asset bytes"
    asset = fixture["site"] / path
    asset.parent.mkdir(parents=True, exist_ok=True)
    asset.write_bytes(data)
    inventory = json.loads(fixture["inventory"].read_text(encoding="utf-8"))
    inventory["non_html_sha256"][path] = hashlib.sha256(data).hexdigest()
    fixture["inventory"].write_text(json.dumps(inventory), encoding="utf-8")
    delegate = _asset_fetcher(fixture)

    def fetch(url, timeout):
        entry, body = delegate(url, timeout)
        if url.endswith("/" + path):
            entry["headers"]["content-type"] = content_type
        return entry, body

    report = _run(tmp_path, fixture, asset_fetcher=fetch)
    assert report["ok"] is accepted, report["errors"]
    asset_report = json.loads(
        Path(report["evidence_files"]["non_html_assets"]).read_text(encoding="utf-8")
    )
    result = next(row for row in asset_report["results"] if row["path"] == path)
    assert result["content_type_ok"] is accepted


def test_only_declared_non_html_overlay_changes_are_accepted(tmp_path):
    fixture = _fixture(tmp_path)
    site = fixture["site"]
    (site / "sitemap-index.xml").write_bytes(b"<sitemapindex/>")
    overlay = {
        "schema": "confenge.live-intelligence-overlay/v1",
        "release_sha": SHA, "source_kind": "official_live",
    }
    bodies = {
        ".well-known/build-info.json": (site / ".well-known/build-info.json").read_bytes(),
        "sitemap-index.xml": b"<sitemapindex>official child</sitemapindex>",
        "sitemap-oportunidades.xml": b"<urlset>official routes</urlset>",
        ".well-known/live-intelligence-overlay.json": json.dumps(overlay).encode(),
    }
    inventory = {
        "release_sha": SHA,
        "non_html_sha256": {p: hashlib.sha256(b).hexdigest() for p, b in bodies.items()},
    }
    def fetch(url, _timeout):
        return _probe_entry(url, 200, bodies[url.removeprefix(CANONICAL_BASE + "/")])
    report = acceptance.verify_non_html_assets(
        site=site, inventory=inventory, overlay=overlay, base=CANONICAL_BASE,
        fetcher=fetch, concurrency=2, timeout=1,
    )
    assert report["ok"], report["errors"]
    assert report["planned"] == report["executed"] == report["passed"] == 4
    # A recognized producer cannot rewrite unrelated immutable assets.
    (site / "style.css").write_bytes(b"body{}")
    bodies["style.css"] = b"body{display:none}"
    inventory["non_html_sha256"]["style.css"] = hashlib.sha256(bodies["style.css"]).hexdigest()
    report = acceptance.verify_non_html_assets(
        site=site, inventory=inventory, overlay=overlay, base=CANONICAL_BASE,
        fetcher=fetch, concurrency=2, timeout=1,
    )
    assert not report["ok"]
    assert "server_non_html_artifact_digest_mismatch:style.css" in report["errors"]


def test_rejects_server_html_not_authorized_by_artifact_or_overlay(tmp_path):
    extra = b"<html><head><title>Surpresa</title></head><body><main>Extra</main></body></html>"
    fixture = _fixture(tmp_path)
    inventory = json.loads(fixture["inventory"].read_text(encoding="utf-8"))
    digest = hashlib.sha256(extra).hexdigest()
    inventory["html_sha256"]["extra/index.html"] = digest
    inventory["http_dispositions"]["extra/index.html"] = {
        "request_path": "/extra/",
        "status": 200,
        "location": None,
        "final_status": 200,
        "effective_html_path": "extra/index.html",
        "sha256": digest,
    }
    fixture["inventory"].write_text(json.dumps(inventory), encoding="utf-8")
    fixture["html"]["extra/index.html"] = extra
    report = _run(tmp_path, fixture)
    assert report["ok"] is False
    assert "public_surface_coverage_failed" in report["errors"]
    assert report["coverage"]["runtime"]["server_unauthorized_html_added"] == [
        "extra/index.html"
    ]


def test_rejects_wrong_public_identity_before_and_after(tmp_path):
    fixture = _fixture(tmp_path)
    report = _run(tmp_path, fixture, identity_fetcher=_identity_fetcher("b" * 40))
    assert report["ok"] is False
    assert "before:public_build_sha_mismatch" in report["errors"]
    assert "before:public_runtime_sha_mismatch" in report["errors"]
    assert "after:public_build_sha_mismatch" in report["errors"]
    assert "after:public_runtime_sha_mismatch" in report["errors"]


def test_rejects_public_build_digest_not_bound_to_exact_artifact(tmp_path):
    fixture = _fixture(tmp_path)
    report = _run(
        tmp_path,
        fixture,
        identity_fetcher=_identity_fetcher(
            build_overrides={"artifact_hash": "e" * 64, "manifest_hash": "f" * 64}
        ),
    )
    assert report["ok"] is False
    for phase in ("before", "after"):
        assert f"{phase}:public_build_artifact_hash_mismatch" in report["errors"]
        assert f"{phase}:public_build_manifest_hash_mismatch" in report["errors"]


def test_rejects_runtime_identity_or_authority_header_mismatch(tmp_path):
    fixture = _fixture(tmp_path)
    report = _run(
        tmp_path,
        fixture,
        identity_fetcher=_identity_fetcher(
            build_headers={
                "server": "nginx",
                "x-confenge-host-architecture-version": "confenge-nginx-node/v1",
            },
            runtime_overrides={"release_bundle_hash": "e" * 64},
            runtime_headers={
                "server": "nginx",
                "x-confenge-host-architecture-version": "confenge-nginx-node/v1",
            },
        ),
    )
    assert report["ok"] is False
    for phase in ("before", "after"):
        assert f"{phase}:public_build_server_header_mismatch" in report["errors"]
        assert f"{phase}:public_build_host_architecture_header_mismatch" in report["errors"]
        assert f"{phase}:public_runtime_release_bundle_hash_mismatch" in report["errors"]
        assert f"{phase}:public_runtime_server_header_mismatch" in report["errors"]
        assert f"{phase}:public_runtime_host_architecture_header_mismatch" in report["errors"]


def test_rejects_incomplete_http_mirror(tmp_path):
    fixture = _fixture(tmp_path)
    report = _run(
        tmp_path,
        fixture,
        html_fetcher=_html_fetcher(fixture["html"], fail={"index.html"}),
    )
    assert report["ok"] is False
    assert "server_html_fetch_incomplete" in report["errors"]
    assert "http_host_html_digest_mismatch:index.html" in report["errors"]
    assert report["server_html_digest_matched"] == 0


def test_cli_matches_post_release_wiring_without_redundant_overlay_argument(
    tmp_path, monkeypatch
):
    captured = {}

    def fake_run(**kwargs):
        captured.update(kwargs)
        return {
            "ok": True,
            "expected_sha": SHA,
            "server_html_expected": 1,
            "server_html_fetched": 1,
            "server_html_digest_matched": 1,
            "errors": [],
        }

    monkeypatch.setattr(acceptance, "run_acceptance", fake_run)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "public_server_acceptance.py",
            "--site",
            "_site",
            "--expected-sha",
            SHA,
            "--base",
            CANONICAL_BASE,
            "--server-inventory",
            f"build/reports/server-inventory-{SHA}.json",
            "--report-dir",
            str(tmp_path / "served-public-acceptance"),
        ],
    )
    assert acceptance.main() == 0
    assert captured["server_overlay_manifest"] is None


def test_cached_old_html_retries_until_exact_host_digest():
    old = b"<title>Anterior</title>"
    current = b"<title>Atual</title>"
    calls = iter(
        [
            _cached_entry("index.html", old, "HIT", "272"),
            _cached_entry("index.html", current, "HIT", "1"),
        ]
    )
    fake_time = _FakeTime()
    fetcher = CachePropagationFetcher(
        {"index.html": hashlib.sha256(current).hexdigest()},
        fetcher=lambda _rel, _timeout: next(calls),
        clock=fake_time.clock,
        sleeper=fake_time.sleep,
    )
    entry, body = fetcher("index.html", 5)
    assert body == current
    assert entry["sha256"] == hashlib.sha256(current).hexdigest()
    assert fake_time.sleeps == [15.0]
    assert [row["decision"] for row in fetcher.attempts["index.html"]] == [
        "retry_cache_propagation",
        "host_digest_matched",
    ]
    assert [row["age"] for row in fetcher.attempts["index.html"]] == ["272", "1"]


def test_miss_with_wrong_html_fails_immediately_without_retry():
    old = b"<title>Anterior</title>"
    current = b"<title>Atual</title>"
    fake_time = _FakeTime()
    fetcher = CachePropagationFetcher(
        {"index.html": hashlib.sha256(current).hexdigest()},
        fetcher=lambda rel, _timeout: _cached_entry(rel, old, "MISS"),
        clock=fake_time.clock,
        sleeper=fake_time.sleep,
    )
    entry, body = fetcher("index.html", 5)
    assert body is None
    assert entry["error"] == "host_digest_mismatch_nontransient_cache:MISS"
    assert fake_time.sleeps == []
    assert len(fetcher.attempts["index.html"]) == 1


def test_cache_deadline_is_global_and_never_accepts_old_html():
    old = b"<title>Anterior</title>"
    current = b"<title>Atual</title>"
    fake_time = _FakeTime()
    fetcher = CachePropagationFetcher(
        {
            "index.html": hashlib.sha256(current).hexdigest(),
            "outra/index.html": hashlib.sha256(current).hexdigest(),
        },
        fetcher=lambda rel, _timeout: _cached_entry(rel, old, "STALE", "300"),
        deadline_seconds=20.0,
        clock=fake_time.clock,
        sleeper=fake_time.sleep,
    )
    first, first_body = fetcher("index.html", 5)
    assert first_body is None
    assert first["error"] == "host_digest_mismatch_cache_deadline_exhausted"
    assert fake_time.sleeps == [15.0, 5.0]
    assert all(delay <= 15 for delay in fake_time.sleeps)

    second, second_body = fetcher("outra/index.html", 5)
    assert second_body is None
    assert second["error"] == "host_digest_mismatch_cache_deadline_exhausted"
    assert fake_time.sleeps == [15.0, 5.0]
    assert len(fetcher.attempts["outra/index.html"]) == 1


def test_accepts_exact_forced_redirect_and_compares_effective_body(tmp_path):
    old_alias = b"<html><head><title>Alias fisico</title></head><body>Antigo</body></html>"
    destination = b"<html><head><title>Destino</title></head><body><main>Conteudo atual</main></body></html>"
    fixture = _fixture(
        tmp_path,
        {
            "index.html": HOME,
            "alias/index.html": old_alias,
            "destino/index.html": destination,
        },
    )
    inventory = json.loads(fixture["inventory"].read_text(encoding="utf-8"))
    inventory["http_dispositions"]["alias/index.html"] = {
        "request_path": "/alias/",
        "status": 301,
        "location": "/destino/",
        "final_status": 200,
        "effective_html_path": "destino/index.html",
        "sha256": hashlib.sha256(destination).hexdigest(),
    }
    fixture["inventory"].write_text(json.dumps(inventory), encoding="utf-8")

    def first_hop(url: str, _timeout: float):
        assert url == f"{CANONICAL_BASE}/alias/"
        return ({
            "url": url,
            "status": 301,
            "location": "/destino/",
            "content_type": "text/html; charset=utf-8",
            "sha256": None,
            "error": None,
        }, None)

    report = _run(
        tmp_path,
        fixture,
        html_fetcher=_html_fetcher(
            fixture["html"], effective={"alias/index.html": "destino/index.html"}
        ),
        disposition_fetcher=first_hop,
    )
    assert report["ok"] is True, report["errors"]
    alias = next(row for row in report["http_responses"] if row["path"] == "alias/index.html")
    assert alias["physical_sha256"] == hashlib.sha256(old_alias).hexdigest()
    assert alias["http_sha256"] == hashlib.sha256(destination).hexdigest()
    assert alias["first_hop"]["status"] == 301
    assert alias["final_url"] == f"{CANONICAL_BASE}/destino/"


def test_rejects_redirect_with_wrong_first_hop_location(tmp_path):
    destination = b"<html><head><title>Destino</title></head><body><main>Atual</main></body></html>"
    fixture = _fixture(
        tmp_path,
        {"index.html": HOME, "alias/index.html": HOME, "destino/index.html": destination},
    )
    inventory = json.loads(fixture["inventory"].read_text(encoding="utf-8"))
    inventory["http_dispositions"]["alias/index.html"] = {
        "request_path": "/alias/",
        "status": 301,
        "location": "/destino/",
        "final_status": 200,
        "effective_html_path": "destino/index.html",
        "sha256": hashlib.sha256(destination).hexdigest(),
    }
    fixture["inventory"].write_text(json.dumps(inventory), encoding="utf-8")

    def wrong_first_hop(url: str, _timeout: float):
        return ({
            "url": url,
            "status": 301,
            "location": "/outro-destino/",
            "content_type": "text/html; charset=utf-8",
            "sha256": None,
            "error": None,
        }, None)

    report = _run(
        tmp_path,
        fixture,
        html_fetcher=_html_fetcher(
            fixture["html"], effective={"alias/index.html": "destino/index.html"}
        ),
        disposition_fetcher=wrong_first_hop,
    )
    assert report["ok"] is False
    assert "http_first_hop_location_mismatch:alias/index.html" in report["errors"]


def test_accepts_exact_410_without_exposing_physical_html(tmp_path):
    physical = b"<html><head><title>Retirado</title></head><body>Rascunho preservado</body></html>"
    not_found = b"<html><head><title>Conteudo indisponivel</title></head><body><main>Esta pagina nao esta disponivel.</main></body></html>"
    fixture = _fixture(
        tmp_path,
        {"index.html": HOME, "404.html": not_found, "retirado/index.html": physical},
    )
    inventory = json.loads(fixture["inventory"].read_text(encoding="utf-8"))
    inventory["http_dispositions"]["retirado/index.html"] = {
        "request_path": "/retirado/",
        "status": 410,
        "location": None,
        "final_status": 410,
        "effective_html_path": "404.html",
        "sha256": hashlib.sha256(not_found).hexdigest(),
    }
    fixture["inventory"].write_text(json.dumps(inventory), encoding="utf-8")

    def gone_first_hop(url: str, _timeout: float):
        assert url == f"{CANONICAL_BASE}/retirado/"
        return ({
            "url": url,
            "status": 410,
            "location": None,
            "content_type": "text/html; charset=utf-8",
            "sha256": hashlib.sha256(not_found).hexdigest(),
            "error": None,
        }, not_found)

    report = _run(
        tmp_path,
        fixture,
        disposition_fetcher=gone_first_hop,
    )
    assert report["ok"] is True, report["errors"]
    retired = next(
        row for row in report["http_responses"] if row["path"] == "retirado/index.html"
    )
    assert retired["status"] == 410
    assert retired["http_sha256"] == hashlib.sha256(not_found).hexdigest()
    assert retired["physical_sha256"] == hashlib.sha256(physical).hexdigest()


def _fixture_with_contract_probe(tmp_path: Path):
    not_found = b"<html><head><title>Conteudo indisponivel</title></head><body><main>Esta pagina nao esta disponivel.</main></body></html>"
    fixture = _fixture(tmp_path, {"index.html": HOME, "404.html": not_found})
    inventory = json.loads(fixture["inventory"].read_text(encoding="utf-8"))
    inventory["contract_probes"] = {
        "/piloto/__confenge_contract_probe__": {
            "request_path": "/piloto/__confenge_contract_probe__",
            "status": 410,
            "location": None,
            "final_status": 410,
            "effective_html_path": "404.html",
            "sha256": hashlib.sha256(not_found).hexdigest(),
            "rule_order": 12,
            "match": "prefix",
        }
    }
    fixture["inventory"].write_text(json.dumps(inventory), encoding="utf-8")
    return fixture, not_found


def _probe_entry(url: str, status: int, body: bytes, cache: str = ""):
    return ({
        "url": url,
        "status": status,
        "location": None,
        "content_type": "text/html; charset=utf-8",
        "headers": {
            **({"cf-cache-status": cache} if cache else {}),
            "content-type": "text/html; charset=utf-8",
        },
        "sha256": hashlib.sha256(body).hexdigest(),
        "bytes_received": len(body),
        "read_completed": True,
        "read_phase": "read_complete",
        "exception_type": None,
        "declared_length": len(body),
        "error": None,
    }, body)


def test_withdrawn_contract_probe_retries_cached_200_then_proves_exact_410(tmp_path):
    fixture, not_found = _fixture_with_contract_probe(tmp_path)
    leaked = b"<html><body>preview interno proof_state: DRAFT</body></html>"
    calls = iter(
        [
            lambda url: _probe_entry(url, 200, leaked, "HIT"),
            lambda url: _probe_entry(url, 410, not_found, "HIT"),
        ]
    )
    fake_time = _FakeTime()

    def probe(url: str, _timeout: float):
        return next(calls)(url)

    report = run_acceptance(
        site=fixture["site"],
        expected_sha=SHA,
        base=CANONICAL_BASE,
        server_inventory=fixture["inventory"],
        server_overlay_manifest=fixture["overlay"],
        report_dir=tmp_path / "report",
        identity_fetcher=_identity_fetcher(),
        html_fetcher=_html_fetcher(fixture["html"]),
        disposition_fetcher=probe,
        asset_fetcher=_asset_fetcher(fixture),
        run_mutations=False,
        clock=fake_time.clock,
        sleeper=fake_time.sleep,
    )
    assert report["ok"] is True, report["errors"]
    assert report["contract_probes"] == {
        "planned": 1,
        "executed": 1,
        "passed": 1,
        "failures": 0,
        "ok": True,
    }
    evidence = json.loads(
        (tmp_path / "report" / "contract-probes.json").read_text(encoding="utf-8")
    )
    assert [row["decision"] for row in evidence["attempts"]["/piloto/__confenge_contract_probe__"]] == [
        "retry_cached_pre_release_200",
        "exact_410_contract_matched",
    ]
    assert evidence["results"][0]["withdrawn_source_body_absent"] is True
    assert fake_time.sleeps == [15.0]


def test_withdrawn_contract_probe_rejects_200_without_transient_cache(tmp_path):
    fixture, _not_found = _fixture_with_contract_probe(tmp_path)
    leaked = b"<html><body>preview interno proof_state: DRAFT</body></html>"
    report = _run(
        tmp_path,
        fixture,
        disposition_fetcher=lambda url, _timeout: _probe_entry(url, 200, leaked, "MISS"),
    )
    assert report["ok"] is False
    assert "withdrawn_contract_probes_failed" in report["errors"]
    evidence = json.loads(
        (tmp_path / "report" / "contract-probes.json").read_text(encoding="utf-8")
    )
    assert evidence["executed"] == 1
    assert evidence["failures"][0]["actual_status"] == 200
    assert len(evidence["attempts"]["/piloto/__confenge_contract_probe__"]) == 1


def test_withdrawn_contract_probe_rejects_404(tmp_path):
    fixture, not_found = _fixture_with_contract_probe(tmp_path)
    report = _run(
        tmp_path,
        fixture,
        disposition_fetcher=lambda url, _timeout: _probe_entry(url, 404, not_found),
    )
    assert report["ok"] is False
    assert "withdrawn_contract_probes_failed" in report["errors"]
    evidence = json.loads(
        (tmp_path / "report" / "contract-probes.json").read_text(encoding="utf-8")
    )
    assert evidence["failures"][0]["actual_status"] == 404
    assert evidence["failures"][0]["error_page_digest_matched"] is False


def test_withdrawn_contract_probe_cached_200_stops_at_global_deadline(tmp_path):
    fixture, _not_found = _fixture_with_contract_probe(tmp_path)
    leaked = b"<html><body>preview interno proof_state: DRAFT</body></html>"
    fake_time = _FakeTime()
    report = _run(
        tmp_path,
        fixture,
        disposition_fetcher=lambda url, _timeout: _probe_entry(url, 200, leaked, "STALE"),
        cache_deadline_seconds=20.0,
        clock=fake_time.clock,
        sleeper=fake_time.sleep,
    )
    assert report["ok"] is False
    assert "withdrawn_contract_probes_failed" in report["errors"]
    evidence = json.loads(
        (tmp_path / "report" / "contract-probes.json").read_text(encoding="utf-8")
    )
    attempts = evidence["attempts"]["/piloto/__confenge_contract_probe__"]
    assert [row["decision"] for row in attempts] == [
        "retry_cached_pre_release_200",
        "retry_cached_pre_release_200",
        "cache_deadline_exhausted",
    ]
    assert fake_time.sleeps == [15.0, 5.0]


def _probe_attempts(tmp_path: Path) -> list[dict]:
    evidence = json.loads(
        (tmp_path / "report" / "contract-probes.json").read_text(encoding="utf-8")
    )
    return evidence["attempts"]["/piloto/__confenge_contract_probe__"], evidence


def _read_failure_entry(url: str, status: int = 410):
    """Read never finished: no digest, nothing proved about the served body."""
    return ({
        "url": url,
        "status": status,
        "location": None,
        "content_type": "text/html; charset=utf-8",
        "headers": {"content-type": "text/html; charset=utf-8"},
        "sha256": None,
        "bytes_received": 0,
        "read_completed": False,
        "read_phase": "body_read",
        "exception_type": "OSError",
        "declared_length": None,
        "error": "first_hop_read_failed:OSError:controlled body read failure",
    }, None)


def test_withdrawn_contract_probe_rejects_confirmed_empty_410_body(tmp_path):
    """Zero bytes actually read has the zero-byte digest and still fails."""
    fixture, _not_found = _fixture_with_contract_probe(tmp_path)

    def empty_410(url: str, _timeout: float):
        entry, _body = _probe_entry(url, 410, b"")
        entry["error"] = "first_hop_empty_410_body"
        return entry, None

    report = _run(tmp_path, fixture, disposition_fetcher=empty_410)
    assert report["ok"] is False
    assert "withdrawn_contract_probes_failed" in report["errors"]
    attempts, evidence = _probe_attempts(tmp_path)
    assert len(attempts) == 1
    assert attempts[0]["decision"] == "response_mismatch_no_retry"
    assert attempts[0]["read_completed"] is True
    assert attempts[0]["bytes_received"] == 0
    assert attempts[0]["sha256"] == hashlib.sha256(b"").hexdigest()
    assert evidence["failures"][0]["error"] == "contract_probe_response_mismatch"


def test_withdrawn_contract_probe_rejects_partial_body(tmp_path):
    fixture, not_found = _fixture_with_contract_probe(tmp_path)

    def partial_410(url: str, _timeout: float):
        entry, _body = _probe_entry(url, 410, not_found[:20])
        entry["declared_length"] = len(not_found)
        entry["error"] = (
            f"first_hop_content_length_mismatch:{len(not_found)}:20"
        )
        return entry, None

    report = _run(tmp_path, fixture, disposition_fetcher=partial_410)
    assert report["ok"] is False
    attempts, evidence = _probe_attempts(tmp_path)
    assert len(attempts) == 1
    assert attempts[0]["decision"] == "partial_body_no_retry"
    assert attempts[0]["read_completed"] is True
    assert attempts[0]["bytes_received"] == 20
    assert attempts[0]["declared_length"] == len(not_found)
    assert evidence["failures"][0]["error"] == "contract_probe_partial_body"


def test_withdrawn_contract_probe_read_exception_is_never_treated_as_empty(tmp_path):
    fixture, _not_found = _fixture_with_contract_probe(tmp_path)
    fake_time = _FakeTime()
    report = _run(
        tmp_path,
        fixture,
        disposition_fetcher=lambda url, _timeout: _read_failure_entry(url),
        clock=fake_time.clock,
        sleeper=fake_time.sleep,
    )
    assert report["ok"] is False
    assert "withdrawn_contract_probes_failed" in report["errors"]
    attempts, evidence = _probe_attempts(tmp_path)
    assert [row["decision"] for row in attempts] == [
        "retry_transport_read_failure",
        "retry_transport_read_failure",
        "read_not_verified_budget_exhausted",
    ]
    assert all(row["sha256"] is None for row in attempts)
    assert all(row["read_completed"] is False for row in attempts)
    assert all(row["exception_type"] == "OSError" for row in attempts)
    assert evidence["failures"][0]["error"] == "contract_probe_read_not_verified"
    assert evidence["failures"][0]["actual_sha256"] is None
    assert fake_time.sleeps == [2.0, 2.0]


@pytest.mark.parametrize("wrong", [
    b"<html><body>rascunho interno proof_state: DRAFT</body></html>",
    b"<html><head><title>Conteudo indisponivel</title></head><body><main>Outra release.</main></body></html>",
])
def test_withdrawn_contract_probe_rejects_wrong_410_body(tmp_path, wrong):
    """Status 410 alone never substitutes the exact withdrawal body."""
    fixture, not_found = _fixture_with_contract_probe(tmp_path)
    assert wrong != not_found
    report = _run(
        tmp_path,
        fixture,
        disposition_fetcher=lambda url, _timeout: _probe_entry(url, 410, wrong),
    )
    assert report["ok"] is False
    assert "withdrawn_contract_probes_failed" in report["errors"]
    attempts, evidence = _probe_attempts(tmp_path)
    assert len(attempts) == 1
    assert attempts[0]["decision"] == "response_mismatch_no_retry"
    assert evidence["failures"][0]["actual_status"] == 410
    assert evidence["failures"][0]["actual_sha256"] == hashlib.sha256(wrong).hexdigest()
    assert evidence["failures"][0]["error_page_digest_matched"] is False


def test_withdrawn_contract_probe_rejects_unexpected_alias_redirect(tmp_path):
    fixture, not_found = _fixture_with_contract_probe(tmp_path)

    def aliased(url: str, _timeout: float):
        entry, body = _probe_entry(url, 301, not_found)
        entry["location"] = CANONICAL_BASE + "/"
        return entry, body

    report = _run(tmp_path, fixture, disposition_fetcher=aliased)
    assert report["ok"] is False
    attempts, evidence = _probe_attempts(tmp_path)
    assert len(attempts) == 1
    assert attempts[0]["decision"] == "response_mismatch_no_retry"
    assert evidence["failures"][0]["actual_status"] == 301
    assert evidence["failures"][0]["actual_location"] == CANONICAL_BASE + "/"


def test_withdrawn_contract_probe_rejects_non_identity_encoding(tmp_path):
    fixture, not_found = _fixture_with_contract_probe(tmp_path)

    def encoded(url: str, _timeout: float):
        entry, body = _probe_entry(url, 410, not_found)
        entry["headers"]["content-encoding"] = "gzip"
        return entry, body

    report = _run(tmp_path, fixture, disposition_fetcher=encoded)
    assert report["ok"] is False
    attempts, evidence = _probe_attempts(tmp_path)
    assert attempts[0]["decision"] == "non_identity_encoding_no_retry"
    assert evidence["failures"][0]["error"] == "contract_probe_non_identity_encoding"


def test_withdrawn_contract_probe_transient_read_failure_then_exact_410(tmp_path):
    """A passing retry never erases the failed first attempt."""
    fixture, not_found = _fixture_with_contract_probe(tmp_path)
    calls = iter([
        lambda url: _read_failure_entry(url),
        lambda url: _probe_entry(url, 410, not_found),
    ])
    fake_time = _FakeTime()
    report = _run(
        tmp_path,
        fixture,
        disposition_fetcher=lambda url, _timeout: next(calls)(url),
        clock=fake_time.clock,
        sleeper=fake_time.sleep,
    )
    assert report["ok"] is True, report["errors"]
    attempts, evidence = _probe_attempts(tmp_path)
    assert [row["decision"] for row in attempts] == [
        "retry_transport_read_failure",
        "exact_410_contract_matched",
    ]
    assert attempts[0]["sha256"] is None and attempts[0]["read_completed"] is False
    assert attempts[1]["sha256"] == hashlib.sha256(not_found).hexdigest()
    assert evidence["results"][0]["attempts"] == 2
    assert evidence["results"][0]["ok"] is True
    assert fake_time.sleeps == [2.0]


def test_cache_retries_do_not_consume_the_transport_read_budget(tmp_path):
    """Orçamentos separados: propagação de cache não gasta a cota de leitura.

    Enquanto o teto de transporte olhava len(attempts), duas retentativas de
    cache zeravam a cota e um transitório recuperável saía como
    read_not_verified_budget_exhausted -- reprovação por diagnóstico ruim.
    """
    fixture, not_found = _fixture_with_contract_probe(tmp_path)
    stale = fixture["html"]["404.html"] + b"<!-- release anterior -->"
    calls = iter([
        lambda url: _cached_entry(url, stale, "HIT"),
        lambda url: _cached_entry(url, stale, "HIT"),
        lambda url: _read_failure_entry(url),
        lambda url: _probe_entry(url, 410, not_found),
    ])
    fake_time = _FakeTime()
    report = _run(
        tmp_path,
        fixture,
        disposition_fetcher=lambda url, _timeout: next(calls)(url),
        clock=fake_time.clock,
        sleeper=fake_time.sleep,
    )
    attempts, evidence = _probe_attempts(tmp_path)
    decisions = [row["decision"] for row in attempts]
    assert "read_not_verified_budget_exhausted" not in decisions, decisions
    assert decisions[-2:] == [
        "retry_transport_read_failure",
        "exact_410_contract_matched",
    ], decisions
    assert report["ok"] is True, report["errors"]
    assert evidence["results"][0]["attempts"] == 4


def test_withdrawn_contract_probe_accepts_exact_410_on_first_attempt(tmp_path):
    fixture, not_found = _fixture_with_contract_probe(tmp_path)
    report = _run(
        tmp_path,
        fixture,
        disposition_fetcher=lambda url, _timeout: _probe_entry(url, 410, not_found),
    )
    assert report["ok"] is True, report["errors"]
    assert report["contract_probes"]["passed"] == 1
    attempts, evidence = _probe_attempts(tmp_path)
    assert len(attempts) == 1
    assert attempts[0]["decision"] == "exact_410_contract_matched"
    assert attempts[0]["read_completed"] is True
    assert attempts[0]["sha256"] == hashlib.sha256(not_found).hexdigest()
    assert evidence["results"][0]["withdrawn_source_body_absent"] is True


def test_withdrawn_contract_probe_forbidden_read_failure_is_not_a_body_mismatch(tmp_path):
    """403 plus a broken read is NOT VERIFIED, never retried, never a mismatch."""
    fixture, _not_found = _fixture_with_contract_probe(tmp_path)
    fake_time = _FakeTime()
    report = _run(
        tmp_path,
        fixture,
        disposition_fetcher=lambda url, _timeout: _read_failure_entry(url, 403),
        clock=fake_time.clock,
        sleeper=fake_time.sleep,
    )
    assert report["ok"] is False
    attempts, evidence = _probe_attempts(tmp_path)
    assert len(attempts) == 1
    assert attempts[0]["decision"] == "read_not_verified_no_retry"
    assert attempts[0]["sha256"] is None
    assert evidence["failures"][0]["error"] == "contract_probe_read_not_verified"
    assert fake_time.sleeps == []


def test_incomplete_read_without_declared_length_reports_no_declared_length():
    def broken_read(_limit):
        raise http.client.IncompleteRead(HOME[:5])

    response = SimpleNamespace(read=broken_read, headers={})
    record = acceptance._read_first_hop_body(response, 410)
    assert record["read_completed"] is False
    assert record["bytes_read"] == 5
    assert record["declared_length"] is None


# ---------------------------------------------------------------------------
# Regras efetivas do robots.txt servido (politica, nao bytes)
# ---------------------------------------------------------------------------
#
# O contrato de bytes de robots_edge_contract prova que a borda nao adulterou o
# nosso arquivo. Estes testes provam a outra metade: que o arquivo continua
# exprimindo a politica vigente. Uma restricao pode sumir da origem sem que um
# unico byte seja adulterado no caminho, e o gate de bytes aprovaria.
#
# O corpo usado aqui e composto do prefixo REAL capturado em confenge.com.br
# (scripts/site/testdata/robots-managed-prefix.txt, 1836 bytes com o separador)
# com o robots.txt do PACOTE, e nao de uma fixture conveniente.

_MANAGED_PREFIX = (
    Path(__file__).resolve().parent / "testdata" / "robots-managed-prefix.txt"
).read_text(encoding="utf-8").encode("utf-8")
_PACKAGE_ROBOTS = acceptance.ROOT / "_site" / "robots.txt"
# O gate npm e o CI pos-build exigem o pacote: pular o modulo sairia verde.
if os.environ.get("ROBOTS_PACKAGE_REQUIRED") == "1" and not _PACKAGE_ROBOTS.is_file():
    raise RuntimeError("ROBOTS_PACKAGE_REQUIRED=1 mas _site/robots.txt nao existe: rode npm run build:site")


def _served_robots() -> bytes:
    return _MANAGED_PREFIX + _PACKAGE_ROBOTS.read_bytes()


@pytest.mark.skipif(not _PACKAGE_ROBOTS.is_file(), reason="pacote nao construido")
def test_the_real_composed_robots_body_satisfies_the_approved_policy_baseline():
    report = acceptance.verify_robots_policy(_served_robots())
    assert report["ok"] is True, report
    assert report["checked"] >= 200
    assert report["divergences"] == []
    assert report["missing_policy_directives"] == []


@pytest.mark.skipif(not _PACKAGE_ROBOTS.is_file(), reason="pacote nao construido")
def test_losing_a_live_private_surface_restriction_fails_closed():
    """Bytes intactos no caminho, politica perdida na origem."""
    body = _served_robots().replace(b"Disallow: /ops/\n", b"")
    report = acceptance.verify_robots_policy(body)
    assert report["ok"] is False
    assert any(e.startswith("robots_effective_rules_diverged") for e in report["errors"])
    lost = {(d["agent"], d["path"]) for d in report["divergences"]}
    assert ("Googlebot", "/ops/") in lost


@pytest.mark.skipif(not _PACKAGE_ROBOTS.is_file(), reason="pacote nao construido")
def test_the_origin_alone_satisfies_the_policy_since_it_carries_it():
    """Desde 2026-09-16 a politica vive na origem versionada.

    A resposta publica nao pode depender da borda: sem nenhum prefixo gerenciado
    (o estado observado em 2026-09-16) o robots.txt do pacote tem de exprimir,
    sozinho, as 234 decisoes aprovadas e o Content-Signal.
    """
    report = acceptance.verify_robots_policy(_PACKAGE_ROBOTS.read_bytes())
    assert report["ok"] is True, report
    assert report["divergences"] == []
    assert report["missing_policy_directives"] == []
    assert report["conflicting_policy_directives"] == []


@pytest.mark.skipif(not _PACKAGE_ROBOTS.is_file(), reason="pacote nao construido")
def test_losing_the_ai_crawler_groups_in_the_origin_is_caught_as_granting_ai_training():
    """Contraprova que substitui a antiga 'desligar a composicao gerenciada'.

    Antes, servir so a origem concedia rastreio de IA porque a negacao existia
    apenas na parcela gerenciada. Agora a origem a carrega, entao a perda que
    tem de reprovar e a remocao dos grupos de IA (ou do Content-Signal) do
    proprio arquivo -- mesma garantia, alvo novo.
    """
    origin = _PACKAGE_ROBOTS.read_bytes()
    stripped = re.sub(rb"User-agent: (?!\*)[^\n]+\nDisallow: /\n", b"", origin)
    assert stripped != origin
    report = acceptance.verify_robots_policy(stripped)
    assert report["ok"] is False
    granted = {d["agent"] for d in report["divergences"] if d["served_allowed"]}
    assert {"GPTBot", "ClaudeBot", "CCBot", "Google-Extended", "Amazonbot"} <= granted
    without_signal = origin.replace(b"Content-Signal: search=yes,ai-train=no,use=reference\n", b"")
    report = acceptance.verify_robots_policy(without_signal)
    assert report["ok"] is False
    assert report["missing_policy_directives"]


@pytest.mark.skipif(not _PACKAGE_ROBOTS.is_file(), reason="pacote nao construido")
def test_a_returning_managed_prefix_that_changes_the_policy_is_rejected():
    """Se a borda voltar a antepor um bloco, ele so passa se disser o MESMO.

    Grupos de mesmo user-agent sao combinados (RFC 9309 2.2.1): um Allow para um
    rastreador negado empata com o nosso Disallow e vence (2.2.2), e um
    Content-Signal com outro valor coexistiria com o aprovado. Os dois casos sao
    divergencia material e reprovam; o prefixo identico ao conhecido passa.
    """
    same = acceptance.verify_robots_policy(_served_robots())
    assert same["ok"] is True, same
    frees_gptbot = _MANAGED_PREFIX.replace(
        b"User-agent: GPTBot\nDisallow: /\n", b"User-agent: GPTBot\nAllow: /\n"
    ) + _PACKAGE_ROBOTS.read_bytes()
    report = acceptance.verify_robots_policy(frees_gptbot)
    assert report["ok"] is False
    assert ("GPTBot", "/") in {(d["agent"], d["path"]) for d in report["divergences"]}
    grants_training = _MANAGED_PREFIX.replace(
        b"ai-train=no", b"ai-train=yes"
    ) + _PACKAGE_ROBOTS.read_bytes()
    report = acceptance.verify_robots_policy(grants_training)
    assert report["ok"] is False
    assert any(e.startswith("robots_policy_directive_conflict") for e in report["errors"]), report["errors"]


_MANAGED_END = b"# END Cloudflare Managed Content"


def _inside_managed_block(extra: bytes) -> bytes:
    """Prefixo conhecido com um grupo a mais DENTRO dos marcadores (o contrato de
    bytes continua passando; so a politica pode reprovar)."""
    return _MANAGED_PREFIX.replace(_MANAGED_END, extra + b"\n" + _MANAGED_END) + _PACKAGE_ROBOTS.read_bytes()


@pytest.mark.skipif(not _PACKAGE_ROBOTS.is_file(), reason="pacote nao construido")
def test_a_longer_allow_for_a_denied_crawler_is_structural_injection_not_a_sampling_gap():
    """Amostra de 18 caminhos nao ve um Allow mais longo (RFC 9309 2.2.2 faria
    'Allow: /*.html$' vencer 'Disallow: /' em todo HTML). A negacao e estrutural:
    qualquer Allow no grupo de um rastreador negado reprova."""
    body = _inside_managed_block(b"User-agent: GPTBot\nAllow: /*.html$\n")
    assert acceptance.robots_edge_contract(body, _PACKAGE_ROBOTS.read_bytes())[0] is True
    report = acceptance.verify_robots_policy(body)
    assert report["ok"] is False
    assert any(e.startswith("robots_denied_crawler_allow_injected") for e in report["errors"]), report["errors"]
    assert report["denied_crawler_allows"] == [{"agent": "GPTBot", "rule": "allow:/*.html$"}]


@pytest.mark.skipif(not _PACKAGE_ROBOTS.is_file(), reason="pacote nao construido")
def test_a_conflicting_content_signal_anywhere_in_the_body_is_rejected():
    """ai-train=yes no grupo de um buscador ou fora de qualquer grupo tambem e
    politica que ninguem aprovou; o conflito nao fica restrito ao grupo '*'."""
    in_other_group = _inside_managed_block(
        b"User-agent: bingbot\nContent-Signal: search=yes,ai-train=yes,use=full\nAllow: /\n"
    )
    report = acceptance.verify_robots_policy(in_other_group)
    assert report["ok"] is False
    assert any(e.startswith("robots_policy_directive_conflict") for e in report["errors"]), report["errors"]
    assert {c["agent"] for c in report["conflicting_policy_directives"]} == {"bingbot"}
    top_level = b"Content-Signal: search=yes,ai-train=yes,use=full\n" + _served_robots()
    report = acceptance.verify_robots_policy(top_level)
    assert report["ok"] is False
    assert any(e.startswith("robots_policy_directive_conflict") for e in report["errors"]), report["errors"]


def test_robots_policy_fails_closed_when_the_published_file_has_no_body():
    report = acceptance.verify_robots_policy(None, published=True)
    assert report["ok"] is False
    assert "robots_policy_body_absent" in report["errors"]


def test_robots_policy_is_skipped_only_when_the_file_is_not_published():
    report = acceptance.verify_robots_policy(None, published=False)
    assert report["ok"] is True
    assert report["applicable"] is False


def test_robots_policy_fails_closed_when_the_baseline_is_missing_or_empty(tmp_path):
    absent = acceptance.verify_robots_policy(b"User-agent: *\n", baseline_path=tmp_path / "nope.json")
    assert absent["ok"] is False and "robots_policy_baseline_missing" in absent["errors"]
    empty = tmp_path / "empty.json"
    empty.write_text(json.dumps({"expected_effective": []}), encoding="utf-8")
    blank = acceptance.verify_robots_policy(b"User-agent: *\n", baseline_path=empty)
    assert blank["ok"] is False and "robots_policy_baseline_empty" in blank["errors"]


@pytest.mark.skipif(not _PACKAGE_ROBOTS.is_file(), reason="pacote nao construido")
def test_an_allow_injected_inside_the_managed_block_fails_closed():
    """Regressao (#650): a amostra de caminhos da linha de base nao via um
    "Allow" injetado dentro do bloco gerenciado da borda -- que o contrato de
    bytes nao inspeciona -- e o gate aprovava a abertura de /ops/. Toda regra
    Allow sob superficie privada reprova, em qualquer grupo, e um filho
    sentinela de cada superficie e sondado para todos os agentes."""
    served = _served_robots()
    marker = b"# END Cloudflare Managed Content"
    assert marker in served
    for injected in (b"Allow: /ops/painel/\n", b"Allow: /%6Fps/\n", b"Allow: /intranet/relatorios\n"):
        body = served.replace(marker, injected + marker, 1)
        report = acceptance.verify_robots_policy(body)
        assert report["ok"] is False, (injected, report["errors"])
        assert any(e.startswith("robots_private_surface_allow_injected") for e in report["errors"]), report["errors"]
    # Um Allow fora das superficies privadas continua aceito.
    body = served.replace(marker, b"Allow: /servicos/\n" + marker, 1)
    report = acceptance.verify_robots_policy(body)
    assert not any(e.startswith("robots_private_surface_allow_injected") for e in report["errors"]), report["errors"]
    # Um grupo novo para um agente nomeado tambem nao escapa: a sentinela
    # reprova mesmo sem regra Allow literal sob o prefixo.
    body = served + b"\nUser-agent: Googlebot\nAllow: /\n"
    report = acceptance.verify_robots_policy(body)
    assert report["ok"] is False
    assert any(d["path"].endswith("/__gate_probe") for d in report["divergences"]), report["divergences"][:3]
