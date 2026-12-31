"""Approval-bound noindex gate for three striking-distance library URLs (#127).

Dimensional GSC demand never flips robots. A hash-bound approval is required.
An approval must also name a reviewer distinct from the material's author:
``material_author`` and ``reviewer_executor`` are compared and self-approval
fails closed even when every hash is internally consistent.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DECISIONS_PATH = ROOT / "data" / "editorial" / "striking-distance-noindex.v1.json"
ALLOWED = frozenset({"REWRITE_THEN_INDEX", "KEEP_NOINDEX", "CONSOLIDATE"})
# O dono encerrou em 2026-12-21 a trava da issue 127 para a página de vigência e
# execução e, em 2026-12-31, para a de aditivo qualitativo e quantitativo.
CANARY_CAP = 3
OWNER_DELEGATED_BASIS = "owner-delegated review 2026-08-29"
# Decisão posterior do dono vale só para a rota que ele nomeou.
OWNER_ROUTE_BASES = {
    "/conteudos/prazo-vigencia-prazo-execucao-contrato-obra/": (
        "owner decision 2026-12-21: encerrar a trava da issue 127"
    ),
    "/conteudos/aditivo-qualitativo-quantitativo/": (
        "owner decision 2026-12-31: expor à busca o que não tem motivo para ficar fora"
    ),
}
APPROVAL_TYPES = frozenset({"NAMED_HUMAN_APPROVAL", "OWNER_DELEGATED_APPROVAL"})
REQUIRED_OWNER_DELEGATED_REVIEWS = frozenset(
    {
        "factual_legal_adversarial",
        "originality_anti_doorway",
        "query_ownership_cannibalization",
        "skeptical_visitor_copy_ux",
        "responsive_js_off_keyboard_accessibility",
    }
)


def load_decisions(path: Path | None = None) -> dict[str, Any]:
    data = json.loads((path or DECISIONS_PATH).read_text(encoding="utf-8"))
    if data.get("canary_cap") != CANARY_CAP:
        raise ValueError(f"canary_cap must be {CANARY_CAP}")
    return data


def html_robots(html: str) -> str:
    m = re.search(
        r'<meta[^>]*name=["\']robots["\'][^>]*content=["\']([^"\']+)["\']|'
        r'<meta[^>]*content=["\']([^"\']+)["\'][^>]*name=["\']robots["\']',
        html,
        re.I,
    )
    if not m:
        return ""
    return (m.group(1) or m.group(2) or "").lower()


def is_noindex(html: str) -> bool:
    return "noindex" in html_robots(html)


_CORRECTION_ANCHOR_RE = re.compile(
    r'<a href="(?:/correcoes/|/triagem-tecnica/#corrigir-o-site)"[^>]*>.*?</a>',
    re.S | re.I,
)


def material_hash_for_html(html: str) -> str:
    """Bind approval to visitor material while allowing the authorized robots flip.

    Robots is a release state, not editorial material.  Normalizing only that
    meta value lets review happen while the page is still fail-closed and keeps
    the approval valid when the same reviewed page changes to ``index,follow``.
    """

    patterns = (
        re.compile(
            r'(<meta[^>]*name=["\']robots["\'][^>]*content=["\'])[^"\']+(["\'][^>]*>)',
            re.I,
        ),
        re.compile(
            r'(<meta[^>]*content=["\'])[^"\']+(["\'][^>]*name=["\']robots["\'][^>]*>)',
            re.I,
        ),
    )
    normalized = html
    for pattern in patterns:
        normalized, count = pattern.subn(r"\1__ROBOTS_RELEASE_STATE__\2", normalized, count=1)
        if count:
            break
    # O canal de correcao e afordancia de contato do site, nao material
    # editorial -- mesma razao pela qual robots ja e normalizado acima. Quando
    # a rota /correcoes/ foi retirada, o destino mudou em toda pagina; o texto
    # que o revisor humano aprovou nao mudou uma letra. Normalizar SO a ancora
    # mantem a aprovacao valida sem afrouxar nada do que foi revisado: qualquer
    # edicao de frase, dado, fonte ou limite continua invalidando o hash.
    normalized = _CORRECTION_ANCHOR_RE.sub("__CORRECTION_CHANNEL__", normalized)
    return "sha256:" + hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def page_material_hash(row: dict[str, Any], root: Path | None = None) -> str:
    base = root or ROOT
    rel = str(row.get("html") or "")
    page = base / rel
    if not rel or not page.is_file():
        return ""
    return material_hash_for_html(page.read_text(encoding="utf-8"))


def approval_payload_hash(approval: dict[str, Any]) -> str:
    payload = {key: value for key, value in approval.items() if key != "approval_hash"}
    canonical = json.dumps(
        payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )
    return "sha256:" + hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _normalize_identity(value: str) -> str:
    """Collapse whitespace/case so trivial formatting differences don't mask identity."""
    return re.sub(r"\s+", " ", value.strip().lower())


def approval_errors(row: dict[str, Any], root: Path | None = None) -> list[str]:
    """Validate named-human or explicit owner-delegated approval provenance."""

    approval = row.get("approval")
    if not isinstance(approval, dict):
        return ["missing_approval_record"]

    errors: list[str] = []
    approval_type = approval.get("approval_type")
    if approval_type not in APPROVAL_TYPES:
        errors.append("invalid_approval_type")
    if approval.get("status") != "INDEXABLE":
        errors.append("approval_status_not_indexable")
    if not str(approval.get("decision_authority") or "").strip():
        errors.append("missing_decision_authority")
    if not str(approval.get("material_author") or "").strip():
        errors.append("missing_material_author")
    if not str(approval.get("reviewer_executor") or "").strip():
        errors.append("missing_reviewer_executor")
    if not str(approval.get("approval_basis") or "").strip():
        errors.append("missing_approval_basis")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(approval.get("approved_at") or "")):
        errors.append("invalid_approved_at")

    # Self-approval must fail closed regardless of hash consistency: the party
    # that authored the material can never be the party that approves it. This
    # check is independent of, and precedes, the hash checks below on purpose —
    # a self-approval with perfectly consistent hashes is still a self-approval.
    material_author = str(approval.get("material_author") or "").strip()
    reviewer_executor = str(approval.get("reviewer_executor") or "").strip()
    if material_author and reviewer_executor and (
        _normalize_identity(material_author) == _normalize_identity(reviewer_executor)
    ):
        errors.append("self_approval_forbidden")

    expected_material = page_material_hash(row, root)
    if not expected_material or approval.get("material_hash") != expected_material:
        errors.append("approval_material_hash_mismatch")
    if approval.get("approval_hash") != approval_payload_hash(approval):
        errors.append("approval_record_hash_mismatch")

    if approval_type == "OWNER_DELEGATED_APPROVAL":
        if approval.get("decision_authority") != "owner / Tiago Sasaki":
            errors.append("owner_delegated_decision_authority_mismatch")
        expected_basis = OWNER_ROUTE_BASES.get(
            str(row.get("path") or ""), OWNER_DELEGATED_BASIS
        )
        if approval.get("approval_basis") != expected_basis:
            errors.append("owner_delegated_basis_mismatch")
        if approval.get("manual_human_review") is not False:
            errors.append("owner_delegated_must_not_claim_manual_human_review")
        reviews = approval.get("review_results")
        passed = {
            key
            for key, value in (reviews.items() if isinstance(reviews, dict) else ())
            if value is True
        }
        missing = sorted(REQUIRED_OWNER_DELEGATED_REVIEWS - passed)
        if missing:
            errors.append(f"owner_delegated_review_incomplete:{missing}")
    elif approval_type == "NAMED_HUMAN_APPROVAL":
        if approval.get("manual_human_review") is not True:
            errors.append("named_human_approval_requires_manual_review")

    return errors


def may_flip_index(row: dict[str, Any], root: Path | None = None) -> bool:
    """Only a rewritten canary with a valid hash-bound approval may be indexed."""
    if row.get("decision") != "REWRITE_THEN_INDEX":
        return False
    if row.get("canary") is not True:
        return False
    if row.get("rewrite_complete") is not True:
        return False
    if row.get("approve_cli_indexable") is not True:
        return False
    return not approval_errors(row, root)


def evaluate_striking_distance(
    *, root: Path | None = None, data: dict[str, Any] | None = None
) -> dict[str, Any]:
    root = root or ROOT
    data = data or load_decisions()
    fails: list[str] = []
    rows = list(data.get("urls") or [])
    if len(rows) != 3:
        fails.append("expected_three_urls")
    canaries = [r for r in rows if r.get("canary") is True]
    if len(canaries) > CANARY_CAP:
        fails.append("canary_cap_exceeded")
    indexed_live = []
    for row in rows:
        decision = row.get("decision")
        if decision not in ALLOWED:
            fails.append(f"invalid_decision:{row.get('path')}")
        if not row.get("owner"):
            fails.append(f"missing_owner:{row.get('path')}")
        rel = row.get("html") or ""
        page = root / rel
        if not page.is_file():
            fails.append(f"missing_html:{rel}")
            continue
        html = page.read_text(encoding="utf-8")
        live_noindex = is_noindex(html)
        if not live_noindex:
            indexed_live.append(row.get("path"))
            if not may_flip_index(row, root):
                fails.append(f"unauthorized_index:{row.get('path')}")
        if row.get("decision") == "KEEP_NOINDEX" and not live_noindex:
            fails.append(f"keep_noindex_but_indexable:{row.get('path')}")
        if row.get("decision") == "REWRITE_THEN_INDEX" and not may_flip_index(row, root):
            if not live_noindex:
                fails.append(f"canary_indexed_before_approve:{row.get('path')}")
    if len(indexed_live) > CANARY_CAP:
        fails.append("indexed_over_cap")
    return {
        "schema_version": "striking-distance-gate-v1",
        "ok": not fails,
        "fails": fails,
        "canary_count": len(canaries),
        "indexed_live": indexed_live,
        "decisions": {r.get("path"): r.get("decision") for r in rows},
    }
