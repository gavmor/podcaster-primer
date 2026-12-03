#!/usr/bin/env python3
"""Check the five per-lesson pocketmod source PDFs, before imposition.

Usage: check_pocketmod_lessons.py N:FILE.pdf [N:FILE.pdf ...]
       e.g. check_pocketmod_lessons.py 1:build/pocketmod-lesson-1-pages.pdf 2:...

Each FILE.pdf is the direct render of build/pocketmod-lesson-N.html: eight pages at
2.75in x 4.25in. For each lesson this checks: page count and size; every page's own
folio "LESSON N ... PAGE k OF 8" is present (so nothing was pushed off the page and the
order is right); the lesson's topic heads page 1; exercise A on pages 3-4 and exercise B
on pages 5-6 each carry Goal / Example / Try it / Listen back / Retry in order; every
"Did the words sound like me?" check is there; the rules for Listen back and the
Before-you-publish checklist are there; every glossary word that pages 3-8 use is
defined on page 2; and, from the rendered pixels, that ink stays inside every edge.

Reuses the PDF/PNG helpers of check_pocketmod_pages.py. Needs poppler-utils. Exit 0 only
if every check passes.
"""
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_pocketmod_pages as base  # noqa: E402

TOPICS = [
    "Why do songs give us chills?",
    "Does creativity need rules?",
    "Why remember some moments and forget others?",
    "Can a place change who we are?",
    "Is confidence something we have or practice?",
]
PARTS = ["GOAL", "EXAMPLE", "TRY IT", "LISTEN BACK", "RETRY"]
# Glossary words that a lesson page may use. Each must be defined on page 2 if used on pages 3-8.
GLOSSARY = ["Recording", "Listener", "Thought", "Detail", "Move", "Thread", "Opening",
            "Signal word", "Turn", "Landing", "Open question", "Retry"]
check, failures = base.check, base.failures


def main_one(n, pdf):
    print(f"\n== Lesson {n}: {pdf}")
    info = base.run(["pdfinfo", pdf])
    m = re.search(r"^Pages:\s+(\d+)", info, re.M)
    pages = int(m.group(1)) if m else -1
    check(pages == 8, f"lesson {n}: page count == 8", f"got {pages}")
    sizes = re.findall(r"^Page size:\s+([\d.]+) x ([\d.]+) pts", info, re.M)
    ok = sizes and all(abs(float(a) - base.PAGE_W_PT) <= base.SIZE_TOL_PT
                       and abs(float(b) - base.PAGE_H_PT) <= base.SIZE_TOL_PT for a, b in sizes)
    check(bool(ok), f"lesson {n}: every page is 198 x 306 pt (2.75in x 4.25in)", str(sizes))

    text = base.run(["pdftotext", "-enc", "UTF-8", pdf, "-"])
    pt = [base.norm(p) for p in text.split("\f")][:pages]
    check(len(pt) == 8, f"lesson {n}: text extracted for every page")
    for k, p in enumerate(pt, 1):
        check(re.search(rf"LESSON {n} .{{0,4}} PAGE {k} OF 8", p) is not None,
              f"lesson {n} page {k} carries its own folio (nothing pushed off the page)", p[-80:])
    if len(pt) < 8:
        return
    check(TOPICS[n - 1] in pt[0], f"lesson {n} page 1 heads the topic: {TOPICS[n - 1]}", pt[0][:90])

    for label, pa, pb in (("A", 3, 4), ("B", 5, 6)):
        first, second = pt[pa - 1], pt[pb - 1]
        check(f"EXERCISE {label} " in first and f"EXERCISE {label} " in second,
              f"lesson {n}: pages {pa}-{pb} are exercise {label}")
        w1 = [first.find(x) for x in PARTS[:3]]
        w2 = [second.find(x) for x in PARTS[3:]]
        check(-1 not in w1 and w1 == sorted(w1), f"lesson {n} page {pa}: Goal > Example > Try it", str(w1))
        check(-1 not in w2 and w2 == sorted(w2), f"lesson {n} page {pb}: Listen back > Retry", str(w2))
        check("Did the words sound like me?" in second, f"lesson {n} page {pb} keeps the 'sound like me' check")
    check("RULES FOR LISTEN BACK" in pt[3], f"lesson {n} page 4 has the rules for Listen back")
    check("Before you publish" in pt[6] and pt[6].count("Yes") >= 5 and pt[6].count("No") >= 5,
          f"lesson {n} page 7 has the Before-you-publish yes/no checklist")
    check("Speak first; research afterward" in pt[6], f"lesson {n} page 7 says speak first, research afterward")
    check("NOTES" in pt[7], f"lesson {n} page 8 is the notes page")

    words = pt[1]
    used = " ".join(pt[2:])
    for term in GLOSSARY:
        pat = rf"\b{re.escape(term)}\b"
        if re.search(pat, used, re.I):
            check(re.search(pat, words) is not None, f"lesson {n}: '{term}' is used, so page 2 defines it")
    # Page 1 must not use a term before page 2 defines it.
    for term in GLOSSARY:
        if re.search(rf"\b{re.escape(term)}\b", pt[0], re.I):
            check(False, f"lesson {n}: page 1 uses '{term}' before page 2 defines it")

    with tempfile.TemporaryDirectory() as d:
        base.run(["pdftoppm", "-r", str(base.DPI), "-png", "-gray", pdf, str(Path(d) / "p")])
        pngs = sorted(Path(d).glob("p-*.png"))
        check(len(pngs) == pages, f"lesson {n}: every page renders", f"rendered {len(pngs)}/{pages}")
        safe = base.SAFE_IN * base.DPI
        for k, png in enumerate(pngs, 1):
            w, h, nch, rows = base.read_png(png)
            bb = base.ink_bbox(w, h, nch, rows)
            if bb is None:
                check(False, f"lesson {n} page {k} has ink")
                continue
            x0, y0, x1, y1 = bb
            margins = (x0, y0, w - 1 - x1, h - 1 - y1)
            check(min(margins) >= safe, f"lesson {n} page {k}: ink stays >= {base.SAFE_IN}in inside every edge",
                  f"margins px {margins}, need {safe:.0f}")


def main(args):
    for a in args:
        n, _, pdf = a.partition(":")
        main_one(int(n), pdf)
    print()
    if failures:
        print(f"{len(failures)} check(s) FAILED:")
        for f in failures:
            print("  -", f)
        return 1
    print("All checks passed.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
