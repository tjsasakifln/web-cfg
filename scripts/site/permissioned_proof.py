"""Prova real de cliente: o mínimo para publicar com verdade e consentimento.

Regra (fundador, 31/12/2026): bastam autorização escrita, escopo autorizado e
forma de retirar. O documento assinado e os dados pessoais ficam em estoque
privado; este repositório é público e guarda só a referência `private://`.
Uso: python3 scripts/site/permissioned_proof.py
"""

from __future__ import annotations

import json
import re
import sys
from datetime import date
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
REGISTRY_PATH = ROOT / "data" / "site" / "permissioned-proof-registry.json"
PERMISSION_CLASSES = ("consented", "redacted")
RECORD_KEYS = {"proof_id", "public_url", "permission_class", "public_fields", "authorization", "withdrawal", "withdrawn_at"}
AUTHORIZATION_KEYS = {"written", "obtained_at", "private_ref", "valid_until"}
WITHDRAWAL_KEYS = {"how"}

SLUG_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
URL_RE = re.compile(r"https://confenge\.com\.br/(?:[a-z0-9-]+/)*")
PRIVATE_REF_RE = re.compile(r"private://[a-z0-9/_-]+")
PII_RE = re.compile(
    r"[\w.+-]+@[\w-]+\.\w+"  # e-mail
    r"|\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b"  # CPF
    r"|\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}\b"  # CNPJ
    r"|\(?\b\d{2}\)?\s?9?\d{4}[-\s]?\d{4}\b"  # telefone
)


def load_registry(path: Path = REGISTRY_PATH) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _iso_date(value: Any) -> date | None:
    try:
        return date.fromisoformat(value)
    except (TypeError, ValueError):
        return None


def record_errors(record: Any, today: date | None = None) -> list[str]:
    today = today or date.today()
    if not isinstance(record, dict):
        return ["record_not_object"]
    errors: list[str] = []
    authorization = record.get("authorization")
    authorization = authorization if isinstance(authorization, dict) else {}
    withdrawal = record.get("withdrawal")
    withdrawal = withdrawal if isinstance(withdrawal, dict) else {}
    # Campo desconhecido é por onde um nome ou contato entraria sem ser visto.
    if set(record) - RECORD_KEYS or set(authorization) - AUTHORIZATION_KEYS or set(withdrawal) - WITHDRAWAL_KEYS:
        errors.append("unknown_field")
    if not SLUG_RE.fullmatch(str(record.get("proof_id") or "")):
        errors.append("proof_id_invalid")
    if not URL_RE.fullmatch(str(record.get("public_url") or "")):
        errors.append("public_url_invalid")
    if record.get("permission_class") not in PERMISSION_CLASSES:
        errors.append("permission_class_invalid")
    fields = record.get("public_fields")
    if not isinstance(fields, list) or not fields or not all(isinstance(f, str) and re.fullmatch(r"[a-z_]+", f) for f in fields):
        errors.append("authorized_scope_missing")
    obtained = _iso_date(authorization.get("obtained_at"))
    if authorization.get("written") is not True or obtained is None or obtained > today:
        errors.append("written_authorization_missing")
    if not PRIVATE_REF_RE.fullmatch(str(authorization.get("private_ref") or "")):
        errors.append("private_reference_missing")
    if not str(withdrawal.get("how") or "").strip():
        errors.append("withdrawal_missing")
    if record.get("withdrawn_at") is not None and _iso_date(record["withdrawn_at"]) is None:
        errors.append("withdrawn_at_invalid")
    # Prazo só existe quando o próprio cliente o impôs na autorização.
    if authorization.get("valid_until") is not None:
        limit = _iso_date(authorization["valid_until"])
        if limit is None or (limit < today and record.get("withdrawn_at") is None):
            errors.append("authorization_expired")
    if PII_RE.search(json.dumps(record, ensure_ascii=False)):
        errors.append("personal_data_in_public_registry")
    return errors


def registry_errors(registry: dict[str, Any], today: date | None = None) -> list[str]:
    records = registry.get("records")
    if not isinstance(records, list):
        return ["records_missing"]
    errors = [f"{index}:{code}" for index, record in enumerate(records) for code in record_errors(record, today)]
    ids = [record.get("proof_id") for record in records if isinstance(record, dict)]
    if len(ids) != len(set(ids)):
        errors.append("proof_id_duplicated")
    return errors


def published(registry: dict[str, Any]) -> list[dict[str, Any]]:
    """Registro válido e não retirado está publicado; não há outro estado."""
    return [r for r in registry.get("records") or [] if not record_errors(r) and r.get("withdrawn_at") is None]


def main() -> int:
    registry = load_registry()
    errors = registry_errors(registry)
    print(json.dumps({"ok": not errors, "published": len(published(registry)), "errors": errors}, ensure_ascii=False))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
