"""python3 -m scripts.contract_news {generate,check,source-state,release-reserve}."""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from .core import MAX_INPUT_BYTES, NewsError, editorial_scope
from .pipeline import Settings, check_publication, generate, read_json, release_reserve, source_state


def main() -> int:
    parser = argparse.ArgumentParser(description="Publish bounded, source-grounded PNCP contract news.")
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("generate")
    create.add_argument("--input", required=True, type=Path)
    create.add_argument("--state-dir", type=Path, default=Path("/var/lib/confenge-web/contract-news/private"))
    create.add_argument("--output-dir", type=Path, default=Path("/var/lib/confenge-web/contract-news/public"))
    create.add_argument("--dry-run", action="store_true")
    create.add_argument("--max-per-run", type=int, default=2)
    create.add_argument("--max-per-day", type=int, default=6)
    create.add_argument("--max-calls-per-day", type=int, default=12)
    create.add_argument("--max-attempts-per-record", type=int, default=1)
    create.add_argument("--timeout", type=int, default=180)
    for command in (create, reserve := commands.add_parser("release-reserve")):
        # Contingencies for days without a new story (ADR-NEWS-001, 30/11/2026).
        command.add_argument("--reserve-max", type=int, default=3)
        command.add_argument("--release-from-hour", type=int, default=18)
    create.add_argument("--repairs-per-attempt", type=int, default=1)
    create.add_argument("--transient-retries", type=int, default=1)
    reserve.add_argument("--state-dir", type=Path, default=Path("/var/lib/confenge-web/contract-news/private"))
    reserve.add_argument("--output-dir", type=Path, default=Path("/var/lib/confenge-web/contract-news/public"))
    reserve.add_argument("--force", action="store_true", help="release even before --release-from-hour")
    check = commands.add_parser("check")
    check.add_argument("--input", required=True, type=Path)
    state = commands.add_parser("source-state")
    state.add_argument("--state-dir", type=Path, default=Path("/var/lib/confenge-web/contract-news/private"))
    state.add_argument("--include-editorial-scope", action="store_true")
    args = parser.parse_args()
    try:
        if args.command == "check":
            result = check_publication(args.input)
        elif args.command == "source-state":
            result = source_state(args.state_dir)
            if args.include_editorial_scope:
                result["editorial_scope"] = editorial_scope()
        elif args.command == "release-reserve":
            settings = Settings(
                state_dir=args.state_dir, output_dir=args.output_dir,
                enabled=os.environ.get("CONFENGE_NEWS_ENABLED") == "1",
                reserve_max=args.reserve_max, release_from_hour=args.release_from_hour,
            )
            result = release_reserve(settings, force=args.force)
        else:
            settings = Settings(
                state_dir=args.state_dir, output_dir=args.output_dir,
                enabled=os.environ.get("CONFENGE_NEWS_ENABLED") == "1",
                max_per_run=args.max_per_run, max_per_day=args.max_per_day,
                max_calls_per_day=args.max_calls_per_day,
                max_attempts_per_record=args.max_attempts_per_record,
                timeout=args.timeout, model=os.environ.get("CONFENGE_NEWS_MODEL") or None,
                repairs_per_attempt=args.repairs_per_attempt, transient_retries=args.transient_retries,
                reserve_max=args.reserve_max, release_from_hour=args.release_from_hour,
            )
            result = generate(read_json(args.input, MAX_INPUT_BYTES), settings,
                              api_key=os.environ.get("ANTHROPIC_API_KEY", ""), dry_run=args.dry_run)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    except (NewsError, OSError):
        exc = sys.exc_info()[1]
        code = str(exc) if isinstance(exc, NewsError) else "filesystem_error"
        print(json.dumps({"status": "error", "code": code}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
