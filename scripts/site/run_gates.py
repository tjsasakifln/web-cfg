#!/usr/bin/env python3
"""Run a list of gate commands side by side (founder decision, 31/12/2026).

Reads one shell command per line on stdin. A line starting with ``~`` is a
warning: it runs and is reported, but never fails the job. Style, scores and
counts belong there; protections do not.

A command that fails while others run is repeated once, alone. Some suites
rewrite generated files or open a fixed port; the second run separates that
interference from a real defect, which fails again and fails the job.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor


def parse(text: str) -> list[tuple[str, bool]]:
    rows = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        warns = line.startswith("~")
        rows.append((line.lstrip("~ ").strip(), warns))
    return rows


def execute(command: str) -> tuple[int, str, float]:
    started = time.monotonic()
    done = subprocess.run(
        ["bash", "-c", command], stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace",
    )
    return done.returncode, done.stdout, time.monotonic() - started


def run(rows: list[tuple[str, bool]], jobs: int) -> int:
    if not rows:
        print("RUN_GATES_FAIL: no command received", file=sys.stderr)
        return 2
    failed = []
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = [(command, warns, pool.submit(execute, command)) for command, warns in rows]
        for command, warns, future in futures:
            code, output, seconds = future.result()
            print(f"{'ok  ' if code == 0 else 'FAIL'} {seconds:6.0f}s {command}", flush=True)
            if code == 0:
                continue
            if warns:
                print(output[-4000:])
                print(f"::warning title=Aviso, não bloqueia::{command}", flush=True)
            else:
                failed.append(command)
    broken = []
    for command in failed:
        code, output, seconds = execute(command)
        print(f"::group::repetido sozinho ({seconds:.0f}s, exit {code}): {command}")
        print(output[-20000:])
        print("::endgroup::", flush=True)
        if code:
            broken.append(command)
    for command in broken:
        print(f"::error title=Verificação reprovada::{command}")
    print(f"RUN_GATES {'FAIL' if broken else 'OK'} total={len(rows)} reprovados={len(broken)}")
    return 1 if broken else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=4)
    return run(parse(sys.stdin.read()), max(1, parser.parse_args().jobs))


if __name__ == "__main__":
    raise SystemExit(main())
