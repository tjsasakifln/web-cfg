#!/usr/bin/env python3
"""Encode the approved plan renders (planta-lote-*.jpg) as WebP for the site.

Usage: python3 scripts/projects-ready/encode_plan_images.py <folder> [--prefer-suffix " (1)"]

For each model in data/ready-projects/plan-models.v1.json, looks for
planta-lote-<id>m2.jpg in <folder>. When a re-approved copy saved by the browser
exists (for example "... (1).jpg"), pass --prefer-suffix to pick it.
Writes <id>.webp (card, 720 px wide) and <id>-ampliada.webp (up to 1800 px).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/ready-projects/plan-models.v1.json"
OUT = ROOT / "assets/projetos-prontos/plantas"


def save(img: Image.Image, width: int, path: Path, quality: int) -> None:
    if img.width > width:
        img = img.resize((width, round(img.height * width / img.width)), Image.LANCZOS)
    img.save(path, "WEBP", quality=quality, method=6)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("folder", type=Path)
    ap.add_argument("--prefer-suffix", action="append", default=[" (1)"])
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    models = json.loads(DATA.read_text(encoding="utf-8"))["models"]
    done = missing = 0
    for m in models:
        stem = f"planta-lote-{m['id']}m2"
        candidates = [args.folder / f"{stem}{s}.jpg" for s in args.prefer_suffix] + [args.folder / f"{stem}.jpg"]
        src = next((c for c in candidates if c.is_file()), None)
        if not src:
            missing += 1
            print(f"faltando: {stem}.jpg", file=sys.stderr)
            continue
        img = Image.open(src).convert("RGB")
        save(img, 720, OUT / f"{m['id']}.webp", 80)
        save(img, 1800, OUT / f"{m['id']}-ampliada.webp", 84)
        done += 1
    print(f"{done} codificadas, {missing} faltando")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
