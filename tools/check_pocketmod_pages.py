#!/usr/bin/env python3
"""Check the eight logical pocket-card pages before imposition.

Usage: check_pocketmod_pages.py FILE.pdf

FILE.pdf is the direct render of build/pocketmod.html: eight pages, one per
logical page, each 2.75in x 4.25in. Checks page count, page size, reading
order, and that nothing is cut off -- the card clips overflow with
`overflow:hidden`, so clipped content would leave ink in the outer margin
band and the page's own folio would be pushed out of the page.

Needs poppler-utils (pdfinfo, pdftotext, pdftoppm). Exit 0 only if every
check passes.
"""
import re
import subprocess
import sys
import tempfile
import zlib
import struct
from pathlib import Path

PAGES = 8
PAGE_W_PT, PAGE_H_PT = 198.0, 306.0  # 2.75in x 4.25in
SIZE_TOL_PT = 0.5
DPI = 200
SAFE_IN = 0.07  # ink must stay this far inside every edge (padding is 11-12px = ~0.115-0.125in)
MIN_CHARS_PER_PAGE = 200

# Each practice card keeps the workbook's five-part format, in this order.
CARD_PARTS = ["GOAL", "EXAMPLE", "TRY IT", "LISTEN BACK", "RETRY"]
CARD_PAGES = (3, 4, 5, 6, 7)

# Panda's five topics, one practice card each, in course order.
TOPICS = [
    "Why do songs give us chills?",
    "Does creativity need rules?",
    "Why remember some moments?",
    "Can a place change who we are?",
    "Is confidence a thing we practise?",
]

KNOWN_POPPLER_WARNINGS = {"Syntax Error: Suspects object is wrong type (boolean)"}

failures = []


def check(ok, label, detail=""):
    print(("PASS " if ok else "FAIL ") + label + (f" -- {detail}" if detail and not ok else ""))
    if not ok:
        failures.append(label)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    stderr = [ln.strip() for ln in r.stderr.splitlines() if ln.strip()]
    unknown = [ln for ln in stderr if ln not in KNOWN_POPPLER_WARNINGS]
    check(r.returncode == 0, f"{cmd[0]} exits 0", r.stderr)
    check(not unknown, f"{cmd[0]} emits no unexpected warnings", "; ".join(unknown))
    return r.stdout


def norm(s):
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", s)


def read_png(path):
    """Decode an 8-bit PNG to (width, height, channels, rows of bytes). No third-party deps."""
    data = Path(path).read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", path
    pos, idat, w, h, bits, ctype = 8, b"", 0, 0, 0, 0
    while pos < len(data):
        ln = struct.unpack(">I", data[pos:pos + 4])[0]
        typ = data[pos + 4:pos + 8]
        if typ == b"IHDR":
            w, h, bits, ctype = struct.unpack(">IIBB", data[pos + 8:pos + 18])
        elif typ == b"IDAT":
            idat += data[pos + 8:pos + 8 + ln]
        pos += 12 + ln
    assert bits == 8, f"{path}: expected 8 bits per channel, got {bits}"
    nch = {0: 1, 2: 3, 4: 2, 6: 4}[ctype]
    raw = zlib.decompress(idat)
    stride = w * nch
    rows, prev, i = [], bytearray(stride), 0
    for _ in range(h):
        f = raw[i]
        i += 1
        line = bytearray(raw[i:i + stride])
        i += stride
        if f == 1:
            for x in range(nch, stride):
                line[x] = (line[x] + line[x - nch]) & 255
        elif f == 2:
            for x in range(stride):
                line[x] = (line[x] + prev[x]) & 255
        elif f == 3:
            for x in range(stride):
                a = line[x - nch] if x >= nch else 0
                line[x] = (line[x] + ((a + prev[x]) >> 1)) & 255
        elif f == 4:
            for x in range(stride):
                a = line[x - nch] if x >= nch else 0
                b = prev[x]
                c = prev[x - nch] if x >= nch else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                pr = a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)
                line[x] = (line[x] + pr) & 255
        rows.append(bytes(line))
        prev = line
    return w, h, nch, rows


def ink_bbox(w, h, nch, rows, threshold=200):
    """Bounding box of non-white pixels, or None for a blank page."""
    x0, y0, x1, y1 = w, h, -1, -1
    for y, row in enumerate(rows):
        xs = [x for x in range(w) if min(row[x * nch:x * nch + min(nch, 3)]) < threshold]
        if xs:
            x0, x1 = min(x0, xs[0]), max(x1, xs[-1])
            y0, y1 = min(y0, y), y
    return None if y1 < 0 else (x0, y0, x1, y1)


def main(pdf):
    pdf = str(pdf)
    info = run(["pdfinfo", pdf])
    m = re.search(r"^Pages:\s+(\d+)", info, re.M)
    pages = int(m.group(1)) if m else -1
    check(pages == PAGES, f"page count == {PAGES}", f"got {pages}")

    sizes = re.findall(r"^Page size:\s+([\d.]+) x ([\d.]+) pts", info, re.M)
    ok = sizes and all(abs(float(a) - PAGE_W_PT) <= SIZE_TOL_PT and abs(float(b) - PAGE_H_PT) <= SIZE_TOL_PT
                       for a, b in sizes)
    check(bool(ok), "every page is 198 x 306 pt (2.75in x 4.25in)", str(sizes))

    text = run(["pdftotext", "-enc", "UTF-8", pdf, "-"])
    page_texts = [norm(p) for p in text.split("\f")][:pages]
    check(len(page_texts) == pages, "text extracted for every page")

    thin = [i + 1 for i, p in enumerate(page_texts) if len(p) < MIN_CHARS_PER_PAGE]
    check(not thin, f"every page has >= {MIN_CHARS_PER_PAGE} extractable chars", f"thin pages: {thin}")

    # The folio is the last element in each page's flex column. If anything above it
    # overflowed, the folio would be clipped away, so its presence proves the page fits.
    for i, p in enumerate(page_texts, 1):
        check(f"PAGE {i} OF 8" in p, f"page {i} carries its own folio (nothing pushed off the page)",
              p[-80:] if p else "empty")

    # Five practice cards, each keeping Goal / Example / Try it / Listen back / Retry.
    for n, pageno in enumerate(CARD_PAGES):
        p = page_texts[pageno - 1]
        check(TOPICS[n] in p, f"page {pageno} heads topic {n + 1}: {TOPICS[n]}", p[:90])
        where = [p.find(part) for part in CARD_PARTS]
        check(-1 not in where and where == sorted(where),
              f"page {pageno} has the five parts in order", str(dict(zip(CARD_PARTS, where))))
        check("Did the words sound like me?" in p, f"page {pageno} keeps the 'sound like me' check")

    cards = " ".join(page_texts[p - 1] for p in CARD_PAGES)
    for part in CARD_PARTS:
        n = len(re.findall(rf"\b{part}\b", cards))
        check(n == len(CARD_PAGES), f"{len(CARD_PAGES)} '{part}' sections across the card pages", f"got {n}")

    # Terms are defined on page 2, before any card uses them.
    for term in ("Recording", "Listener", "Detail", "Thought", "Landing", "Signal word", "Turn",
                 "Open question", "Retry"):
        check(term in page_texts[1], f"page 2 defines: {term}")

    with tempfile.TemporaryDirectory() as d:
        run(["pdftoppm", "-r", str(DPI), "-png", "-gray", pdf, str(Path(d) / "p")])
        pngs = sorted(Path(d).glob("p-*.png"))
        check(len(pngs) == pages, "every page renders", f"rendered {len(pngs)}/{pages}")
        safe = SAFE_IN * DPI
        for i, png in enumerate(pngs, 1):
            w, h, nch, rows = read_png(png)
            bb = ink_bbox(w, h, nch, rows)
            if bb is None:
                check(False, f"page {i} has ink")
                continue
            x0, y0, x1, y1 = bb
            margins = (x0, y0, w - 1 - x1, h - 1 - y1)
            check(min(margins) >= safe,
                  f"page {i} ink stays >= {SAFE_IN}in inside every edge (no cut-off text)",
                  f"margins px {margins}, need {safe:.0f} (left, top, right, bottom)")

    print()
    if failures:
        print(f"{len(failures)} check(s) FAILED:")
        for f in failures:
            print("  -", f)
        return 1
    print("All checks passed.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
