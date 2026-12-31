#!/usr/bin/env python3
"""Tell whether main's commit carries exactly the tree its PR already approved.

Branch protection requires an up-to-date branch, so the merged tree normally
equals the PR head tree. When it does, and both required checks concluded with
success on that head, the release does not repeat the full suite. Any doubt
(API error, different tree, missing or red check) answers ``false`` and the
release runs everything.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys

REQUIRED = ("site-ci", "pSEO quality gates")
ACTIONS_APP = "github-actions"


def api(path: str):
    done = subprocess.run(["gh", "api", path], capture_output=True, text=True, timeout=60, check=True)
    return json.loads(done.stdout)


def approved(repo: str, sha: str, fetch=api) -> tuple[bool, str]:
    if not re.fullmatch(r"[0-9a-f]{40}", sha):
        return False, "invalid sha"
    tree = fetch(f"repos/{repo}/commits/{sha}")["commit"]["tree"]["sha"]
    pulls = [
        pull for pull in fetch(f"repos/{repo}/commits/{sha}/pulls")
        if pull.get("merged_at") and pull.get("merge_commit_sha") == sha
        and pull["base"]["ref"] == "main"
    ]
    if len(pulls) != 1:
        return False, f"{len(pulls)} merged pull requests for this commit"
    head = pulls[0]["head"]["sha"]
    if fetch(f"repos/{repo}/commits/{head}")["commit"]["tree"]["sha"] != tree:
        return False, "the merged tree differs from the tree tested in the pull request"
    runs = fetch(f"repos/{repo}/commits/{head}/check-runs?per_page=100&filter=latest")["check_runs"]
    for name in REQUIRED:
        found = [run for run in runs if run["name"] == name and run["app"]["slug"] == ACTIONS_APP]
        if not found or any(run["conclusion"] != "success" for run in found):
            return False, f"check {name!r} is not green on {head}"
    return True, f"tree {tree} already approved in pull request {pulls[0]['number']}"


def main() -> int:
    try:
        ok, reason = approved(os.environ["GITHUB_REPOSITORY"], os.environ["RELEASE_SHA"])
    except Exception as error:  # noqa: BLE001 - doubt means the full suite runs
        ok, reason = False, f"{type(error).__name__}"
    print(f"APPROVED_TREE {str(ok).lower()}: {reason}", file=sys.stderr)
    print(f"approved={str(ok).lower()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
