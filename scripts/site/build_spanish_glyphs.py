#!/usr/bin/env python3
"""Build the supplementary Archivo face with the Spanish glyphs: ñ Ñ ¿ ¡.

The site ships a pt-BR subset of Archivo Var without these four characters.
Replacing that file would change the preload of every route, so /es/ and the
language selector get a second, tiny face limited by ``unicode-range``.

The outlines come from the shipped file itself: the tilde is the one of õ/Õ,
centred on n/N, and ¿ ¡ are ? ! turned by 180 degrees with the top at the
x-height. Variation deltas (wght, wdth) follow the same operations, so the
glyphs match their neighbours at every weight and width.

Usage:
    python3 scripts/site/build_spanish_glyphs.py            # print the file name
    python3 scripts/site/build_spanish_glyphs.py --write    # write under assets/
"""
from __future__ import annotations

import argparse
import hashlib
import io
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables.TupleVariation import TupleVariation

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "assets/archivo-var-latin-b19be0f7.woff2"
GLYPHS = {0xF1: "ntilde", 0xD1: "Ntilde", 0xBF: "questiondown", 0xA1: "exclamdown"}


def _outline(font: TTFont, name: str):
    """Points (with the four phantom points), end points, flags and deltas."""
    glyf, hmtx = font["glyf"], font["hmtx"]
    points, control = glyf._getCoordinatesAndControls(name, hmtx.metrics)
    regions = []
    for variation in font["gvar"].variations[name]:
        filled = TupleVariation(dict(variation.axes), list(variation.coordinates))
        filled.calcInferredDeltas(points, control.endPts)
        regions.append((filled.axes, [tuple(d) for d in filled.coordinates]))
    glyph = glyf[name]
    return list(points), list(control.endPts), list(glyph.flags), regions


def _store(font: TTFont, codepoint: int, name: str, points, ends, flags, regions) -> None:
    """``points`` and the deltas carry only left origin and advance as phantoms."""
    outline = points[:-4]
    glyph = Glyph()
    glyph.numberOfContours = len(ends)
    glyph.coordinates = GlyphCoordinates([(round(x), round(y)) for x, y in outline])
    glyph.endPtsOfContours = ends
    glyph.flags = bytearray(flags)
    from fontTools.ttLib.tables.ttProgram import Program

    glyph.program = Program()
    glyph.program.fromBytecode(b"")
    font["glyf"][name] = glyph
    glyph.recalcBounds(font["glyf"])
    font["hmtx"][name] = (round(points[-3][0]), glyph.xMin)
    font["gvar"].variations[name] = [
        TupleVariation(axes, [(round(x), round(y)) for x, y in deltas]) for axes, deltas in regions
    ]
    for table in font["cmap"].tables:
        if table.isUnicode():
            table.cmap[codepoint] = name


def _with_tilde(font: TTFont, base: str, donor: str):
    points, ends, flags, regions = _outline(font, base)
    d_points, d_ends, d_flags, d_regions = _outline(font, donor)
    starts = [0] + [end + 1 for end in d_ends[:-1]]
    top = max(range(len(d_ends)), key=lambda i: min(y for _, y in d_points[starts[i]:d_ends[i] + 1]))
    span = slice(starts[top], d_ends[top] + 1)
    size = len(points) - 4
    shift = (points[-3][0] - d_points[-3][0]) / 2
    merged = points[:size] + [(x + shift, y) for x, y in d_points[span]] + points[size:]
    out = []
    for (axes, deltas), (d_axes, d_deltas) in zip(regions, d_regions, strict=True):
        if axes != d_axes:
            raise ValueError(f"{base} and {donor} vary over different regions")
        move = (deltas[-3][0] - d_deltas[-3][0]) / 2
        out.append((axes, deltas[:size] + [(x + move, y) for x, y in d_deltas[span]] + deltas[size:]))
    count = span.stop - span.start
    return merged, ends + [size + count - 1], flags + d_flags[span], out


def _turned(font: TTFont, base: str):
    points, ends, flags, regions = _outline(font, base)
    size = len(points) - 4
    advance, height = points[-3][0], font["OS/2"].sxHeight
    turned = [(advance - x, height - y) for x, y in points[:size]] + points[size:]
    out = []
    for axes, deltas in regions:
        wider = deltas[-3][0]
        out.append((axes, [(wider - x, -y) for x, y in deltas[:size]] + deltas[size:]))
    return turned, ends, flags, out


def build() -> bytes:
    font = TTFont(str(SOURCE), recalcTimestamp=False)
    font["glyf"].ensureDecompiled() if hasattr(font["glyf"], "ensureDecompiled") else None
    made = {
        0xF1: _with_tilde(font, "n", "otilde"),
        0xD1: _with_tilde(font, "N", "Otilde"),
        0xBF: _turned(font, "question"),
        0xA1: _turned(font, "exclam"),
    }
    order = font.getGlyphOrder() + list(GLYPHS.values())
    font.setGlyphOrder(order)
    font["glyf"].setGlyphOrder(order)
    for codepoint, outline in made.items():
        _store(font, codepoint, GLYPHS[codepoint], *outline)
    # Advances vary through the phantom points above; HVAR covers the old glyphs.
    for tag in ("HVAR", "GPOS", "GSUB", "GDEF"):
        if tag in font:
            del font[tag]
    options = subset.Options(flavor="woff2", notdef_outline=True, name_IDs=["*"], recalc_timestamp=False)
    worker = subset.Subsetter(options)
    worker.populate(unicodes=list(GLYPHS))
    worker.subset(font)
    font.flavor = "woff2"
    out = io.BytesIO()
    font.save(out)
    return out.getvalue()


def target(data: bytes) -> Path:
    return ROOT / f"assets/archivo-var-es-{hashlib.sha256(data).hexdigest()[:8]}.woff2"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    data = build()
    path = target(data)
    if args.write:
        path.write_bytes(data)
    print(f"{path.relative_to(ROOT)} {len(data)} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
