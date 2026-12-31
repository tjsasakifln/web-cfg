#!/usr/bin/env python3
"""Fail closed on executable inline scripts not authorized by the public CSP."""

from __future__ import annotations

import json
import re
import sys
from collections import Counter
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.site.cache_contract import parse_header_rules  # noqa: E402
from scripts.site.csp_contract import (  # noqa: E402
    FIREBASE_AUTH_CONNECTIONS,
    FIREBASE_POPUP_FRAMES,
    FIREBASE_POPUP_SCRIPT,
    MENU_LOAD_RECOVERY_BODY,
    NO_JS_BOOTSTRAP_BODY,
    PROJECT_ORDERS_DOCUMENT,
    STEP_VIEWER_DOCUMENT,
    WALLET_DOCUMENTS,
    WALLET_ISOLATED_DOCUMENT,
    WALLET_ISOLATED_DOCUMENTS,
    apply_artifact_csp_hashes,
    apply_script_src_hashes,
    apply_style_src_hashes,
    apply_wallet_document_policies,
    apply_project_order_document_policy,
    csp_directives_from_text,
    evaluate_security_headers,
    evaluate_project_order_policy,
    executable_inline_hashes,
    inline_style_hashes,
    parse_styles,
    sha256_source,
    verify_parser_is_fail_closed,
)

HEADERS = ROOT / "_headers"
SITE = ROOT / "_site"
PACKAGE = ROOT / "package.json"
SITE_CI = ROOT / ".github" / "workflows" / "site-ci.yml"
DOWNLOADABLE = "/radar/nacional-obras-publicas/gsc-demand-sample.json"


def _policy(value: str) -> dict[str, list[str]]:
    return csp_directives_from_text(f"Content-Security-Policy: {value}")


def test_wallet_policy_is_scoped_and_idempotent() -> None:
    import tempfile

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "ferramentas").mkdir()
        (root / "ferramentas/index.html").touch()
        (root / "ferramentas/editor-ifc").mkdir()
        editor_jsonld = '{"@context":"https://schema.org","name":"Editor IFC"}'
        responsive_bootstrap = NO_JS_BOOTSTRAP_BODY
        navigation_recovery = MENU_LOAD_RECOVERY_BODY
        (root / "ferramentas/editor-ifc/index.html").write_text(
            f'<script>{responsive_bootstrap}</script>'
            f'<script>{navigation_recovery}</script>'
            f'<script type="application/ld+json">{editor_jsonld}</script>'
            '<script>window.unauthorized=1</script>',
            encoding="utf-8",
        )
        (root / "bim/web").mkdir(parents=True)
        (root / "bim/web/visualizador.html").touch()
        (root / "bim/fotogrametria").mkdir()
        (root / "bim/fotogrametria/index.html").touch()
        original = _headers_with_script_src("'self'") + (
            "\n/ferramentas/\n  X-Content-Type-Options: nosniff\n"
            "\n/bim/web/*\n  Content-Security-Policy: default-src 'none'; "
            "script-src 'self' 'wasm-unsafe-eval'; connect-src 'self' blob:; frame-src 'self'\n"
            "\n/bim/fotogrametria/*\n  Cross-Origin-Opener-Policy: same-origin\n"
            "  Cross-Origin-Embedder-Policy: require-corp\n"
            "  Content-Security-Policy: default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; "
            "connect-src 'self' blob:; frame-src 'self'\n"
        )
        result = apply_wallet_document_policies(original, root)
        assert apply_wallet_document_policies(result, root) == result
        before, after = map(parse_header_rules, (original, result))
        for pattern in ("/*", "/bim/web/*", "/bim/fotogrametria/*"):
            assert after[pattern] == before[pattern]
        assert after["/ferramentas/"]["x-content-type-options"] == "nosniff"
        assert "/ferramentas/calculadora-bdi/" not in after
        for route in ("/ferramentas/", "/ferramentas/editor-ifc/", "/bim/web/visualizador.html", WALLET_ISOLATED_DOCUMENT):
            directives = _policy(after[route]["content-security-policy"])
            assert set(FIREBASE_AUTH_CONNECTIONS) <= set(directives["connect-src"])
            if route == WALLET_ISOLATED_DOCUMENT:
                assert directives["frame-src"] == ["'self'"]
                assert FIREBASE_POPUP_SCRIPT not in directives["script-src"]
            else:
                assert set(FIREBASE_POPUP_FRAMES) <= set(directives["frame-src"])
                assert FIREBASE_POPUP_SCRIPT in directives["script-src"]
            if route.startswith("/bim/") or route == "/ferramentas/editor-ifc/":
                assert directives["default-src"] == ["'none'"]
                assert "'wasm-unsafe-eval'" in directives["script-src"]
            if route == "/ferramentas/editor-ifc/":
                assert sha256_source(editor_jsonld) in directives["script-src"]
                assert sha256_source(responsive_bootstrap) in directives["script-src"]
                assert sha256_source(navigation_recovery) in directives["script-src"]
                assert sha256_source("window.unauthorized=1") not in directives["script-src"]
                assert "'unsafe-inline'" not in directives["script-src"]
                assert sha256_source(editor_jsonld) not in _policy(after["/*"]["content-security-policy"])["script-src"]
                assert sha256_source(responsive_bootstrap) not in _policy(after["/*"]["content-security-policy"])["script-src"]


def test_cad_viewer_allows_wasm_only_on_its_document() -> None:
    import tempfile

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        viewer = root / STEP_VIEWER_DOCUMENT.lstrip("/") / "index.html"
        viewer.parent.mkdir(parents=True)
        viewer.touch()
        original = _headers_with_script_src("'self'")
        rendered = apply_wallet_document_policies(original, root)
        policies = parse_header_rules(rendered)
        assert policies["/*"] == parse_header_rules(original)["/*"]
        viewer_policy = _policy(policies[STEP_VIEWER_DOCUMENT]["content-security-policy"])
        assert viewer_policy["script-src"] == ["'self'", "'wasm-unsafe-eval'"]
        assert viewer_policy["worker-src"] == ["'self'"]
        assert apply_wallet_document_policies(rendered, root) == rendered


def test_final_artifact_csp_rehashes_responsive_editor() -> None:
    """The _site policy must match the post-assembly HTML, not stale source headers."""
    import tempfile

    from scripts.pseo.build_site import (
        ensure_progressive_enhancement_marker,
        refresh_final_public_csp,
    )

    bootstrap = "document.documentElement.classList.replace('no-js','js');"
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "index.html").write_text("<html><head></head><body></body></html>", encoding="utf-8")
        editor = root / "ferramentas/editor-ifc/index.html"
        editor.parent.mkdir(parents=True)
        original_html = (
            '<html class="no-js"><head><script defer src="/script.js"></script>'
            '</head><body><h1>Editor IFC</h1></body></html>'
        )
        editor.write_text(original_html, encoding="utf-8")
        source_headers = _headers_with_script_src("'self'") + (
            "\n/bim/web/*\n  Content-Security-Policy: default-src 'none'; "
            "script-src 'self' 'wasm-unsafe-eval'; connect-src 'self' blob:; frame-src 'self'\n"
        )
        headers = root / "_headers"
        headers.write_text(apply_artifact_csp_hashes(source_headers, root), encoding="utf-8")
        before = parse_header_rules(headers.read_text(encoding="utf-8"))
        assert sha256_source(bootstrap) not in _policy(
            before["/ferramentas/editor-ifc/"]["content-security-policy"]
        )["script-src"]

        final_html = ensure_progressive_enhancement_marker(original_html)
        assert f"<script>{bootstrap}</script>" in final_html
        editor.write_text(final_html, encoding="utf-8")
        assert refresh_final_public_csp(root)
        after = parse_header_rules(headers.read_text(encoding="utf-8"))
        assert sha256_source(bootstrap) in _policy(
            after["/ferramentas/editor-ifc/"]["content-security-policy"]
        )["script-src"]
        assert sha256_source(bootstrap) not in _policy(after["/*"]["content-security-policy"])["script-src"]
        assert sha256_source(bootstrap) not in _policy(after["/bim/web/*"]["content-security-policy"])["script-src"]
        assert not refresh_final_public_csp(root)


def test_websfm_meta_allows_firebase_without_popup_sources() -> None:
    document = ROOT / "bim/fotogrametria/index.html"
    meta = re.search(
        r'<meta\s+http-equiv="Content-Security-Policy"\s+content="([^"]+)"',
        document.read_text(encoding="utf-8"),
        re.IGNORECASE,
    )
    assert meta, "WebSfM must retain its document CSP"
    directives = _policy(unescape(meta.group(1)))
    assert set(FIREBASE_AUTH_CONNECTIONS) <= set(directives["connect-src"])
    assert FIREBASE_POPUP_SCRIPT not in directives["script-src"]
    assert "'wasm-unsafe-eval'" in directives["script-src"]


def test_project_orders_password_policy_is_exact_and_isolated() -> None:
    import tempfile

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "projetos-prontos/pedidos").mkdir(parents=True)
        page = root / "projetos-prontos/pedidos/index.html"
        page.write_text('<script>privateBootstrap()</script><style>.private{color:red}</style>', encoding="utf-8")
        (root / "cad/freecad").mkdir(parents=True)
        (root / "cad/freecad/index.html").write_text(
            '<script>freecadBootstrap()</script><style>.freecad{color:blue}</style>', encoding="utf-8"
        )
        (root / "index.html").write_text('<script>publicBootstrap()</script>', encoding="utf-8")
        original = _headers_with_script_src("'self'") + (
            "\n/ferramentas/\n  Content-Security-Policy: script-src 'self' https://apis.google.com\n"
            "\n/projetos-prontos/\n  X-Content-Type-Options: nosniff\n"
            f"\n{PROJECT_ORDERS_DOCUMENT}\n  Cache-Control: no-store\n"
        )
        result = apply_project_order_document_policy(original, root)
        assert apply_project_order_document_policy(result, root) == result
        before, after = map(parse_header_rules, (original, result))
        for route in ("/*", "/ferramentas/", "/projetos-prontos/"):
            assert after[route] == before[route]
        assert after[PROJECT_ORDERS_DOCUMENT]["cache-control"] == "no-store"
        policy = _policy(after[PROJECT_ORDERS_DOCUMENT]["content-security-policy"])
        assert evaluate_project_order_policy(policy) == []
        assert policy["script-src"] == policy["style-src"] == ["'self'"]
        assert policy["connect-src"] == ["'self'", *FIREBASE_AUTH_CONNECTIONS]
        assert policy["img-src"] == ["'self'", "data:", "blob:"]
        assert policy["frame-src"] == ["'none'"]
        assert "google-analytics" not in str(policy) and FIREBASE_POPUP_SCRIPT not in str(policy)
        assert len(executable_inline_hashes(root)) == 1
        assert sum(inline_style_hashes(root)[0].values()) == 0
        for directive, source in (("connect-src", "https://www.google-analytics.com"),
                                  ("script-src", FIREBASE_POPUP_SCRIPT),
                                  ("frame-src", FIREBASE_POPUP_FRAMES[0])):
            widened = {key: list(values) for key, values in policy.items()}
            widened[directive].append(source)
            assert evaluate_project_order_policy(widened)
        page.unlink()
        assert apply_project_order_document_policy(original, root) == original


def test_build_refreshes_canonical_csp_before_final_host_render() -> None:
    """The host consumes canonical _headers, not the artifact's private copy."""
    command = json.loads(PACKAGE.read_text(encoding="utf-8"))["scripts"]["build:site"]
    steps = [step.strip() for step in command.split("&&")]
    assemble = steps.index("python3 scripts/pseo/build_site.py")
    refresh = steps.index("npm run csp:refresh")
    final_host = max(i for i, step in enumerate(steps) if step == "npm run host-contract:render")
    assert assemble < refresh < final_host, "canonical CSP must bind final HTML before host configuration"


def test_package_refreshes_canonical_csp_from_downloaded_artifact() -> None:
    workflow = (ROOT / ".github/workflows/netcup-release.yml").read_text(encoding="utf-8")
    package = workflow.split("  package:\n", 1)[1].split("  stage:\n", 1)[0]
    clean = package.index("git diff --quiet")
    refresh = package.index("python3 scripts/site/csp_contract.py --write _headers --root _site")
    verify = package.index("python3 scripts/site/test_csp_contract.py")
    render = package.index("node scripts/migration/netcup/render.mjs")
    pack = package.index("python3 deploy/netcup/package_release.py")
    assert clean < refresh < verify < render < pack


def _headers_with_script_src(
    script_src: str,
    extra_global: str = "",
    style_src: str = "'self' 'unsafe-hashes'",
) -> str:
    return (
        "/*\n"
        f"  Content-Security-Policy: default-src 'self'; img-src 'self' data: https://i.ytimg.com "
        "https://www.google-analytics.com https://region1.google-analytics.com; "
        f"style-src {style_src}; "
        f"script-src {script_src}; "
        "script-src-attr 'none'; frame-src 'self' https://www.youtube-nocookie.com "
        "https://challenges.cloudflare.com; connect-src 'self' https://challenges.cloudflare.com "
        "https://www.google-analytics.com https://region1.google-analytics.com "
        "https://*.clarity.ms; "
        "object-src 'none'; form-action 'self'; base-uri 'self'; frame-ancestors 'self'; "
        "upgrade-insecure-requests\n"
        "  Strict-Transport-Security: max-age=31536000; includeSubDomains; preload\n"
        "  X-Frame-Options: SAMEORIGIN\n"
        "  X-Content-Type-Options: nosniff\n"
        "  Referrer-Policy: strict-origin-when-cross-origin\n"
        "  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), "
        "usb=(), interest-cohort=()\n"
        f"{extra_global}"
    )


def test_unsafe_inline_fails() -> None:
    text = _headers_with_script_src("'self' 'unsafe-inline'")
    directives = csp_directives_from_text(text)
    errors = evaluate_security_headers(directives, parse_header_rules(text))
    assert any("unsafe-inline" in item for item in errors), errors


def test_style_unsafe_inline_fails() -> None:
    text = _headers_with_script_src("'self'", style_src="'self' 'unsafe-inline'")
    directives = csp_directives_from_text(text)
    errors = evaluate_security_headers(directives, parse_header_rules(text))
    assert any("style-src" in item and "unsafe-inline" in item for item in errors), errors


def test_missing_security_headers_fail() -> None:
    text = (
        "/*\n"
        "  Content-Security-Policy: default-src 'self'; script-src 'self'; "
        "script-src-attr 'none'; form-action 'none'; frame-ancestors 'none'\n"
    )
    directives = csp_directives_from_text(text)
    errors = evaluate_security_headers(directives, parse_header_rules(text))
    assert any("HSTS" in item for item in errors), errors
    assert any("X-Frame-Options" in item for item in errors), errors
    assert any("nosniff" in item for item in errors), errors
    assert any("Referrer-Policy" in item for item in errors), errors
    assert any("Permissions-Policy" in item for item in errors), errors
    assert any("form-action" in item for item in errors), errors


def test_new_third_party_host_fails() -> None:
    text = _headers_with_script_src("'self' https://evil.example")
    directives = csp_directives_from_text(text)
    errors = evaluate_security_headers(directives, parse_header_rules(text))
    assert any("unexpected third-party" in item for item in errors), errors


def test_exact_ga4_measurement_hosts_pass_without_ads() -> None:
    text = _headers_with_script_src(
        "'self' https://challenges.cloudflare.com https://www.googletagmanager.com "
        "https://www.clarity.ms https://scripts.clarity.ms"
    )
    directives = csp_directives_from_text(text)
    errors = evaluate_security_headers(directives, parse_header_rules(text))
    assert errors == []
    assert "bing.com" not in text, "Clarity advertising cookie sync must stay blocked"


def test_ads_doubleclick_and_ga_wildcards_remain_forbidden() -> None:
    base = _headers_with_script_src(
        "'self' https://challenges.cloudflare.com https://www.googletagmanager.com"
    )
    for forbidden in (
        "https://googleads.g.doubleclick.net",
        "https://www.googleadservices.com",
        "https://*.google-analytics.com",
    ):
        text = base.replace(
            "connect-src 'self'",
            f"connect-src 'self' {forbidden}",
        )
        errors = evaluate_security_headers(
            csp_directives_from_text(text), parse_header_rules(text)
        )
        assert any("connect-src" in item for item in errors), (forbidden, errors)


def test_wildcard_or_unsafe_eval_fails() -> None:
    text = _headers_with_script_src("'self' * 'unsafe-eval'")
    directives = csp_directives_from_text(text)
    errors = evaluate_security_headers(directives, parse_header_rules(text))
    assert any("script-src controls" in item for item in errors), errors


def test_permissions_policy_must_keep_every_denial() -> None:
    text = _headers_with_script_src(
        "'self' https://challenges.cloudflare.com",
        extra_global="  Permissions-Policy: camera=()\n",
    )
    directives = csp_directives_from_text(text)
    errors = evaluate_security_headers(directives, parse_header_rules(text))
    assert any("Permissions-Policy must deny" in item for item in errors), errors


def test_apply_script_src_hashes_is_noop_without_csp() -> None:
    stub = "/*\n  X-Robots-Tag: all\n"
    assert apply_script_src_hashes(stub, ["'sha256-aaa='"]) == stub


def test_apply_script_src_hashes_round_trip() -> None:
    original = _headers_with_script_src("'self' 'sha256-oldhash==' https://challenges.cloudflare.com")
    updated = apply_script_src_hashes(original, ["'sha256-aaa='", "'sha256-bbb='"])
    directives = csp_directives_from_text(updated)
    assert set(directives["script-src"]) == {
        "'self'", "https://challenges.cloudflare.com", "'sha256-aaa='", "'sha256-bbb='",
    }


def test_apply_style_src_hashes_round_trip() -> None:
    original = _headers_with_script_src(
        "'self'", style_src="'self' 'unsafe-hashes' 'sha256-oldhash=='"
    )
    updated = apply_style_src_hashes(original, ["'sha256-aaa='", "'sha256-bbb='"])
    style_src = csp_directives_from_text(updated)["style-src"]
    assert "'self'" in style_src
    assert "'unsafe-hashes'" in style_src
    assert "'sha256-aaa='" in style_src
    assert "'sha256-bbb='" in style_src
    assert "'sha256-oldhash=='" not in style_src


def test_corporate_hash_refresh_preserves_independent_worker_policy() -> None:
    portal = _headers_with_script_src("'self'")
    worker = "/bim/web/modelagem-step.mjs\n  Content-Security-Policy: script-src 'self' 'unsafe-eval'\n"
    updated = apply_script_src_hashes(portal + worker, ["'sha256-example='"])
    assert updated.endswith(worker)
    assert "'sha256-example='" in csp_directives_from_text(updated)["script-src"]


def test_hash_refresh_is_idempotent_and_preserves_header_indentation() -> None:
    original = _headers_with_script_src("'self' 'sha256-oldhash=='").replace(
        "  Content-Security-Policy:", "        Content-Security-Policy:"
    )
    once = apply_script_src_hashes(original, ["'sha256-aaa='"])
    twice = apply_script_src_hashes(once, ["'sha256-aaa='"])
    assert twice == once
    csp_line = next(line for line in twice.splitlines() if "Content-Security-Policy:" in line)
    assert csp_line.startswith("  Content-Security-Policy:")
    assert not csp_line.startswith("    Content-Security-Policy:")


def test_style_parser_covers_blocks_and_attributes() -> None:
    blocks, attributes = parse_styles(
        '<div style="--bar: 25%"></div><style>.safe { color: green }</style>'
    )
    assert blocks == [".safe { color: green }"]
    assert attributes == ["--bar: 25%"]


def wallet_policy_errors(route: str, value: str) -> list[str]:
    errors = []
    wallet = _policy(value)
    if not set(FIREBASE_AUTH_CONNECTIONS) <= set(wallet.get("connect-src", [])):
        errors.append(f"Wallet CSP blocks Firebase Auth: {route}")
    frames = set(wallet.get("frame-src", []))
    popup_script = FIREBASE_POPUP_SCRIPT in wallet.get("script-src", [])
    if route in WALLET_ISOLATED_DOCUMENTS:
        if popup_script or frames.intersection(FIREBASE_POPUP_FRAMES):
            errors.append(f"Isolated wallet should open social login in the catalogue: {route}")
    elif not popup_script or not set(FIREBASE_POPUP_FRAMES) <= frames:
        errors.append(f"Wallet CSP blocks Firebase OAuth: {route}")
    if len(value.encode("utf-8")) > 7168:
        errors.append(f"Wallet CSP exceeds 7168 bytes: {route}")
    return errors


def test_isolated_wallet_policy_accepts_token_auth_and_rejects_popup_sources() -> None:
    base = "default-src 'none'; script-src 'self'; connect-src 'self' " + " ".join(FIREBASE_AUTH_CONNECTIONS) + "; frame-src 'none'"
    for route in WALLET_ISOLATED_DOCUMENTS:
        assert wallet_policy_errors(route, base) == []
        assert wallet_policy_errors(route, base.replace("script-src 'self'", "script-src 'self' " + FIREBASE_POPUP_SCRIPT))
        assert wallet_policy_errors(route, base.replace("frame-src 'none'", "frame-src " + FIREBASE_POPUP_FRAMES[0]))
        assert wallet_policy_errors(route, base.replace(FIREBASE_AUTH_CONNECTIONS[0], ""))
    assert wallet_policy_errors("/ferramentas/", base), "the catalogue still requires its social login policy"


def evaluate_live() -> tuple[list[str], Counter[str], Counter[str], Counter[str]]:
    verify_parser_is_fail_closed()
    text = HEADERS.read_text(encoding="utf-8")
    directives = csp_directives_from_text(text)
    rules = parse_header_rules(text)
    errors = evaluate_security_headers(directives, rules)
    for route in WALLET_DOCUMENTS:
        path = route.lstrip("/") + ("index.html" if route.endswith("/") else "")
        if not (SITE / path).is_file():
            errors.append(f"Wallet document missing from the artifact: {route}")
            continue
        value = rules.get(route, {}).get("content-security-policy", "")
        if not value:
            errors.append(f"Wallet document has no scoped CSP: {route}")
            continue
        errors.extend(wallet_policy_errors(route, value))
    order_policy = rules.get(PROJECT_ORDERS_DOCUMENT, {}).get("content-security-policy", "")
    if not (SITE / "projetos-prontos/pedidos/index.html").is_file():
        errors.append("Project orders document missing from the artifact")
    if not order_policy:
        errors.append("Project orders document has no scoped CSP")
    else:
        errors.extend(evaluate_project_order_policy(_policy(order_policy)))
    for route, values in rules.items():
        if route in (*WALLET_DOCUMENTS, PROJECT_ORDERS_DOCUMENT) or "content-security-policy" not in values:
            continue
        if any(origin in values["content-security-policy"]
               for origin in (*FIREBASE_AUTH_CONNECTIONS, FIREBASE_POPUP_SCRIPT, *FIREBASE_POPUP_FRAMES)):
            errors.append(f"Unrelated policy authorizes wallet origins: {route}")
    script_src = set(directives.get("script-src", []))
    style_src = set(directives.get("style-src", []))

    csp_line = next(
        (line.strip() for line in text.splitlines() if line.strip().lower().startswith("content-security-policy:")),
        "",
    )
    if len(csp_line.encode("utf-8")) > 7168:
        errors.append(f"Content-Security-Policy header exceeds 7168 bytes: {len(csp_line.encode('utf-8'))}")

    package = json.loads(PACKAGE.read_text(encoding="utf-8"))
    if package.get("scripts", {}).get("test:csp-browser") != "node scripts/site/test_csp_browser.mjs":
        errors.append("package.json must expose the CSP browser canary")
    workflow = SITE_CI.read_text(encoding="utf-8")
    if "npm run test:csp-browser" not in workflow or 'CSP_BROWSER_REQUIRED: "1"' not in workflow:
        errors.append("site-ci must run the CSP browser canary fail-closed")

    disposition = parse_header_rules(text).get(DOWNLOADABLE, {}).get("content-disposition", "")
    if "attachment" not in disposition.lower():
        errors.append(f"{DOWNLOADABLE} must send Content-Disposition attachment")

    observed = executable_inline_hashes(SITE)
    authorized = {token for token in script_src if token.startswith("'sha256-")}
    generated_src = set(
        csp_directives_from_text(apply_script_src_hashes(text, list(observed))).get("script-src", [])
    )
    generated_hashes = {token for token in generated_src if token.startswith("'sha256-")}
    if generated_hashes != set(observed):
        errors.append("CSP hash generator did not reproduce the executable-inline census")
    missing = set(observed) - authorized
    stale = authorized - set(observed)
    if missing:
        errors.append(f"{len(missing)} executable inline script hash(es) are missing")
    if stale:
        errors.append(f"{len(stale)} stale inline script hash(es) remain in CSP")

    style_blocks, style_attributes = inline_style_hashes(SITE)
    observed_styles = style_blocks + style_attributes
    authorized_styles = {token for token in style_src if token.startswith("'sha256-")}
    generated_style_src = set(
        csp_directives_from_text(apply_artifact_csp_hashes(text, SITE)).get("style-src", [])
    )
    generated_style_hashes = {
        token for token in generated_style_src if token.startswith("'sha256-")
    }
    if generated_style_hashes != set(observed_styles):
        errors.append("CSP hash generator did not reproduce the inline-style census")
    missing_styles = set(observed_styles) - authorized_styles
    stale_styles = authorized_styles - set(observed_styles)
    if missing_styles:
        errors.append(f"{len(missing_styles)} inline style hash(es) are missing")
    if stale_styles:
        errors.append(f"{len(stale_styles)} stale inline style hash(es) remain in CSP")
    return errors, observed, style_blocks, style_attributes


def main() -> int:
    tests = [v for k, v in list(globals().items()) if k.startswith("test_") and callable(v)]
    failed = 0
    for test in tests:
        try:
            test()
            print("OK", test.__name__)
        except Exception as exc:  # noqa: BLE001
            failed += 1
            print("FAIL", test.__name__, exc)
    errors, observed, style_blocks, style_attributes = evaluate_live()
    if errors:
        for error in errors:
            print(f"FAIL {error}")
        return 1
    print(
        "CSP_CONTRACT_OK "
        f"html={len(list(SITE.rglob('*.html')))} "
        f"inline_scripts={sum(observed.values())}/{len(observed)} "
        f"style_blocks={sum(style_blocks.values())}/{len(style_blocks)} "
        f"style_attributes={sum(style_attributes.values())}/{len(style_attributes)}"
    )
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
