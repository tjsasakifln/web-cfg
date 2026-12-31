#!/usr/bin/env python3
"""Assert minimal shape of merge-blocking CI workflows.

These checks ensure site-ci and pSEO quality gates cannot silently soften
into non-blocking installs or continue-on-error on central fail paths.
They also encode the stable job names that branch protection must require.

Deliberate failure mode (for local demo):
  WORKFLOW_GATE_FORCE_FAIL=1 python3 scripts/site/test_workflow_gates.py
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SITE_CI = ROOT / ".github" / "workflows" / "site-ci.yml"
PSEO = ROOT / ".github" / "workflows" / "pseo.yml"
CODEQL = ROOT / ".github" / "workflows" / "codeql.yml"
LIGHTHOUSE_RUNNER = ROOT / "scripts" / "site" / "run_lighthouse.mjs"
# Every measurement runs in a disposable child process, so the audits the
# image regression gate depends on are collected there.
LIGHTHOUSE_MEASURE_CHILD = ROOT / "scripts" / "site" / "lighthouse_measure_child.mjs"
LIGHTHOUSE_THRESHOLDS = ROOT / "scripts" / "site" / "lighthouse_thresholds.mjs"
INTERFACE_COVERAGE_POLICY = ROOT / "data" / "quality" / "interface-coverage-policy.json"
WORKFLOWS_DIR = ROOT / ".github" / "workflows"
NETLIFY_TOML = ROOT / "netlify.toml"
NETLIFY_IGNORE_SCRIPT = ROOT / "scripts" / "pseo" / "ignore_evidence_build.sh"
PACKAGE_JSON = ROOT / "package.json"
PACKAGE_LOCK = ROOT / "package-lock.json"
NVMRC = ROOT / ".nvmrc"
REVOPS_SCHEDULED = WORKFLOWS_DIR / "revops-scheduled.yml"
CONTACT_QA = WORKFLOWS_DIR / "contact-qa.yml"
PYTHON_REQUIREMENTS = ROOT / "requirements-ci.txt"
UI_GEOMETRY = ROOT / "scripts" / "site" / "test_ui_geometry.mjs"
TOOLS_UIUX = ROOT / "scripts" / "site" / "verify_tools_uiux_e2e.mjs"
CHROME_VERSION_RESOLVER = ROOT / "scripts" / "site" / "resolve_chrome_version.mjs"

# Stable check contexts documented in docs/ops/REQUIRED-BRANCH-CHECKS.md
EXPECTED_SITE_CI_JOB_NAME = "site-ci"
EXPECTED_PSEO_JOB_NAME = "pSEO quality gates"


def _read(path: Path) -> str:
    assert path.is_file(), f"missing workflow: {path}"
    return path.read_text(encoding="utf-8")


def _job_block(text: str, job_id: str) -> str:
    """Return YAML text from `job_id:` until the next top-level job or EOF."""
    m = re.search(rf"(?m)^  {re.escape(job_id)}:\n", text)
    assert m, f"job id {job_id!r} not found"
    start = m.start()
    rest = text[start + 1 :]
    m2 = re.search(r"(?m)^  [A-Za-z0-9_-]+:\n", rest)
    end = start + 1 + (m2.start() if m2 else len(rest))
    return text[start:end]


def _has_main_pr_and_push(text: str) -> list[str]:
    errors: list[str] = []
    if not re.search(r"(?m)^on:\s*$", text) and "on:" not in text.split("\n", 3)[0:3]:
        # workflows use `on:` block
        pass
    # push to main
    if not re.search(
        r"push:\s*\n(?:\s+.+\n)*?\s+branches:\s*\[main\]", text
    ) and not re.search(r'push:\s*\n\s+branches:\s*\n\s+-\s+main', text):
        # also accept push: with branches: [main] on same structure as site-ci
        if "branches: [main]" not in text and "- main" not in text:
            errors.append("workflow must target main on push and/or list main branch")
    # pull_request present (to main preferred)
    if "pull_request" not in text:
        errors.append("workflow must run on pull_request")
    return errors


def _event_block(text: str, event: str) -> str:
    """Return one event entry from the top-level ``on`` mapping.

    GitHub evaluates ``pull_request.branches`` against the PR base branch. A
    branch filter therefore suppresses required checks on stacked PRs; an
    empty ``pull_request:`` entry is deliberate and means every PR base.
    """
    match = re.search(rf"(?m)^  {re.escape(event)}:\s*(?:\{{\}})?\s*$", text)
    if not match:
        return ""
    rest = text[match.end() :]
    boundary = re.search(r"(?m)^(?:  [A-Za-z0-9_-]+:|jobs:)\s*", rest)
    end = match.end() + (boundary.start() if boundary else len(rest))
    return text[match.start() : end]


def _assert_unfiltered_pull_request(path: Path, label: str) -> None:
    text = _read(path)
    block = _event_block(text, "pull_request")
    if not block:
        raise AssertionError(f"{label} must run on pull_request")
    if re.search(r"(?m)^\s+branches(?:-ignore)?:", block):
        raise AssertionError(
            f"{label} pull_request must not filter base branches; "
            "stacked PRs require the same gates as main PRs"
        )


def _step_block(job: str, step_name: str):
    """Body of the named `- name:` step inside a job block, or None if absent."""
    marker = f"- name: {step_name}\n"
    start = job.find(marker)
    if start < 0:
        return None
    rest = job[start + len(marker):]
    end = rest.find("\n      - name:")
    return rest if end < 0 else rest[:end]


def test_site_ci_shape():
    text = _read(SITE_CI)
    errors: list[str] = []

    if not text.lstrip().startswith("name: site-ci"):
        errors.append("site-ci workflow name must be 'site-ci'")

    job = _job_block(text, "site_ci")
    if f"name: {EXPECTED_SITE_CI_JOB_NAME}" not in job and f'name: "{EXPECTED_SITE_CI_JOB_NAME}"' not in job:
        errors.append(
            f"site-ci aggregate job must set name: {EXPECTED_SITE_CI_JOB_NAME!r} "
            "(stable GitHub check context)"
        )
    validation = _job_block(text, "gates")
    if "name: site-validation" not in validation:
        errors.append("site-ci validation job must have a distinct site-validation context")
    if "needs: [gates, execution_evidence]" not in job:
        errors.append("stable site-ci context must aggregate validation and execution evidence")

    # Triggers
    if "pull_request" not in text:
        errors.append("site-ci must run on pull_request")
    if _event_block(text, "push"):
        errors.append("site-ci must not run again on push: netcup-release owns main")

    # Hard npm ci — no soft fallback that hides lock desync
    install = ""
    m = re.search(
        r"(?ms)name:\s*Install dependencies\n\s+run:\s*\|\n((?:\s{10,}.*\n)+)",
        text,
    )
    if not m:
        # fallback: any install step
        m = re.search(r"(?ms)Install dependencies.*?run:\s*\|\n((?:\s{8,}.*\n)+)", text)
    if m:
        install = m.group(1)
    if "npm ci" not in text:
        errors.append("site-ci must run npm ci")
    # EBADENGINE is only a warning without this flag, so a dependency declaring a
    # Node floor above the runner installs green (Dependabot #264, #265).
    if "npm ci --engine-strict" not in text:
        errors.append(
            "site-ci must install with 'npm ci --engine-strict' so EBADENGINE fails the build"
        )
    if re.search(r"npm ci\s*\|\|\s*npm install", text):
        errors.append("site-ci must not use 'npm ci || npm install' (hides lock failures)")
    if "npm install" in text and "npm ci" in text:
        # allow pip install only
        if re.search(r"(?m)^\s+npm install\s*$", text) or "|| npm install" in text:
            errors.append("site-ci install must not fall back to bare npm install")

    # No continue-on-error on job or non-upload steps
    if re.search(r"(?m)^\s+continue-on-error:\s*true\s*$", validation):
        # upload may use if: always() but not continue-on-error true on gates
        # Allow only if solely under a clearly named non-gate step — forbid any true
        errors.append("site-ci gates job must not use continue-on-error: true")

    # Central scripts must appear
    for needle in (
        "npm run build:site",
        "npm run test:cluster-medicao-published",
        "npm run test:html-integrity:site",
        "python3 scripts/site/test_fingerprint_css.py",
        "python3 scripts/site/test_cache_contract.py",
        "npm run pseo:validate",
        "npm run pseo:audit",
        "npm run audit:public-artifact",
        "npm run test:lead-function",
        "npm run test:external-runtime",
        "npm run organic:test",
        "npm run test:diagnose-margin",
        "npm run editorial:test",
        "npm run discovery:test",
        "npm run test:contact-journeys",
        "npm run test:ativacao-01",
        "npm run test:probe-inventory",
        "npm run test:ai-mention",
    ):
        if needle not in text:
            errors.append(f"site-ci missing required step command: {needle}")

    # The read-only production inspection gate (#682) is a named step of the
    # gates job whose body runs both fail-closed tests; the execution_evidence
    # job requires it by that exact name (see the required-step list below).
    inspection = _step_block(validation, "Money asset production inspection is read-only")
    if inspection is None:
        errors.append("site-ci gates job must keep the 'Money asset production inspection is read-only' step")
    else:
        for command in ("npm run test:ativacao-01", "npm run test:probe-inventory"):
            if command not in inspection:
                errors.append(f"'Money asset production inspection is read-only' step must run {command}")

    if text.find("npm run test:cluster-medicao-published") < text.find(
        "npm run build:site"
    ):
        errors.append("site-ci must audit cluster originality after build:site")
    build_at = text.find("npm run build:site")
    fingerprint_at = text.find("python3 scripts/site/test_fingerprint_css.py")
    cache_at = text.find("python3 scripts/site/test_cache_contract.py")
    upload_at = text.find("actions/upload-artifact")
    if not (build_at < fingerprint_at and (upload_at < 0 or fingerprint_at < upload_at)):
        errors.append("site-ci must fingerprint/audit every local CSS after build and before upload")
    if not (build_at < cache_at and (upload_at < 0 or cache_at < upload_at)):
        errors.append("site-ci must validate the published CSS/cache contract after build and before upload")

    node_major = _read(NVMRC).strip()
    if f'node-version: "{node_major}"' not in text:
        errors.append(f'site-ci must pin node-version: "{node_major}"')
    runtime_path = r'PATH="\$\{NETCUP_RUNTIME_NODE_DIR:\?[^}]+\}:\$PATH" '
    for command in ("npm run test:runtime", "python3 -m pytest deploy/netcup/tests -q"):
        if not re.search(runtime_path + re.escape(command), text):
            errors.append(f"site-ci must run {command!r} with the Netcup Node version")

    chrome_at = text.find("browser-actions/setup-chrome")
    ui_at = text.find("npm run test:ui")
    deliverables_ui_at = text.find("npm run test:deliverables-hub-ui")
    axe_at = text.find("npm run audit:axe")
    if chrome_at < 0:
        errors.append("site-ci must install Chrome via browser-actions/setup-chrome")
    if chrome_at >= 0 and ui_at >= 0 and chrome_at > ui_at:
        errors.append("site-ci must install Chrome before npm run test:ui")
    if deliverables_ui_at < 0:
        errors.append("site-ci must execute the /entregas narrow-breakpoint UI gate")
    elif chrome_at >= 0 and chrome_at > deliverables_ui_at:
        errors.append("site-ci must install Chrome before npm run test:deliverables-hub-ui")
    if chrome_at >= 0 and axe_at >= 0 and chrome_at > axe_at:
        errors.append("site-ci must install Chrome before npm run audit:axe")
    if 'UI_GEOMETRY_REQUIRED: "1"' not in text:
        errors.append("site-ci must fail closed when UI geometry cannot launch Chrome")
    if "node scripts/site/measure_first_fold.mjs --artifact --report build/reports/first-fold-current.json" not in text:
        errors.append("site-ci must measure the exact rendered artifact, not only read historical first-fold records")
    fold_upload = text.split("- name: Preserve mandatory first-fold evidence", 1)[-1].split("- name:", 1)[0]
    if "path: build/reports/first-fold-current.json" not in fold_upload or "if-no-files-found: error" not in fold_upload:
        errors.append("site-ci must preserve mandatory first-fold evidence and reject its absence")
    if 'LH_HOME_RUNS: "3"' not in text:
        errors.append("site-ci must run the #185 home Lighthouse gate three times")
    build_at = text.find("- name: Build public site")
    lighthouse_at = text.find("- name: Lighthouse local (_site)")
    if not (0 <= build_at < lighthouse_at):
        errors.append("site-ci must build the exact public artifact before measuring it with Lighthouse")
    lighthouse_step = _step_block(text, "Lighthouse local (_site)")
    if lighthouse_step is None:
        errors.append("site-ci must keep the canonical Lighthouse step")
    else:
        if re.search(r"(?m)^\s+if\s*:", lighthouse_step):
            errors.append("the canonical Lighthouse step may not be conditional or skipped")

        def executable_line_at(command: str) -> int:
            match = re.search(rf"(?m)^\s+{re.escape(command)}\s*$", lighthouse_step)
            return match.start() if match else -1

        stale_at = executable_line_at("rm -f docs/lighthouse-runs/summary.json")
        measure_at = executable_line_at("npm run test:lighthouse:sales")
        if not (0 <= stale_at < measure_at):
            errors.append("site-ci must measure the built artifact, never committed evidence")
    if text.count("npm run test:lighthouse-gates") != 1:
        errors.append(
            "site-ci must validate Lighthouse gates exactly once, after the canonical measurement"
        )
    if text.count("npm run audit:performance") != 1:
        errors.append(
            "site-ci must audit performance exactly once, after the canonical measurement"
        )
    for needle in ("npm run audit:accessibility", "npm run test:lighthouse-gates", "npm run audit:performance"):
        if needle not in text:
            errors.append(f"site-ci missing adversarial UI gate: {needle}")

    assert not errors, "site-ci shape failures:\n- " + "\n- ".join(errors)


def test_pseo_shape():
    text = _read(PSEO)
    errors: list[str] = []

    if "name: pSEO quality gates" not in text.split("\n", 1)[0] and not text.lstrip().startswith(
        "name: pSEO quality gates"
    ):
        errors.append("workflow name must be 'pSEO quality gates'")

    job = _job_block(text, "pseo")
    if f"name: {EXPECTED_PSEO_JOB_NAME}" not in job and f'name: "{EXPECTED_PSEO_JOB_NAME}"' not in job:
        errors.append(
            f"pseo job must set name: {EXPECTED_PSEO_JOB_NAME!r} (stable GitHub check context)"
        )

    if "pull_request" not in text:
        errors.append("pseo must run on pull_request")
    if _event_block(text, "push"):
        errors.append("pseo must not run again on push: netcup-release owns main")

    if "npm ci" not in text:
        errors.append("pseo must run npm ci")
    if "npm ci --engine-strict" not in text:
        errors.append(
            "pseo must install with 'npm ci --engine-strict' so EBADENGINE fails the build"
        )
    if re.search(r"npm ci\s*\|\|\s*npm install", text):
        errors.append("pseo must not use 'npm ci || npm install'")
    # Soft "if lock then ci else install" also hides missing lock expectations
    if re.search(r"npm install", text) and "pip install" not in text.replace("npm install", ""):
        pass
    if "else npm install" in text or "npm install; fi" in text:
        errors.append("pseo must not fall back to npm install when lockfile missing/broken")

    if re.search(r"(?m)^\s+continue-on-error:\s*true\s*$", job):
        errors.append("pseo job must not use continue-on-error: true")

    for needle in (
        "npm run build:site",
        "npm run test:cluster-medicao-published",
        "npm run test:html-integrity:site",
        "npm run audit:public-artifact",
        "npm run pseo:validate",
        "npm run pseo:audit",
        "npm run pseo:test",
        "npm run test:ui",
        "npm run audit:layout-sitewide",
    ):
        if needle not in text:
            errors.append(f"pseo missing required step command: {needle}")

    if text.find("npm run test:cluster-medicao-published") < text.find(
        "npm run build:site"
    ):
        errors.append("pseo must audit cluster originality after build:site")

    node_major = _read(NVMRC).strip()
    if f'node-version: "{node_major}"' not in text:
        errors.append(f'pseo must pin node-version: "{node_major}"')

    chrome_at = text.find("browser-actions/setup-chrome")
    npm_test_at = text.find("npm run test:ui")
    if chrome_at < 0:
        errors.append("pseo must install Chrome via browser-actions/setup-chrome")
    if chrome_at >= 0 and npm_test_at >= 0 and chrome_at > npm_test_at:
        errors.append("pseo must install Chrome before its browser suites")
    if 'UI_GEOMETRY_REQUIRED: "1"' not in text:
        errors.append("pseo must fail closed when UI geometry cannot launch Chrome")

    assert not errors, "pseo shape failures:\n- " + "\n- ".join(errors)


def test_node_pins_match_runtime_baseline():
    """Use the same Node major for site tooling, CI and artifact builds."""
    import json as _json

    errors: list[str] = []

    expected = _read(NVMRC).strip()
    if not re.fullmatch(r"\d+", expected):
        raise AssertionError(f".nvmrc must pin one Node major, got {expected!r}")

    toml_text = _read(NETLIFY_TOML)
    m = re.search(r'NODE_VERSION\s*=\s*"(\d+)', toml_text)
    if not m:
        raise AssertionError("legacy netlify.toml must pin [build.environment] NODE_VERSION")
    if m.group(1) != expected:
        errors.append(
            f"legacy netlify.toml NODE_VERSION must match .nvmrc={expected}, got {m.group(1)}"
        )

    # The upper bound keeps the declared support within the tested major.
    pkg = _json.loads(_read(PACKAGE_JSON))
    engines = (pkg.get("engines") or {}).get("node", "").strip()
    engines_match = re.fullmatch(
        r">=(?P<lo>\d+)(?P<lo_rest>(?:\.\d+){0,2})\s+<(?P<hi>\d+)",
        engines,
    )
    if not engines_match:
        errors.append(
            f'package.json engines.node must look like ">={expected} <{int(expected) + 1}" '
            '(a minor or patch floor is allowed), '
            f"got {engines!r}"
        )
    elif (
        engines_match.group("lo") != expected
        or engines_match.group("hi") != str(int(expected) + 1)
    ):
        errors.append(
            f"package.json engines.node must bound Node {expected} to match "
            f".nvmrc={expected}, got {engines!r}"
        )

    lock = _json.loads(_read(PACKAGE_LOCK))
    lock_packages = lock.get("packages") or {}
    lock_root = lock_packages.get("") or {}
    lock_engine = (lock_root.get("engines") or {}).get("node", "").strip()
    if lock_engine != engines:
        errors.append(
            "package-lock.json root engines.node must exactly match package.json, "
            f"got {lock_engine!r} versus {engines!r}"
        )

    def version_tuple(value: str) -> tuple[int, int, int]:
        parts = [int(part) for part in value.split(".")]
        return tuple((parts + [0, 0, 0])[:3])

    for name in ("lighthouse", "@firebase/app"):
        dependency = lock_packages.get(f"node_modules/{name}") or {}
        node_engine = (dependency.get("engines") or {}).get("node", "").strip()
        required_match = re.fullmatch(r">=(\d+(?:\.\d+){0,2})", node_engine)
        if not required_match:
            errors.append(f"locked {name} has an unrecognized Node floor: {node_engine!r}")
        elif engines_match:
            configured_floor = engines_match.group("lo") + engines_match.group("lo_rest")
            required_floor = required_match.group(1)
            if version_tuple(configured_floor) < version_tuple(required_floor):
                errors.append(
                    f"package.json Node floor {configured_floor} is below locked "
                    f"{name} requirement {required_floor}"
                )

    # .nvmrc is the site toolchain baseline for local dev, CI and previews.
    if not NVMRC.is_file():
        errors.append(".nvmrc must exist as the site toolchain Node baseline")
    else:
        nvmrc = NVMRC.read_text(encoding="utf-8").strip().lstrip("v")
        if nvmrc.split(".")[0] != expected:
            errors.append(f".nvmrc must pin Node {expected}, got {nvmrc!r}")

    # Netcup and the private Marketplace app have their own runtime contracts.
    runtime_pins = {"site-ci.yml": 2, "engineering-marketplace.yml": 3}
    for wf in sorted(WORKFLOWS_DIR.glob("*.yml")):
        text = wf.read_text(encoding="utf-8")
        pins = re.findall(r"node-version:\s*[\"']?(\d+(?:\.\d+){0,2})", text)
        if wf.name in runtime_pins:
            if pins[:1] != ["22.23.5"] or len(pins) != runtime_pins[wf.name]:
                errors.append(f"{wf.name} must pin its production runtime and site tooling steps")
            pins = pins[1:]
        for pin in pins:
            if pin.split(".")[0] != expected:
                errors.append(
                    f"{wf.name} pins node-version {pin}, but .nvmrc pins {expected} "
                    "for site tooling"
                )

    assert not errors, "node pin drift:\n- " + "\n- ".join(errors)


def test_revops_scheduled_install_keeps_the_runtime_floor_fail_closed():
    """The production scheduler must not bypass the lock or engine contract."""
    text = _read(REVOPS_SCHEDULED)
    if "npm ci --engine-strict" not in text:
        raise AssertionError("revops scheduler must enforce the Node engine floor")
    if re.search(r"npm ci[^\n]*\|\|\s*npm install", text):
        raise AssertionError("revops scheduler must not hide a broken lock with npm install")


def test_contact_qa_supports_explicit_no_email_proof():
    """The production proof defaults to no notification and cannot force e-mail."""
    text = _read(CONTACT_QA)
    errors: list[str] = []
    dispatch = _event_block(text, "workflow_dispatch")
    if not re.search(
        r"(?ms)^\s{6}verify_email:\s*$.*?^\s{8}required:\s*true\s*$.*?^\s{8}default:\s*false\s*$.*?^\s{8}type:\s*boolean\s*$",
        dispatch,
    ):
        errors.append("verify_email must remain a required boolean whose safe default is false")
    for needle in (
        "scenario:",
        "default: priority-aditivo",
        "- priority-aditivo",
        "- legacy-sst",
    ):
        if needle not in dispatch:
            errors.append(f"contact proof fixed scenario input missing {needle}")

    gate = _step_block(_job_block(text, "contact-proof"), "Require exact main revision and explicit proof mode")
    if gate is None:
        errors.append("contact proof must validate the selected notification mode")
    else:
        for needle in (
            "VERIFY_EMAIL: ${{ inputs.verify_email }}",
            "SCENARIO: ${{ inputs.scenario }}",
            'true|false) ;;',
            "priority-aditivo:false|legacy-sst:true) ;;",
            'test "$EXPECTED_SHA" = "$RELEASE_SHA"',
            'test "$RELEASE_REF" = refs/heads/main',
        ):
            if needle not in gate:
                errors.append(f"contact proof mode/revision gate missing {needle}")

    probe = _step_block(_job_block(text, "contact-proof"), "Prove persistence, safe handoff and optional isolated QA email")
    if probe is None:
        errors.append("contact proof probe step is missing")
    else:
        for needle in (
            "VERIFY_EMAIL: ${{ inputs.verify_email }}",
            "SCENARIO: ${{ inputs.scenario }}",
            "true) export PROBE_VERIFY_EMAIL=1 ;;",
            "false) export PROBE_VERIFY_EMAIL=0 ;;",
            "priority-aditivo) export PROBE_SCENARIO=priority-aditivo PROBE_PAGE_PATH=/aditivos-obras-publicas/ ;;",
            "legacy-sst) export PROBE_SCENARIO=legacy-sst PROBE_PAGE_PATH=/ ;;",
            "node scripts/site/synthetic_lead_probe.mjs https://confenge.com.br",
        ):
            if needle not in probe:
                errors.append(f"contact proof safe-mode mapping missing {needle}")
        if re.search(r'(?m)^\s+PROBE_VERIFY_EMAIL:\s*["\']?1["\']?\s*$', probe):
            errors.append("contact proof must not force the email-enabled probe mode")

    assert not errors, "contact QA no-email shape failures:\n- " + "\n- ".join(errors)


def test_ci_supply_chain_is_pinned():
    """Remote Actions and the complete Python resolver set must be immutable."""
    errors: list[str] = []
    sha = re.compile(r"^[0-9a-f]{40}$")
    for workflow in sorted(WORKFLOWS_DIR.glob("*.yml")):
        for line_number, line in enumerate(_read(workflow).splitlines(), start=1):
            match = re.search(r"\buses:\s*([^@\s]+)@([^\s#]+)", line)
            if not match or match.group(1).startswith("./"):
                continue
            if not sha.fullmatch(match.group(2)):
                errors.append(
                    f"{workflow.name}:{line_number} remote action is not pinned by commit SHA"
                )
            if not re.search(r"#\s*v\d+", line):
                errors.append(
                    f"{workflow.name}:{line_number} pinned action needs a reviewed version comment"
                )

    if not PYTHON_REQUIREMENTS.is_file():
        errors.append("requirements-ci.txt is missing")
    else:
        names: set[str] = set()
        for line_number, raw in enumerate(_read(PYTHON_REQUIREMENTS).splitlines(), start=1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            match = re.fullmatch(r"([A-Za-z0-9_.-]+)==([^\s]+)", line)
            if not match:
                errors.append(
                    f"requirements-ci.txt:{line_number} must use one exact == pin"
                )
                continue
            normalized = match.group(1).lower().replace("_", "-")
            if normalized in names:
                errors.append(f"requirements-ci.txt:{line_number} duplicates {normalized}")
            names.add(normalized)
        for required in ("pytest", "google-api-python-client", "google-auth"):
            if required not in names:
                errors.append(f"requirements-ci.txt is missing {required}")

    for workflow in sorted(WORKFLOWS_DIR.glob("*.yml")):
        text = _read(workflow)
        if re.search(r"(?m)^\s+(?:python\s+-m\s+)?pip install(?![^\n]*-r requirements-ci\.txt)", text):
            errors.append(f"{workflow.name} installs Python outside requirements-ci.txt")
        if re.search(r"pip install[^\n]*\|\|\s*true", text):
            errors.append(f"{workflow.name} hides a failed Python install")

    assert not errors, "CI supply-chain pin failures:\n- " + "\n- ".join(errors)


def _on_block(text: str) -> str:
    """YAML `on:` mapping only — used to forbid path filters that skip merge."""
    m = re.search(r"(?m)^on:\n", text)
    assert m, "workflow missing top-level on:"
    start = m.start()
    rest = text[start + 1 :]
    m2 = re.search(r"(?m)^[A-Za-z0-9_-]+:\n", rest)
    end = start + 1 + (m2.start() if m2 else len(rest))
    return text[start:end]


def test_merge_workflows_have_no_path_skip():
    """site-ci and pSEO must not skip on path filters. test:affected is local only."""
    for label, path in (("site-ci", SITE_CI), ("pseo", PSEO)):
        text = _read(path)
        on = _on_block(text)
        if re.search(r"(?m)^\s+paths:\s*$", on) or re.search(r"(?m)^\s+paths:\s*\[", on):
            raise AssertionError(f"{label} on.paths would skip merge work")
        if re.search(r"(?m)^\s+paths-ignore:", on):
            raise AssertionError(f"{label} on.paths-ignore would skip merge work")
        if re.search(r"test:affected(?!-selector)", text):
            raise AssertionError(
                f"{label} must not run test:affected (local feedback only; merge stays full)"
            )


def test_legacy_netlify_preview_cannot_skip_main_commits():
    """Every push to main must keep the legacy preview artifact reproducible.

    This compatibility gate prevents Netlify's default change detector from
    serving a misleading stale preview. It does not prove or trigger canonical
    production; ``netcup-release.yml`` owns that path.
    """
    text = _read(NETLIFY_TOML)
    commands = re.findall(r'(?m)^\s*ignore\s*=\s*["\']([^"\']+)["\']\s*$', text)
    if commands != ["exit 1"]:
        raise AssertionError(
            "legacy netlify.toml must override preview skip detection with exactly ignore = \"exit 1\""
        )
    if NETLIFY_IGNORE_SCRIPT.exists():
        raise AssertionError("obsolete Netlify ignore script must not remain available")


def test_merge_workflows_cover_every_pr_base():
    """Required checks must not disappear when a PR targets a feature branch."""
    _assert_unfiltered_pull_request(SITE_CI, "site-ci")
    _assert_unfiltered_pull_request(PSEO, "pseo")


def test_required_workflows_cover_every_npm_test_suite():
    """No suite of `npm test` may disappear when the two workflows share it."""
    scripts = json.loads(_read(PACKAGE_JSON))["scripts"]

    def expand(name: str, seen: set[str]) -> set[str]:
        if name not in seen:
            seen.add(name)
            for child in re.findall(r"npm run ([\w:.-]+)", scripts.get(name, "")):
                expand(child, seen)
        return seen

    covered: set[str] = set()
    for path in (SITE_CI, PSEO):
        for name in re.findall(r"npm run ([\w:.-]+)", _read(path)):
            expand(name, covered)
    missing = set(re.findall(r"npm run ([\w:.-]+)", scripts["test"])) - covered
    assert not missing, f"suites that no required workflow runs: {sorted(missing)}"


def test_release_repeats_the_suites_unless_the_exact_tree_was_approved():
    netcup = _read(WORKFLOWS_DIR / "netcup-release.yml")
    short = _read(WORKFLOWS_DIR / "release-build.yml")
    assert "python3 scripts/site/approved_tree.py" in _job_block(netcup, "preflight")
    assert "if: needs.preflight.outputs.approved == 'true'" in _job_block(netcup, "release_build")
    for job in ("gates", "pseo_gates"):
        assert "if: needs.preflight.outputs.approved != 'true'" in _job_block(netcup, job)
    package = _job_block(netcup, "package")
    for needle in (
        "needs.preflight.outputs.approved == 'true' && needs.release_build.result == 'success'",
        "needs.preflight.outputs.approved != 'true' && needs.gates.result == 'success' && needs.pseo_gates.result == 'success'",
    ):
        assert needle in package, needle
    # A skipped path upstream makes GitHub skip any job that relies on the
    # implicit success(), so each later job states the result it needs.
    for job, needed in (("stage", "package"), ("qualify", "package"), ("promote", "stage"),
                        ("promote", "qualify"), ("public_project_inspection", "promote")):
        block = _job_block(netcup, job)
        assert "!cancelled()" in block and f"needs.{needed}.result == 'success'" in block, job
    for needle in (
        "npm run test:ready-projects", "npm run test:lead-function", "npm run test:secrets-scan",
        "node tests/project-commerce/orders-browser.mjs", "npm run test:contact-journeys",
        "npm run test:csp-browser", "npm run audit:public-artifact", "RELEASE_BLOCKED",
        "name: site-ci-public-${{ github.sha }}", "name: site-ci-routes-${{ github.sha }}",
    ):
        assert needle in short, f"release-build lost {needle}"
    assert "continue-on-error" not in short


def test_browser_actions_use_the_puppeteer_chrome_contract():
    """Browser gates must install Puppeteer's exact Chrome revision first."""
    resolver = _read(CHROME_VERSION_RESOLVER)
    for needle in (
        'import { PUPPETEER_REVISIONS } from "puppeteer-core"',
        "PUPPETEER_REVISIONS.chrome",
        r"/^\d+\.\d+\.\d+\.\d+$/",
        "console.log(`version=${version}`)",
    ):
        assert needle in resolver, f"Chrome resolver must fail closed with {needle!r}"

    contracts = (
        (SITE_CI, "gates", "Setup Chrome"),
        (PSEO, "pseo", "Setup Chrome"),
        (CONTACT_QA, "contact-proof", "Setup Chrome"),
        (WORKFLOWS_DIR / "netcup-release.yml", "qualify", "Setup Chrome for candidate qualification"),
        (WORKFLOWS_DIR / "netcup-release.yml", "promote", "Setup Chrome for public runtime verification"),
    )
    for path, job_name, setup_name in contracts:
        job = _job_block(_read(path), job_name)
        resolver_at = job.find("- name: Resolve contracted Chrome version\n")
        setup_at = job.find(f"- name: {setup_name}\n")
        assert resolver_at >= 0, f"{path.name}:{job_name} must resolve Chrome from Puppeteer"
        assert setup_at >= 0, f"{path.name}:{job_name} is missing its Chrome setup step"
        assert job[:resolver_at].rfind("npm ci") >= 0, (
            f"{path.name}:{job_name} must resolve Chrome only after npm ci installs Puppeteer"
        )
        assert resolver_at < setup_at, (
            f"{path.name}:{job_name} must resolve Chrome before browser setup/use"
        )
        resolve_step = _step_block(job, "Resolve contracted Chrome version")
        assert resolve_step is not None
        assert "id: browser_contract" in resolve_step
        assert 'node scripts/site/resolve_chrome_version.mjs >> "$GITHUB_OUTPUT"' in resolve_step
        setup = _step_block(job, setup_name)
        assert setup is not None
        assert "browser-actions/setup-chrome@" in setup
        assert "chrome-version: ${{ steps.browser_contract.outputs.version }}" in setup, (
            f"{path.name}:{job_name} must not float to stable Chrome"
        )
        assert job.count("browser-actions/setup-chrome@") == 1, (
            f"{path.name}:{job_name} must not retain another uncontracted Chrome setup"
        )

    site_ci = _read(SITE_CI)
    for path in (
        "build/reports/wallet-input-*.json",
        "build/reports/wallet-input-*.png",
        "build/reports/tool-credits-pix-click-failure.png",
    ):
        assert path in site_ci, f"site-ci must upload browser failure evidence: {path}"
    wallet_step = _step_block(_job_block(site_ci, "gates"), "Verify the credits panel in the browser")
    assert wallet_step is not None
    assert "TOOL_CREDITS_EXPECTED_CHROME_VERSION: ${{ steps.browser_contract.outputs.version }}" in wallet_step, (
        "wallet browser gate must assert the launched Chrome matches the resolved contract"
    )

def test_post_build_browser_gates_use_public_artifact():
    """Browser checks after build must serve _site, never the source tree."""
    for label, path in (("UI geometry", UI_GEOMETRY), ("tools UI/UX", TOOLS_UIUX)):
        text = _read(path)
        if "resolveSiteRoot" not in text:
            raise AssertionError(f"{label} must resolve the built public artifact")
        if "join(ROOT, urlPath)" in text:
            raise AssertionError(f"{label} still serves the source tree")
        if "PUBLIC_ARTIFACT_REQUIRED" not in text:
            raise AssertionError(f"{label} must fail closed when _site is absent")
        if "startsWith(`${SITE_ROOT}${sep}`)" not in text:
            raise AssertionError(f"{label} must reject sibling paths that only share the _site prefix")
    for label, path in (("site-ci", SITE_CI), ("pseo", PSEO)):
        if 'PUBLIC_ARTIFACT_REQUIRED: "1"' not in _read(path):
            raise AssertionError(f"{label} must require _site for post-build browser gates")


def test_lighthouse_covers_article_cover_regression_routes():
    """The image acceptance gate must exercise the article and pillar changed by #253."""
    workflow = _read(SITE_CI)
    runner = _read(LIGHTHOUSE_RUNNER)
    thresholds = _read(LIGHTHOUSE_THRESHOLDS)
    policy = json.loads(_read(INTERFACE_COVERAGE_POLICY))
    routes = (
        "/conteudos/documentos-reequilibrio-obra-publica/",
        "/acompanhamento-contratos-obras/",
    )
    image_gate_routes = {
        entry["route"]
        for entry in policy["lighthouse"]["canonical_representatives"]
        if entry.get("image_gate")
    }
    image_gate_routes.update(
        entry["route"]
        for entry in policy["lighthouse"].get("additional_pages", [])
        if entry.get("image_gate")
    )
    missing = set(routes) - image_gate_routes
    if missing:
        raise AssertionError(f"interface coverage policy is missing image gates: {sorted(missing)}")
    if "LH_PAGES:" in workflow:
        raise AssertionError("site-ci must derive Lighthouse coverage instead of fixing a route list")
    if "npm run test:lighthouse" not in workflow:
        raise AssertionError("site-ci must execute the derived Lighthouse matrix")
    for needle in (
        "coverage.lighthouse.pages",
        "coverage.lighthouse.image_gate_pages",
    ):
        if needle not in runner:
            raise AssertionError(f"Lighthouse image regression gate missing {needle}")
    measure_child = _read(LIGHTHOUSE_MEASURE_CHILD)
    for needle in (
        'audits["image-aspect-ratio"]?.score',
        'audits["image-size-responsive"]?.score',
    ):
        if needle not in measure_child:
            raise AssertionError(f"Lighthouse image regression gate missing {needle}")
    for needle in (
        "imageGatePages.has(row.path)",
        "seoOnlyExemptPages.has(row.path) ? row.seo_without_crawlability : row.seo",
        "!Number.isFinite(seoScore)",
        "seoScore < thresholds.seo",
    ):
        if needle not in thresholds:
            raise AssertionError(f"Lighthouse threshold module missing {needle}")


def test_codeql_is_fail_closed():
    """A security-analysis failure must remain a failed workflow conclusion."""
    text = _read(CODEQL)
    job = _job_block(text, "analyze")
    if re.search(r"(?m)^\s+continue-on-error:\s*true\s*$", job):
        raise AssertionError("CodeQL analysis must not convert failure into success")
    if "security-events: write" not in job:
        raise AssertionError("CodeQL must retain permission to upload security events")
    if "github/codeql-action/analyze" not in job:
        raise AssertionError("CodeQL analyze action is missing")


def test_copy_ci_is_check_not_write():
    """CI copy path must verify em-dashes without mutating the tree.

    `npm run scrub:em-dashes` remains the explicit fixer (`--write`).
    """
    pkg = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    copy = pkg["scripts"]["test:copy"]
    expanded = copy
    for _ in range(6):
        nxt = re.sub(
            r"npm run ([A-Za-z0-9:_-]+)",
            lambda m: pkg["scripts"].get(m.group(1), m.group(0)),
            expanded,
        )
        if nxt == expanded:
            break
        expanded = nxt
    if "scrub_em_dashes.py --write" in expanded:
        raise AssertionError(
            "test:copy must not run scrub_em_dashes.py --write "
            "(CI/check cannot mutate tracked files)"
        )
    if "scrub_em_dashes.py --check" not in expanded:
        raise AssertionError("test:copy must keep scrub_em_dashes.py --check")
    if "test_copy_gates.py" not in expanded:
        raise AssertionError("test:copy must keep test_copy_gates.py")
    if "test_truthful_gates.py" not in expanded:
        raise AssertionError("test:copy must keep test_truthful_gates.py")
    fixer = pkg["scripts"].get("scrub:em-dashes", "")
    if "scrub_em_dashes.py --write" not in fixer:
        raise AssertionError("scrub:em-dashes fixer must keep --write")
    site_ci = _read(SITE_CI)
    if "npm run test:copy" not in site_ci:
        raise AssertionError("site-ci must run npm run test:copy")


def test_site_excellence_precedes_the_netcup_release_artifact():
    """#468 perceptual evidence and the scorecard must gate the exact release SHA."""
    workflow = _read(SITE_CI)
    browser = _read(ROOT / "scripts" / "site" / "test_deliverables_hub_ui.mjs")
    netcup = _read(WORKFLOWS_DIR / "netcup-release.yml")
    chrome_at = workflow.find("browser-actions/setup-chrome")
    perceptual_at = workflow.find("npm run test:deliverables-hub-ui")
    scorecard_at = workflow.find("npm run quality:site-excellence")
    export_at = workflow.find("Export exact gated public artifact")
    if not (0 <= chrome_at < perceptual_at < scorecard_at < export_at):
        raise AssertionError(
            "site-ci must run Chrome -> #468 perceptual probe -> excellence scorecard "
            "before exporting the release artifact"
        )
    for needle in (
        'UI_GEOMETRY_REQUIRED: "1"',
        'PUBLIC_ARTIFACT_REQUIRED: "1"',
        "DELIVERABLES_HUB_REPORT: build/reports/deliverables-hub-ui.json",
        "AXE_REPORT_PATH: build/reports/axe-report.json",
        "build/reports/site-excellence.json",
        "build/reports/site-excellence.md",
    ):
        if needle not in workflow:
            raise AssertionError(f"site-ci excellence path missing {needle}")
    if "DELIVERABLES_HUB_REPORT" not in browser or "writeFileSync" not in browser:
        raise AssertionError("#468 browser probe must emit structured route/viewport evidence")
    axe = _read(ROOT / "scripts" / "site" / "audit_axe.mjs")
    if "AXE_REPORT_PATH" not in axe:
        raise AssertionError("axe audit must emit a private scorecard artifact")
    scorecard = _read(ROOT / "scripts" / "site" / "site_excellence.py")
    if 'reports_dir / "axe-report.json"' not in scorecard:
        raise AssertionError("scorecard must consume the current private axe evidence")
    if "uses: ./.github/workflows/site-ci.yml" not in netcup:
        raise AssertionError("Netcup release must continue to reuse the exact site-ci gate")


def test_required_execution_evidence_fails_closed_after_the_gate_job():
    """The API-backed verifier catches skipped/neutral/missing mandatory steps."""
    workflow = _read(SITE_CI)
    evidence = _job_block(workflow, "execution_evidence")
    required = (
        "if: always()",
        "needs: gates",
        "actions: read",
        "verify_required_execution.py",
        '--required-job site-validation',
        '--required-step "Contact and lead pathway gates"',
        '--required-step "Money asset production inspection is read-only"',
        '--required-step "Final public-surface coverage and copy gate"',
        '--required-step "Build public site"',
        '--required-step "Playwright checklist on _site"',
        '--required-step "Rendered first-fold measurement on exact artifact"',
        '--required-step "Preserve mandatory first-fold evidence"',
        '--required-step "Lighthouse local (_site)"',
    )
    for needle in required:
        if needle not in (workflow if needle == "actions: read" else evidence):
            raise AssertionError(f"required execution evidence missing {needle!r}")
    verifier = ROOT / "scripts" / "site" / "verify_required_execution.py"
    assert verifier.is_file(), "missing required execution verifier"
    source = verifier.read_text(encoding="utf-8")
    assert "empty-selection" in source
    assert "endswith(\" / \" + required_job)" in source
    assert "required step" in source and "head_sha" in source
    # Execute a negative fixture against the real shape checker: retaining a
    # green UI step cannot compensate for deleting the rendered measurement.
    from unittest.mock import patch
    original_read = _read
    command = "node scripts/site/measure_first_fold.mjs --artifact --report build/reports/first-fold-current.json"
    with patch.dict(globals(), {"_read": lambda file: original_read(file).replace(command, "") if file == SITE_CI else original_read(file)}):
        try:
            test_site_ci_shape()
        except AssertionError as error:
            assert "must measure the exact rendered artifact" in str(error)
        else:
            raise AssertionError("removed first-fold measurement command escaped the workflow gate")

    lighthouse_marker = "- name: Lighthouse local (_site)\n"
    with patch.dict(
        globals(),
        {
            "_read": lambda file: original_read(file).replace(
                lighthouse_marker,
                lighthouse_marker + "        if: false\n",
                1,
            )
            if file == SITE_CI
            else original_read(file)
        },
    ):
        try:
            test_site_ci_shape()
        except AssertionError as error:
            assert "may not be conditional or skipped" in str(error)
        else:
            raise AssertionError("a skipped canonical Lighthouse measurement escaped the workflow gate")


def test_deliberate_force_fail_env():
    """Controlled negative path: env forces red so CI can prove the test blocks."""
    if os.environ.get("WORKFLOW_GATE_FORCE_FAIL") == "1":
        raise AssertionError(
            "deliberate workflow-gate failure (WORKFLOW_GATE_FORCE_FAIL=1) — "
            "restore by unsetting the env var"
        )


def _producer_checkout_errors(block: str) -> list[str]:
    required = (
        'EXTRA_CLI_REQUIRED: "1"',
        'EXTRA_CLI_ROOT: ${{ runner.temp }}/extra-cli-contract',
        'Path("data/pseo/manifest.json").read_text())["source_commit_sha"]',
        're.fullmatch(r"[0-9a-f]{40}", sha)',
        'git init --quiet "$EXTRA_CLI_ROOT"',
        'fetch --no-tags --depth=1 https://github.com/tjsasakifln/extra-cli.git "${{ steps.producer-contract.outputs.sha }}"',
        'git -C "$EXTRA_CLI_ROOT" checkout --quiet --detach FETCH_HEAD',
        'printf \'EXTRA_CLI_ROOT=%s\\n\' "$EXTRA_CLI_ROOT" >> "$GITHUB_ENV"',
        'test ! -e "$EXTRA_CLI_ROOT"',
        'test ! -L "$EXTRA_CLI_ROOT"',
        'git -C "$EXTRA_CLI_ROOT" rev-parse HEAD',
    )
    errors = [f"producer contract checkout missing {needle}" for needle in required if needle not in block]
    if '${{ runner.' in block.split('    steps:', 1)[0]:
        errors.append('runner context is unavailable in job-level env')
    for name in (
        "Resolve contracted producer revision",
        "Checkout contracted producer for fixture integration",
        "Verify contracted producer checkout",
    ):
        marker = f"- name: {name}"
        if marker not in block:
            errors.append(f"producer contract setup missing {name}")
            continue
        step = block.split(marker, 1)[1].split("\n      - ", 1)[0]
        if re.search(r"(?m)^\s+(?:if|continue-on-error):", step):
            errors.append(f"producer contract setup may be skipped: {name}")
    return errors


def test_cross_repo_fixture_integration_cannot_skip_or_use_an_unpinned_producer():
    for workflow, job in ((SITE_CI, "gates"), (PSEO, "pseo")):
        block = _job_block(_read(workflow), job)
        assert not _producer_checkout_errors(block), _producer_checkout_errors(block)
        for old, new in (
            ('EXTRA_CLI_REQUIRED: "1"', 'EXTRA_CLI_REQUIRED: "0"'),
            ('extra-cli.git "${{ steps.producer-contract.outputs.sha }}"', 'extra-cli.git main'),
            ('https://github.com/tjsasakifln/extra-cli.git', 'https://github.com/unrelated/example.git'),
            ('EXTRA_CLI_ROOT: ${{ runner.temp }}/extra-cli-contract', 'EXTRA_CLI_ROOT: ${{ github.workspace }}/.worktrees/extra-cli-contract'),
            ('git init --quiet "$EXTRA_CLI_ROOT"', ':'),
            ('- name: Verify contracted producer checkout', '- name: Verify contracted producer checkout\n        if: false'),
        ):
            assert _producer_checkout_errors(block.replace(old, new)), f"mutation escaped: {old}"
        # Execute the real shell step, including absence, revision and no-clobber
        # counterproofs. External CSS must leave the public-source tree entirely.
        invalid_job_env = block.replace('    steps:', '      FIXTURE_ROOT: ${{ runner.temp }}/fixture\n    steps:', 1)
        assert _producer_checkout_errors(invalid_job_env)
        command = ''
        for name in ('Checkout contracted producer for fixture integration', 'Verify contracted producer checkout'):
            step = block.split(f'- name: {name}', 1)[1].split('\n      - ', 1)[0]
            assert 'uses: actions/checkout@' not in step, 'external fixture must not leave a workspace-bound post-checkout action'
            command += textwrap.dedent(step.split('run: |\n', 1)[1]) + '\n'
        for scenario in ('matching', 'missing', 'wrong-revision', 'destination-exists', 'destination-symlink'):
            with tempfile.TemporaryDirectory(prefix='producer-isolation-') as tmp:
                fixture = Path(tmp)
                workspace = fixture / 'workspace'
                workspace.mkdir()
                source = fixture / 'producer'
                destination = fixture / 'runner-temp/extra-cli-contract'
                destination.parent.mkdir()
                sha = 'a' * 40
                if scenario != 'missing':
                    source.mkdir(parents=True)
                    (source / 'external.css').write_text('.foreign{color:red}')
                    for args in (['init', '-q'], ['add', '.'], ['-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid', 'commit', '-qm', 'fixture']):
                        subprocess.run(['git', '-C', str(source), *args], check=True, capture_output=True)
                    sha = subprocess.check_output(['git', '-C', str(source), 'rev-parse', 'HEAD'], text=True).strip()
                if scenario == 'destination-exists':
                    destination.mkdir()
                    (destination / 'keep').write_text('must not be overwritten')
                if scenario == 'destination-symlink':
                    destination.symlink_to(fixture / 'absent-target')
                expected = 'b' * 40 if scenario == 'wrong-revision' else sha
                env_file = fixture / 'github-env'
                test_command = command.replace('${{ steps.producer-contract.outputs.sha }}', expected).replace('https://github.com/tjsasakifln/extra-cli.git', str(source))
                result = subprocess.run(['bash', '-c', test_command], cwd=workspace, env={**os.environ, 'EXTRA_CLI_ROOT': str(destination), 'GITHUB_ENV': str(env_file)}, capture_output=True, text=True)
                assert (result.returncode == 0) == (scenario == 'matching'), (scenario, result.stderr)
                if scenario == 'matching':
                    assert not list(workspace.rglob('*.css'))
                    assert (destination / 'external.css').is_file()
                    assert env_file.read_text() == f'EXTRA_CLI_ROOT={destination}\n'
                else:
                    assert not env_file.exists(), 'failed checkout must not expose a fixture root to later tests'
                if scenario == 'destination-exists':
                    assert (destination / 'keep').read_text() == 'must not be overwritten'
                    assert (source / 'external.css').is_file()
    evidence = _job_block(_read(SITE_CI), "execution_evidence")
    for name in (
        "Resolve contracted producer revision",
        "Checkout contracted producer for fixture integration",
        "Verify contracted producer checkout",
    ):
        assert f'--required-step "{name}"' in evidence


def test_durable_gsc_read_feeds_the_scorecard_only_on_the_release_path():
    """#413: the scorecard consumes the authenticated durable GSC read, never a
    packaged repository snapshot. The read runs before the scorecard, only when
    the release path exports the artifact, with the read-only OPS_TOKEN passed
    explicitly from netcup-release, and it can never fail the job by itself."""
    workflow = _read(SITE_CI)
    gates = _job_block(workflow, "gates")
    netcup = _read(WORKFLOWS_DIR / "netcup-release.yml")
    errors = []
    marker = "- name: Read durable GSC consumer (#413)"
    if marker not in gates:
        errors.append("site-ci gates job must read the durable GSC consumer before the scorecard")
        step = ""
    else:
        step = gates.split(marker, 1)[1].split("\n      - ", 1)[0]
    read_at = workflow.find(marker)
    scorecard_at = workflow.find("npm run quality:site-excellence")
    if not (0 <= read_at < scorecard_at):
        errors.append("the durable GSC read must precede the site-excellence scorecard")
    for needle in (
        "if: always() && inputs.export_public_artifact",
        "BASE_URL: https://confenge.com.br",
        "OPS_TOKEN: ${{ secrets.OPS_TOKEN }}",
        "mkdir -p build/reports",
        "node scripts/revops/verify_gsc_freshness.mjs > build/reports/gsc-insights-durable.json || true",
    ):
        if needle not in step:
            errors.append(f"durable GSC read step missing: {needle}")
    if re.search(r"(?m)^\s+continue-on-error:", step):
        errors.append("durable GSC read must use '|| true', not continue-on-error")
    if "--fixture" in step:
        errors.append("durable GSC read must never use a fixture in CI")
    call_block = workflow.split("workflow_call:", 1)[1].split("\npermissions:", 1)[0]
    if not re.search(r"(?m)^\s+secrets:\s*\n\s+OPS_TOKEN:", call_block):
        errors.append("site-ci workflow_call must declare the OPS_TOKEN secret")
    if "required: false" not in call_block:
        errors.append("OPS_TOKEN must stay optional so pull_request/fork runs remain fail-closed, not broken")
    gates_call = netcup.split("uses: ./.github/workflows/site-ci.yml", 1)[1].split("\n  pseo_gates:", 1)[0]
    if "OPS_TOKEN: ${{ secrets.OPS_TOKEN }}" not in gates_call and "secrets: inherit" not in gates_call:
        errors.append("netcup-release must pass OPS_TOKEN to the reusable site-ci call")
    if "build/reports/gsc-insights-durable.json" not in gates.split("- name: Upload reports", 1)[1]:
        errors.append("the sanitized durable read must be uploaded with the site-ci reports")
    assert not errors, "durable GSC read shape failures:\n- " + "\n- ".join(errors)


def main() -> int:
    tests = [
        test_site_ci_shape,
        test_pseo_shape,
        test_node_pins_match_runtime_baseline,
        test_revops_scheduled_install_keeps_the_runtime_floor_fail_closed,
        test_contact_qa_supports_explicit_no_email_proof,
        test_ci_supply_chain_is_pinned,
        test_merge_workflows_have_no_path_skip,
        test_legacy_netlify_preview_cannot_skip_main_commits,
        test_merge_workflows_cover_every_pr_base,
        test_required_workflows_cover_every_npm_test_suite,
        test_release_repeats_the_suites_unless_the_exact_tree_was_approved,
        test_browser_actions_use_the_puppeteer_chrome_contract,
        test_post_build_browser_gates_use_public_artifact,
        test_lighthouse_covers_article_cover_regression_routes,
        test_codeql_is_fail_closed,
        test_copy_ci_is_check_not_write,
        test_site_excellence_precedes_the_netcup_release_artifact,
        test_required_execution_evidence_fails_closed_after_the_gate_job,
        test_cross_repo_fixture_integration_cannot_skip_or_use_an_unpinned_producer,
        test_durable_gsc_read_feeds_the_scorecard_only_on_the_release_path,
        test_deliberate_force_fail_env,
    ]
    failed = 0
    for t in tests:
        try:
            t()
            print(f"OK {t.__name__}")
        except AssertionError as e:
            failed += 1
            print(f"FAIL {t.__name__}: {e}")
        except Exception as e:  # noqa: BLE001
            failed += 1
            print(f"ERROR {t.__name__}: {e}")
    if failed:
        print(f"WORKFLOW_GATES_FAIL count={failed}")
        return 1
    print("WORKFLOW_GATES_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
