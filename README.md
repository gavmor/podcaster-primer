# podcaster-primer

Panda's solo podcast workbook: five topics, each with two exercises, a feedback-and-retry loop, an independent final assessment, and a sourced reading list. Panda speaks first and researches afterward; the method page says so, and CI checks that it still does.

Every push to `main` builds the PDF with [Takumi](https://github.com/kane50613/takumi), checks it, and publishes it as a GitHub Release asset. Get the latest PDF from the [Releases page](../../releases/latest).

## Source of truth

- `src/build_html.py` is the only source of the workbook's content and styling. It writes `build/workbook.html` (the full 18-page workbook) and `build/pocketmod.html` (a condensed 8-page pocket card, 2.75in x 4.25in per page, one `<div class="page">` per logical page in reading order 1-8).
- `build/` is generated and git-ignored. Do not commit HTML or PDFs.
- `reference/visual-reference-v2.pdf` is a frozen snapshot of the approved layout, kept for human comparison only. Nothing builds it and nothing reads it. At the time of the import, all 18 pages of the build matched it pixel-for-pixel at 50 dpi.

## Build locally

Requirements: Node >= 18, Python 3 (standard library only), and `poppler-utils` (`pdfinfo`, `pdftotext`, `pdffonts`, `pdftoppm`) for the checks.

```
npm ci            # installs @takumi-rs/cli exactly as pinned in package-lock.json (0.3.1)
npm run build     # src/build_html.py -> build/workbook.html -> build/podcaster-primer.pdf
npm run check     # tools/check_pdf.py build/podcaster-primer.pdf
```

The build is byte-deterministic: two builds with the same inputs gave the same SHA-256. Takumi renders with its built-in Geist font, so no system fonts are involved.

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

## Releases

`.github/workflows/build-release.yml` runs on `push` to `main` only.

- Tag and release: `build-<first 12 chars of the commit SHA>`, created at that exact commit. Asset: `podcaster-primer-<sha12>.pdf`, plus `SHA256SUMS`. The release notes link the commit and the workflow run.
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
