# Pocket card: content spec

The pocket card is a condensed version of the 18-page workbook, written to
`build/pocketmod.html` by `src/build_html.py`. Eight logical pages, each one
`<div class="page">` of exactly 2.75in x 4.25in, emitted in reading order 1-8.
Imposing those eight pages onto one folded letter sheet happens elsewhere.

## Why one eight-page card, not several

Option (a), a single pocketmod, was chosen. The eight pages hold all five
practice cards plus the three pages those cards need to work on their own: how
to use the card, the words, and the two checklists. A second sheet would split
the five topics across two sheets, so she would have to carry both to practise,
and each sheet would have to repeat the words page. Everything fits with at
least 0.18in of vertical slack per page (measured, see "Fit" below), so a
second sheet buys nothing.

## Page map

| Page | Content |
| --- | --- |
| 1 | Cover, what you will do, six how-to-use steps, the practice-not-a-script note, contents of pages 3-8 |
| 2 | Nine words, each with one plain meaning; note explaining the capitalised move names |
| 3 | Topic 1 — Why do songs give us chills? (OPEN DOOR · FIND A THREAD) |
| 4 | Topic 2 — Does creativity need rules? (MOMENT · NAME THE TURN) |
| 5 | Topic 3 — Why remember some moments? (FIND A THREAD · STAY WITH IT) |
| 6 | Topic 4 — Can a place change who we are? (NAME THE TURN · STAY WITH IT) |
| 7 | Topic 5 — Is confidence a thing we practise? (FIND A LANDING · OPEN DOOR) |
| 8 | Rules for Listen back (3 rules); Before you publish (5 yes/no checks); pointer to the full workbook |

Every page 3-7 card keeps the workbook's five parts, in the workbook's order:
**Goal**, **Example**, **Try it** (numbered checkbox steps), **Listen back**
(yes/no checkboxes, including the workbook's "Did the words sound like me?"),
**Retry**.

## What was condensed, and what was cut

Kept, in condensed form:

- All five topics, in course order, with the workbook's move names.
- The five-part exercise format on every card.
- The "Did the words sound like me?" check on every card.
- The rules for Listen back, and the Before-you-publish checklist (page 8).
- "Speak first; research afterward" (page 8).
- The practice-not-a-script note (page 1).

Cut or merged:

- **One exercise per topic instead of two.** The workbook has exercise A and
  exercise B for each topic (ten in total). Each pocket card merges the two
  into one recording that practises both moves of that topic. Worked examples
  and steps were shortened to the shortest wording that still names the move.
- **The standalone "Six moves" page.** The move names ride on each card's GOAL
  label (`GOAL · OPEN DOOR · FIND A THREAD`) instead, and the card title says
  in plain English what the move is. Page 2 notes that the capitalised names
  come from the full workbook and are not needed to use the card.
- **The method page.** Its five-part explanation is replaced by the six
  how-to-use steps on page 1; its Listen-back rules moved to page 8.
- **The final recording page** (a new question with no card).
- **The optional assessment table.**
- **The sources page** (A Pattern Language, Agarwal et al., the podcast outline
  templates, Fundamentals of Game Design). Links are of no use on a folded
  card; page 8 points back to the full workbook, which still carries them.
- **Four glossary words**: "Move", "Thread", "Opening" and "Prompt" are not
  used in the pocket copy, so they are not defined. Two entries were added
  because the cards use them directly: "Signal word" and "Open question".
  Nine words remain (Recording, Listener, Detail, Thought, Landing, Signal
  word, Turn, Open question, Retry) against the workbook's eleven.
- **Writing space.** The workbook's ruled lines ("Notes or a phrase I want to
  keep") do not appear: there is no room, and the card is meant to be read
  while recording, not written on apart from the checkboxes.

Nothing was invented. Every sentence is a shortened form of workbook copy, or a
navigation line (contents, folios) about this card itself.

## Print constraints met

- Page size exactly 2.75in x 4.25in (198 x 306 pt), confirmed with `pdfinfo`.
- Body text 9.4 CSS px = 7.05 pt. The smallest text (labels, folios) is 8.8 px
  = 6.6 pt. Takumi renders at exactly 96 CSS px per inch, verified by measuring
  a known-width box in a rendered PNG.
- Checkboxes are 14 x 14 CSS px = 0.146in (3.7mm) squares drawn with a border,
  not a font glyph and not a form field, so they print and can be ticked.
- Every line of copy was shortened until it fits on one line where possible, so
  no step or check wraps awkwardly in a 2.51in-wide column.

## Fit

`tools/check_pocketmod_pages.py` fails if any page's ink comes within 0.07in of
an edge, and if any page's folio is missing (the folio is last in each page's
flex column, so overflow would clip it away). Measured slack below the last
line of each page, at the time of writing: page 1 0.21in, page 2 0.22in,
pages 3, 4 and 7 0.18in, page 5 0.36in, page 6 0.20in, page 8 0.38in.

## Per-lesson pocketmods (option b, built as well as option a)

Both options ship. Besides the combined card above, `src/build_html.py` writes
`build/pocketmod-lesson-1.html` to `-5.html`: one self-contained eight-page card
per lesson. Every lesson fits eight pages; nothing in the lessons was cut.

| Page | Content |
| --- | --- |
| 1 | Cover (the topic), what you will do, seven how-to-use steps, practice-not-a-script note. Uses no glossary word. |
| 2 | The words this lesson uses (7 or 8, defined before use), then the lesson's two moves with one example each |
| 3 | Exercise A: Goal, Example, Try it (the workbook's text, word for word) |
| 4 | Exercise A: Listen back, Retry, rules for Listen back |
| 5 | Exercise B: Goal, Example, Try it |
| 6 | Exercise B: Listen back, Retry |
| 7 | Before you publish (5 yes/no checks), "speak first; research afterward" |
| 8 | Ruled notes: "Notes or a phrase I want to keep", "One thing I will try next" |

Shortened from the workbook: the glossary's examples (kept only for Detail and
for the moves, and for the moves cut to one short example), the six-moves page
(only the lesson's two moves are defined), the workbook's explanatory paragraph
on the publish page. Left out: the method page, final recording, assessment
table, sources (all remain in the 18-page workbook).

Words defined per lesson: L1 Recording, Listener, Thought, Detail, Move, Thread,
Opening, Retry. L2 Recording, Listener, Thought, Move, Signal word, Turn, Retry.
L3 Recording, Listener, Thought, Detail, Move, Thread, Retry. L4 Recording,
Listener, Thought, Detail, Move, Signal word, Turn, Retry. L5 Recording,
Listener, Thought, Move, Signal word, Landing, Open question, Retry.
`tools/check_pocketmod_lessons.py` fails if a lesson uses a glossary word that
its page 2 does not define, or uses one on page 1.

Same type sizes and checkbox size as the combined card (7.05pt body, 6.6pt
labels, 0.146in boxes); page 2 of lessons 4 and 5 is the tightest page.
