#!/usr/bin/env python3
"""Check the pocket card's text is still large enough to read on paper.

This is the one property the other checkers miss. `check_pocketmod_pages.py`
catches overflow and cut-off ink, and `verify_pocketmod.py` catches a wrong
cell or rotation, but a card whose body type was shrunk to 4pt passes all of
them: it fits, it is not clipped, and it is imposed correctly. It is just
unreadable. So check the size directly.

What it measures is the size on paper, not the size in the HTML: the text
sizes come out of the content stream and are multiplied by the imposition
scale (source page fitted into one cell of the sheet), so shrinking the card
to fit a smaller sheet would be caught too.

Layout-agnostic -- it only needs a source PDF whose pages tile the sheet --
so it keeps working for a per-lesson card as well as the combined one.

Usage:
    tools/py.sh tools/check_pocketmod_legibility.py build/pocketmod-pages.pdf

Dependency: pypdf (pinned in tools/requirements.txt); the other pocket-card
checkers are standard library, this one is not.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from pypdf import PdfReader

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pocketmod_layout import COLS, ROWS, SHEETS  # noqa: E402

#: Smallest text we are willing to print on the card, in points. 6.5pt is
#: about the floor for comfortable reading of short lines in a sans face;
#: the card currently sets body at 7.05pt and labels at 6.6pt.
MIN_PT = 6.5


def text_sizes(page) -> set[float]:
    """Every distinct text size on the page, in points.

    takumi lays the document out in CSS px and parks the per-page offset and
    the px->pt scale in the page CTM, so the nominal font size in the text
    object has to be multiplied by the CTM's vertical scale.
    """
    sizes: set[float] = set()

    def visit(text, cm, tm, font_dict, font_size, _s=sizes):
        if text.strip():
            vscale = (cm[1] ** 2 + cm[3] ** 2) ** 0.5
            _s.add(round(font_size * (vscale or 1.0), 2))

    page.extract_text(visitor_text=visit)
    return sizes


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("source", type=Path, help="the pocket-card source PDF, before imposition")
    ap.add_argument("--sheet", choices=sorted(SHEETS), default="letter-landscape")
    ap.add_argument("--min-pt", type=float, default=MIN_PT)
    args = ap.parse_args(argv)

    pages = PdfReader(args.source).pages
    if not pages:
        raise SystemExit(f"{args.source}: no pages")

    sheet_w, sheet_h = SHEETS[args.sheet]
    cell_w, cell_h = sheet_w / COLS, sheet_h / ROWS
    box = pages[0].cropbox
    src_w, src_h = float(box.width), float(box.height)
    scale = min(cell_w / src_w, cell_h / src_h)
    print(
        f"{src_w:g}x{src_h:g}pt source page into a {cell_w:g}x{cell_h:g}pt cell "
        f"=> printed at {scale:.4f}x"
    )

    failures = []
    smallest = None
    for pno, page in enumerate(pages, 1):
        sizes = sorted(round(s * scale, 2) for s in text_sizes(page))
        if not sizes:
            failures.append(f"page {pno} has no text")
            print(f"FAIL page {pno}: no text")
            continue
        lo = sizes[0]
        smallest = lo if smallest is None else min(smallest, lo)
        if lo < args.min_pt:
            failures.append(f"page {pno} prints text at {lo}pt, under the {args.min_pt}pt floor")
        print(
            ("PASS" if lo >= args.min_pt else "FAIL")
            + f" page {pno} prints at " + ", ".join(f"{s:g}pt" for s in sizes)
        )

    print(f"\nsmallest printed text: {smallest}pt (floor {args.min_pt}pt)")
    if failures:
        print(f"\n{len(failures)} check(s) FAILED:")
        for f in failures:
            print("  -", f)
        return 1
    print("All checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
