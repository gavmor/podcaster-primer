#!/usr/bin/env python3
"""The PocketMod imposition tables. Standard library only, so the checker can
import them without needing the PDF library the imposer uses.

Sheet held landscape, printed side up, cells read top row left-to-right then
bottom row left-to-right. See tools/impose_pocketmod.py for why these are the
right numbers.
"""

COLS, ROWS = 4, 2

PT_PER_IN = 72.0

#: Sheets, as (width_pt, height_pt) in the orientation they are printed.
SHEETS = {
    "letter-landscape": (11.0 * PT_PER_IN, 8.5 * PT_PER_IN),
    "a4-landscape": (841.89, 595.28),
}

#: Each layout is the eight grid cells, as (source page number, rotation in
#: degrees). Rotation is 0 or 180; 180 means the panel is printed upside down.
LAYOUTS = {
    # Original PocketMod: page bottoms at the sheet edge, page 1 on a
    # horizontal fold. The default, and what the fold instructions assume.
    #
    #   +-----+-----+-----+-----+
    #   |  5  |  4  |  3  |  2  |   rotated 180
    #   +-----+==cut==cut==+-----+
    #   |  6  |  7  |  8  |  1  |   upright
    #   +-----+-----+-----+-----+
    "pocketmod": ((5, 180), (4, 180), (3, 180), (2, 180),
                  (6, 0), (7, 0), (8, 0), (1, 0)),
    # The same booklet with page tops at the sheet edge instead
    # (what pocketmod.sty and pdfjam-pocketmod produce).
    "pocketmod-edge-top": ((2, 0), (3, 0), (4, 0), (5, 0),
                           (1, 180), (8, 180), (7, 180), (6, 180)),
    # The usual mini-zine template: page 1 on a vertical fold.
    "zine": ((7, 180), (6, 180), (5, 180), (4, 180),
             (8, 0), (1, 0), (2, 0), (3, 0)),
}
