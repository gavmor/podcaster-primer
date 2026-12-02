#!/usr/bin/env python3
"""Check a built workbook PDF: structure, text extraction, content invariants.

Usage: check_pdf.py FILE.pdf
Needs poppler-utils (pdfinfo, pdftotext, pdffonts, pdftoppm). Exit 0 only if every check passes.
"""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

EXPECTED_PAGES = 18
MIN_CHARS_PER_PAGE = 150
EXERCISES = 11  # five topics x exercises A and B, plus the final recording

# The five topics, in course order. Typographic quotes are normalised before matching.
TOPICS = [
    "Why do songs give us chills?",
    "Does creativity need rules?",
    "Why remember some moments and forget others?",
    "Can a place change who we are?",
    "Is confidence something we have or practice?",
]

# Panda's preference: speak first, research afterward.
SPEAK_FIRST = "Speak first; research afterward if you wish."

# Sourced references that must survive in the printed PDF.
SOURCES = [
    "A Pattern Language",
    "doi.org/10.1186/s40410-017-0073-1",
    "Agarwal, Nunes & Blunt (2021)",
    "doi.org/10.1007/s10648-021-09595-9",
    "podcast script templates",
    "solo podcast templates",
    "Fundamentals of Game Design",
    "solo outline template",
]

# Poppler 24.02 prints this for a valid `/MarkInfo << /Suspects false >>` (see README).
# It is the only stderr line tolerated; anything else is a failure.
KNOWN_POPPLER_WARNINGS = {"Syntax Error: Suspects object is wrong type (boolean)"}

failures = []


def check(ok, label, detail=""):
    print(("PASS " if ok else "FAIL ") + label + (f" -- {detail}" if detail and not ok else ""))
    if not ok:
        failures.append(label)


def run(cmd):
    """Run a poppler tool; fail on non-zero exit or unexpected stderr, return stdout."""
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    stderr = [ln.strip() for ln in r.stderr.splitlines() if ln.strip()]
    known = [ln for ln in stderr if ln in KNOWN_POPPLER_WARNINGS]
    unknown = [ln for ln in stderr if ln not in KNOWN_POPPLER_WARNINGS]
    for ln in known:
        print(f"NOTE {cmd[0]}: known poppler false positive: {ln}")
    check(r.returncode == 0, f"{cmd[0]} exits 0", r.stderr)
    check(not unknown, f"{cmd[0]} emits no unexpected warnings", "; ".join(unknown))
    return r.stdout


def norm(s):
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", s)


def main(pdf):
    pdf = str(pdf)
    info = run(["pdfinfo", pdf])
    m = re.search(r"^Pages:\s+(\d+)", info, re.M)
    pages = int(m.group(1)) if m else -1
    check(pages == EXPECTED_PAGES, f"page count == {EXPECTED_PAGES}", f"got {pages}")
    check("takumi" in info.lower(), "Producer is Takumi")
    check(bool(re.search(r"^Title:\s+Panda\S+s Guided Podcast Course$", info, re.M)), "document Title is set")
    check(b"/Outlines" in Path(pdf).read_bytes(), "PDF has bookmarks (outline)")

    fonts = run(["pdffonts", pdf]).splitlines()[2:]
    check(bool(fonts), "fonts present")
    check(all(re.search(r"\byes\s+(yes|no)\s+(yes|no)\s+\d+\s+\d+\s*$", ln) for ln in fonts),
          "all fonts embedded", "; ".join(fonts))

    text = run(["pdftotext", "-enc", "UTF-8", pdf, "-"])
    page_texts = [norm(p) for p in text.split("\f")][:pages]
    check(len(page_texts) == pages, "text extracted for every page")
    thin = [i + 1 for i, p in enumerate(page_texts) if len(p) < MIN_CHARS_PER_PAGE]
    check(not thin, f"every page has >= {MIN_CHARS_PER_PAGE} extractable chars", f"thin pages: {thin}")

    # Five topics: each is the heading of its own MODULE nn / LESSON page, in order.
    lesson_pages = []
    for n, topic in enumerate(TOPICS, 1):
        marker = f"MODULE {n:02} / LESSON"
        hits = [i for i, p in enumerate(page_texts) if marker in p and topic in p]
        check(len(hits) == 1, f"topic {n} on its lesson page: {topic}", f"hits={hits}")
        lesson_pages.append(hits[0] if hits else -1)
    check(lesson_pages == sorted(set(lesson_pages)) and -1 not in lesson_pages,
          "five topics appear in order across pages", f"pages={lesson_pages}")
    full = " ".join(page_texts)
    first = [full.find(t) for t in TOPICS]
    check(first == sorted(first) and -1 not in first, "topic first-occurrence offsets ascend", str(first))

    # Ten topic exercises (A and B per topic) plus the final recording: each is a full five-part block.
    for part in ("GOAL", "EXAMPLE", "TRY IT", "LISTEN BACK", "RETRY"):
        n = len(re.findall(rf"\b{part}\b", full))
        check(n == EXERCISES, f"{EXERCISES} '{part}' sections", f"got {n}")
    n = len(re.findall(r"Did the words sound like me\?", full))
    check(n == EXERCISES, f"{EXERCISES} 'Did the words sound like me?' questions", f"got {n}")
    for n, topic in enumerate(TOPICS, 1):
        a = [i for i, p in enumerate(page_texts) if f"MODULE {n:02} / LESSON" in p and "EXERCISE A" in p]
        b = [i for i, p in enumerate(page_texts) if f"MODULE {n:02} / EXERCISE B" in p]
        check(len(a) == 1 and len(b) == 1, f"module {n} has exercise A and exercise B pages", f"a={a} b={b}")

    check(SPEAK_FIRST in full, "speak-first, research-afterward preference present")
    # Speaking happens before research in the method: preference stated on the method page.
    check(any("THE METHOD" in p and SPEAK_FIRST in p for p in page_texts), "preference sits on the method page")

    for s in SOURCES:
        check(s in full, f"source present: {s}")

    with tempfile.TemporaryDirectory() as d:
        run(["pdftoppm", "-r", "30", "-png", pdf, str(Path(d) / "p")])
        rendered = len(list(Path(d).glob("p-*.png")))
        check(rendered == pages, "every page renders", f"rendered {rendered}/{pages}")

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
