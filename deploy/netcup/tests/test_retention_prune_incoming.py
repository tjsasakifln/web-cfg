"""Surplus and watermark rules of the host job retention/confenge-web-prune-incoming.

The script is installed byte-for-byte at /usr/local/libexec on the Netcup host
and imports release_control from /opt/confenge-web/lib. Here it is loaded with
the repository copy of release_control, CONFENGE_RELEASE_ROOT pointing at a
temporary tree and CONFENGE_RELEASE_TEST_MODE=1. Free space is simulated: it
grows by exactly the bytes of every bundle the job removes.
"""
from __future__ import annotations

import fcntl
import hashlib
import importlib.machinery
import importlib.util
import json
import os
import sys
from pathlib import Path
from types import ModuleType

import pytest

from deploy.netcup.lib import release_control as control

RETENTION = Path(__file__).resolve().parents[1] / "retention"
SCRIPT = RETENTION / "confenge-web-prune-incoming"
PAYLOAD_BYTES = 64 * 1024
FLOOR = 10 * 1024**3
GIB = 1024**3
TARGET = 100 * GIB
ALARM = 64 * GIB


def sha(label: str) -> str:
    return hashlib.sha1(label.encode()).hexdigest()


def load_script(monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    # Resolve `import release_control` to the repository copy, never to a
    # host installation that may exist on the machine running the tests.
    monkeypatch.setitem(sys.modules, "release_control", control)
    monkeypatch.setattr(sys, "path", list(sys.path))
    monkeypatch.setattr(sys, "dont_write_bytecode", True)
    loader = importlib.machinery.SourceFileLoader("confenge_web_prune_incoming", str(SCRIPT))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class Host:
    """A release root with bundles, links and a simulated filesystem."""

    def __init__(self, base: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        self.root = base / "confenge-web"
        self.incoming = self.root / "incoming"
        self.releases = self.root / "releases"
        self.incoming.mkdir(parents=True)
        self.releases.mkdir()
        self.monkeypatch = monkeypatch
        self.clock = 1_700_000_000 * 10**9
        self.foreign: set[str] = set()
        monkeypatch.setenv("CONFENGE_RELEASE_ROOT", str(self.root))
        monkeypatch.setenv("CONFENGE_RELEASE_TEST_MODE", "1")
        monkeypatch.delenv("CONFENGE_RELEASE_CONTROL_SHA256", raising=False)
        self.script = load_script(monkeypatch)
        monkeypatch.setattr(self.script, "SPACE_PATH", base)
        self.initial_used: int | None = None
        self.free_at_start = FLOOR
        monkeypatch.setattr(self.script, "free_bytes", self.free_bytes)
        real_stat = Path.stat
        foreign = self.foreign

        class ForeignOwner:
            def __init__(self, result: os.stat_result) -> None:
                self._result = result

            def __getattr__(self, name: str):
                if name == "st_uid":
                    return os.getuid() + 1
                return getattr(self._result, name)

        def stat(path: Path, *args, **kwargs):
            result = real_stat(path, *args, **kwargs)
            if path.name in foreign and path.parent.name == "incoming":
                return ForeignOwner(result)
            return result

        monkeypatch.setattr(Path, "stat", stat)

    def bundle(self, name: str) -> Path:
        """Add a bundle that arrived after every bundle added before it."""
        directory = self.incoming / name
        directory.mkdir()
        package = directory / f"confenge-web-{name}.tar.gz"
        package.write_bytes(os.urandom(PAYLOAD_BYTES))
        (directory / f"{package.name}.sha256").write_text(f"{'0' * 64}  {package.name}\n")
        manifest = directory / "release-manifest.json"
        manifest.write_text(json.dumps({"commit": name}))
        self.clock += 60 * 10**9
        os.utime(manifest, ns=(self.clock, self.clock))
        # A directory mtime that disagrees with arrival, as after a re-upload.
        os.utime(directory, ns=(2_000_000_000 * 10**9, 2_000_000_000 * 10**9))
        return directory

    def extracted(self, name: str) -> Path:
        directory = self.releases / name
        directory.mkdir()
        return directory

    def link(self, link: str, name: str) -> None:
        if not (self.releases / name).exists():
            self.extracted(name)
        (self.root / link).symlink_to(Path("releases") / name)

    def used(self) -> int:
        total = 0
        for directory in self.incoming.iterdir():
            if directory.is_dir() and not directory.is_symlink():
                total += sum(f.stat().st_blocks * 512 for f in directory.iterdir() if f.is_file())
        return total

    def bundle_size(self) -> int:
        sizes = {
            sum(f.stat().st_blocks * 512 for f in d.iterdir())
            for d in self.incoming.iterdir()
            if control.FULL_SHA.fullmatch(d.name) and not d.is_symlink()
        }
        assert len(sizes) == 1, sizes
        return sizes.pop()

    def free_bytes(self) -> int:
        if self.initial_used is None:
            self.initial_used = self.used()
        return self.free_at_start + self.initial_used - self.used()

    def run(self, capsys: pytest.CaptureFixture[str], *args: str) -> list[dict]:
        self.initial_used = None
        self.exit_code = 0
        self.monkeypatch.setattr(sys, "argv", ["confenge-web-prune-incoming", *args])
        capsys.readouterr()
        try:
            self.script.main()
        except SystemExit as exc:
            if exc.code != self.script.EXIT_HEADROOM_ALARM:
                raise
            self.exit_code = exc.code
        return [json.loads(line) for line in capsys.readouterr().out.splitlines()]

    def present(self) -> set[str]:
        return {p.name for p in self.incoming.iterdir()}

    def evidence(self) -> list[dict]:
        path = self.root / "evidence" / "deploy.ndjson"
        if not path.exists():
            return []
        return [json.loads(line) for line in path.read_text().splitlines()]


@pytest.fixture
def host(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Host:
    return Host(tmp_path, monkeypatch)


def populate(host: Host, count: int) -> list[str]:
    """`count` bundles, oldest first; current is the newest one."""
    names = [sha(f"bundle-{index}") for index in range(count)]
    for name in names:
        host.bundle(name)
    host.link("current", names[-1])
    return names


def test_nothing_is_removed_while_free_space_meets_the_target(host: Host, capsys) -> None:
    names = populate(host, 10)
    host.free_at_start = TARGET

    plan, = host.run(capsys, "--apply")

    assert host.exit_code == 0
    assert plan["target_free_bytes"] == TARGET
    assert plan["planned"] == []
    assert host.present() == set(names)
    assert host.evidence() == []


def test_removes_oldest_first_and_stops_at_the_target(host: Host, capsys) -> None:
    names = populate(host, 10)
    size = host.bundle_size()
    host.free_at_start = TARGET - 3 * size + 1

    plan, result = host.run(capsys, "--apply")

    assert plan["planned"] == names[:3]
    assert result["removed_count"] == 3
    assert result["free_after"] >= TARGET
    assert host.present() == set(names[3:])
    record, = host.evidence()
    assert record["event"] == "INCOMING_BUNDLES_PRUNED"
    assert record["removed"] == names[:3]
    assert record["sha"] == names[-1]
    assert record["keep_newest"] == 5
    assert record["max_bundles"] == 10


def test_rechecks_free_space_before_each_removal(host: Host, capsys) -> None:
    names = populate(host, 10)
    size = host.bundle_size()
    host.free_at_start = TARGET - 3 * size + 1
    real_rmtree = host.script.shutil.rmtree

    def rmtree_then_space_freed_elsewhere(path, *args, **kwargs):
        real_rmtree(path, *args, **kwargs)
        host.free_at_start += 3 * size  # another process released space

    host.monkeypatch.setattr(host.script.shutil, "rmtree", rmtree_then_space_freed_elsewhere)

    plan, result = host.run(capsys, "--apply")

    assert plan["planned"] == names[:3]
    assert result["removed_count"] == 1
    assert host.present() == set(names[1:])


def test_order_follows_manifest_arrival_not_name_or_directory_mtime(host: Host, capsys) -> None:
    names = [sha(f"arrival-{index}") for index in range(10)]
    arrival = sorted(names, reverse=True)  # arrival order differs from name order
    for name in arrival:
        host.bundle(name)
    host.link("current", arrival[-1])
    size = host.bundle_size()
    host.free_at_start = TARGET - 2 * size + 1

    plan, _ = host.run(capsys, "--apply")

    assert plan["planned"] == arrival[:2]
    assert host.present() == set(arrival[2:])


def test_plan_mode_reports_without_removing(host: Host, capsys) -> None:
    names = populate(host, 10)
    host.free_at_start = 1

    plan, alarm = host.run(capsys)

    assert host.exit_code == 0  # a dry run reports the alarm without failing
    assert alarm["alarm"] == "host_storage_headroom_low"
    assert plan["mode"] == "plan"
    assert plan["planned"] == names[:5]
    assert host.present() == set(names)
    assert host.evidence() == []


def test_protected_bundles_survive_an_unreachable_target(host: Host, capsys) -> None:
    names = populate(host, 40)
    current = names[-1]
    rollback = names[0]
    extracted = names[1]
    foreign = names[2]
    host.link("rollback", rollback)
    host.extracted(extracted)
    host.foreign.add(foreign)
    upload = host.incoming / f".upload-{sha('staging')}-123-1"
    upload.mkdir()
    (upload / "partial.tar.gz").write_bytes(os.urandom(PAYLOAD_BYTES))
    stray = host.incoming / "operator-notes"
    stray.mkdir()
    linked = host.incoming / sha("symlinked")
    linked.symlink_to(host.incoming / names[3])
    host.free_at_start = 0

    plan, result, warning, alarm = host.run(capsys, "--apply", "--target-free-bytes", str(10**18))

    newest = set(names[-5:])
    kept = {current, rollback, extracted, foreign, *newest}
    expected_removed = [name for name in names if name not in kept]
    assert plan["planned"] == expected_removed
    assert result["removed_count"] == len(expected_removed)
    assert warning["warning"] == "target not reached; nothing else eligible"
    assert alarm["alarm"] == "host_storage_headroom_low"
    assert host.exit_code == 75
    assert host.present() == kept | {upload.name, stray.name, linked.name}
    assert (upload / "partial.tar.gz").is_file()
    assert (host.releases / extracted).is_dir()
    assert host.evidence()[-1]["removed"] == expected_removed


def test_keep_newest_is_configurable(host: Host, capsys) -> None:
    names = populate(host, 10)
    host.free_at_start = 0

    plan, _, _, _ = host.run(capsys, "--apply", "--keep-newest", "3")

    assert plan["planned"] == names[:7]
    assert host.present() == set(names[7:])


def test_surplus_bundles_are_removed_even_with_ample_free_space(host: Host, capsys) -> None:
    names = populate(host, 30)
    extracted = names[3]
    host.extracted(extracted)
    host.free_at_start = 4 * TARGET

    plan, result = host.run(capsys, "--apply")

    removed = [name for name in names[:20] if name != extracted]
    assert plan["planned"] == removed
    assert plan["surplus"] == len(removed) and plan["max_bundles"] == 10
    assert result["removed_count"] == len(removed)
    assert host.present() == {extracted, *names[20:]}  # the ten newest and a rollback source
    assert host.exit_code == 0
    assert host.evidence()[-1]["removed"] == removed


def test_watermark_applies_only_between_keep_newest_and_max_bundles(host: Host, capsys) -> None:
    names = populate(host, 14)
    size = host.bundle_size()
    host.free_at_start = TARGET - 6 * size + 1  # four surplus removals leave two to the watermark

    plan, result = host.run(capsys, "--apply")

    assert plan["planned"] == names[:6] and plan["surplus"] == 4
    assert result["removed_count"] == 6
    assert host.present() == set(names[6:])


def test_max_bundles_follows_a_larger_keep_newest(host: Host, capsys) -> None:
    names = populate(host, 30)
    host.free_at_start = TARGET

    plan, _ = host.run(capsys, "--apply", "--keep-newest", "20")

    assert plan["max_bundles"] == 20
    assert host.present() == set(names[10:])


def test_requires_current_release(host: Host, capsys) -> None:
    host.bundle(sha("orphan"))
    host.free_at_start = 0

    with pytest.raises(control.ReleaseError, match="current release required"):
        host.run(capsys, "--apply")
    assert host.present() == {sha("orphan")}


def test_defers_while_a_deployment_holds_the_lock(host: Host, capsys) -> None:
    names = populate(host, 25)
    host.free_at_start = 0
    control.ensure_layout(host.root)
    descriptor = os.open(host.root / "locks" / "deploy.lock", os.O_CREAT | os.O_RDWR, 0o640)
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with pytest.raises(control.ReleaseError, match="deploy lock busy"):
            host.run(capsys, "--apply")
    finally:
        os.close(descriptor)
    assert host.present() == set(names)


def test_refuses_incoming_outside_the_database_filesystem(host: Host, capsys) -> None:
    populate(host, 25)
    host.monkeypatch.setattr(host.script, "SPACE_PATH", Path("/proc"))

    with pytest.raises(control.ReleaseError, match="not on the PostgreSQL filesystem"):
        host.run(capsys, "--apply")


def test_default_target_keeps_headroom_above_the_crawler_floor(host: Host) -> None:
    assert host.script.CRAWLER_FLOOR == 50 * GIB
    assert host.script.DEFAULT_TARGET == TARGET
    assert host.script.CRAWLER_FLOOR < host.script.DEFAULT_ALARM == ALARM < TARGET


def test_alarm_fails_the_unit_when_pruning_cannot_restore_headroom(host: Host, capsys) -> None:
    names = populate(host, 10)
    size = host.bundle_size()
    host.free_at_start = ALARM - 10 * size  # five eligible bundles cannot close the gap

    plan, result, warning, alarm = host.run(capsys, "--apply")

    assert result["removed_count"] == 5
    assert host.present() == set(names[5:])
    assert warning["shortfall_bytes"] > 0
    assert alarm == {
        "alarm": "host_storage_headroom_low", "free_bytes": ALARM - 5 * size,
        "alarm_below_bytes": ALARM, "crawler_floor_bytes": 50 * GIB,
    }
    assert host.exit_code == 75


def test_no_alarm_while_free_space_is_between_alarm_and_target(host: Host, capsys) -> None:
    populate(host, 5)  # every bundle is among the newest: nothing eligible
    host.free_at_start = ALARM

    lines = host.run(capsys, "--apply")

    assert host.exit_code == 0
    assert all("alarm" not in line for line in lines)


@pytest.mark.parametrize("args", [
    ["--keep-newest", "0"], ["--target-free-bytes", "0"], ["--max-bundles", "4"],
    ["--alarm-below-bytes", str(50 * GIB)], ["--target-free-bytes", str(60 * GIB)],
])
def test_rejects_non_positive_limits(host: Host, capsys, args: list[str]) -> None:
    populate(host, 25)
    with pytest.raises(SystemExit):
        host.run(capsys, "--apply", *args)


def unit(name: str) -> dict[str, list[str]]:
    values: dict[str, list[str]] = {}
    for line in (RETENTION / name).read_text().splitlines():
        if "=" in line and not line.startswith(("#", "[")):
            key, value = line.split("=", 1)
            values.setdefault(key, []).append(value)
    return values


def test_units_confine_each_job_to_its_own_storage() -> None:
    incoming = unit("confenge-web-prune-incoming.service")
    extracted = unit("confenge-web-prune-extracted.service")
    for service in (incoming, extracted):
        assert service["User"] == ["confenge-deploy"]
        assert service["ProtectSystem"] == ["strict"]
        assert service["NoNewPrivileges"] == ["true"]
    assert incoming["ExecStart"] == ["/usr/local/libexec/confenge-web-prune-incoming --apply"]
    assert incoming["ReadWritePaths"] == [
        "/opt/confenge-web/incoming /opt/confenge-web/locks /opt/confenge-web/evidence"
    ]
    assert extracted["ExecStart"] == ["/usr/local/libexec/confenge-web-prune-extracted --apply"]
    assert extracted["ReadWritePaths"] == [
        "/opt/confenge-web/releases /opt/confenge-web/locks /opt/confenge-web/evidence"
    ]
    assert unit("confenge-web-prune-incoming.timer")["OnCalendar"] == ["hourly"]
    assert unit("confenge-web-prune-extracted.timer")["Unit"] == [
        "confenge-web-prune-extracted.service"
    ]
