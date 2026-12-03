#!/usr/bin/env python3
"""Check an imposed PocketMod sheet against the 8-page source, pixel by pixel.

Renders the source pages and the imposed sheet with pdftoppm, then for every
cell of the 4x2 grid compares the cell to the source page the layout says
belongs there, turned the way the layout says. It also compares against the
same page turned the *other* way; the correct orientation has to win clearly,
otherwise the check is not actually telling rotation apart.

    python3 tools/verify_pocketmod.py SOURCE.pdf IMPOSED.pdf [--layout NAME]

Needs poppler-utils (pdftoppm), which the repo already requires. No Python
dependencies beyond the standard library.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pocketmod_layout import COLS, LAYOUTS, ROWS  # noqa: E402

DPI = 96  # 11in -> 1056px, 8.5in -> 816px, 2.75in -> 264px, 4.25in -> 408px
#: Cells are scored as total absolute difference over total ink, so a blank
#: margin does not drown out a wrong digit.
#: Measured on the numbered test sheet: correct cells score 0.000 (upright) to
#: 0.03 (a 180-degree turn); on the real, text-dense pocket card, correct cells
#: score 0.000 to 0.28 (blurred, see BLOCK); the wrong rotation scores above 1.1.
MAX_INK_DIFF = 0.40
#: The wrong rotation has to score at least this much worse.
MIN_ROTATION_MARGIN = 0.25
#: The closest of the other seven pages has to score at least this much worse.
#: Measured: sparse numbered test sheet >= 0.05, the real pocket card >= 0.20.
MIN_PAGE_MARGIN = 0.04


def read_pgm(path: Path) -> tuple[int, int, bytes]:
    """Read a binary P5 PGM, returning (width, height, one byte per pixel)."""
    data = path.read_bytes()
    fields: list[bytes] = []
    pos = 0
    while len(fields) < 4:
        while data[pos : pos + 1].isspace():
            pos += 1
        if data[pos : pos + 1] == b"#":
            pos = data.index(b"\n", pos) + 1
            continue
        end = pos
        while not data[end : end + 1].isspace():
            end += 1
        fields.append(data[pos:end])
        pos = end
    magic, width, height, maxval = fields
    if magic != b"P5" or maxval != b"255":
        raise SystemExit(f"{path}: expected 8-bit binary PGM, got {magic!r}")
    return int(width), int(height), data[pos + 1 :]


def render(pdf: Path, out_prefix: Path, page: int | None = None) -> Path:
    cmd = ["pdftoppm", "-gray", "-r", str(DPI), "-singlefile"]
    if page is not None:
        cmd += ["-f", str(page), "-l", str(page)]
    cmd += [str(pdf), str(out_prefix)]
    subprocess.run(cmd, check=True, capture_output=True)
    return out_prefix.with_suffix(".pgm")


def crop(pixels: bytes, width: int, x0: int, y0: int, w: int, h: int) -> bytes:
    return b"".join(
        pixels[(y0 + r) * width + x0 : (y0 + r) * width + x0 + w]
        for r in range(h)
    )


def ink_diff(a: bytes, b: bytes) -> float:
    """Total absolute difference divided by the ink in the darker of the two."""
    if len(a) != len(b):
        raise SystemExit(f"size mismatch: {len(a)} vs {len(b)} pixels")
    diff = sum(abs(x - y) for x, y in zip(a, b))
    ink = max(sum(255 - x for x in a), sum(255 - y for y in b), 1)
    return diff / ink


#: Block size for averaging before comparing. Poppler anti-aliases small text
#: differently once a panel is turned 180 degrees (a different sub-pixel phase),
#: so dense real text scores ~0.6 pixel-for-pixel even when the panel is exactly
#: right. Averaging 6x6 blocks removes that noise and keeps layout differences.
BLOCK = 6


def blur(pixels: bytes, width: int, height: int) -> bytes:
    out = bytearray()
    for by in range(0, height - height % BLOCK, BLOCK):
        for bx in range(0, width - width % BLOCK, BLOCK):
            total = sum(
                sum(pixels[y * width + bx : y * width + bx + BLOCK])
                for y in range(by, by + BLOCK)
            )
            out.append(total // (BLOCK * BLOCK))
    return bytes(out)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="the 8-page source PDF")
    parser.add_argument("imposed", type=Path, help="the imposed one-page sheet")
    parser.add_argument("--layout", choices=sorted(LAYOUTS), default="pocketmod")
    args = parser.parse_args(argv)
    layout = LAYOUTS[args.layout]

    failures: list[str] = []
    with tempfile.TemporaryDirectory() as tmp:
        tmpdir = Path(tmp)
        sheet_w, sheet_h, sheet = read_pgm(
            render(args.imposed, tmpdir / "sheet")
        )
        cell_w, cell_h = sheet_w // COLS, sheet_h // ROWS
        if (cell_w * COLS, cell_h * ROWS) != (sheet_w, sheet_h):
            raise SystemExit(f"sheet {sheet_w}x{sheet_h} is not a {COLS}x{ROWS} grid")

        sources = {}
        for number in range(1, 9):
            src_w, src_h, src = read_pgm(
                render(args.source, tmpdir / f"p{number}", number)
            )
            if (src_w, src_h) != (cell_w, cell_h):
                raise SystemExit(
                    f"page {number} renders {src_w}x{src_h}, "
                    f"cell is {cell_w}x{cell_h}"
                )
            sources[number] = src

        def turned_to(number: int, rotation: int) -> bytes:
            src = sources[number]
            return blur(bytes(reversed(src)) if rotation == 180 else src, cell_w, cell_h)

        for index, (page_number, rotation) in enumerate(layout):
            col, row = index % COLS, index // COLS
            cell = blur(
                crop(sheet, sheet_w, col * cell_w, row * cell_h, cell_w, cell_h),
                cell_w, cell_h,
            )
            hit = ink_diff(cell, turned_to(page_number, rotation))
            miss = ink_diff(cell, turned_to(page_number, 180 - rotation))
            rival = min(
                ink_diff(cell, turned_to(n, rotation)) for n in sources if n != page_number
            )
            where = f"{'top' if row == 0 else 'bottom'} row, column {col + 1}"
            status = "ok"
            if hit > MAX_INK_DIFF:
                failures.append(f"{where}: not page {page_number} at {rotation} deg")
                status = "FAIL"
            elif rival - hit < MIN_PAGE_MARGIN:
                failures.append(f"{where}: page {page_number} not clearly better than another page")
                status = "FAIL"
            elif miss - hit < MIN_ROTATION_MARGIN:
                failures.append(f"{where}: rotation of page {page_number} undecidable")
                status = "FAIL"
            print(
                f"{status:4} {where}: page {page_number} rotated {rotation:3} deg "
                f"(diff {hit:.3f}, other rotation {miss:.3f}, closest other page {rival:.3f})"
            )

    if failures:
        for line in failures:
            print(f"FAIL {line}", file=sys.stderr)
        return 1
    print(f"all 8 cells match layout '{args.layout}'")
    return 0


if __name__ == "__main__":
    sys.exit(main())
