#!/usr/bin/env python3
"""Print-simulate a PocketMod sheet so a human can check the fold on screen.

`tools/verify_pocketmod.py` already proves machine-side that every cell holds
the right source page in the right rotation. This answers the other question --
"what does the folded booklet actually look like?" -- by doing on screen what
scissors would do on paper: cut the rendered sheet into its eight cells, undo
the printed rotation, and lay the cells out in booklet reading order 1..N.

If the imposition is right, the output reads as a normal booklet: every panel
upright, and each panel's "PAGE n OF 8" folio matching its position.

Usage:

    pdftoppm -r 150 -png build/podcaster-primer-pocketmod.pdf build/verify/sheet
    tools/pil.sh tools/print_simulate_pocketmod.py \\
        build/verify/sheet-1.png build/verify/pocketmod-folded-simulation.png

Manual aid, not part of `npm run check`: it needs Pillow, which the CI checks
deliberately do not. Run it through `tools/pil.sh`, or with any Python that has
Pillow installed.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pocketmod_layout import COLS, LAYOUTS, ROWS  # noqa: E402

PAD, LABEL_H = 14, 26


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("sheet_png", type=Path, help="the rendered one-page sheet")
    ap.add_argument("out_png", type=Path, help="where to write the contact sheet")
    ap.add_argument("--layout", choices=sorted(LAYOUTS), default="pocketmod")
    args = ap.parse_args(argv)

    layout = LAYOUTS[args.layout]
    sheet = Image.open(args.sheet_png).convert("RGB")
    w, h = sheet.size
    cw, ch = w // COLS, h // ROWS
    print(f"{args.sheet_png}: {w}x{h}, cell {cw}x{ch}, layout {args.layout}")

    cells = {}
    for i, (page, rotation) in enumerate(layout):
        row, col = divmod(i, COLS)
        cell = sheet.crop((col * cw, row * ch, (col + 1) * cw, (row + 1) * ch))
        if rotation:
            cell = cell.rotate(-rotation, expand=True)   # undo the printed turn
        cells[page] = cell
        print(f"  row {row} col {col} -> page {page} (printed rotated {rotation} deg)")

    want = list(range(1, len(layout) + 1))
    if sorted(cells) != want:
        raise SystemExit(f"layout {args.layout!r} does not cover pages {want}: {sorted(cells)}")

    out = Image.new(
        "RGB",
        (COLS * (cw + PAD) + PAD, ROWS * (ch + LABEL_H + PAD) + PAD),
        "white",
    )
    draw = ImageDraw.Draw(out)
    for n in want:
        row, col = divmod(n - 1, COLS)
        x = PAD + col * (cw + PAD)
        y = PAD + row * (ch + LABEL_H + PAD)
        draw.text((x + 2, y + 6), f"booklet page {n}", fill="red")
        out.paste(cells[n], (x, y + LABEL_H))
        draw.rectangle([x - 1, y + LABEL_H - 1, x + cw, y + LABEL_H + ch], outline="red")

    args.out_png.parent.mkdir(parents=True, exist_ok=True)
    out.save(args.out_png)
    print(f"wrote {args.out_png} ({out.size[0]}x{out.size[1]})")
    print("Check by eye: every panel upright, folio matching its red label.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
