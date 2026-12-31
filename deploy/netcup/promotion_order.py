#!/usr/bin/env python3
"""Decide whether a qualified release may still become, or stay, the live one.

A release takes about two hours to qualify, so ``main`` usually advances while
it runs. Requiring the candidate to be the tip of ``main`` discarded every
qualified release whenever merges came faster than that. The rule is order:

* the candidate must still belong to the history of ``main``;
* it must descend from the release serving visitors, so the site never moves
  back to an older version;
* nothing this promotion would newly publish may already be reverted on
  ``main``.

The tip of ``main`` is always acceptable, whatever is live, because it is the
recovery path. Anything that cannot be established stops the promotion.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

MAIN_REF = "refs/release-order/main"
FETCH_ATTEMPTS = 3
SHA = re.compile(r"[0-9a-f]{40}")
REVERTED = re.compile(r"This reverts commit ([0-9a-f]{7,40})")


class OrderError(RuntimeError):
    """The promotion order is wrong or could not be established."""


def git(repository: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(repository), *args], capture_output=True, text=True, check=False
    )
    if result.returncode != 0:
        raise OrderError(f"git {args[0]} failed: {result.stderr.strip()[-300:]}")
    return result.stdout.strip()


def fetch_main(repository: Path, store: Path) -> str:
    """Read the current history of ``main``: commits only, no trees or files.

    It goes into an empty repository of its own. Adding a filtered history to the
    runner's checkout makes git 2.56 repack the objects it already has there, and
    that aborted a qualified release when ``main`` was ahead of the candidate.
    """
    origin = git(repository, "remote", "get-url", "origin")
    git(repository, "init", "--quiet", "--bare", str(store))
    # The last check runs on an accepted release that is already live: a passing
    # network error must not be what withdraws it.
    for attempt in range(1, FETCH_ATTEMPTS + 1):
        try:
            git(
                store, "fetch", "--quiet", "--no-tags", "--no-auto-maintenance", "--filter=tree:0",
                origin, f"+refs/heads/main:{MAIN_REF}",
            )
            break
        except OrderError:
            if attempt == FETCH_ATTEMPTS:
                raise
            time.sleep(2 * attempt)
    return git(store, "rev-parse", "--verify", f"{MAIN_REF}^{{commit}}")


def history(repository: Path, sha: str) -> set[str]:
    """The commit and everything before it.

    Membership in this set answers every question about order. Asking git about
    an identity it does not hold would make a partial clone look it up remotely.
    """
    return set(git(repository, "rev-list", sha).split())


def withdrawn_by_main(
    repository: Path, candidate: str, tip: str, published: set[str], live: set[str]
) -> str | None:
    """Return the revert on ``main`` that withdraws something unpublished yet."""
    log = git(repository, "log", "--format=%H%x1f%s%x1f%B%x1e", f"{candidate}..{tip}")
    unpublished = published - live
    for record in filter(None, (item.strip() for item in log.split("\x1e"))):
        commit, subject, body = record.split("\x1f", 2)
        targets = REVERTED.findall(body)
        if not targets and subject.startswith('Revert "'):
            return commit  # It does not say what it withdraws: assume the worst.
        if any(sha.startswith(target) for target in targets for sha in unpublished):
            return commit
    return None


def check_order(repository: Path, candidate: str, live: str) -> str:
    for name, value in (("candidate", candidate), ("live release", live)):
        if not SHA.fullmatch(value):
            raise OrderError(f"{name} is not a full commit SHA")
    # git may still be writing when the folder goes: a leftover in the runner's
    # temporary folder must not stop a qualified release (31/12/2026).
    with tempfile.TemporaryDirectory(prefix="release-order-", ignore_cleanup_errors=True) as directory:
        return decide(Path(directory) / "main.git", repository, candidate, live)


def decide(store: Path, repository: Path, candidate: str, live: str) -> str:
    tip = fetch_main(repository, store)
    if candidate == tip:
        return "candidate is the tip of main"
    if candidate not in history(store, tip):
        raise OrderError(f"release {candidate} is not in the history of main {tip}")
    if candidate != live:
        published = history(store, candidate)
        if live not in published:
            raise OrderError(f"release {candidate} does not descend from the live release {live}")
        revert = withdrawn_by_main(
            store, candidate, tip, published, history(store, live))
        if revert:
            raise OrderError(f"main already withdraws part of release {candidate} in {revert}")
    return f"candidate precedes main {tip}; the newer commit follows in its own release"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--live", required=True, help="release live before this promotion")
    parser.add_argument("--repository", type=Path, default=Path("."))
    args = parser.parse_args(argv)
    try:
        reason = check_order(args.repository, args.candidate, args.live)
    except OrderError as exc:
        print(f"NETCUP_PROMOTE_BLOCKED: {exc}", file=sys.stderr)
        return 1
    print(f"NETCUP_PROMOTE_ORDER_OK: {reason}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
