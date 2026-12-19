"""Durable budgets, idempotent generation and atomic public snapshot promotion."""

from __future__ import annotations

import copy
import fcntl
import hashlib
import json
import os
import re
import subprocess
import tempfile
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any

from .core import (
    EDITORIAL_TIMEZONE, EDITORIAL_VERSION, MAX_INPUT_BYTES, MAX_SNAPSHOT_BYTES, POINTER_SCHEMA, PUBLICATION_SCHEMA,
    NewsError, classify, editorial_day, fingerprint, iso, json_bytes, public_facts, slug_for, timestamp,
    validate_analysis, validate_draft, validate_input, validate_publication,
    validate_research, validate_review, within_editorial_window,
)
from .anthropic_client import AnthropicClient
from .editorial import editorial_ready

LEDGER_SCHEMA = "confenge.contract-news-ledger/v1"
EDITORIAL_STAGES = ("research", "analyze", "generate", "review")
CALLS_PER_ARTICLE = len(EDITORIAL_STAGES)
# A rejected draft is rewritten once from the same research and analysis.
CALLS_PER_REPAIR = 2
# Approved stories held for days when supply, inference or scheduling fail.
RESERVE_MAX_AGE = timedelta(days=5)
NON_VERDICT_PREFIXES = ("anthropic_", "daily_", "publication_disabled", "render_gate")
TRANSIENT_ERRORS = frozenset({"anthropic_timeout", "anthropic_transport_error", "anthropic_http_429",
                              "anthropic_invalid_json", "anthropic_missing_structured_text"})
# The account, not the contract, is at fault: end the round and leave the contract
# and the day's quotas untouched. In 13-19/12/2026 an empty balance at the former
# provider used up the single attempt of every candidate, hence the legacy code.
ACCOUNT_ERRORS = frozenset({"anthropic_credit_exhausted", "anthropic_http_401", "anthropic_http_402",
                            "anthropic_http_403"})
LEGACY_ACCOUNT_ERROR = "openai_agents_turn_failed"
REPAIR_GUIDANCE = {
    "missing_source_attribution": "Atribua os fatos ao PNCP de forma explícita no texto, citando o portal pelo nome.",
    "uncontrolled_numeric_or_markup_claim": "Remova ou corrija números e datas que não aparecem nas fontes; "
                                            "reproduza valores e datas exatamente como estão nos documentos.",
    "unsupported_editorial_punctuation": "Não use travessões; reescreva com vírgulas, pontos ou parênteses.",
    "unsafe_editorial_markup": "Retire URLs, HTML, Markdown e marcadores; use apenas texto corrido.",
    "raw_uppercase_editorial": "Escreva nomes e objetos em caixa normal, sem trechos inteiros em maiúsculas.",
    "editorial_depth_out_of_bounds": "Ajuste a extensão total do texto para ficar entre 320 e 1.200 palavras.",
    "repeated_editorial_paragraph": "Cada parágrafo deve trazer conteúdo próprio; elimine repetições.",
    "editorial_lacks_added_value": "Inclua seções de contexto e análise técnica apoiadas em documentos além do contrato.",
    "invalid_paragraph_count": "Escreva de dois a quatro parágrafos factuais.",
    "editorial_review_rejected": "Corrija cada problema apontado pela revisão editorial em review_issues.",
}


@dataclass(frozen=True)
class Settings:
    state_dir: Path
    output_dir: Path
    enabled: bool = False
    max_per_run: int = 2
    max_per_day: int = 6
    max_calls_per_day: int = 12
    max_attempts_per_record: int = 1
    timeout: int = 180
    model: str | None = None
    # Contingencies (off in the library, on in the production CLI):
    repairs_per_attempt: int = 0      # rewrite a rejected draft from the same research
    transient_retries: int = 0        # retry a stage once after a transient API failure
    reserve_max: int = 0              # approved stories held back for days without supply
    release_from_hour: int = 18       # Sao Paulo hour from which the reserve may cover the day

    def validate(self) -> None:
        for value, maximum in ((self.max_per_run, 2), (self.max_per_day, 6), (self.max_calls_per_day, 12), (self.max_attempts_per_record, 2), (self.timeout, 180)):
            if type(value) is not int or not 1 <= value <= maximum:
                raise NewsError("invalid_operational_limit")
        for value, maximum in ((self.repairs_per_attempt, 1), (self.transient_retries, 1), (self.reserve_max, 4), (self.release_from_hour, 23)):
            if type(value) is not int or not 0 <= value <= maximum:
                raise NewsError("invalid_operational_limit")
        state, public = self.state_dir.resolve(), self.output_dir.resolve()
        if state == public or public in state.parents or state in public.parents:
            raise NewsError("private_and_public_directories_must_be_separate")


def read_json(path: Path, limit: int) -> Any:
    try:
        if path.stat().st_size > limit:
            raise NewsError("file_too_large")
        with path.open("rb") as file:
            raw = file.read(limit + 1)
        if len(raw) > limit:
            raise NewsError("file_too_large")
        return json.loads(raw)
    except (ValueError, UnicodeDecodeError) as exc:
        if isinstance(exc, NewsError):
            raise
        raise NewsError("invalid_json_file") from None


def atomic_write(path: Path, raw: bytes, mode: int) -> None:
    fd, name = tempfile.mkstemp(prefix=".contract-news-", dir=path.parent)
    temp = Path(name)
    try:
        with os.fdopen(fd, "wb") as handle:
            os.fchmod(handle.fileno(), mode)
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp, path)
        dir_fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(dir_fd)
        finally:
            os.close(dir_fd)
    finally:
        temp.unlink(missing_ok=True)


def _save_ledger(settings: Settings, ledger: dict) -> None:
    atomic_write(settings.state_dir / "ledger.json", json_bytes(ledger), 0o600)


def _new_ledger(now: datetime) -> dict:
    return {"schema": LEDGER_SCHEMA, "changed_at": iso(now), "articles": {}, "attempts": {}, "budget": {}, "reserve": {}}


def _attempt_key(fact_fingerprint: str) -> str:
    """A deliberate editorial revision may run once without losing paid history."""
    return hashlib.sha256(json_bytes({
        "fingerprint": fact_fingerprint, "editorial_version": EDITORIAL_VERSION,
    })).hexdigest()


def _needs_editorial_refresh(row: dict) -> bool:
    return row.get("editorial_version") != EDITORIAL_VERSION


def _load_ledger(settings: Settings, now: datetime) -> dict:
    path = settings.state_dir / "ledger.json"
    if not path.exists():
        if (settings.output_dir / "current.json").exists():
            raise NewsError("missing_ledger_with_existing_publication")
        return _new_ledger(now)
    ledger = read_json(path, 64 * 1024 * 1024)
    if not isinstance(ledger, dict) or ledger.get("schema") != LEDGER_SCHEMA:
        raise NewsError("invalid_ledger")
    if any(not isinstance(ledger.get(key), dict) for key in ("articles", "attempts", "budget")):
        raise NewsError("invalid_ledger")
    timestamp(ledger.get("changed_at"), "ledger_changed_at")
    for key, row in ledger["articles"].items():
        if not isinstance(row, dict) or row.get("article", {}).get("id") != key:
            raise NewsError("invalid_ledger_article")
        if row.get("fingerprint") != fingerprint(row["article"]["facts"]):
            raise NewsError("ledger_fingerprint_mismatch")
        if row.get("editorial_version") != row["article"].get("editorial_version"):
            raise NewsError("ledger_editorial_version_mismatch")
        if "last_document_checked_at" in row:
            timestamp(row["last_document_checked_at"], "last_document_checked_at")
    validate_publication(_snapshot(ledger))
    # Ledgers written before the reserve existed have none.
    reserve = ledger.setdefault("reserve", {})
    if not isinstance(reserve, dict):
        raise NewsError("invalid_ledger_reserve")
    approval_times = []
    for key, row in reserve.items():
        if (not isinstance(row, dict) or row.get("article", {}).get("id") != key or key in ledger["articles"]
                or row.get("fingerprint") != fingerprint(row["article"]["facts"])):
            raise NewsError("invalid_ledger_reserve")
        approved = timestamp(row.get("approved_at"), "reserve_approved_at")
        article = row["article"]
        if (timestamp(article.get("published_at"), "published_at") != approved
                or timestamp(article.get("modified_at"), "modified_at") != approved):
            raise NewsError("invalid_article_times")
        approval_times.append(approved)
    if approval_times:
        # The private reserve can be approved after the last public snapshot.
        # Do not move the public timestamp or weaken its independent validation.
        validate_publication({"schema": PUBLICATION_SCHEMA, "generated_at": iso(max(approval_times)),
                              "articles": [row["article"] for row in reserve.values()]})
    return ledger


def _snapshot(ledger: dict) -> dict:
    return {
        "schema": PUBLICATION_SCHEMA,
        "generated_at": ledger["changed_at"],
        "articles": sorted((row["article"] for row in ledger["articles"].values()), key=lambda article: (article["published_at"], article["id"]), reverse=True),
    }


def _stopped(settings: Settings) -> bool:
    if not settings.enabled or (settings.state_dir / "STOP").exists():
        return True
    release_link = os.environ.get("CONFENGE_NEWS_RELEASE_LINK")
    release_sha = os.environ.get("CONFENGE_NEWS_RELEASE_SHA")
    if release_link is None and release_sha is None:
        return False
    # The scheduler may pin the currently promoted site release. A partial or
    # malformed guard never silently disables this check.
    if not release_link or not release_sha or not re.fullmatch(r"[a-f0-9]{40}", release_sha):
        return True
    try:
        link = Path(release_link)
        if not link.is_absolute() or not link.is_symlink():
            return True
        return link.resolve(strict=True).name != release_sha
    except (OSError, ValueError, RuntimeError):
        return True


def validate_rendered_snapshot(snapshot: dict, state_dir: Path) -> None:
    """Run the actual production renderer before any public pointer is changed."""
    script = Path(__file__).resolve().parents[2] / "runtime/contract-news/validate.mjs"
    if not script.is_file():
        raise NewsError("render_gate_missing")
    fd, name = tempfile.mkstemp(prefix="render-candidate-", suffix=".json", dir=state_dir)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(json_bytes(snapshot))
        try:
            result = subprocess.run([os.environ.get("CONFENGE_NEWS_NODE", "node"), str(script), name],
                                    check=False, capture_output=True, timeout=30)
        except subprocess.TimeoutExpired:
            raise NewsError("render_gate_timeout") from None
        except OSError:
            raise NewsError("render_gate_unavailable") from None
        if result.returncode != 0:
            raise NewsError("render_gate_rejected")
        try:
            verdict = json.loads(result.stdout)
        except ValueError:
            raise NewsError("render_gate_invalid_result") from None
        if verdict.get("ok") is not True or verdict.get("articles") != len(snapshot["articles"]):
            raise NewsError("render_gate_invalid_result")
    finally:
        Path(name).unlink(missing_ok=True)


def promote(settings: Settings, ledger: dict) -> dict:
    """The pointer is replaced last; incomplete snapshots are never discoverable."""
    if _stopped(settings):
        raise NewsError("publication_disabled")
    snapshot = validate_publication(_snapshot(ledger))
    validate_rendered_snapshot(snapshot, settings.state_dir)
    raw = json_bytes(snapshot)
    sha = hashlib.sha256(raw).hexdigest()
    filename = f"snapshot-{sha}.json"
    destination = settings.output_dir / filename
    settings.output_dir.mkdir(parents=True, exist_ok=True, mode=0o755)
    if not destination.exists():
        atomic_write(destination, raw, 0o644)
    elif destination.read_bytes() != raw:
        raise NewsError("existing_snapshot_hash_mismatch")
    pointer = {
        "schema": POINTER_SCHEMA, "file": filename, "sha256": sha,
        "generated_at": snapshot["generated_at"], "article_count": len(snapshot["articles"]),
    }
    if _stopped(settings):
        raise NewsError("publication_disabled")
    atomic_write(settings.output_dir / "current.json", json_bytes(pointer), 0o644)
    # Keep the current and two predecessors for requests already reading a pointer.
    older = sorted((p for p in settings.output_dir.glob("snapshot-*.json") if p.name != filename), key=lambda p: p.stat().st_mtime_ns, reverse=True)
    for path in older[2:]:
        if len(path.name) == len("snapshot-") + 64 + len(".json"):
            path.unlink(missing_ok=True)
    return pointer


def _day_budget(ledger: dict, now: datetime) -> dict:
    today = editorial_day(now).isoformat()
    value = ledger["budget"].setdefault(today, {"attempts": 0, "calls": 0, "publications": 0})
    if not isinstance(value, dict) or any(type(value.get(key)) is not int or value[key] < 0 for key in ("attempts", "calls", "publications")):
        raise NewsError("invalid_ledger_budget")
    for previous in list(ledger["budget"]):
        if previous < (now - timedelta(days=35)).date().isoformat():
            del ledger["budget"][previous]
    return value


DIVERSITY_WINDOW_DAYS = 14


def _recent_mix(ledger: dict, now: datetime) -> dict:
    """Counts of recently published categories, buyers and states (new stories only)."""
    mix = {"category": {}, "buyer": {}, "state": {}}
    since = now - timedelta(days=DIVERSITY_WINDOW_DAYS)
    for row in ledger["articles"].values():
        article = row["article"]
        if timestamp(article["published_at"]) < since:
            continue
        for key, value in (("category", article["category"]), ("buyer", article["facts"]["buyer"]),
                           ("state", article["facts"]["administrative_location"]["state"])):
            mix[key][value] = mix[key].get(value, 0) + 1
    return mix


def _reserve_call(settings: Settings, ledger: dict, at: datetime) -> None:
    if _stopped(settings):
        raise NewsError("publication_disabled")
    budget = _day_budget(ledger, at)
    if budget["calls"] >= settings.max_calls_per_day:
        raise NewsError("daily_call_budget_exhausted")
    budget["calls"] += 1
    _save_ledger(settings, ledger)


def _published_today(ledger: dict, now: datetime) -> bool:
    today = editorial_day(now)
    return any(editorial_day(timestamp(row["article"]["published_at"])) == today
               for row in ledger["articles"].values())


def _call_stage(settings: Settings, ledger: dict, clock: Any, client: Any, stage: str, *args: Any) -> dict:
    """Reserve one call per paid request; retry once only after a transient failure."""
    for retry in range(settings.transient_retries + 1):
        _reserve_call(settings, ledger, clock())
        try:
            return client.call(stage, *args)
        except NewsError as exc:
            code = str(exc)
            transient = code in TRANSIENT_ERRORS or code.startswith("anthropic_http_5")
            budget = _day_budget(ledger, clock())
            if not transient or retry == settings.transient_retries or budget["calls"] >= settings.max_calls_per_day:
                raise
    raise NewsError("unreachable_stage_retry")  # pragma: no cover


def _revision(draft: Any, code: str, review: Any) -> dict:
    issues = review.get("issues") if isinstance(review, dict) else None
    return {
        "origin": "confenge_validation",
        "violation": code,
        "guidance": REPAIR_GUIDANCE.get(code, "Corrija o rascunho para cumprir as regras editoriais e de fonte."),
        "review_issues": [str(issue)[:500] for issue in issues[:8]] if isinstance(issues, list) else [],
        "previous_draft": draft,
    }


def _release_from_reserve(settings: Settings, ledger: dict, now: datetime, *, force: bool = False) -> dict:
    """Cover a civil day without a new story with the oldest valid reserved story."""
    reserve = ledger.setdefault("reserve", {})
    dropped = []
    for key, row in list(reserve.items()):
        approved = timestamp(row["approved_at"])
        if (now - approved > RESERVE_MAX_AGE or _needs_editorial_refresh(row)
                or not within_editorial_window(row["article"]["facts"], now)):
            dropped.append(key)
            del reserve[key]
    report = {"reserve_size": len(reserve), "reserve_dropped": len(dropped)}
    if _published_today(ledger, now):
        return {**report, "reserve_status": "target_met"}
    if not force and now.astimezone(EDITORIAL_TIMEZONE).hour < settings.release_from_hour:
        return {**report, "reserve_status": "waiting"}
    if not reserve:
        return {**report, "reserve_status": "empty"}
    key = min(reserve, key=lambda identity: (reserve[identity]["approved_at"], identity))
    row = reserve.pop(key)
    row["article"]["published_at"] = row["article"]["modified_at"] = iso(now)
    row.pop("approved_at", None)
    prospective = copy.deepcopy(ledger)
    prospective["articles"][key] = row
    prospective["changed_at"] = iso(now)
    validate_publication(_snapshot(prospective))
    ledger["articles"][key] = row
    ledger["changed_at"] = prospective["changed_at"]
    return {**report, "reserve_size": len(reserve), "reserve_status": "released"}


def release_reserve(settings: Settings, *, now: datetime | None = None, force: bool = False) -> dict:
    """Publication without the producer or the API: the day's last line of defence."""
    settings.validate()
    now = now or datetime.now(timezone.utc)
    if _stopped(settings):
        return {"status": "disabled", "published": 0}
    if not (settings.state_dir / "ledger.json").exists():
        return {"status": "empty", "published": 0, "daily_target_met": False}
    lock_fd = os.open(settings.state_dir / ".lock", os.O_CREAT | os.O_RDWR, 0o600)
    try:
        try:
            fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return {"status": "locked", "published": 0}
        ledger = _load_ledger(settings, now)
        report = _release_from_reserve(settings, ledger, now, force=force)
        _save_ledger(settings, ledger)
        pointer = promote(settings, ledger) if report["reserve_status"] == "released" else None
        return {"status": "published" if pointer else "unchanged", "published": int(bool(pointer)),
                "daily_target_met": _published_today(ledger, now), "editorial_day": editorial_day(now).isoformat(),
                "snapshot_sha256": pointer["sha256"] if pointer else None, **report}
    finally:
        os.close(lock_fd)


def generate(document: Any, settings: Settings, *, api_key: str = "", client: Any = None, now: datetime | None = None, dry_run: bool = False, clock: Any = None) -> dict:
    """One bounded execution. Tests inject a client; the CLI always uses Anthropic."""
    settings.validate()
    if now is not None and clock is not None:
        raise NewsError("ambiguous_clock")
    fixed = now
    clock = clock or ((lambda: fixed) if fixed is not None else (lambda: datetime.now(timezone.utc)))
    now = clock()
    facts, input_rejections = validate_input(document, now)
    # No creation of state/locks, API calls or publication in a dry run.
    if dry_run:
        candidates = [f for f in facts if classify(f) and editorial_ready(f) and within_editorial_window(f, now)]
        return {"status": "dry_run", "valid_records": len(facts), "eligible_new": len(candidates), "rejections": input_rejections, "calls": 0, "published": 0}
    if _stopped(settings):
        return {"status": "disabled", "calls": 0, "published": 0}
    if client is None and not api_key:
        raise NewsError("missing_anthropic_api_key")
    settings.state_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(settings.state_dir, 0o700)
    lock_fd = os.open(settings.state_dir / ".lock", os.O_CREAT | os.O_RDWR, 0o600)
    try:
        try:
            fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return {"status": "locked", "calls": 0, "published": 0}
        ledger = _load_ledger(settings, now)
        budget = _day_budget(ledger, now)
        initial_calls = sum(row["calls"] for row in ledger["budget"].values())
        processed = published = new_published = unchanged = reserved = 0
        rejections = list(input_rejections)
        client = client or AnthropicClient(api_key, model=settings.model, timeout=settings.timeout)
        today = editorial_day(now)
        daily_target_met = any(editorial_day(timestamp(row["article"]["published_at"])) == today
                               for row in ledger["articles"].values())

        recent = _recent_mix(ledger, now)

        def priority(fact: dict) -> tuple:
            existing = ledger["articles"].get(fact["id"])
            refresh = bool(existing and _needs_editorial_refresh(existing))
            complete = fact.get("editorial_context", {}).get("documents_status") == "complete"
            # Until the civil day has a new story, an unpublished contract outranks
            # editorial migrations so a rewrite backlog cannot starve daily cadence.
            # Afterwards migrations resume first, as before.
            lead = (refresh, bool(existing)) if daily_target_met else (existing is None, refresh)
            # Among equals, prefer the theme, buyer and state published least in the
            # recent window; value only breaks ties, so the feed is not one long run
            # of the largest works.
            spread = (-recent["category"].get(classify(fact) or "", 0),
                      -recent["buyer"].get(fact["buyer"], 0),
                      -recent["state"].get(fact["administrative_location"]["state"], 0))
            return (*lead, complete, *spread, Decimal(fact["value"]["amount"]), fact["source_published_at"])
        candidates = sorted(facts, key=priority, reverse=True)
        # Rechecks advance an internal cursor even when public article bytes do not
        # change, so the same oldest identities cannot monopolize every batch.
        for fact in facts:
            if fact["id"] in ledger["articles"]:
                ledger["articles"][fact["id"]]["last_source_checked"] = fact["source_checked_at"]
                # All registry rechecks may happen together, while only a few
                # documents are read. Advance this cursor only for an actual
                # documentary attempt, including a failed list/PDF request.
                if fact.get("editorial_context", {}).get("documents_status") in {"complete", "partial", "unavailable", "empty"}:
                    ledger["articles"][fact["id"]]["last_document_checked_at"] = iso(now)
        for row in document.get("recheck_results", []):
            if isinstance(row, dict) and row.get("id") in ledger["articles"] and row.get("status") in {"verified", "ineligible", "unavailable"}:
                ledger["articles"][row["id"]]["last_recheck_attempt_at"] = iso(now)
        for fact in candidates:
            budget = _day_budget(ledger, clock())
            existing = ledger["articles"].get(fact["id"])
            category = classify(fact)
            if not category:
                continue
            if not existing and not within_editorial_window(fact, now):
                continue
            fp = fingerprint(fact)
            if existing and existing["fingerprint"] == fp and not _needs_editorial_refresh(existing):
                unchanged += 1
                continue
            held = ledger["reserve"].get(fact["id"])
            if held is not None:
                if held["fingerprint"] == fp and not _needs_editorial_refresh(held):
                    unchanged += 1
                    continue
                # The facts changed after approval: the held text is no longer exact.
                del ledger["reserve"][fact["id"]]
            if not editorial_ready(fact):
                rejections.append("insufficient_source_context")
                continue
            attempt_key = _attempt_key(fp)
            attempt = ledger["attempts"].get(attempt_key, {"count": 0})
            if not isinstance(attempt, dict) or type(attempt.get("count")) is not int or attempt["count"] < 0:
                raise NewsError("invalid_attempt_ledger")
            if attempt.get("error") == LEGACY_ACCOUNT_ERROR:
                attempt = {"count": 0}
            if attempt["count"] >= settings.max_attempts_per_record:
                continue
            if processed >= settings.max_per_run or budget["attempts"] >= settings.max_per_day or budget["publications"] >= settings.max_per_day or budget["calls"] + CALLS_PER_ARTICLE > settings.max_calls_per_day:
                break
            if _stopped(settings):
                break
            # Reserve the attempt and first call durably before any paid request.
            processed += 1
            budget["attempts"] += 1
            ledger["attempts"][attempt_key] = {
                "count": attempt["count"] + 1, "at": iso(now), "status": "started",
                "fingerprint": fp, "editorial_version": EDITORIAL_VERSION,
            }
            stage = lambda name, *args: _call_stage(settings, ledger, clock, client, name, *args)
            try:
                research = validate_research(stage("research", fact), fact)
                analysis = validate_analysis(stage("analyze", fact, research), research)
                context = {"research": research, "analysis": analysis}
                repairs = 0
                while True:
                    draft = stage("generate", fact, context)
                    review = None
                    try:
                        rendered = validate_draft(draft, fact)
                        review = stage("review", fact, {
                            "article": rendered, "subject": draft["subject"],
                            "research": research, "analysis": analysis,
                        })
                        validate_review(review)
                        break
                    except NewsError as exc:
                        code = str(exc)
                        # Only a verdict on the text is repaired; transport and
                        # budget failures keep their meaning.
                        verdict = review is not None or not code.startswith(NON_VERDICT_PREFIXES)
                        spare = _day_budget(ledger, clock())["calls"] + CALLS_PER_REPAIR <= settings.max_calls_per_day
                        if not verdict or repairs >= settings.repairs_per_attempt or not spare:
                            raise
                        repairs += 1
                        ledger["attempts"][attempt_key]["repaired_from"] = code
                        context = {"research": research, "analysis": analysis,
                                   "revision": _revision(draft, code, review)}
                approved_at = clock()
                budget = _day_budget(ledger, approved_at)
                if budget["publications"] >= settings.max_per_day:
                    raise NewsError("daily_publication_budget_exhausted")
                article = {
                    "id": fact["id"], "slug": existing["article"]["slug"] if existing else slug_for(fact, draft["subject"]),
                    **rendered, "category": category, "editorial_version": EDITORIAL_VERSION,
                    "published_at": existing["article"]["published_at"] if existing else iso(approved_at),
                    "modified_at": iso(approved_at), "facts": public_facts(fact),
                }
                prospective = copy.deepcopy(ledger)
                prospective["articles"][fact["id"]] = {
                    "fingerprint": fp, "editorial_version": EDITORIAL_VERSION, "article": article,
                    "last_source_checked": fact["source_checked_at"], "last_recheck_attempt_at": iso(now),
                    "last_document_checked_at": iso(now),
                }
                prospective["changed_at"] = iso(approved_at)
                validate_publication(_snapshot(prospective))
                ledger["attempts"][attempt_key]["status"] = "accepted"
                budget["publications"] += 1
                if (existing is None and settings.reserve_max and _published_today(ledger, approved_at)
                        and len(ledger["reserve"]) < settings.reserve_max):
                    # The day already has its new story: keep this one for a day
                    # whose source, inference or schedule fails.
                    ledger["reserve"][fact["id"]] = {**prospective["articles"][fact["id"]], "approved_at": iso(approved_at)}
                    reserved += 1
                    _save_ledger(settings, ledger)
                    continue
                ledger["articles"][fact["id"]] = prospective["articles"][fact["id"]]
                ledger["changed_at"] = prospective["changed_at"]
                published += 1
                if existing is None:
                    new_published += 1
                # Persist acceptance before promotion: a crash cannot cause repaying.
                _save_ledger(settings, ledger)
            except (NewsError, TimeoutError, OSError) as exc:
                code = str(exc) if isinstance(exc, NewsError) else "generation_transport_error"
                ledger["attempts"][attempt_key].update(status="rejected", error=code)
                _save_ledger(settings, ledger)
                rejections.append(code)
                if code in ACCOUNT_ERRORS:
                    ledger["attempts"][attempt_key]["count"] = attempt["count"]
                    budget = _day_budget(ledger, clock())
                    for counter in ("attempts", "calls"):
                        budget[counter] = max(0, budget[counter] - 1)
                    _save_ledger(settings, ledger)
                    break
        reserve_report = {}
        if settings.reserve_max and not _stopped(settings):
            reserve_report = _release_from_reserve(settings, ledger, clock())
            if reserve_report["reserve_status"] == "released":
                published += 1
        _save_ledger(settings, ledger)
        # Accepted data may need promotion after a previous process was interrupted.
        pointer = None
        if not _stopped(settings) and (ledger["articles"] or not rejections):
            pointer = promote(settings, ledger)
        report_day = editorial_day(clock())
        published_today = bool(pointer) and any(editorial_day(timestamp(row["article"]["published_at"])) == report_day
                                               for row in ledger["articles"].values())
        return {
            **reserve_report, "reserved": reserved,
            "status": "published" if published else "unchanged",
            "published": published, "new_published": new_published, "total_articles": len(ledger["articles"]),
            "editorial_day": report_day.isoformat(), "daily_target_met": published_today,
            "unchanged": unchanged, "attempted": processed,
            "calls": sum(row["calls"] for row in ledger["budget"].values()) - initial_calls, "rejections": rejections,
            "snapshot_sha256": pointer["sha256"] if pointer else None,
            "editorial_version": EDITORIAL_VERSION,
        }
    finally:
        os.close(lock_fd)


def source_state(state_dir: Path) -> dict:
    """Private SELECT-only projection used by extra-cli to recheck known IDs."""
    path = state_dir / "ledger.json"
    if not path.exists():
        return {"published_ids": [], "recheck_ids": []}
    ledger = read_json(path, 64 * 1024 * 1024)
    if not isinstance(ledger, dict) or ledger.get("schema") != LEDGER_SCHEMA or not isinstance(ledger.get("articles"), dict):
        raise NewsError("invalid_ledger")
    validate_publication(_snapshot(ledger))
    rows = ledger["articles"]
    def checked(identity: str) -> datetime:
        row = rows[identity]
        values = [row.get("last_source_checked", row["article"]["facts"]["source_checked_at"])]
        if row.get("last_recheck_attempt_at"):
            values.append(row["last_recheck_attempt_at"])
        return max(timestamp(value) for value in values)
    def documents_checked(identity: str) -> datetime:
        value = rows[identity].get("last_document_checked_at")
        return timestamp(value) if value else datetime.min.replace(tzinfo=timezone.utc)
    # Held stories are known to the producer like published ones, so they are
    # not offered again as new while they wait in the reserve.
    reserve = ledger.get("reserve", {})
    held = sorted(reserve) if isinstance(reserve, dict) else []
    return {
        "published_ids": sorted({*rows, *held}),
        "recheck_ids": sorted(rows, key=lambda identity: (
            not _needs_editorial_refresh(rows[identity]), documents_checked(identity), checked(identity), identity,
        ))[:5],
    }


def check_publication(path: Path) -> dict:
    snapshot = read_json(path, MAX_SNAPSHOT_BYTES)
    if isinstance(snapshot, dict) and snapshot.get("schema") == POINTER_SCHEMA:
        pointer = snapshot
        filename = pointer.get("file", "")
        expected = f"snapshot-{pointer.get('sha256')}.json"
        if filename != expected or not isinstance(pointer.get("sha256"), str) or len(pointer["sha256"]) != 64 or any(c not in "0123456789abcdef" for c in pointer["sha256"]):
            raise NewsError("invalid_publication_pointer")
        target = path.parent / filename
        if target.is_symlink() or target.stat().st_size > MAX_SNAPSHOT_BYTES:
            raise NewsError("invalid_snapshot_file")
        raw = target.read_bytes()
        if hashlib.sha256(raw).hexdigest() != pointer["sha256"]:
            raise NewsError("snapshot_digest_mismatch")
        try:
            snapshot = json.loads(raw)
        except ValueError:
            raise NewsError("invalid_json_file") from None
        validate_publication(snapshot)
        if pointer.get("generated_at") != snapshot["generated_at"] or pointer.get("article_count") != len(snapshot["articles"]):
            raise NewsError("pointer_snapshot_mismatch")
    validate_publication(snapshot)
    return {"status": "valid", "articles": len(snapshot["articles"]), "generated_at": snapshot["generated_at"]}
