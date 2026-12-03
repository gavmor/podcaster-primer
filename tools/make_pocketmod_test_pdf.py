#!/usr/bin/env python3
"""Write build/pocketmod-test.html: 8 numbered 2.75in x 4.25in pages.

Each page carries a huge digit, a dark bar across the TOP of the panel and a
marker in the BOTTOM-RIGHT corner, so that both the page number and the
rotation of every panel can be read off an imposed sheet.

Render it with the same engine the workbook uses:

    python3 tools/make_pocketmod_test_pdf.py
    npx takumi pdf build/pocketmod-test.html -o build/pocketmod-test.pdf
"""

from pathlib import Path

BUILD = Path(__file__).resolve().parent.parent / "build"

CSS = """
@page{size:2.75in 4.25in;margin:0}
*{box-sizing:border-box}
body{margin:0;font-family:Geist,sans-serif;color:#19283a}
section{width:2.75in;height:4.25in;position:relative;border:2px solid #19283a;
        break-after:page;display:flex;align-items:center;justify-content:center}
section:last-child{break-after:auto}
.top{position:absolute;top:0;left:0;right:0;height:.42in;background:#19283a;
     color:white;font-size:17px;font-weight:700;letter-spacing:2px;
     display:flex;align-items:center;justify-content:center}
.num{font-size:150px;font-weight:700;line-height:1}
.br{position:absolute;right:.1in;bottom:.06in;font-size:15px;font-weight:700}
"""


def main() -> None:
    BUILD.mkdir(exist_ok=True)
    sections = "".join(
        f'<section><div class="top">TOP {n}</div>'
        f'<div class="num">{n}</div>'
        f'<div class="br">{n}br</div></section>'
        for n in range(1, 9)
    )
    html = (
        "<!doctype html><html><head><meta charset=\"utf-8\">"
        f"<style>{CSS}</style></head><body>{sections}</body></html>"
    )
    out = BUILD / "pocketmod-test.html"
    out.write_text(html, encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
