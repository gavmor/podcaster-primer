#!/usr/bin/env python3
"""Check the imposed pocket-card sheet and its companion full workbook.

Usage: check_pocketmod_sheet.py POCKETMOD.pdf WORKBOOK.pdf
Needs poppler-utils (pdfinfo, pdftotext). Standard library only. Exit 0 only if every check passes.

Checks: the sheet is exactly 1 page, US letter landscape (792x612pt); the workbook is still 18
pages; every word of text falls wholly inside one of the eight 198x306pt cells (nothing crosses a
fold or the sheet edge); each cell carries the folio "PAGE n OF 8" the layout says belongs there,
so the order is right. Orientation and pixels are checked by tools/verify_pocketmod.py.
"""
import re
import subprocess
import sys

sys.path.insert(0, __import__("os").path.dirname(__file__))
from pocketmod_layout import COLS, LAYOUTS, ROWS, SHEETS  # noqa: E402

EXPECTED_WORKBOOK_PAGES = 18
TOL_PT = 1.0
failures = []


def check(ok, label, detail=""):
    print(("PASS " if ok else "FAIL ") + label + (f" -- {detail}" if detail and not ok else ""))
    if not ok:
        failures.append(label)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        check(False, f"{cmd[0]} exits 0", r.stderr.strip()[:200])
        return ""
    return r.stdout


def pages_and_size(pdf):
    out = run(["pdfinfo", pdf])
    pages = re.search(r"^Pages:\s+(\d+)", out, re.M)
    size = re.search(r"^Page size:\s+([\d.]+) x ([\d.]+) pts", out, re.M)
    return (int(pages.group(1)) if pages else -1,
            (float(size.group(1)), float(size.group(2))) if size else None)


def main(sheet, workbook):
    n, size = pages_and_size(sheet)
    check(n == 1, "pocket-card PDF has exactly 1 page", f"got {n}")
    w, h = SHEETS["letter-landscape"]
    check(size is not None and abs(size[0] - w) <= TOL_PT and abs(size[1] - h) <= TOL_PT,
          "pocket-card page is letter landscape (792 x 612 pt)", f"got {size}")
    n18, _ = pages_and_size(workbook)
    check(n18 == EXPECTED_WORKBOOK_PAGES, f"full workbook still has {EXPECTED_WORKBOOK_PAGES} pages",
          f"got {n18}")

    xml = run(["pdftotext", "-bbox", sheet, "-"])
    words = [(float(a), float(b), float(c), float(d), t) for a, b, c, d, t in re.findall(
        r'<word xMin="([\d.-]+)" yMin="([\d.-]+)" xMax="([\d.-]+)" yMax="([\d.-]+)">(.*?)</word>',
        xml)]
    check(len(words) > 400, "sheet has extractable text", f"{len(words)} words")
    cw, ch = w / COLS, h / ROWS
    cells = {i: [] for i in range(COLS * ROWS)}
    for x0, y0, x1, y1, t in words:
        col = min(COLS - 1, max(0, int((x0 + x1) / 2 // cw)))
        row = min(ROWS - 1, max(0, int((y0 + y1) / 2 // ch)))
        cells[row * COLS + col].append((x0, y0, x1, y1, t))
    for i, ws in cells.items():
        r, c = divmod(i, COLS)
        bx0, by0, bx1, by1 = c * cw, r * ch, (c + 1) * cw, (r + 1) * ch
        out = [t for x0, y0, x1, y1, t in ws
               if x0 < bx0 - TOL_PT or y0 < by0 - TOL_PT or x1 > bx1 + TOL_PT or y1 > by1 + TOL_PT]
        check(not out, f"cell {i + 1} (row {r + 1}, col {c + 1}): no text outside the cell",
              f"{len(out)} words, e.g. {out[:3]}")
    for i, (page, rot) in enumerate(LAYOUTS["pocketmod"]):
        text = " ".join(t for *_, t in cells[i])
        m = re.findall(r"PAGE\s+(\d)\s+OF\s+8", text)
        check(m == [str(page)], f"cell {i + 1} carries folio for page {page}", f"found {m}")
    print(f"\n{len(failures)} failure(s)" if failures else "\nall checks passed")
    return 1 if failures else 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))
