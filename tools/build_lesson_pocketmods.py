#!/usr/bin/env python3
"""Render and impose the five per-lesson pocketmods.

Usage: build_lesson_pocketmods.py            (needs pypdf: run it through tools/py.sh)

For each lesson n = 1..5 this renders build/pocketmod-lesson-n.html (eight pages of
2.75in x 4.25in, written by src/build_html.py) to build/pocketmod-lesson-n-pages.pdf with
Takumi, then imposes those eight pages onto one letter-landscape sheet,
build/podcaster-primer-pocketmod-lesson-n-<slug>.pdf, with tools/impose_pocketmod.py.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
SLUGS = ["chills", "rules", "memory", "place", "confidence"]


def sheet_name(n):
    return f"podcaster-primer-pocketmod-lesson-{n}-{SLUGS[n - 1]}.pdf"


def run(cmd):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run(cmd, cwd=ROOT).returncode


def main():
    for n in range(1, 6):
        pages = BUILD / f"pocketmod-lesson-{n}-pages.pdf"
        rc = run(["npx", "takumi", "pdf", str(BUILD / f"pocketmod-lesson-{n}.html"), "--deny-warnings",
                  "--title", f"Panda's Podcast Pocket Card: Lesson {n}", "-o", str(pages)])
        if rc:
            return rc
        rc = run([sys.executable, str(ROOT / "tools" / "impose_pocketmod.py"), str(pages),
                  str(BUILD / sheet_name(n))])
        if rc:
            return rc
    return 0


if __name__ == "__main__":
    sys.exit(main())
