#!/usr/bin/env python3
"""Admit a release upload only when the shared filesystem keeps its headroom.

Streamed over pinned SSH by netcup-release before the bundle is uploaded
(`ssh host python3 - --bundle-bytes N < host_headroom.py`), so nothing has to
be installed on the host. The release filesystem also holds PostgreSQL and the
extra-cli contract crawler, which refuses to write below 50 GiB free; below it
the market radar goes stale and the public contract news stop (2026-11-23..25).

One deploy needs about three times its bundle: the uploaded bundle plus the
extracted release tree. The upload is admitted only if, after it, free space
stays at least `--margin-bytes` above that floor. When it would not, the
versioned retention job is asked once to prune old bundles up to the required
level; if free space is still short the deploy is refused with exit status 3.
Output is one JSON line with byte counts only.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

GIB = 1024**3
CRAWLER_FLOOR = 50 * GIB  # extra-cli storage-retention low_free
DEFAULT_MARGIN = 14 * GIB  # matches the retention alarm (64 GiB)
RELEASE_FOOTPRINT_FACTOR = 3
SPACE_PATH = Path("/var/lib/postgresql")
PRUNE = Path("/usr/local/libexec/confenge-web-prune-incoming")
EXIT_REFUSED = 3


def free_bytes() -> int:
    return shutil.disk_usage(SPACE_PATH.resolve(strict=True)).free


def required_bytes(bundle_bytes: int, margin: int) -> int:
    return CRAWLER_FLOOR + margin + RELEASE_FOOTPRINT_FACTOR * bundle_bytes


def run_prune(target: int) -> dict:
    if not PRUNE.is_file():
        return {"status": "prune_unavailable"}
    try:
        completed = subprocess.run(
            [str(PRUNE), "--apply", "--target-free-bytes", str(target)],
            capture_output=True, text=True, timeout=1500, check=False,
        )
    except subprocess.TimeoutExpired:
        return {"status": "prune_timeout"}
    # 75 is the retention alarm: pruning ran, headroom is still low.
    return {"status": "pruned" if completed.returncode in (0, 75) else "prune_failed",
            "exit_code": completed.returncode}


def admit(bundle_bytes: int, margin: int, *, free=None, prune=None) -> tuple[int, dict]:
    free = free or free_bytes
    prune = prune or run_prune
    required = required_bytes(bundle_bytes, margin)
    before = free()
    report = {"schema": "confenge.host-headroom/v1", "bundle_bytes": bundle_bytes,
              "crawler_floor_bytes": CRAWLER_FLOOR, "required_free_bytes": required,
              "free_before": before}
    if before >= required:
        return 0, {**report, "status": "admitted", "free_after": before}
    report["prune"] = prune(required)
    after = free()
    report["free_after"] = after
    if after >= required:
        return 0, {**report, "status": "admitted_after_prune"}
    return EXIT_REFUSED, {**report, "status": "refused", "shortfall_bytes": required - after}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bundle-bytes", type=int, required=True)
    parser.add_argument("--margin-bytes", type=int, default=DEFAULT_MARGIN)
    args = parser.parse_args(argv)
    if args.bundle_bytes <= 0 or args.margin_bytes < 0:
        raise SystemExit("bundle bytes must be positive and margin non-negative")
    code, report = admit(args.bundle_bytes, args.margin_bytes)
    print(json.dumps(report, sort_keys=True), flush=True)
    return code


if __name__ == "__main__":
    sys.exit(main())
