"""Disposable git histories for the promotion-order tests."""
from __future__ import annotations

import os
import subprocess
from pathlib import Path

ENV = {
    **{key: value for key, value in os.environ.items() if not key.startswith("GIT_")},
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_SYSTEM": os.devnull,
    "GIT_AUTHOR_NAME": "fixture",
    "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
    "GIT_COMMITTER_NAME": "fixture",
    "GIT_COMMITTER_EMAIL": "fixture@example.invalid",
}


def git(directory: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(directory), *args], check=True, capture_output=True, text=True, env=ENV
    ).stdout.strip()


class History:
    """A remote with one ``main`` and shallow checkouts like the runner's."""

    def __init__(self, directory: Path) -> None:
        self.directory = directory
        self.origin = directory / "origin.git"
        self.origin.mkdir()
        git(self.origin, "init", "--quiet", "--bare", "--initial-branch=main")
        for key, value in (
            ("uploadpack.allowFilter", "true"), ("uploadpack.allowAnySHA1InWant", "true"),
            ("core.fsync", "none"),  # Disposable: do not wait for the disk.
        ):
            git(self.origin, "config", key, value)
        self.tree = git(self.origin, "hash-object", "-t", "tree", "-w", os.devnull)
        self.tip = ""

    def commit(self, subject: str, body: str = "", parents: tuple[str, ...] | None = None) -> str:
        """Add a commit after the last one, or after explicit parents."""
        if parents is None:
            parents = (self.tip,) if self.tip else ()
        flags = [flag for parent in parents for flag in ("-p", parent)]
        message = [flag for text in (subject, body) if text for flag in ("-m", text)]
        self.tip = git(self.origin, "commit-tree", self.tree, *flags, *message)
        return self.tip

    def set_main(self, sha: str) -> None:
        git(self.origin, "update-ref", "refs/heads/main", sha)

    def checkout(self, sha: str, name: str) -> Path:
        target = self.directory / name
        target.mkdir()
        git(target, "init", "--quiet")
        git(target, "config", "core.fsync", "none")
        git(target, "remote", "add", "origin", self.origin.as_uri())
        git(target, "fetch", "--quiet", "--no-tags", "--depth=1", "origin", sha)
        git(target, "checkout", "--quiet", "--detach", "FETCH_HEAD")
        return target
