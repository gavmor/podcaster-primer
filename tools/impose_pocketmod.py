#!/usr/bin/env python3
"""Impose an 8-page PDF onto one letter-landscape sheet as a PocketMod.

A PocketMod is eight pages on ONE side of ONE sheet. Print single-sided at 100%
scale, make one short cut along the middle of the sheet through the two centre
panels, fold, and you get a 2.75in x 4.25in booklet that reads 1-8 in order,
every page upright.

Why a 4x2 grid of 2.75in x 4.25in panels: US letter landscape is 11in x 8.5in,
so 11/4 = 2.75 and 8.5/2 = 4.25. The panels tile the sheet exactly, no scaling.

Layout (the tables live in tools/pocketmod_layout.py), sheet held landscape,
printed side up:

    +---------+---------+---------+---------+
    |   5     |   4     |   3     |   2     |   top row, each rotated 180
    +---------+====cut====cut=====+---------+
    |   6     |   7     |   8     |   1     |   bottom row, upright
    +---------+---------+---------+---------+

Page 1 (the cover) is bottom-right. The cut is the horizontal centre line of the
sheet, spanning only the two middle columns (from 1/4 to 3/4 of the width).

Why this layout is right (three checks that all agree):

1.  Sources. `layout.pages.imposition.get_pocketmod_pages` (idmillington/layout)
    tabulates all four variants; this is `page_edge_bottom=True,
    first_page_vertical=False`, and its docstring says the original PocketMod
    software puts the first page on a horizontal fold and that page-bottoms at
    the paper edge is the normal choice. printreadykit's zine maker publishes
    the same numbers. The other published variants are the same booklet flipped:
    `pocketmod.sty` and `pdfjam-pocketmod` use page_edge_bottom=False (top row
    2 3 4 5 upright, bottom row 1 8 7 6 rotated), and the common mini-zine
    template uses first_page_vertical=True (top 7 6 5 4 rotated, bottom 8 1 2 3).
    All are selectable via --layout.

2.  Topology. The cut leaves the sheet joined across the centre line only at
    columns 1 and 4, so the eight panels form a closed ring. Walking that ring
    gives 6 7 8 1 | 2 3 4 5 -- cyclically consecutive, which is exactly the
    condition for the folded booklet to read in order.

3.  Orientation. Across the centre line the rows are head-to-head, so the two
    uncut bridges fold at the TOP of their pages and every page comes out
    upright; the bottom of every page sits at a sheet edge, where printers put
    their unprintable margin.

Verified: tools/make_pocketmod_test_pdf.py renders a numbered 8-page source,
this script imposes it, and tools/verify_pocketmod.py compares every cell of
the rendered sheet against the source page the table says belongs there, in
the rotation the table says. All eight cells match, and the same check fails
on the other two layouts.

Usage:
    python3 tools/make_pocketmod_test_pdf.py
    npx takumi pdf build/pocketmod-test.html -o build/pocketmod-test.pdf
    python3 tools/impose_pocketmod.py IN.pdf OUT.pdf [--layout NAME] [--sheet NAME]
    python3 tools/verify_pocketmod.py IN.pdf OUT.pdf [--layout NAME]

Dependency: pypdf (pure Python, BSD-3), `pip install pypdf`, tested with 7.2.0
on Python 3.12 and 3.14. Note that Ubuntu's system pip refuses to install into
/usr (PEP 668), so CI needs a venv or actions/setup-python. Only this script
needs pypdf; the layout tables and the checker are standard library.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from pypdf import PdfReader, PdfWriter, Transformation

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pocketmod_layout import COLS, LAYOUTS, PT_PER_IN, ROWS, SHEETS  # noqa: E402


def _placement(src_w: float, src_h: float, cell_w: float, cell_h: float):
    """Scale to fit the cell, and the offsets that centre the result in it."""
    scale = min(cell_w / src_w, cell_h / src_h)
    return scale, (cell_w - src_w * scale) / 2.0, (cell_h - src_h * scale) / 2.0


def impose(source: Path, sheet: tuple[float, float], layout) -> PdfWriter:
    # Clone into a writer first: pypdf 7 refuses to rewrite the content stream
    # of a page that is not attached to one, and /Rotate has to be baked in.
    staging = PdfWriter(clone_from=str(source))
    if len(staging.pages) != 8:
        raise SystemExit(
            f"input must have exactly 8 pages, got {len(staging.pages)}"
        )
    for page in staging.pages:
        if page.rotation:
            page.transfer_rotation_to_content()

    sheet_w, sheet_h = sheet
    cell_w, cell_h = sheet_w / COLS, sheet_h / ROWS
    writer = PdfWriter()
    out = writer.add_blank_page(width=sheet_w, height=sheet_h)

    for cell_index, (page_number, rotation) in enumerate(layout):
        if rotation not in (0, 180):
            raise SystemExit(f"unsupported rotation {rotation}")
        src = staging.pages[page_number - 1]
        box = src.cropbox
        src_w, src_h = float(box.width), float(box.height)
        scale, off_x, off_y = _placement(src_w, src_h, cell_w, cell_h)

        col = cell_index % COLS
        row = cell_index // COLS           # 0 = top row
        x0 = col * cell_w
        y0 = (ROWS - 1 - row) * cell_h     # PDF origin is bottom-left

        # Move the page's own box to the origin, scale it, optionally turn it
        # half round, then drop it into its cell.
        ctm = (
            Transformation()
            .translate(-float(box.left), -float(box.bottom))
            .scale(scale, scale)
        )
        if rotation == 180:
            ctm = ctm.rotate(180).translate(
                x0 + off_x + src_w * scale, y0 + off_y + src_h * scale
            )
        else:
            ctm = ctm.translate(x0 + off_x, y0 + off_y)

        out.merge_transformed_page(src, ctm)

    return writer


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Impose an 8-page PDF as a single-sheet PocketMod.",
    )
    parser.add_argument("input", type=Path, help="8-page source PDF")
    parser.add_argument("output", type=Path, help="one-page imposed PDF")
    parser.add_argument(
        "--layout", choices=sorted(LAYOUTS), default="pocketmod",
        help="imposition variant (default: pocketmod)",
    )
    parser.add_argument(
        "--sheet", choices=sorted(SHEETS), default="letter-landscape",
        help="output sheet size (default: letter-landscape)",
    )
    args = parser.parse_args(argv)

    reader = PdfReader(args.input)
    pages = len(reader.pages)
    del reader
    if pages != 8:
        raise SystemExit(f"input must have exactly 8 pages, got {pages}")
    writer = impose(args.input, SHEETS[args.sheet], LAYOUTS[args.layout])

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("wb") as fh:
        writer.write(fh)

    w, h = SHEETS[args.sheet]
    print(
        f"{args.input} -> {args.output}: 1 page, {w/PT_PER_IN:g}x{h/PT_PER_IN:g}in, "
        f"layout {args.layout}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
