"""Prova real: aceita o registro completo e recusa o que falta."""

from __future__ import annotations

import copy
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.site.permissioned_proof import load_registry, published, record_errors, registry_errors  # noqa: E402

TODAY = date(2026, 12, 31)
VALID = {
    "proof_id": "prova-de-teste",
    "public_url": "https://confenge.com.br/avaliacao-imoveis-urbanos/",
    "permission_class": "redacted",
    "public_fields": ["comment"],
    "authorization": {"written": True, "obtained_at": "2026-12-01", "private_ref": "private://provas/prova-de-teste"},
    "withdrawal": {"how": "Pedido por escrito ao canal combinado; sai do ar na publicação seguinte."},
    "withdrawn_at": None,
}


def changed(path: str, value: object) -> dict:
    record = copy.deepcopy(VALID)
    *parents, key = path.split(".")
    target = record
    for parent in parents:
        target = target[parent]
    target[key] = value
    return record


def test_registry_is_valid() -> None:
    assert registry_errors(load_registry()) == []


def test_complete_record_is_published_and_withdrawal_unpublishes() -> None:
    assert record_errors(VALID, TODAY) == []
    assert len(published({"records": [VALID]})) == 1
    assert published({"records": [changed("withdrawn_at", "2026-12-20")]}) == []


def test_missing_consent_scope_or_withdrawal_is_refused() -> None:
    for path, value, code in (
        ("authorization.written", False, "written_authorization_missing"),
        ("authorization.obtained_at", "2027-01-05", "written_authorization_missing"),
        ("authorization.private_ref", "https://drive.google.com/x", "private_reference_missing"),
        ("authorization.valid_until", "2026-12-30", "authorization_expired"),
        ("public_fields", [], "authorized_scope_missing"),
        ("withdrawal.how", "", "withdrawal_missing"),
        ("public_url", "https://example.com/", "public_url_invalid"),
        ("permission_class", "demonstrativo", "permission_class_invalid"),
    ):
        assert code in record_errors(changed(path, value), TODAY), path


def test_personal_data_never_enters_the_public_registry() -> None:
    for text in ("fulano@exemplo.com", "123.456.789-09", "12.345.678/0001-90", "(48) 99999-1234"):
        assert "personal_data_in_public_registry" in record_errors(changed("withdrawal.how", text), TODAY), text
    assert "unknown_field" in record_errors({**VALID, "client_name": "Fulano"}, TODAY)


def test_duplicate_ids_are_refused() -> None:
    assert "proof_id_duplicated" in registry_errors({"records": [VALID, VALID]}, TODAY)


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print(f"OK {name}")
