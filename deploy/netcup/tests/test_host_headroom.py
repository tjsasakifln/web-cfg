"""Deploy admission against the shared filesystem headroom (host_headroom.py)."""
from __future__ import annotations

import importlib.machinery
import importlib.util
import json
from pathlib import Path

import pytest

from deploy.netcup import host_headroom as headroom

GIB = 1024**3
BUNDLE = 1_100_000_000
REQUIRED = 50 * GIB + 14 * GIB + 3 * BUNDLE
RETENTION = Path(__file__).resolve().parents[1] / "retention" / "confenge-web-prune-incoming"


def retention_module():
    loader = importlib.machinery.SourceFileLoader("prune_incoming_constants", str(RETENTION))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    import sys
    from deploy.netcup.lib import release_control
    sys.modules.setdefault("release_control", release_control)
    loader.exec_module(module)
    return module


class Disk:
    def __init__(self, free: int, freed_by_prune: int = 0) -> None:
        self.value = free
        self.freed_by_prune = freed_by_prune
        self.prune_targets: list[int] = []

    def free(self) -> int:
        return self.value

    def prune(self, target: int) -> dict:
        self.prune_targets.append(target)
        self.value += self.freed_by_prune
        return {"status": "pruned", "exit_code": 0}


def test_admits_without_pruning_when_headroom_is_available() -> None:
    disk = Disk(REQUIRED)

    code, report = headroom.admit(BUNDLE, 14 * GIB, free=disk.free, prune=disk.prune)

    assert code == 0
    assert report["status"] == "admitted"
    assert report["required_free_bytes"] == REQUIRED
    assert disk.prune_targets == []


def test_prunes_up_to_the_required_level_then_admits() -> None:
    disk = Disk(REQUIRED - 5 * GIB, freed_by_prune=6 * GIB)

    code, report = headroom.admit(BUNDLE, 14 * GIB, free=disk.free, prune=disk.prune)

    assert code == 0
    assert report["status"] == "admitted_after_prune"
    assert disk.prune_targets == [REQUIRED]


def test_refuses_when_pruning_cannot_protect_the_crawler_floor() -> None:
    disk = Disk(REQUIRED - 5 * GIB, freed_by_prune=1 * GIB)

    code, report = headroom.admit(BUNDLE, 14 * GIB, free=disk.free, prune=disk.prune)

    assert code == headroom.EXIT_REFUSED == 3
    assert report["status"] == "refused"
    assert report["shortfall_bytes"] == 4 * GIB
    assert report["crawler_floor_bytes"] == 50 * GIB


def test_report_carries_byte_counts_only(capsys, monkeypatch) -> None:
    monkeypatch.setattr(headroom, "free_bytes", lambda: 500 * GIB)

    assert headroom.main(["--bundle-bytes", str(BUNDLE)]) == 0

    report = json.loads(capsys.readouterr().out)
    assert set(report) == {"schema", "bundle_bytes", "crawler_floor_bytes", "required_free_bytes",
                           "free_before", "free_after", "status"}


@pytest.mark.parametrize("argv", [["--bundle-bytes", "0"], ["--bundle-bytes", "1", "--margin-bytes", "-1"]])
def test_rejects_invalid_arguments(argv: list[str]) -> None:
    with pytest.raises(SystemExit):
        headroom.main(argv)


def test_missing_retention_job_refuses_instead_of_guessing(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr(headroom, "PRUNE", tmp_path / "absent")
    assert headroom.run_prune(REQUIRED) == {"status": "prune_unavailable"}


def test_floor_and_margin_agree_with_the_retention_job() -> None:
    retention = retention_module()
    assert headroom.CRAWLER_FLOOR == retention.CRAWLER_FLOOR
    assert headroom.CRAWLER_FLOOR + headroom.DEFAULT_MARGIN == retention.DEFAULT_ALARM
    assert headroom.SPACE_PATH == retention.SPACE_PATH


def test_release_workflow_admits_the_upload_before_sending_it() -> None:
    workflow = (Path(__file__).resolve().parents[3] / ".github/workflows/netcup-release.yml").read_text()
    admission = workflow.index("deploy/netcup/host_headroom.py")
    upload = workflow.index('install -d -m 0750 \'$upload\'')
    assert admission < upload
