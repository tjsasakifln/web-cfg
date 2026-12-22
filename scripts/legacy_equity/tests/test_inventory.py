"""Drive the shipped inventory loader — no reimplementation of decision rules."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))

from legacy_equity.inventory import (  # noqa: E402
    ACTIONS,
    ALLOWLIST_QUERY_KEYS,
    HANDOFF_PATH,
    INVENTORY_PATH,
    LEGACY_HANDOFF_PATH,
    MANIFESTO_PATH,
    PII_QUERY_KEYS,
    REQUIRED_FIELDS,
    apply_query_string_policy,
    inventory_sha256,
    load_inventory,
    manifesto_sha256,
    ready_redirects,
    validate_inventory,
)


def test_loader_reads_committed_inventory():
    data = load_inventory()
    assert data["meta"]["version"] == "v2"
    assert data["meta"]["schema"] == "smartlic-url-map-v2"
    assert data["entries"], "inventory has no entries"
    assert inventory_sha256()


def test_manifesto_projection_is_byte_identical():
    assert INVENTORY_PATH.read_bytes() == MANIFESTO_PATH.read_bytes()
    assert inventory_sha256() == manifesto_sha256()
    pin = INVENTORY_PATH.with_suffix(".sha256").read_text(encoding="utf-8").strip()
    assert pin == inventory_sha256()
    assert pin == (MANIFESTO_PATH.parent / "manifesto.v1.sha256").read_text(encoding="utf-8").strip()


def test_required_fields_on_every_entry():
    data = load_inventory()
    report = validate_inventory(data)
    assert report["ok"], report["errors"][:20]
    for entry in data["entries"]:
        for field in REQUIRED_FIELDS:
            assert field in entry, f"{entry.get('legacy_url')} missing {field}"
        assert entry["action"] in ACTIONS
        assert entry["decision"] == entry["action"]
        assert entry["target"] == entry["target_url"]


def test_actions_are_only_the_six_verbs():
    data = load_inventory()
    seen = {e["action"] for e in data["entries"]}
    assert seen <= ACTIONS
    assert "REDIRECT" not in seen
    assert "RETIRE" not in seen


def test_determinism_two_hashes_agree():
    first = hashlib.sha256(INVENTORY_PATH.read_bytes()).hexdigest()
    second = hashlib.sha256(INVENTORY_PATH.read_bytes()).hexdigest()
    assert first == second
    assert first == inventory_sha256()


def test_handoff_pins_inventory_hash():
    digest = inventory_sha256()
    handoff = HANDOFF_PATH.read_text(encoding="utf-8")
    legacy = LEGACY_HANDOFF_PATH.read_text(encoding="utf-8")
    assert digest in handoff
    assert digest in legacy
    assert "https://confenge.com.br/" in handoff
    assert "28" in handoff
    assert "Never 301 leftover" in handoff or "301 `/*` to CONFENGE home" in handoff


def test_coverage_includes_gsc_and_families():
    data = load_inventory()
    urls = {e["legacy_url"] for e in data["entries"]}
    assert "https://smartlic.tech/" in urls
    assert "https://smartlic.tech/cnpj/{cnpj}" in urls
    assert "https://smartlic.tech/blog/aditivos-contratuais-o-que-sao-como-monitorar" in urls
    assert "https://smartlic.tech/perguntas/indice-reajuste-contrato-publico" in urls
    assert "https://smartlic.tech/blog/como-consultar-contratos-publicos-pncp" in urls
    assert len(urls) >= 1000
    assert len(ready_redirects(data)) == 11


def test_execute_set_matches_ready_redirects():
    data = load_inventory()
    execute = json.loads((INVENTORY_PATH.parent / "execute-set.v2.json").read_text(encoding="utf-8"))
    ready = ready_redirects(data)
    assert execute["inventory_sha256"] == inventory_sha256()
    assert execute["default_status"] == 410
    assert len(execute["redirects"]) == len(ready) == 11
    execute_paths = {row["path"] for row in execute["redirects"]}
    for entry in ready:
        path = entry["legacy_url"].removeprefix("https://smartlic.tech") or "/"
        if path != "/" and path.endswith("/"):
            path = path.rstrip("/")
        assert path in execute_paths


def test_execute_set_names_a_review_date_for_every_hold():
    execute = json.loads((INVENTORY_PATH.parent / "execute-set.v2.json").read_text(encoding="utf-8"))
    assert len(execute["holds"]) == 54
    current_deadline = load_inventory()["meta"]["hold_review_date"]
    assert execute["hold_review_date"] == current_deadline
    assert {row["review_date"] for row in execute["holds"]} == {current_deadline}


def test_hold_survives_its_review_date_and_stays_closed():
    from datetime import date, timedelta

    # Decisão do dono de 2026-12-21: a retenção não vence por calendário.
    # Passada a data, nada muda: a URL segue fechada e sem destino.
    deadline = date(2026, 1, 15)
    data = load_inventory()
    data["meta"]["hold_review_date"] = deadline.isoformat()
    for entry in data["entries"]:
        if entry["action"] == "HOLD_TARGET_NOT_READY":
            entry["review_date"] = deadline.isoformat()
    assert validate_inventory(data, today=deadline)["ok"]
    report = validate_inventory(data, today=deadline + timedelta(days=1))
    assert report["ok"], report["errors"]
    hold = next(e for e in data["entries"] if e["action"] == "HOLD_TARGET_NOT_READY")
    hold["review_date"] = "sem data"
    report = validate_inventory(data, today=deadline)
    assert any("requires an ISO review_date" in item for item in report["errors"])


def test_current_hold_review_covers_every_url():
    from datetime import date, timedelta

    data = load_inventory()
    deadline = date.fromisoformat(data["meta"]["hold_review_date"])
    review_day = (deadline - timedelta(days=28)).isoformat()
    document_path = ROOT / "docs/migrations/smartlic" / f"HOLD-REVIEW-{review_day}.md"
    assert document_path.is_file(), f"missing review evidence: {document_path}"
    document = document_path.read_text(encoding="utf-8")
    assert deadline.isoformat() in document
    holds = [row for row in data["entries"] if row["action"] == "HOLD_TARGET_NOT_READY"]
    assert len(holds) == 54
    for row in holds:
        assert row["legacy_url"] in document, f"missing HOLD review: {row['legacy_url']}"


def test_query_pii_is_dropped_from_location():
    data = load_inventory()
    ready = ready_redirects(data)
    assert ready
    for entry in ready:
        policy = entry["query_string_policy"]
        assert policy["mode"] == "allowlist"
        persist = list(policy["persist"])
        assert persist == list(ALLOWLIST_QUERY_KEYS)
        target = entry["target"]
        dirty = (
            "email=ada@example.com&phone=48999999999&name=Ada&cnpj=00000000000191"
            "&cpf=00000000191&utm_source=gsc&jornada=defesa&evil=1"
        )
        location = apply_query_string_policy(target, dirty, persist)
        lowered = location.lower()
        for key in PII_QUERY_KEYS:
            assert key not in lowered, (entry["legacy_url"], location)
        assert "evil=" not in location
        assert "utm_source=gsc" in location
        assert "jornada=defesa" in location
        assert location.startswith(target.rstrip("/"))
        cases = {c["name"]: c for c in entry["test_cases"]}
        pii_case = cases["pii-query-dropped"]
        assert "email" in pii_case["expect"]["forbid"]
        assert "cnpj" in pii_case["expect"]["forbid"]
        assert pii_case["expect"]["location"] == target


def test_payment_delay_blog_does_not_target_work_delay_pillar():
    data = load_inventory()
    row = next(
        e
        for e in data["entries"]
        if e["legacy_url"]
        == "https://smartlic.tech/blog/orgaos-risco-atraso-pagamento-licitacao"
    )
    assert row["action"] == "REDIRECT_301"
    assert row["target"] == (
        "https://confenge.com.br/conteudos/atraso-pagamento-contrato-publico-suspender/"
    )
    assert "atrasos-prorrogacao-obras-publicas" not in row["target"]
    assert "payment" in row["semantic_equivalence"].lower()
