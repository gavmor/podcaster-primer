# podcaster-primer

Panda's solo podcast workbook: five topics, each with two exercises, a feedback-and-retry loop, an independent final assessment, and a sourced reading list. Panda speaks first and researches afterward; the method page says so, and CI checks that it still does.

Every push to `main` builds the PDF with [Takumi](https://github.com/kane50613/takumi), checks it, and publishes it as a GitHub Release asset. Get the latest PDF from the [Releases page](../../releases/latest).

## Source of truth

- `src/build_html.py` is the only source of the workbook's content and styling. It writes `build/workbook.html` (the full 18-page workbook) and `build/pocketmod.html` (a condensed 8-page pocket card, 2.75in x 4.25in per page, one `<div class="page">` per logical page in reading order 1-8).
- `build/` is generated and git-ignored. Do not commit HTML or PDFs.
- `reference/visual-reference-v2.pdf` is a frozen snapshot of the approved layout, kept for human comparison only. Nothing builds it and nothing reads it. At the time of the import, all 18 pages of the build matched it pixel-for-pixel at 50 dpi.

## Build locally

Requirements: Node >= 18, Python 3, `poppler-utils` (`pdfinfo`, `pdftotext`, `pdffonts`, `pdftoppm`) for the checks, and `pypdf` (pinned in `tools/requirements.txt`) to impose the pocket card and to check its type size. Every other check uses only the standard library. `tools/py.sh` uses `pypdf` if Python can import it, otherwise runs it through `uv`; with neither, `pip install -r tools/requirements.txt` in a venv.

```
npm ci            # installs @takumi-rs/cli exactly as pinned in package-lock.json (0.3.1)
npm run build     # writes build/podcaster-primer.pdf (18 pages) and build/podcaster-primer-pocketmod.pdf (1 sheet)
npm run check     # every check below
```

`npm run build` is `html` (both HTML files), `pdf` (the workbook), then `pdf:pocketmod` (render the 8 pocket pages at 2.75in x 4.25in to `build/pocketmod-pages.pdf`, then impose them onto one letter-landscape sheet). The build is byte-deterministic: two builds with the same inputs gave the same SHA-256. Takumi renders with its built-in Geist font, so no system fonts are involved.

## Print and fold the pocket card

Two PDFs come out of every build (and every release):

- `podcaster-primer-<sha12>.pdf` is the **full, detailed 18-page workbook**: all exercises, the method, the assessment and the sources. Print or read this one for the whole course.
- `podcaster-primer-pocketmod-<sha12>.pdf` is the **condensed pocket card**: one letter sheet that folds into an 8-page booklet. It drops the second exercise of each topic, the assessment and the sources; the workbook keeps them.

Print the pocket card with these settings:

- Single-sided (not duplex). Everything is on one side of one sheet.
- Paper: US Letter, orientation Landscape.
- Scale: 100% / "Actual size". Do **not** choose "Fit to page" or "Shrink to printable area", and set margins to "None" or "Default" with scaling off. Scaling moves the folds; a printer that cannot print to the edge is fine, because the page content sits inside each panel.

Fold and cut:

1. Put the sheet in front of you in landscape. The top row of panels is upside down. This is correct.
2. Crease the sheet into eight equal panels: fold it in half top edge to bottom edge and unfold; fold it in half left to right and unfold; then fold each side in half again and unfold.
3. Cut **one slit** along the horizontal centre crease, through the two middle panels only (from the first vertical crease to the third). Leave the outer panels attached.
4. Fold the sheet in half top edge to bottom edge, so the slit sits on the fold. Hold the two ends and push them together so the slit opens into a diamond.
5. Keep pushing until the four panels on each side meet, then flatten the pages to one side to form a booklet. The cover ("page 1") is on the front and the pages read 1 to 8 in order, all upright.

If the pages come out out of order or upside down, check that the print was single-sided and not scaled, and that the paper was landscape.

## What CI checks for the pocket card

- `tools/check_pocketmod_pages.py build/pocketmod-pages.pdf` (before imposition): eight pages at 198 x 306 pt, in order, content intact. See the section below.
- `tools/check_pocketmod_legibility.py build/pocketmod-pages.pdf` (before imposition): the type is still big enough to read on paper. See the section below.
- `tools/check_pocketmod_sheet.py build/podcaster-primer-pocketmod.pdf build/podcaster-primer.pdf`: the pocket PDF is exactly 1 page at 792 x 612 pt (letter landscape, 1pt tolerance); the workbook is still 18 pages; each of the eight cells holds the page the layout says (read from the "PAGE n OF 8" folio), and no word extends outside its cell.
- `tools/verify_pocketmod.py build/pocketmod-pages.pdf build/podcaster-primer-pocketmod.pdf`: pixel comparison of every cell with its source page, including rotation.

## What CI checks (`tools/check_pdf.py`)

- exactly 18 pages, Takumi producer, document title, bookmarks
- all fonts embedded, every page renders, every page has extractable text
- the five topics each head their own `MODULE nn / LESSON` page, in order
- five exercise A and five exercise B prompts
- the speak-first, research-afterward preference on the method page
- the source citations and DOIs
- no unexpected poppler warnings

If you change the page count or a topic title on purpose, update the constants at the top of `tools/check_pdf.py`.

## Checking the pocket card's pages (`tools/check_pocketmod_pages.py`)

`tools/check_pocketmod_pages.py` checks the eight logical pocket-card pages *before* imposition. Render them first, then check:

```
npx takumi pdf build/pocketmod.html --deny-warnings \
  --title "Panda's Podcast Pocket Card" -o build/pocketmod-pages.pdf
python3 tools/check_pocketmod_pages.py build/pocketmod-pages.pdf
```

It verifies eight pages at 198 x 306 pt, reading order 1-8 (each page names its own number in its folio), the five topics on pages 3-7 with Goal / Example / Try it / Listen back / Retry in order, the words defined on page 2, and -- by decoding the rendered PNGs -- that ink on every page stays at least 0.07in inside each edge, so nothing is cut off.

## Checking the pocket card is readable (`tools/check_pocketmod_legibility.py`)

Everything above answers "does it fit and is it imposed right". Nothing above answers "can Panda read it". A card whose body type was shrunk to 4pt passes every other check: it fits, it is not clipped, and the cells are in the right places. It is simply unreadable. So the type size is checked on its own:

```
tools/py.sh tools/check_pocketmod_legibility.py build/pocketmod-pages.pdf
```

It reads the real text sizes out of the PDF content stream and multiplies them by the imposition scale, so it reports the size that lands on paper rather than the size in the CSS, and fails if anything prints below 6.5pt (`--min-pt` to change it). The card currently sets body text at 7.05pt and its smallest labels and folios at 6.6pt, at an imposition scale of exactly 1.0 -- the 2.75in x 4.25in source pages tile the letter-landscape sheet with no shrinking.

It needs `pypdf`, so run it through `tools/py.sh`. It makes no assumption about how many pages the card has, so it works for a per-lesson card too.

## Releases

`.github/workflows/build-release.yml` runs on `push` to `main` only.

- Tag and release: `build-<first 12 chars of the commit SHA>`, created at that exact commit. Assets: `podcaster-primer-<sha12>.pdf` (full workbook), `podcaster-primer-pocketmod-<sha12>.pdf` (pocket card), plus `SHA256SUMS` covering both. The release notes link the commit and the workflow run.
- No release loop: the workflow never pushes commits. Releases and tags are created with the default `GITHUB_TOKEN`, and events caused by that token do not start workflow runs. The trigger is branches only, not tags or releases.
- Re-running a workflow for a commit replaces that release's assets instead of failing.
- Least privilege: the build job has read-only permissions; only the release job has `contents: write`. Actions are pinned to commit SHAs.

## The poppler warning: `Suspects object is wrong type (boolean)`

Takumi's PDFs print this when read by poppler 24.02 (`pdfinfo`, Ubuntu 24.04). The PDF is not malformed. Findings:

- The catalog contains `/MarkInfo << /Marked true /Suspects false >>`. `/Suspects` is an optional boolean in the PDF spec (ISO 32000), so `false` is valid.
- Same-length byte patches of the file: `/Suspects true` gives no warning, and renaming the key gives no warning. Only `false` warns.
- Poppler 24.02's `Catalog::getMarkInfo` reads `if (value.isBool() && value.getBool()) {...} else if (!value.isNull()) error("... wrong type ...")`. A boolean `false` falls into the error branch, and the message then names the type as `boolean`. That is a bug in poppler. Current poppler master checks `isBool()` first and then `getBool()`, so it no longer warns.
- Takumi can't avoid it from the command line: it always writes `/Suspects false`.

So the PDF is valid and poppler 24.02 reports a false positive. The checker prints it as a `NOTE` and tolerates exactly that one line; any other stderr from a poppler tool fails the check. Once CI runs a poppler with the fix, the allow-list entry can be removed.

I haven't validated the file with a second, independent PDF validator such as qpdf or veraPDF. Poppler is the only parser used.
