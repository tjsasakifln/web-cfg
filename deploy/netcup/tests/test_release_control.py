from __future__ import annotations

import functools
import hashlib
import http.server
import json
import os
import shutil
import subprocess
import sys
import tarfile
import threading
import urllib.error
import urllib.request
from pathlib import Path
from typing import Self

import pytest

from deploy.netcup.lib import release_control as control
from deploy.netcup.lib import schedule_gate as schedule
from deploy.netcup.lib.runtime_launcher import runtime_environment
from deploy.netcup.lib.schedule_gate import validate_gate
from deploy.netcup.package_release import build_release, sha256_file

REPO_ROOT = Path(__file__).resolve().parents[3]


@pytest.fixture(scope="module", autouse=True)
def private_dependency_fixture(tmp_path_factory: pytest.TempPathFactory):
    # These release-controller tests repeatedly build small fixture archives.
    # The actual installed closure is smoke-tested after packaging in CI.
    directory = tmp_path_factory.mktemp("private-runtime-deps")
    for name in ("package.json", "package-lock.json"):
        (directory / name).write_text("{}\n", encoding="utf-8")
    for package in ("firebase-admin", "firebase-admin/node_modules/nested-fixture"):
        package_dir = directory / "node_modules" / package
        package_dir.mkdir(parents=True)
        (package_dir / "package.json").write_text("{}\n", encoding="utf-8")
    with pytest.MonkeyPatch.context() as monkeypatch:
        monkeypatch.setattr("deploy.netcup.package_release.TOOLS_COMMERCE_DEPS", directory)
        # Keep control-plane unit fixtures small. The real scientific closure
        # and calculations are tested before and after extraction in CI.
        science = directory / "science"
        science.mkdir()
        (science / "requirements.lock").write_text("fixture==1\n")
        (science / "license-inventory.json").write_text("[]\n")
        binary = science / "python/bin/python3.12"
        binary.parent.mkdir(parents=True)
        binary.write_bytes(b"\x7fELFcontrolled-unit-fixture")
        binary.chmod(0o755)
        patches = []
        for relative in ("sectionproperties/pre/pre.py", "concreteproperties/analysis_section.py"):
            file = science / "python/lib/python3.12/site-packages" / relative
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text("# controlled unit fixture\n")
            patches.append({"path": relative, "modified_sha256": sha256_file(file)})
        (science / "runtime-manifest.json").write_text(json.dumps({
            "schema":"confenge.science-runtime/v1", "platform":"linux-x86_64-gnu",
            "python":"3.12.16", "triangle_included":False, "patches":patches,
            "requirements_sha256":sha256_file(science / "requirements.lock"),
            "licenses_sha256":sha256_file(science / "license-inventory.json"),
        }))
        monkeypatch.setattr("deploy.netcup.package_release.SCIENCE_TOOLS", science)
        yield


def test_live_intel_overlay_paths_are_explicit() -> None:
    assert not control.is_live_intel_overlay("_site/oportunidades/abc/index.html")
    assert control.is_live_intel_overlay("_site/sitemap-oportunidades.xml")
    assert control.is_live_intel_overlay("_site/sitemap-index.xml")
    assert control.is_live_intel_overlay("_site/ferramentas/index.html")
    assert control.is_live_intel_overlay(
        "data/live_intelligence/accepted/opportunities.json"
    )
    assert not control.is_live_intel_overlay(
        "data/live_intelligence/official/manifest.json"
    )
    assert not control.is_live_intel_overlay("_site/index.html")
    assert not control.is_live_intel_overlay("netlify/functions/lead.cjs")
    assert not control.is_live_intel_withdrawal(
        "_site/oportunidades/pe-2026-000188-reforma-ubs-londrina-pr/index.html"
    )
    assert control.is_live_intel_withdrawal("_site/sitemap-oportunidades.xml")
    assert not control.is_live_intel_withdrawal("_site/ferramentas/index.html")
    assert not control.is_live_intel_withdrawal("_site/sitemap-index.xml")
    assert control.is_release_ephemeral(
        "scripts/live_intelligence/__pycache__/publish.cpython-313.pyc"
    )
    assert not control.is_release_ephemeral("scripts/live_intelligence/publish.py")
SHA_A = "a" * 40
SHA_B = "b" * 40
SHA_C = "c" * 40


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, _format: str, *_args: object) -> None:
        return


@pytest.fixture
def host(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    root = tmp_path / "host"
    monkeypatch.setenv("CONFENGE_RELEASE_TEST_MODE", "1")
    monkeypatch.setenv("CONFENGE_RELEASE_ROOT", str(root))
    monkeypatch.setenv("CONFENGE_ORIGIN_HOST", "confenge.com.br")
    monkeypatch.setenv("CONFENGE_NEWS_DIR", str(tmp_path / "contract-news-public"))
    monkeypatch.setattr(control, "CACHE_TRANSITION_MIN_AGE_SECONDS", 0)
    return root


def make_site(tmp_path: Path, sha: str) -> Path:
    site = tmp_path / f"site-{sha[0]}"
    well_known = site / ".well-known"
    well_known.mkdir(parents=True)
    news = site / "noticias/contratos-publicos"
    news.mkdir(parents=True)
    for name in ("index.html", "sitemap.xml", "news-sitemap.xml", "feed.xml"):
        shutil.copy2(REPO_ROOT / "noticias/contratos-publicos" / name, news / name)
    artifact_hash = sha256_file(Path(__file__))
    manifest_hash = sha256_file(REPO_ROOT / "deploy" / "netcup" / "package_release.py")
    (site / "404.html").write_text(
        "<!doctype html><html lang='pt-BR'><body>Página não encontrada</body></html>\n",
        encoding="utf-8",
    )
    css = f"body {{ color: #06182d; }} /* {sha} */\n".encode()
    css_sha = hashlib.sha256(css).hexdigest()
    css_href = f"/assets/css/styles.{css_sha[:12]}.css"
    css_asset = site / css_href.lstrip("/")
    css_asset.parent.mkdir(parents=True)
    css_asset.write_bytes(css)
    (site / "styles.css").write_bytes(css)
    (site / "index.html").write_text(
        "<!doctype html><html lang='pt-BR'><head>"
        f"<link rel='stylesheet' href='{css_href}'>"
        "</head><body>CONFENGE</body></html>\n",
        encoding="utf-8",
    )
    (well_known / "css-assets.json").write_text(
        json.dumps(
            {
                "schema_version": "1.0.0",
                "source": "scripts.site.fingerprint_css",
                "files": {
                    "styles.css": {
                        "sha256": css_sha,
                        "hash": css_sha[:12],
                        "href": css_href,
                    }
                },
            },
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    identity = {
        "schema_version": "1.2.0",
        "commit": sha,
        "build_time": "2026-08-26T12:00:00Z",
        "artifact_hash": artifact_hash,
        "manifest_hash": manifest_hash,
    }
    build_manifest = {
        "schema_version": "1.0.0",
        "commit": sha,
        "artifact_hash": artifact_hash,
        "manifest_hash": manifest_hash,
    }
    pseo = {"schema_version": "1.0.0", "web_cfg_sha": sha}
    release_result = {
        "commit": sha,
        "web_cfg_sha": sha,
        "artifact_hash": artifact_hash,
        "manifest_hash": manifest_hash,
        "status": "BUILT",
    }
    for name, payload in (
        ("build-info.json", identity),
        ("build-manifest.json", build_manifest),
        ("pseo-build.json", pseo),
        ("release-result.json", release_result),
    ):
        (well_known / name).write_text(
            json.dumps(payload, sort_keys=True) + "\n", encoding="utf-8"
        )
    return site


def make_host_contract(tmp_path: Path) -> Path:
    output = tmp_path / "host-contract"
    subprocess.run(
        [
            "node",
            "scripts/migration/netcup/render.mjs",
            "--root",
            str(REPO_ROOT),
            "--output",
            str(output),
        ],
        cwd=REPO_ROOT,
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    )
    return output


def make_incoming(tmp_path: Path, host: Path, sha: str) -> dict[str, Path]:
    site = make_site(tmp_path, sha)
    output = tmp_path / f"package-{sha[0]}"
    result = build_release(
        repo_root=REPO_ROOT,
        site=site,
        host_contract=make_host_contract(tmp_path),
        output_dir=output,
        sha=sha,
        node_version="v22.19.0",
        python_version="3.12.10",
        ci_run_id="1234",
        ci_run_url="https://github.com/tjsasakifln/web-cfg/actions/runs/1234",
        source_date_epoch=1787756400,
    )
    incoming = host / "incoming" / sha
    incoming.mkdir(parents=True)
    for path in result.values():
        shutil.copy2(path, incoming / path.name)
    return {key: incoming / path.name for key, path in result.items()}


class LiveServer:
    def __init__(self, root: Path):
        handler = functools.partial(
            QuietHandler, directory=str(root / "current" / "_site")
        )
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    def __enter__(self) -> Self:
        self.thread.start()
        os.environ["CONFENGE_LOCAL_ORIGIN"] = (
            f"http://127.0.0.1:{self.server.server_port}"
        )
        return self

    def __exit__(self, *_args: object) -> None:
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)
        os.environ.pop("CONFENGE_LOCAL_ORIGIN", None)


def test_stage_valid_and_verify(host: Path, tmp_path: Path) -> None:
    make_incoming(tmp_path, host, SHA_A)
    manifest = control.stage_release(SHA_A)
    assert manifest["commit"] == SHA_A
    verified = control.verify_release(SHA_A)
    assert verified["artifact"]["sha256"] == manifest["artifact"]["sha256"]
    assert not os.path.lexists(host / "current")


def test_runtime_identity_is_derived_from_the_current_immutable_release(
    host: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    make_incoming(tmp_path, host, SHA_A)
    control.stage_release(SHA_A)
    control.atomic_release_link(host, "current", SHA_A)
    monkeypatch.setenv("NODE_ENV", "production")
    monkeypatch.setenv("RUNTIME_PORT", "18100")
    monkeypatch.setenv("CONFENGE_STORAGE_BACKEND", "filesystem")
    monkeypatch.setenv("CONFENGE_STORAGE_DIR", "/var/lib/confenge-web")
    release, env = runtime_environment(host)
    manifest = json.loads(
        (release / "metadata" / "release-manifest.json").read_text(encoding="utf-8")
    )
    assert env["RUNTIME_RELEASE_SHA"] == SHA_A
    assert env["RUNTIME_PORT"] == "18100"
    assert env["RUNTIME_PUBLIC_ARTIFACT_HASH"] == manifest["public_artifact"]["artifact_hash"]
    assert env["RUNTIME_RELEASE_BUNDLE_HASH"] == manifest["artifact"]["sha256"]


def test_schedule_gate_refuses_double_execution_until_legacy_disablement_is_bound(
    host: Path, tmp_path: Path
) -> None:
    make_incoming(tmp_path, host, SHA_A)
    control.stage_release(SHA_A)
    control.atomic_release_link(host, "current", SHA_A)
    with pytest.raises(control.ReleaseError, match="gate is absent"):
        validate_gate(host, "search-observation-tick")
    gate_path = host / "shared" / "schedule-cutover.json"
    gate = {
        "schema": "confenge.schedule-cutover/v1",
        "authorized_release_sha": SHA_A,
        "legacy_executor": {
            "netlify_search_observation_disabled": False,
            "disabled_at": "2026-08-26T12:00:00Z",
            "evidence": "netlify-config-evidence",
        },
        "jobs": {"search-observation-tick": True},
    }
    gate_path.write_text(json.dumps(gate) + "\n", encoding="utf-8")
    gate_path.chmod(0o640)
    with pytest.raises(control.ReleaseError, match="disablement is not proven"):
        validate_gate(host, "search-observation-tick")
    gate["legacy_executor"]["netlify_search_observation_disabled"] = True
    gate_path.write_text(json.dumps(gate) + "\n", encoding="utf-8")
    assert validate_gate(host, "search-observation-tick")["authorized_release_sha"] == SHA_A


def test_retention_gate_and_runner_are_sha_bound_without_a_legacy_executor(
    host: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    make_incoming(tmp_path, host, SHA_A)
    control.stage_release(SHA_A)
    control.atomic_release_link(host, "current", SHA_A)
    gate_path = host / "shared" / "schedule-cutover.json"
    gate = {
        "schema": "confenge.schedule-cutover/v1",
        "authorized_release_sha": SHA_A,
        "jobs": {"storage-retention": True},
    }
    gate_path.write_text(json.dumps(gate) + "\n", encoding="utf-8")
    gate_path.chmod(0o640)
    assert schedule.validate_gate(host, "storage-retention")["authorized_release_sha"] == SHA_A
    monkeypatch.setattr(schedule, "expected_gate_gid", lambda: os.getgid() + 1)
    with pytest.raises(control.ReleaseError, match="confenge-web group-owned"):
        schedule.validate_gate(host, "storage-retention")
    monkeypatch.setattr(schedule, "expected_gate_gid", os.getgid)

    observed: dict[str, object] = {}

    def fake_run(command, **kwargs):
        observed.update({"command": command, **kwargs})
        return subprocess.CompletedProcess(command, 2)

    monkeypatch.setattr(schedule.subprocess, "run", fake_run)
    release = host / "releases" / SHA_A
    _, gate_descriptor = schedule.open_validated_gate(host, "storage-retention")
    lock_descriptor = schedule.acquire_job_lock(host, "storage-retention")
    try:
        with control.deploy_lock(host) as deploy_descriptor:
            assert (
                schedule.run_retention(
                    host,
                    release,
                    {"CONFENGE_STORAGE_DIR": "/var/lib/confenge-web"},
                    gate_descriptor,
                    lock_descriptor,
                    deploy_descriptor,
                )
                == 2
            )
    finally:
        os.close(gate_descriptor)
        os.close(lock_descriptor)
    assert observed["command"] == [
        "node",
        str(release / "scripts" / "storage" / "retention.mjs"),
        "--store",
        "/var/lib/confenge-web",
        "--apply",
    ]
    assert observed["cwd"] == release
    assert observed["check"] is False
    with pytest.raises(control.ReleaseError, match="path must match"):
        schedule.run_retention(
            host,
            release,
            {"CONFENGE_STORAGE_DIR": "/tmp/not-authoritative"},
            gate_descriptor,
            lock_descriptor,
            deploy_descriptor,
        )
    gate["authorized_release_sha"] = SHA_B
    gate_path.write_text(json.dumps(gate) + "\n", encoding="utf-8")
    with pytest.raises(control.ReleaseError, match="authorization is not proven"):
        schedule.validate_gate(host, "storage-retention")


def test_schedule_runner_refuses_release_flip_after_gate_validation(
    host: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    called = False
    monkeypatch.setattr(
        schedule,
        "open_validated_gate",
        lambda _root, _job: (
            {"authorized_release_sha": SHA_A},
            os.open("/dev/null", os.O_RDONLY),
        ),
    )
    monkeypatch.setattr(
        schedule,
        "runtime_environment",
        lambda _root: (
            host / "releases" / SHA_B,
            {"CONFENGE_STORAGE_DIR": "/var/lib/confenge-web"},
        ),
    )

    def fake_run_retention(*_args: object) -> int:
        nonlocal called
        called = True
        return 0

    monkeypatch.setattr(schedule, "run_retention", fake_run_retention)
    assert schedule.main(["storage-retention"]) == 78
    assert called is False


def test_schedule_gate_rejects_non_object_json(host: Path) -> None:
    shared = host / "shared"
    shared.mkdir(parents=True)
    gate_path = shared / "schedule-cutover.json"
    gate_path.write_text("[]\n", encoding="utf-8")
    gate_path.chmod(0o640)
    with pytest.raises(control.ReleaseError, match="gate is invalid"):
        schedule.validate_gate(host, "storage-retention")


def test_retention_lock_is_exclusive_and_non_blocking(host: Path) -> None:
    (host / "shared").mkdir(parents=True)
    first = schedule.acquire_job_lock(host, "storage-retention")
    try:
        with pytest.raises(control.ReleaseError, match="lock is already held"):
            schedule.acquire_job_lock(host, "storage-retention")
    finally:
        os.close(first)
    second = schedule.acquire_job_lock(host, "storage-retention")
    os.close(second)


def test_short_sha_is_rejected(host: Path) -> None:
    with pytest.raises(control.ReleaseError, match="exactly 40"):
        control.stage_release("abc123")


def test_checksum_invalid_is_rejected(host: Path, tmp_path: Path) -> None:
    incoming = make_incoming(tmp_path, host, SHA_A)
    with incoming["artifact"].open("ab") as handle:
        handle.write(b"corruption")
    with pytest.raises(control.ReleaseError, match="checksum mismatch"):
        control.stage_release(SHA_A)
    assert not (host / "releases" / SHA_A).exists()


def test_sha_mismatch_is_rejected(host: Path, tmp_path: Path) -> None:
    incoming = make_incoming(tmp_path, host, SHA_A)
    manifest = json.loads(incoming["manifest"].read_text(encoding="utf-8"))
    manifest["commit"] = SHA_B
    incoming["manifest"].write_text(json.dumps(manifest) + "\n", encoding="utf-8")
    with pytest.raises(control.ReleaseError, match="repo/SHA mismatch"):
        control.stage_release(SHA_A)


def test_expected_artifact_binding_applies_only_to_the_candidate_sha(
    host: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    incoming = make_incoming(tmp_path, host, SHA_A)
    actual = control.sha256_file(incoming["artifact"])
    wrong = "0" * 64 if actual != "0" * 64 else "1" * 64

    # A candidate verified by the local runner must be the same bundle received
    # by the host, even though its own envelope is internally self-consistent.
    monkeypatch.setenv("CONFENGE_EXPECTED_RELEASE_SHA", SHA_A)
    monkeypatch.setenv("CONFENGE_EXPECTED_RELEASE_ARTIFACT_SHA256", wrong)
    with pytest.raises(control.ReleaseError, match="locally verified release artifact"):
        control.validate_incoming(host, SHA_A)

    # The candidate binding must not be misapplied to an older rollback target.
    monkeypatch.setenv("CONFENGE_EXPECTED_RELEASE_SHA", SHA_B)
    package, _ = control.validate_incoming(host, SHA_A)
    assert package == incoming["artifact"]


def test_release_verification_binds_the_stored_files_manifest_to_the_package(
    host: Path, tmp_path: Path
) -> None:
    make_incoming(tmp_path, host, SHA_A)
    control.stage_release(SHA_A)
    release = host / "releases" / SHA_A
    page = release / "_site/index.html"
    page.write_text("<main>tampered after extraction</main>\n", encoding="utf-8")
    files_manifest = release / "metadata/files.sha256"
    rewritten = []
    for line in files_manifest.read_text(encoding="utf-8").splitlines():
        if line.endswith("  _site/index.html"):
            line = f"{control.sha256_file(page)}  _site/index.html"
        rewritten.append(line)
    files_manifest.write_text("\n".join(rewritten) + "\n", encoding="utf-8")

    # Re-hashing both the modified body and its mutable local ledger used to
    # satisfy tree verification. The uploaded tar member is now the authority.
    assert control.verify_release_tree(host, SHA_A)["commit"] == SHA_A
    with pytest.raises(
        control.ReleaseError,
        match="stored metadata/files.sha256 differs from the immutable incoming package",
    ):
        control.verify_release_envelope_and_tree(host, SHA_A)
    with pytest.raises(
        control.ReleaseError,
        match="stored metadata/files.sha256 differs from the immutable incoming package",
    ):
        control.stage_release(SHA_A)


def test_promote_is_atomic_and_live_identity_matches(
    host: Path, tmp_path: Path
) -> None:
    make_incoming(tmp_path, host, SHA_A)
    control.stage_release(SHA_A)
    with LiveServer(host):
        control.promote_release(SHA_A, None)
        assert (host / "current").is_symlink()
        assert control.read_release_link(host, "current") == SHA_A
        with urllib.request.urlopen(
            os.environ["CONFENGE_LOCAL_ORIGIN"] + "/.well-known/build-info.json"
        ) as response:
            assert json.load(response)["commit"] == SHA_A


def _fingerprinted_css(release: Path) -> tuple[str, Path]:
    payload = json.loads(
        (release / "_site/.well-known/css-assets.json").read_text(encoding="utf-8")
    )
    rel = "_site/" + payload["files"]["styles.css"]["href"].lstrip("/")
    return rel, release / rel


def test_promote_retains_exact_predecessor_assets_for_stale_html(
    host: Path, tmp_path: Path
) -> None:
    make_incoming(tmp_path / "a", host, SHA_A)
    make_incoming(tmp_path / "b", host, SHA_B)
    control.stage_release(SHA_A)
    control.stage_release(SHA_B)
    release_a = host / "releases" / SHA_A
    release_b = host / "releases" / SHA_B
    old_rel, old_asset = _fingerprinted_css(release_a)
    new_rel, new_asset = _fingerprinted_css(release_b)
    assert old_rel != new_rel
    old_digest = control.sha256_file(old_asset)
    new_digest = control.sha256_file(new_asset)

    with LiveServer(host):
        control.promote_release(SHA_A, None)
        control.promote_release(SHA_B, SHA_A)
        with urllib.request.urlopen(
            os.environ["CONFENGE_LOCAL_ORIGIN"] + "/" + old_rel.removeprefix("_site/")
        ) as response:
            assert hashlib.sha256(response.read()).hexdigest() == old_digest

    transition = json.loads(
        (release_b / control.CACHE_TRANSITION_MANIFEST).read_text(encoding="utf-8")
    )
    assert transition["predecessor_sha"] == SHA_A
    assert transition["files"] == {old_rel: old_digest}
    assert control.sha256_file(release_b / old_rel) == old_digest
    assert control.sha256_file(new_asset) == new_digest
    assert control.verify_release_envelope_and_tree(host, SHA_B)["commit"] == SHA_B


def test_second_rapid_promotion_is_blocked_before_swap(
    host: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    for index, sha in enumerate((SHA_A, SHA_B, SHA_C)):
        make_incoming(tmp_path / str(index), host, sha)
        control.stage_release(sha)
    with LiveServer(host):
        control.promote_release(SHA_A, None)
        control.promote_release(SHA_B, SHA_A)
        monkeypatch.setattr(control, "CACHE_TRANSITION_MIN_AGE_SECONDS", 300)
        control.rollback_release(SHA_A, expected_current=SHA_B)
        with pytest.raises(control.ReleaseError, match="guard is active"):
            control.rollback_release(SHA_C, expected_current=SHA_A)
    assert control.read_release_link(host, "current") == SHA_A
    assert not (host / "releases" / SHA_C / control.CACHE_TRANSITION_MANIFEST).exists()


def test_rollback_retains_assets_from_release_being_replaced(
    host: Path, tmp_path: Path
) -> None:
    make_incoming(tmp_path / "a", host, SHA_A)
    make_incoming(tmp_path / "b", host, SHA_B)
    control.stage_release(SHA_A)
    control.stage_release(SHA_B)
    release_a = host / "releases" / SHA_A
    release_b = host / "releases" / SHA_B
    b_rel, b_asset = _fingerprinted_css(release_b)
    b_digest = control.sha256_file(b_asset)
    with LiveServer(host):
        control.promote_release(SHA_A, None)
        control.promote_release(SHA_B, SHA_A)
        control.rollback_release(SHA_A, expected_current=SHA_B)
        with urllib.request.urlopen(
            os.environ["CONFENGE_LOCAL_ORIGIN"] + "/" + b_rel.removeprefix("_site/")
        ) as response:
            assert hashlib.sha256(response.read()).hexdigest() == b_digest
    transition = json.loads(
        (release_a / control.CACHE_TRANSITION_MANIFEST).read_text(encoding="utf-8")
    )
    assert transition["predecessor_sha"] == SHA_B
    assert transition["files"] == {b_rel: b_digest}


def test_cache_transition_rejects_mutable_paths_and_tampering(
    host: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert control.is_cache_transition_asset(
        "_site/assets/css/home-base.dff7df09001b.css"
    )
    assert control.is_cache_transition_asset(
        "_site/assets/archivo-var-latin-b19be0f7.woff2"
    )
    assert not control.is_cache_transition_asset("_site/styles.css")
    assert not control.is_cache_transition_asset("_site/assets/css/home-base.css")
    assert not control.is_cache_transition_asset("_site/assets/data.abcdef123456.json")
    make_incoming(tmp_path / "a", host, SHA_A)
    make_incoming(tmp_path / "b", host, SHA_B)
    control.stage_release(SHA_A)
    control.stage_release(SHA_B)
    release_a = host / "releases" / SHA_A
    release_b = host / "releases" / SHA_B
    old_rel, _old_asset = _fingerprinted_css(release_a)
    collision = release_b / old_rel
    collision.parent.mkdir(parents=True, exist_ok=True)
    collision.write_bytes(b"untrusted pre-existing bytes")
    with pytest.raises(control.ReleaseError, match="target already exists"):
        control._prepare_cache_transition(host, SHA_B, SHA_A)
    assert collision.read_bytes() == b"untrusted pre-existing bytes"
    collision.unlink()
    monkeypatch.setattr(control, "CACHE_TRANSITION_MAX_FILES", 0)
    with pytest.raises(control.ReleaseError, match="count exceeds fixed limit"):
        control._prepare_cache_transition(host, SHA_B, SHA_A)
    monkeypatch.setattr(control, "CACHE_TRANSITION_MAX_FILES", 512)
    with LiveServer(host):
        control.promote_release(SHA_A, None)
        control.promote_release(SHA_B, SHA_A)
    transition = json.loads(
        (release_b / control.CACHE_TRANSITION_MANIFEST).read_text(encoding="utf-8")
    )
    retained = release_b / next(iter(transition["files"]))
    retained.write_bytes(b"tampered")
    with pytest.raises(control.ReleaseError, match="checksum mismatch"):
        control.verify_release_envelope_and_tree(host, SHA_B)


def test_interrupted_cache_transition_is_journaled_and_retryable(
    host: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    make_incoming(tmp_path / "a", host, SHA_A)
    make_incoming(tmp_path / "b", host, SHA_B)
    control.stage_release(SHA_A)
    control.stage_release(SHA_B)
    original_write = Path.write_bytes
    crashed = {"done": False}

    def crash_after_asset_write(path: Path, body: bytes) -> int:
        written = original_write(path, body)
        if control.is_cache_transition_asset(
            path.relative_to(host / "releases" / SHA_B).as_posix()
        ) and not crashed["done"]:
            crashed["done"] = True
            raise KeyboardInterrupt("simulated host crash")
        return written

    monkeypatch.setattr(Path, "write_bytes", crash_after_asset_write)
    with pytest.raises(KeyboardInterrupt, match="simulated host crash"):
        control._prepare_cache_transition(host, SHA_B, SHA_A)
    journal = json.loads(
        (host / "releases" / SHA_B / control.CACHE_TRANSITION_MANIFEST).read_text(
            encoding="utf-8"
        )
    )
    assert journal["state"] == "PREPARING"
    monkeypatch.setattr(Path, "write_bytes", original_write)
    with LiveServer(host):
        control.promote_release(SHA_A, None)
        control.promote_release(SHA_B, SHA_A)
    ready = json.loads(
        (host / "releases" / SHA_B / control.CACHE_TRANSITION_MANIFEST).read_text(
            encoding="utf-8"
        )
    )
    assert ready["state"] == "READY"
    assert control.verify_release_envelope_and_tree(host, SHA_B)["commit"] == SHA_B


def test_cache_transition_extracts_source_tar_in_constant_passes(
    host: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    make_incoming(tmp_path / "a", host, SHA_A)
    make_incoming(tmp_path / "b", host, SHA_B)
    control.stage_release(SHA_A)
    control.stage_release(SHA_B)
    source_package = host / "incoming" / SHA_A / f"confenge-web-{SHA_A}.tar.gz"
    original_open = control.tarfile.open
    opens = {"source": 0}

    def counted_open(name, *args, **kwargs):
        if Path(name) == source_package:
            opens["source"] += 1
        return original_open(name, *args, **kwargs)

    monkeypatch.setattr(control.tarfile, "open", counted_open)
    control._prepare_cache_transition(host, SHA_B, SHA_A)
    # The ledger is checked before and after the write, while all selected
    # assets share one extraction pass. The count is independent of asset count.
    assert opens["source"] == 3


def test_concurrent_promote_is_refused_by_host_lock(host: Path) -> None:
    control.ensure_layout(host)
    with (
        control.deploy_lock(host),
        pytest.raises(control.ReleaseError, match="deploy lock busy"),
    ):
        control.promote_release(SHA_A, None)


def test_promote_rejects_a_stale_authorized_predecessor(
    host: Path, tmp_path: Path
) -> None:
    make_incoming(tmp_path, host, SHA_A)
    make_incoming(tmp_path, host, SHA_B)
    control.stage_release(SHA_A)
    control.stage_release(SHA_B)
    with LiveServer(host):
        control.promote_release(SHA_A, None)
        with pytest.raises(control.ReleaseError, match="changed since authorization"):
            control.promote_release(SHA_B, None)
    assert control.read_release_link(host, "current") == SHA_A


def test_promote_refuses_a_corrupt_recovery_predecessor_before_swap(
    host: Path, tmp_path: Path
) -> None:
    make_incoming(tmp_path / "a", host, SHA_A)
    make_incoming(tmp_path / "b", host, SHA_B)
    control.stage_release(SHA_A)
    control.stage_release(SHA_B)
    with LiveServer(host):
        control.promote_release(SHA_A, None)
        (host / "releases" / SHA_A / "_site/index.html").write_text(
            "<main>corrupted predecessor</main>\n", encoding="utf-8"
        )
        with pytest.raises(control.ReleaseError):
            control.promote_release(SHA_B, SHA_A)
    assert control.read_release_link(host, "current") == SHA_A
    assert control.read_release_link(host, "rollback") is None


def test_idempotent_promote_validates_the_real_rollback_predecessor(
    host: Path, tmp_path: Path
) -> None:
    make_incoming(tmp_path / "a", host, SHA_A)
    make_incoming(tmp_path / "b", host, SHA_B)
    control.stage_release(SHA_A)
    control.stage_release(SHA_B)
    with LiveServer(host):
        control.promote_release(SHA_A, None)
        control.promote_release(SHA_B, SHA_A)
        assert control.read_release_link(host, "rollback") == SHA_A
        (host / "releases" / SHA_A / "_site/index.html").write_text(
            "<main>corrupted rollback</main>\n", encoding="utf-8"
        )
        with pytest.raises(control.ReleaseError):
            control.promote_release(SHA_B, SHA_B)
    assert control.read_release_link(host, "current") == SHA_B
    assert control.read_release_link(host, "rollback") == SHA_A


def test_rollback_can_escape_a_corrupt_current_release(
    host: Path, tmp_path: Path
) -> None:
    make_incoming(tmp_path / "a", host, SHA_A)
    make_incoming(tmp_path / "b", host, SHA_B)
    control.stage_release(SHA_A)
    control.stage_release(SHA_B)
    with LiveServer(host):
        control.promote_release(SHA_A, None)
        control.promote_release(SHA_B, SHA_A)
        (host / "releases" / SHA_B / "_site/index.html").write_text(
            "<main>corrupted current release</main>\n", encoding="utf-8"
        )
        control.rollback_release(SHA_A, expected_current=SHA_B)
    assert control.read_release_link(host, "current") == SHA_A
    assert control.read_release_link(host, "rollback") == SHA_B


def test_served_inventory_requires_current_and_rejects_post_stage_injection(
    host: Path, tmp_path: Path
) -> None:
    make_incoming(tmp_path, host, SHA_A)
    control.stage_release(SHA_A)
    with pytest.raises(control.ReleaseError, match="current release mismatch"):
        control.served_html_inventory(SHA_A)
    with LiveServer(host):
        control.promote_release(SHA_A, None)
        inventory = control.served_html_inventory(SHA_A)
        assert inventory["schema"] == "confenge.served-html-inventory/v1"
        assert inventory["release_sha"] == SHA_A
        site = host / "releases" / SHA_A / "_site"
        assert inventory["non_html_sha256"] == {
            path.relative_to(site).as_posix(): control.sha256_file(path)
            for path in site.rglob("*") if path.is_file() and path.suffix != ".html"
        }
        assert inventory["html_sha256"]["index.html"] == control.sha256_file(
            host / "releases" / SHA_A / "_site/index.html"
        )
        assert inventory["http_dispositions"]["index.html"] == {
            "request_path": "/",
            "status": 200,
            "location": None,
            "final_status": 200,
            "effective_html_path": "index.html",
            "sha256": inventory["html_sha256"]["index.html"],
        }
        assert inventory["build_info"]["commit"] == SHA_A
        rogue = (
            host
            / "releases"
            / SHA_A
            / "_site/oportunidades/nao-aceita-pelo-produtor/index.html"
        )
        rogue.parent.mkdir(parents=True)
        rogue.write_text("<main>injetada</main>\n", encoding="utf-8")
        with pytest.raises(control.ReleaseError, match="file set mismatch"):
            control.served_html_inventory(SHA_A)


def test_served_inventory_resolves_contract_redirects_and_gone_without_route_allowlist(
    host: Path, tmp_path: Path
) -> None:
    site = make_site(tmp_path, SHA_A)
    contract_dir = make_host_contract(tmp_path)
    contract = json.loads(
        (contract_dir / "contract.normalized.json").read_text(encoding="utf-8")
    )
    aliases = [
        rule
        for rule in contract["routes"]
        if rule["from"]["kind"] == "path"
        and rule["from"]["match"] == "exact"
        and rule["action"] == "redirect"
        and rule["force"] is True
        and rule["status"] in {301, 302}
        and rule["to"]["absolute"] is False
        and ":splat" not in rule["to"]["pathname"]
        and rule["to"]["fragment"] is None
    ][:2]
    gone = next(
        rule
        for rule in contract["routes"]
        if rule["from"]["kind"] == "path"
        and rule["from"]["match"] == "exact"
        and rule["action"] == "gone"
        and not rule["from"]["path"].endswith(".html")
    )
    assert len(aliases) == 2

    def html_rel(path: str) -> str:
        clean = path.lstrip("/")
        return clean if clean.endswith(".html") else f"{clean.rstrip('/')}/index.html"

    for index, rule in enumerate(aliases):
        for role, path in (
            ("alias", rule["from"]["path"]),
            ("destination", rule["to"]["pathname"]),
        ):
            target = site / html_rel(path)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(
                f"<main>{role}-{index}</main>\n", encoding="utf-8"
            )
    gone_html = site / html_rel(gone["from"]["path"])
    gone_html.parent.mkdir(parents=True, exist_ok=True)
    gone_html.write_text("<main>must-not-be-served</main>\n", encoding="utf-8")
    (site / "404.html").write_text("<main>gone</main>\n", encoding="utf-8")

    output = tmp_path / "package-http-dispositions"
    package = build_release(
        repo_root=REPO_ROOT,
        site=site,
        host_contract=contract_dir,
        output_dir=output,
        sha=SHA_A,
        node_version="v22.19.0",
        python_version="3.12.10",
        ci_run_id="1234",
        ci_run_url="https://github.com/tjsasakifln/web-cfg/actions/runs/1234",
        source_date_epoch=1787756400,
    )
    incoming = host / "incoming" / SHA_A
    incoming.mkdir(parents=True)
    for path in package.values():
        shutil.copy2(path, incoming / path.name)
    control.stage_release(SHA_A)
    with LiveServer(host):
        control.promote_release(SHA_A, None)
        inventory = control.served_html_inventory(SHA_A)

    for rule in aliases:
        source_rel = html_rel(rule["from"]["path"])
        destination_rel = html_rel(rule["to"]["pathname"])
        disposition = inventory["http_dispositions"][source_rel]
        assert disposition["status"] == rule["status"]
        assert disposition["location"] == rule["to"]["raw"]
        assert disposition["final_status"] == 200
        assert disposition["effective_html_path"] == destination_rel
        assert disposition["sha256"] == inventory["html_sha256"][destination_rel]
    gone_disposition = inventory["http_dispositions"][html_rel(gone["from"]["path"])]
    assert gone_disposition == {
        "request_path": control._html_request_path(html_rel(gone["from"]["path"])),
        "status": 410,
        "location": None,
        "final_status": 410,
        "effective_html_path": "404.html",
        "sha256": inventory["html_sha256"]["404.html"],
    }
    assert inventory["contract_probes"][gone["from"]["path"]] == {
        "request_path": gone["from"]["path"],
        "status": 410,
        "location": None,
        "final_status": 410,
        "effective_html_path": "404.html",
        "sha256": inventory["html_sha256"]["404.html"],
        "rule_order": gone["order"],
        "match": "exact",
    }

    # Contract-only withdrawn URLs remain observable even when no corresponding
    # HTML exists in the candidate. They are probes, not served-page inventory.
    absent_gone = next(
        rule
        for rule in contract["routes"]
        if rule["from"]["kind"] == "path"
        and rule["from"]["match"] == "exact"
        and rule["action"] == "gone"
        and control._html_for_request(site, rule["from"]["path"]) is None
    )
    absent_path = absent_gone["from"]["path"]
    assert absent_path not in {
        value["request_path"] for value in inventory["http_dispositions"].values()
    }
    assert inventory["contract_probes"][absent_path]["status"] == 410
    assert inventory["contract_probes"][absent_path]["sha256"] == inventory[
        "html_sha256"
    ]["404.html"]
    assert any(
        path.endswith("/__confenge_contract_probe__")
        and probe["match"] == "prefix"
        and probe["status"] == 410
        for path, probe in inventory["contract_probes"].items()
    )


def test_rollback_and_previous_release_preserved(host: Path, tmp_path: Path) -> None:
    make_incoming(tmp_path, host, SHA_A)
    make_incoming(tmp_path, host, SHA_B)
    control.stage_release(SHA_A)
    control.stage_release(SHA_B)
    with LiveServer(host):
        control.promote_release(SHA_A, None)
        control.promote_release(SHA_B, SHA_A)
        assert (host / "releases" / SHA_A).is_dir()
        assert control.read_release_link(host, "rollback") == SHA_A
        control.rollback_release(SHA_A)
        assert control.read_release_link(host, "current") == SHA_A
        assert control.read_release_link(host, "rollback") == SHA_B


def test_compensating_rollback_rejects_stale_candidate_without_swap(
    host: Path, tmp_path: Path
) -> None:
    for index, sha in enumerate((SHA_A, SHA_B, SHA_C)):
        make_incoming(tmp_path / str(index), host, sha)
        control.stage_release(sha)
    with LiveServer(host):
        control.promote_release(SHA_A, None)
        control.promote_release(SHA_B, SHA_A)
        control.promote_release(SHA_C, SHA_B)
        with pytest.raises(control.ReleaseError, match="changed since authorization"):
            control.rollback_release(SHA_A, expected_current=SHA_B)
    assert control.read_release_link(host, "current") == SHA_C


def test_promote_rollback_and_idempotent_switch_always_reload_nginx(
    host: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    make_incoming(tmp_path, host, SHA_A)
    make_incoming(tmp_path, host, SHA_B)
    control.stage_release(SHA_A)
    control.stage_release(SHA_B)
    reloads = {"n": 0}

    def reload_nginx() -> None:
        reloads["n"] += 1

    monkeypatch.setattr(control, "nginx_reload", reload_nginx)
    with LiveServer(host):
        control.promote_release(SHA_A, None)
        control.promote_release(SHA_B, SHA_A)
        control.rollback_release(SHA_A)
        control.promote_release(SHA_A, SHA_A)
    assert reloads["n"] == 4


def test_rollback_to_missing_sha_fails(host: Path) -> None:
    with pytest.raises(control.ReleaseError, match="does not exist"):
        control.rollback_release(SHA_C)


def test_prune_preserves_current_rollback_and_n_previous(
    host: Path, tmp_path: Path
) -> None:
    shas = [f"{value:040x}" for value in range(1, 7)]
    for index, sha in enumerate(shas):
        make_incoming(tmp_path / str(index), host, sha)
        control.stage_release(sha)
        os.utime(host / "releases" / sha, ns=(index + 1, index + 1))
    with LiveServer(host):
        control.promote_release(shas[0], None)
        control.promote_release(shas[1], shas[0])
    removed = control.prune_releases(keep=1)
    assert shas[1] not in removed
    assert shas[0] not in removed
    assert shas[-1] not in removed
    assert (host / "releases" / shas[1]).is_dir()
    assert (host / "releases" / shas[0]).is_dir()
    assert len(removed) == 3


def test_symlink_escape_is_rejected(host: Path, tmp_path: Path) -> None:
    make_incoming(tmp_path, host, SHA_A)
    control.stage_release(SHA_A)
    (host / "outside").mkdir()
    (host / "current").symlink_to(host / "outside")
    with pytest.raises(control.ReleaseError, match="escapes"):
        control.promote_release(SHA_A, None)
    assert (host / "current").resolve() == (host / "outside").resolve()


def test_interrupted_stage_is_cleaned_and_retried(host: Path, tmp_path: Path) -> None:
    make_incoming(tmp_path, host, SHA_A)
    interrupted = host / "releases" / f".stage-{SHA_A}-interrupted"
    interrupted.mkdir(parents=True)
    (interrupted / "partial").write_text("partial", encoding="utf-8")
    control.stage_release(SHA_A)
    assert not interrupted.exists()
    assert (host / "releases" / SHA_A).is_dir()


def test_run_scoped_upload_is_atomically_adopted(host: Path, tmp_path: Path) -> None:
    make_incoming(tmp_path, host, SHA_A)
    fixed = host / "incoming" / SHA_A
    upload = host / "incoming" / f".upload-{SHA_A}-1234-1"
    fixed.rename(upload)
    control.stage_release(SHA_A, upload)
    assert fixed.is_dir()
    assert not upload.exists()
    assert (host / "releases" / SHA_A).is_dir()


def test_preexisting_divergent_release_is_rejected(host: Path, tmp_path: Path) -> None:
    make_incoming(tmp_path, host, SHA_A)
    control.stage_release(SHA_A)
    (host / "releases" / SHA_A / "_site" / "index.html").write_text(
        "divergent", encoding="utf-8"
    )
    with pytest.raises(control.ReleaseError, match="checksum mismatch"):
        control.stage_release(SHA_A)


def test_failed_post_swap_check_restores_previous(
    host: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    make_incoming(tmp_path, host, SHA_A)
    make_incoming(tmp_path, host, SHA_B)
    control.stage_release(SHA_A)
    control.stage_release(SHA_B)
    with LiveServer(host):
        control.promote_release(SHA_A, None)
        monkeypatch.setenv("CONFENGE_TEST_LIVE_FAIL_SHA", SHA_B)
        with pytest.raises(control.ReleaseError, match="previous release restored"):
            control.promote_release(SHA_B, SHA_A)
        assert control.read_release_link(host, "current") == SHA_A
        control.smoke_live(SHA_A)
        b_rel, b_asset = _fingerprinted_css(host / "releases" / SHA_B)
        b_digest = control.sha256_file(b_asset)
        assert control.sha256_file(host / "releases" / SHA_A / b_rel) == b_digest
        with urllib.request.urlopen(
            os.environ["CONFENGE_LOCAL_ORIGIN"] + "/" + b_rel.removeprefix("_site/")
        ) as response:
            assert hashlib.sha256(response.read()).hexdigest() == b_digest


def test_failed_switch_seals_and_restores_a_route_exact_legacy_overlay(
    host: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from scripts.live_intelligence.test_consume import _write_539_candidate

    make_incoming(tmp_path, host, SHA_A)
    make_incoming(tmp_path, host, SHA_B)
    control.stage_release(SHA_A)
    control.stage_release(SHA_B)
    release_a = host / "releases" / SHA_A
    export = _write_539_candidate(tmp_path / "legacy-official", catalog_mode="official_live")
    with LiveServer(host):
        control.promote_release(SHA_A, None)
        monkeypatch.delenv("CONFENGE_RELEASE_TEST_MODE", raising=False)
        monkeypatch.setattr(control, "HOST_OFFICIAL_DIR", export)
        control._publish_live_intelligence_overlay(release_a)
        (release_a / control.LIVE_INTEL_OVERLAY_MANIFEST).unlink()
        (release_a / control.LIVE_INTEL_PUBLIC_MANIFEST).unlink()
        before = {
            path.relative_to(release_a).as_posix(): control.sha256_file(path)
            for path in release_a.rglob("*")
            if path.is_file() and not control.is_release_ephemeral(
                path.relative_to(release_a).as_posix()
            )
        }
        monkeypatch.setenv("CONFENGE_RELEASE_TEST_MODE", "1")
        monkeypatch.setenv("CONFENGE_TEST_LIVE_FAIL_SHA", SHA_B)
        with pytest.raises(control.ReleaseError, match="previous release restored"):
            control.promote_release(SHA_B, SHA_A)
    assert control.read_release_link(host, "current") == SHA_A
    after = {
        path.relative_to(release_a).as_posix(): control.sha256_file(path)
        for path in release_a.rglob("*")
        if path.is_file() and not control.is_release_ephemeral(
            path.relative_to(release_a).as_posix()
        )
    }
    assert all(
        after.get(rel) == digest for rel, digest in before.items()
    ), "legacy current release/docroot bytes must remain unchanged"
    transition = json.loads(
        (release_a / control.CACHE_TRANSITION_MANIFEST).read_text(encoding="utf-8")
    )
    assert set(after) - set(before) == {
        control.CACHE_TRANSITION_MANIFEST,
        *transition["files"],
    }
    assert not (release_a / control.LIVE_INTEL_OVERLAY_MANIFEST).exists()
    assert not (release_a / control.LIVE_INTEL_PUBLIC_MANIFEST).exists()
    assert control._legacy_overlay_state_path(release_a, SHA_A).is_file()
    assert control.verify_release_tree_at(release_a, SHA_A)["commit"] == SHA_A


def test_failed_evidence_write_after_swap_restores_previous(
    host: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    make_incoming(tmp_path, host, SHA_A)
    make_incoming(tmp_path, host, SHA_B)
    control.stage_release(SHA_A)
    control.stage_release(SHA_B)
    with LiveServer(host):
        control.promote_release(SHA_A, None)
        original_append = control.append_evidence

        def fail_promoted(root: Path, event: str, sha: str, **details: object) -> None:
            if event == "PROMOTED" and sha == SHA_B:
                raise OSError("test-injected evidence write failure")
            original_append(root, event, sha, **details)

        monkeypatch.setattr(control, "append_evidence", fail_promoted)
        with pytest.raises(control.ReleaseError, match="previous release restored"):
            control.promote_release(SHA_B, SHA_A)
        assert control.read_release_link(host, "current") == SHA_A
        control.smoke_live(SHA_A)


def test_same_inputs_produce_identical_tarball(tmp_path: Path) -> None:
    site = make_site(tmp_path, SHA_A)
    kwargs = {
        "repo_root": REPO_ROOT,
        "site": site,
        "host_contract": make_host_contract(tmp_path),
        "sha": SHA_A,
        "node_version": "v22.19.0",
        "python_version": "3.12.10",
        "ci_run_id": "1234",
        "ci_run_url": "https://github.com/tjsasakifln/web-cfg/actions/runs/1234",
        "source_date_epoch": 1787756400,
    }
    first = build_release(output_dir=tmp_path / "first", **kwargs)
    second = build_release(output_dir=tmp_path / "second", **kwargs)
    assert first["artifact"].read_bytes() == second["artifact"].read_bytes()
    assert sha256_file(first["artifact"]) == sha256_file(second["artifact"])
    with tarfile.open(first["artifact"], "r:gz") as archive:
        names = archive.getnames()
    assert not any("__pycache__" in name or name.endswith(".pyc") for name in names)
    assert all(
        not name.startswith((".git", "node_modules"))
        and (
            "/node_modules/" not in name
            or name.startswith("runtime/tools-commerce/node_modules/")
        )
        for name in names
    )
    for required in (
        "_site/index.html",
        "runtime/server.mjs",
        "runtime/contract-news/server.mjs",
        "runtime/contract-news/validate.mjs",
        "runtime/contract.json",
        "runtime/tools-commerce/deps/package.json",
        "runtime/tools-commerce/deps/package-lock.json",
        "runtime/tools-commerce/node_modules/firebase-admin/package.json",
        "runtime/tools-commerce/node_modules/firebase-admin/node_modules/nested-fixture/package.json",
        "netlify/functions/lead.cjs",
        "data/revops/closed-loop-funnel.v1.json",
        "data/nurture/tracks.json",
        "data/site/editorial-policy.json",
        "data/editorial/contract-news-source.json",
        "data/bofu-dominance/core/gsc-live-overlay.v1.json",
        "data/offers/flags.json",
        "data/offers/catalog.snapshot.json",
        "data/offers/provider-mapping.json",
        "nginx/generated/headers.generated.conf",
        "nginx/generated/redirects.generated.conf",
        "nginx/generated/runtime-upstream.generated.conf",
        "nginx/generated/runtime-locations.generated.conf",
        "nginx/generated/locations.generated.conf",
        "ops/bin/stage-release",
        "ops/bin/verify-release",
        "ops/bin/promote-release",
        "ops/bin/rollback",
        "ops/contract-news/run.py",
        "ops/contract-news/verify_public.py",
        "scripts/__init__.py",
        "scripts/live_intelligence/publish.py",
        "scripts/organic/sitemap_graph.py",
        "scripts/contract_news/__main__.py",
        "scripts/contract_news/pipeline.py",
        "scripts/contract_news/core.py",
        "scripts/contract_news/anthropic_client.py",
        "scripts/storage/lib.cjs",
        "scripts/storage/retention.mjs",
        "scripts/site/shell_nav.py",
        "scripts/site/navigation_discovery.py",
        "scripts/site/public_ia.py",
        "scripts/site/brand.py",
        "scripts/site/authority.py",
        "scripts/site/public_footer.py",
        "scripts/pseo/html_shell.py",
        "scripts/pseo/reproducible.py",
        "data/site/brand.json",
        "data/site/public-ia-map.json",
        "data/organic/public-family-registry.json",
        "schedules/confenge-web-retention.service",
        "schedules/confenge-web-retention.timer",
        "schedules/confenge-web-retention-alert@.service",
        "nginx/confenge-web-logrotate",
    ):
        assert required in names


def test_release_payload_runs_official_index_renderer_with_canonical_shell_in_isolation(
    tmp_path: Path,
) -> None:
    """The staged overlay must not borrow shell modules or data from checkout.

    ``render_opportunities_index_html`` imports shell_nav only while rendering,
    which meant an ordinary in-process test could pass from an already-imported
    source checkout while the host package failed.  Execute the real publish
    path from an extracted payload under ``-I -S`` and a foreign cwd instead.
    """
    from scripts.live_intelligence.test_consume import _write_539_candidate

    site = make_site(tmp_path, SHA_A)
    official = _write_539_candidate(
        tmp_path / "official", catalog_mode="official_live"
    )
    release = build_release(
        repo_root=REPO_ROOT,
        site=site,
        host_contract=make_host_contract(tmp_path),
        output_dir=tmp_path / "bundle",
        sha=SHA_A,
        node_version="v22.19.0",
        python_version="3.12.10",
        ci_run_id="payload-isolation",
        ci_run_url="https://example.invalid/payload-isolation",
        source_date_epoch=1787756400,
    )

    def extract(name: str) -> Path:
        target = tmp_path / name
        with tarfile.open(release["artifact"], "r:gz") as archive:
            archive.extractall(target)
        return target

    runner = """
import os
import sys
from pathlib import Path

payload = Path(os.environ['PAYLOAD']).resolve()
repo = Path(os.environ['REPO']).resolve()
assert Path.cwd().resolve() != repo
assert str(repo) not in sys.path
sys.path.insert(0, str(payload))
from scripts.pseo import html_shell
from scripts.site.public_footer import render_public_footer
from scripts.live_intelligence.publish import publish
assert html_shell._render_public_footer is not None
assert html_shell.FOOTER == render_public_footer()
result = publish(
    root=payload,
    public_root=payload / '_site',
    mutate_discovery=True,
    withdraw_if_absent=True,
)
assert result['ok'] is True and result['skipped'] is False, result
html = (payload / '_site' / 'oportunidades' / 'index.html').read_text(encoding='utf-8')
for required in ('BreadcrumbList', 'Oportunidades públicas acompanhadas', 'Identificador público:', 'Origem dos dados:', 'data-cta-position="header_nav"', 'data-cta-position="mobile_nav"', 'Projetos', 'A CONFENGE', 'href="/empresa/"'):
    assert required in html, required
print('PAYLOAD_CANONICAL_SHELL_OK')
"""
    environment = {
        "PATH": os.environ.get("PATH", ""),
        "PAYLOAD": str(extract("payload")),
        "REPO": str(REPO_ROOT),
        "CONFENGE_LI_OFFICIAL_DIR": str(official),
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    command = [sys.executable, "-I", "-S", "-c", runner]
    passed = subprocess.run(
        command,
        cwd=tmp_path,
        env=environment,
        text=True,
        capture_output=True,
        check=False,
    )
    assert passed.returncode == 0, passed.stderr
    assert "PAYLOAD_CANONICAL_SHELL_OK" in passed.stdout

    for missing_module in ("shell_nav", "navigation_discovery"):
        broken_payload = extract(f"payload-without-{missing_module}")
        (broken_payload / "scripts" / "site" / f"{missing_module}.py").unlink()
        environment["PAYLOAD"] = str(broken_payload)
        broken = subprocess.run(
            command,
            cwd=tmp_path,
            env=environment,
            text=True,
            capture_output=True,
            check=False,
        )
        assert broken.returncode != 0, missing_module
        assert missing_module in broken.stderr


def test_overlay_import_failure_is_fail_closed_when_official_present(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("CONFENGE_RELEASE_TEST_MODE", raising=False)
    official = tmp_path / "official"
    official.mkdir()
    (official / "manifest.json").write_text("{}\n", encoding="utf-8")
    monkeypatch.setattr(control, "HOST_OFFICIAL_DIR", official)
    release = tmp_path / "release"
    release.mkdir()
    (release / "_site").mkdir()
    with pytest.raises(control.ReleaseError, match="missing packaged scripts"):
        control._publish_live_intelligence_overlay(release)


def test_runtime_stylesheet_alias_uses_verified_fingerprinted_asset(
    tmp_path: Path,
) -> None:
    site = make_site(tmp_path, SHA_A)
    release = tmp_path / "release-with-css-map"
    shutil.copytree(site, release / "_site")
    page = release / "_site/oportunidades/index.html"
    page.parent.mkdir(parents=True)
    main = '<main data-proof="unchanged">Fato técnico preservado.</main>'
    original = (
        "<!doctype html><html><head>"
        + control.RUNTIME_STYLESHEET_ALIAS.decode("ascii")
        + "</head><body>"
        + main
        + "</body></html>\n"
    )
    page.write_text(original, encoding="utf-8")

    css_manifest = control.load_json(release / control.CSS_ASSET_MANIFEST)
    expected_href = css_manifest["files"]["styles.css"]["href"]
    css_asset = release / "_site" / expected_href.lstrip("/")
    expected_css = css_asset.read_bytes()
    css_asset.write_bytes(b"tampered\n")
    with pytest.raises(control.ReleaseError, match="bytes do not match"):
        control._rewrite_live_intelligence_stylesheet_aliases(release)
    assert page.read_text(encoding="utf-8") == original
    css_asset.write_bytes(expected_css)

    control._rewrite_live_intelligence_stylesheet_aliases(release)

    rewritten = page.read_text(encoding="utf-8")
    assert f'href="{expected_href}"' in rewritten
    assert 'href="/styles.css"' not in rewritten
    assert rewritten == original.replace(
        control.RUNTIME_STYLESHEET_ALIAS.decode("ascii"),
        f'<link href="{expected_href}" rel="stylesheet"/>',
        1,
    )


def test_runtime_stylesheet_alias_fails_closed_without_asset_manifest(
    tmp_path: Path,
) -> None:
    release = tmp_path / "release-without-css-map"
    page = release / "_site/oportunidades/index.html"
    page.parent.mkdir(parents=True)
    original = (
        "<!doctype html><html><head>"
        + control.RUNTIME_STYLESHEET_ALIAS.decode("ascii")
        + "</head><body><main>Preservar.</main></body></html>\n"
    )
    page.write_text(original, encoding="utf-8")

    with pytest.raises(control.ReleaseError, match="asset manifest is missing"):
        control._rewrite_live_intelligence_stylesheet_aliases(release)

    assert page.read_text(encoding="utf-8") == original


def test_overlay_withdraws_fixtures_without_scripts_when_official_absent(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("CONFENGE_RELEASE_TEST_MODE", raising=False)
    monkeypatch.delenv("CONFENGE_LI_OFFICIAL_DIR", raising=False)
    monkeypatch.setattr(control, "HOST_OFFICIAL_DIR", tmp_path / "no-official")
    release = tmp_path / "release"
    fixture = (
        release
        / "_site"
        / "oportunidades"
        / "pe-2026-000188-reforma-ubs-londrina-pr"
        / "index.html"
    )
    fixture.parent.mkdir(parents=True)
    fixture.write_text(
        '<html><body data-intel-surface="opportunity" '
        'data-route-family="live-opportunity">fixture</body></html>\n',
        encoding="utf-8",
    )
    control._publish_live_intelligence_overlay(release)
    assert not fixture.exists()
    assert not (release / "_site" / "oportunidades").exists()


def _stage_release_with_fixture_opportunity(
    host: Path, tmp_path: Path, *, rogue_child: bool = False
) -> Path:
    site = make_site(tmp_path, SHA_A)
    fixture = (
        site / "oportunidades" / "pe-2026-000188-reforma-ubs-londrina-pr" / "index.html"
    )
    fixture.parent.mkdir(parents=True)
    fixture.write_text(
        '<html><body data-intel-surface="opportunity" '
        'data-route-family="live-opportunity">fixture</body></html>\n',
        encoding="utf-8",
    )
    if rogue_child:
        rogue = site / "oportunidades/nao-gerenciada/index.html"
        rogue.parent.mkdir(parents=True)
        rogue.write_text("<main>página arbitrária</main>\n", encoding="utf-8")
    output = tmp_path / "package-withdraw"
    result = build_release(
        repo_root=REPO_ROOT,
        site=site,
        host_contract=make_host_contract(tmp_path),
        output_dir=output,
        sha=SHA_A,
        node_version="v22.19.0",
        python_version="3.12.10",
        ci_run_id="1234",
        ci_run_url="https://github.com/tjsasakifln/web-cfg/actions/runs/1234",
        source_date_epoch=1787756400,
    )
    incoming = host / "incoming" / SHA_A
    incoming.mkdir(parents=True)
    for path in result.values():
        shutil.copy2(path, incoming / path.name)
    control.stage_release(SHA_A)
    return host / "releases" / SHA_A


def _write_test_accepted_overlay(
    release: Path, records: list[dict[str, object]]
) -> dict[str, object]:
    files_manifest = release / "metadata/files.sha256"
    expected = (
        control._parse_files_manifest(files_manifest)
        if files_manifest.is_file()
        else {}
    )
    managed_packaged_html = (
        control._managed_packaged_opportunity_pages(release, expected)
        if expected
        else set()
    )
    opportunities = release / "_site/oportunidades"
    if opportunities.is_dir():
        shutil.rmtree(opportunities)
    for record in records:
        route = str(record["route"])
        page = release / f"_site{route}index.html"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(
            f"<html><body>{record['opportunity_id']}</body></html>\n",
            encoding="utf-8",
        )
    accepted = release / "data/live_intelligence/accepted/opportunities.json"
    accepted.parent.mkdir(parents=True, exist_ok=True)
    accepted.write_text(
        json.dumps(
            {
                "source_kind": "official_live",
                "official_live": True,
                "source_run_id": "test-mixed-indexability",
                "as_of": "2026-11-09",
                "manifest_hash": "f" * 64,
                "consumer_observed_manifest_hash": "f" * 64,
                "opportunities": records,
            },
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    control._write_live_intelligence_overlay_manifest(
        release,
        SHA_A,
        expected,
        managed_packaged_html=managed_packaged_html,
    )
    return control.load_json(release / control.LIVE_INTEL_PUBLIC_MANIFEST)


def _test_opportunity(
    opportunity_id: str, publication_state: str, index_eligible: bool
) -> dict[str, object]:
    route = f"/oportunidades/{opportunity_id}/"
    return {
        "opportunity_id": opportunity_id,
        "route": route,
        "source_kind": "official_live",
        "publication_state": publication_state,
        "index_eligible": index_eligible,
        "content_hash": hashlib.sha256(opportunity_id.encode()).hexdigest(),
    }


def test_overlay_cannot_seal_a_rogue_packaged_child_removal(
    host: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    release = _stage_release_with_fixture_opportunity(
        host, tmp_path, rogue_child=True
    )
    monkeypatch.delenv("CONFENGE_RELEASE_TEST_MODE", raising=False)
    monkeypatch.delenv("CONFENGE_LI_OFFICIAL_DIR", raising=False)
    monkeypatch.setattr(control, "HOST_OFFICIAL_DIR", tmp_path / "no-official")
    with pytest.raises(
        control.ReleaseError, match="publisher changed undeclared files"
    ):
        control._publish_live_intelligence_overlay(release)


def test_overlay_withdraws_fixtures_when_official_absent(
    host: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    release = _stage_release_with_fixture_opportunity(host, tmp_path)
    fixture = (
        release
        / "_site"
        / "oportunidades"
        / "pe-2026-000188-reforma-ubs-londrina-pr"
        / "index.html"
    )
    assert fixture.is_file()
    monkeypatch.delenv("CONFENGE_RELEASE_TEST_MODE", raising=False)
    monkeypatch.delenv("CONFENGE_LI_OFFICIAL_DIR", raising=False)
    monkeypatch.setattr(control, "HOST_OFFICIAL_DIR", tmp_path / "no-official")
    control._publish_live_intelligence_overlay(release)
    assert not fixture.exists()
    pyc_dir = release / "scripts" / "live_intelligence" / "__pycache__"
    pyc_dir.mkdir(parents=True)
    (pyc_dir / "publish.cpython-313.pyc").write_bytes(b"\0")
    verified = control.verify_release_tree_at(release, SHA_A)
    assert verified["commit"] == SHA_A


def test_overlay_prunes_fixture_and_keeps_sealed_noindex_page_when_official_present(
    host: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from scripts.live_intelligence.test_consume import _write_539_candidate

    release = _stage_release_with_fixture_opportunity(host, tmp_path)
    fixture = (
        release
        / "_site"
        / "oportunidades"
        / "pe-2026-000188-reforma-ubs-londrina-pr"
        / "index.html"
    )
    export = _write_539_candidate(tmp_path / "official-src", catalog_mode="official_live")
    monkeypatch.delenv("CONFENGE_RELEASE_TEST_MODE", raising=False)
    monkeypatch.setattr(control, "HOST_OFFICIAL_DIR", export)
    control._publish_live_intelligence_overlay(release)
    assert not fixture.exists()
    index_page = (
        release / "_site" / "oportunidades" / "12345678000190-1" / "2026" / "index.html"
    )
    assert index_page.is_file()
    html = index_page.read_text(encoding="utf-8")
    assert 'content="noindex,nofollow" name="robots"' in html
    assert "situação atual não foi revalidada" in html
    css_manifest = control.load_json(release / control.CSS_ASSET_MANIFEST)
    assert (
        f'href="{css_manifest["files"]["styles.css"]["href"]}"'
        in html
    )
    assert 'href="/styles.css"' not in html
    assert "UNKNOWN" not in html
    assert "1M_10M" not in html
    public_snapshot = control.load_json(
        release / control.LIVE_INTEL_PUBLIC_MANIFEST
    )
    assert public_snapshot["schema"] == control.LIVE_INTEL_PUBLIC_SCHEMA
    assert public_snapshot["release_sha"] == SHA_A
    assert public_snapshot["manifest_hash"] == public_snapshot[
        "consumer_observed_manifest_hash"
    ]
    assert public_snapshot["routes"] == [
        {
            "opportunity_id": "12345678000190-1/2026",
            "route": "/oportunidades/12345678000190-1/2026/",
            "html_path": "_site/oportunidades/12345678000190-1/2026/index.html",
            "content_hash": public_snapshot["routes"][0]["content_hash"],
            "sha256": control.sha256_file(index_page),
        }
    ]
    assert public_snapshot["indexable_routes"] == []
    assert control.verify_release_tree_at(release, SHA_A)["commit"] == SHA_A


def test_public_overlay_separates_indexable_routes_and_rejects_tampering(
    tmp_path: Path,
) -> None:
    release = tmp_path / f".stage-{SHA_A}-mixed"
    release.mkdir()
    noindex = _test_opportunity(
        "z-historical/2026", "PUBLISHABLE_NOINDEX", False
    )
    index = _test_opportunity("a-current/2026", "PUBLISHABLE_INDEX", True)
    public = _write_test_accepted_overlay(release, [noindex, index])

    assert [item["route"] for item in public["routes"]] == [
        "/oportunidades/a-current/2026/",
        "/oportunidades/z-historical/2026/",
    ]
    assert public["indexable_routes"] == ["/oportunidades/a-current/2026/"]
    control._overlay_contract(release, SHA_A, {})

    public_path = release / control.LIVE_INTEL_PUBLIC_MANIFEST
    original = public_path.read_bytes()
    public["indexable_routes"] = [
        "/oportunidades/a-current/2026/",
        "/oportunidades/z-historical/2026/",
    ]
    public_path.write_text(
        json.dumps(public, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with pytest.raises(control.ReleaseError, match="public live-intelligence overlay"):
        control._overlay_contract(release, SHA_A, {})
    public_path.write_bytes(original)
    control._overlay_contract(release, SHA_A, {})

    accepted_path = release / "data/live_intelligence/accepted/opportunities.json"
    accepted_original = accepted_path.read_bytes()
    accepted = control.load_json(accepted_path)
    accepted["opportunities"][1]["index_eligible"] = False
    accepted_path.write_text(
        json.dumps(accepted, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    with pytest.raises(control.ReleaseError, match="accepted_projection_sha256 mismatch"):
        control._overlay_contract(release, SHA_A, {})
    accepted_path.write_bytes(accepted_original)
    control._overlay_contract(release, SHA_A, {})


def test_installed_legacy_v1_may_lack_indexable_routes_but_candidate_may_not(
    tmp_path: Path,
) -> None:
    release = tmp_path / "host/releases" / SHA_A
    release.mkdir(parents=True)
    public = _write_test_accepted_overlay(
        release,
        [_test_opportunity("historical/2026", "PUBLISHABLE_NOINDEX", False)],
    )
    assert public["indexable_routes"] == []
    public.pop("indexable_routes")
    public_path = release / control.LIVE_INTEL_PUBLIC_MANIFEST
    public_path.write_text(
        json.dumps(public, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    internal_path = release / control.LIVE_INTEL_OVERLAY_MANIFEST
    internal = control.load_json(internal_path)
    internal["files"][control.LIVE_INTEL_PUBLIC_MANIFEST] = control.sha256_file(
        public_path
    )
    internal_path.write_text(
        json.dumps(internal, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )

    control._overlay_contract(
        release, SHA_A, {}, allow_legacy_public_manifest=True
    )

    candidate = release.parent / f".stage-{SHA_A}-legacy-shape"
    shutil.copytree(release, candidate)
    with pytest.raises(control.ReleaseError, match="public live-intelligence overlay"):
        control._overlay_contract(candidate, SHA_A, {})


def test_stale_official_overlay_withdraws_records_and_keeps_truthful_hub(
    host: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from scripts.live_intelligence import consume
    from scripts.live_intelligence.test_consume import _write_539_candidate

    def stale(manifest: dict) -> None:
        manifest["source_as_of"] = "2026-01-01T00:00:00+00:00"
        manifest["generated_at"] = "2026-08-01T00:00:00+00:00"
        manifest["as_of"] = "2026-01-01"
        manifest["freshness"] = {
            **manifest["freshness"],
            "source_as_of": manifest["source_as_of"],
            "generated_at": manifest["generated_at"],
        }
        manifest["manifest_hash"] = consume.manifest_hash_of(manifest)

    release = _stage_release_with_fixture_opportunity(host, tmp_path)
    export = _write_539_candidate(
        tmp_path / "stale-official",
        catalog_mode="official_live",
        mutate_manifest=stale,
    )
    monkeypatch.delenv("CONFENGE_RELEASE_TEST_MODE", raising=False)
    monkeypatch.setattr(control, "HOST_OFFICIAL_DIR", export)
    result = control._publish_live_intelligence_overlay(release)
    assert result["status"] == "withdrawn"
    assert result["official_live"] is False
    assert (release / "_site/oportunidades/index.html").is_file()
    assert not (
        release / "_site/oportunidades/12345678000190-1/2026/index.html"
    ).exists()
    public = control.load_json(release / control.LIVE_INTEL_PUBLIC_MANIFEST)
    assert public["routes"] == []
    assert public["static_html_paths"] == ["_site/oportunidades/index.html"]
    assert public["official_live"] is False
    assert control.verify_release_tree_at(release, SHA_A)["commit"] == SHA_A


def test_release_verification_rejects_rogue_or_tampered_opportunity_overlay(
    host: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from scripts.live_intelligence.test_consume import _write_539_candidate

    release = _stage_release_with_fixture_opportunity(host, tmp_path)
    export = _write_539_candidate(tmp_path / "official-integrity", catalog_mode="official_live")
    monkeypatch.delenv("CONFENGE_RELEASE_TEST_MODE", raising=False)
    monkeypatch.setattr(control, "HOST_OFFICIAL_DIR", export)
    control._publish_live_intelligence_overlay(release)
    accepted = (
        release / "_site/oportunidades/12345678000190-1/2026/index.html"
    )
    original = accepted.read_bytes()

    rogue = release / "_site/oportunidades/nao-aceita-pelo-produtor/index.html"
    rogue.parent.mkdir(parents=True)
    rogue.write_text("<main>injetada</main>\n", encoding="utf-8")
    with pytest.raises(control.ReleaseError, match="file set mismatch"):
        control.verify_release_tree_at(release, SHA_A)
    shutil.rmtree(rogue.parent)

    accepted.write_text("<main>adulterada</main>\n", encoding="utf-8")
    with pytest.raises(
        control.ReleaseError, match="overlay routes differ|overlay checksum mismatch"
    ):
        control.verify_release_tree_at(release, SHA_A)
    accepted.write_bytes(original)
    assert control.verify_release_tree_at(release, SHA_A)["commit"] == SHA_A


# systemd returns from `restart` as soon as it has spawned a Type=simple unit, so
# the runtime has not bound its socket yet. Asserting identity immediately made
# every promote a race: the first connection was refused, the switch was declared
# failed, and the automatic rollback then failed the same way against the same
# not-yet-listening process. Observed in production:
#   PROMOTED_FAILED_AFTER_SWAP  ... Connection refused
#   AUTO_ROLLBACK_FAILED
# while the runtime logged runtime_listening 300ms later and served 200s.

def test_runtime_readiness_waits_through_connection_refused(monkeypatch):
    attempts = {"n": 0}

    def flaky(url, host_header=None):
        attempts["n"] += 1
        if attempts["n"] < 3:
            err = control.ReleaseError(f"smoke request failed for {url}: refused")
            raise err from ConnectionRefusedError(111, "Connection refused")
        return {"release_sha": "abc"}

    monkeypatch.setattr(control, "_http_get_json", flaky)
    monkeypatch.setattr(control, "RUNTIME_READY_POLL_SECONDS", 0)
    identity = control._await_runtime_identity("127.0.0.1", 18100, timeout=5)
    assert identity == {"release_sha": "abc"}
    assert attempts["n"] == 3


def test_runtime_readiness_gives_up_at_the_deadline(monkeypatch):
    def always_refused(url, host_header=None):
        raise control.ReleaseError("smoke request failed") from ConnectionRefusedError(111, "refused")

    monkeypatch.setattr(control, "_http_get_json", always_refused)
    monkeypatch.setattr(control, "RUNTIME_READY_POLL_SECONDS", 0)
    with pytest.raises(control.ReleaseError, match="did not become reachable"):
        control._await_runtime_identity("127.0.0.1", 18100, timeout=0.01)


def test_an_http_error_is_never_masked_by_waiting(monkeypatch):
    """HTTPError is a URLError subclass, but it is an answered request."""
    calls = {"n": 0}

    def bad_status(url, host_header=None):
        calls["n"] += 1
        error = urllib.error.HTTPError(url, 503, "unavailable", {}, None)
        raise control.ReleaseError("smoke request failed: HTTP 503") from error

    monkeypatch.setattr(control, "_http_get_json", bad_status)
    monkeypatch.setattr(control, "RUNTIME_READY_POLL_SECONDS", 0)
    with pytest.raises(control.ReleaseError, match="HTTP 503"):
        control._await_runtime_identity("127.0.0.1", 18100, timeout=5)
    assert calls["n"] == 1, "an answered non-200 response must not be retried"


@pytest.mark.parametrize(
    ("message", "cause"),
    [
        ("smoke returned invalid JSON", json.JSONDecodeError("invalid", "{", 1)),
        ("smoke returned non-object JSON", None),
    ],
)
def test_an_invalid_runtime_body_is_never_masked_by_waiting(
    monkeypatch, message, cause
):
    calls = {"n": 0}

    def invalid_body(url, host_header=None):
        calls["n"] += 1
        error = control.ReleaseError(message)
        if cause is None:
            raise error
        raise error from cause

    monkeypatch.setattr(control, "_http_get_json", invalid_body)
    monkeypatch.setattr(control, "RUNTIME_READY_POLL_SECONDS", 0)
    with pytest.raises(control.ReleaseError, match=message):
        control._await_runtime_identity("127.0.0.1", 18100, timeout=5)
    assert calls["n"] == 1, "an answered invalid body must not be retried"


def test_a_wrong_runtime_identity_is_never_masked_by_waiting(monkeypatch):
    calls = {"n": 0}

    def wrong_identity(url, host_header=None):
        calls["n"] += 1
        return {
            "release_sha": "wrong",
            "public_artifact_hash": "public",
            "release_bundle_hash": "bundle",
            "host_architecture_version": "architecture",
            "storage_backend": "filesystem",
        }

    manifest = {
        "commit": "expected",
        "host_contract": {
            "runtime_upstream": {"host": "127.0.0.1", "port": 18100}
        },
        "public_artifact": {"artifact_hash": "public"},
        "artifact": {"sha256": "bundle"},
        "contract_versions": {"host_architecture": "architecture"},
    }
    monkeypatch.delenv("CONFENGE_RELEASE_TEST_MODE", raising=False)
    monkeypatch.setattr(control, "_http_get_json", wrong_identity)
    monkeypatch.setattr(control, "RUNTIME_READY_POLL_SECONDS", 0)
    with pytest.raises(control.ReleaseError, match="runtime identity mismatch"):
        control.smoke_runtime(manifest)
    assert calls["n"] == 1, "a reachable runtime with wrong identity must fail once"


def test_only_the_declared_overlay_files_may_move_their_digest() -> None:
    """Only the three pre-existing exact overlay allowances remain available.

    The opportunities hub is now generated from official host data, not from
    the withdrawn fixture package. Its exact legacy rewrite allowance remains
    necessary for rollback to previously validated releases. Ordinary packaged
    pages remain immutable; no new rewrite authority is added.
    """
    from deploy.netcup.lib.release_control import (
        LIVE_INTEL_OVERLAY_REWRITES,
        is_live_intel_overlay,
    )

    assert "_site/oportunidades/index.html" in LIVE_INTEL_OVERLAY_REWRITES
    assert is_live_intel_overlay("_site/oportunidades/index.html")

    # Counter-case: an ordinary packaged page must NEVER be allowed to drift.
    for guarded in (
        "_site/index.html",
        "_site/privacidade/index.html",
        "_site/casos/index.html",
        "_site/script.js",
        "_headers",
    ):
        assert guarded not in LIVE_INTEL_OVERLAY_REWRITES, guarded

    # The allowance is an explicit list, not a prefix: adding a sibling under
    # the same directory must still require a deliberate decision.
    assert "_site/oportunidades/pe-2026-000188-reforma-ubs-londrina-pr/index.html" \
        not in LIVE_INTEL_OVERLAY_REWRITES
    assert len(LIVE_INTEL_OVERLAY_REWRITES) == 3

    # A sibling under the family is not authorized until the release-local
    # accepted projection names its exact id/route and the stage manifest binds
    # its digest.
    assert not is_live_intel_overlay("_site/oportunidades/whatever/index.html")
    assert not is_live_intel_overlay("_site/casos/index.html")
