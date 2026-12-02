---
name: documentation-writer
description: Write, review, classify, and restructure technical documentation using the Diátaxis framework (tutorials, how-to guides, reference, explanation). Use this skill whenever the user asks to write or improve docs of any kind — READMEs, getting-started guides, tutorials, how-tos, API/CLI/config reference, architecture or concept pages, docs sites, docstrings-to-docs, onboarding guides — or to audit, reorganize, or critique existing documentation, decide "where this page should go", split a muddled page, or set up a docs structure. Trigger even if the user never says "Diátaxis" or "documentation framework"; any request to produce or fix prose meant to help people use a product counts.
---

# Documentation writer (Diátaxis)

Documentation serves four distinct user needs. Each need gets its own kind of document, written in its own way. Most bad docs are not badly *written* — they mix needs, so every reader gets something they didn't come for. Your job is to keep each piece of writing serving exactly one need, and to link across instead of blending.

## The compass

Ask two questions about the reader (or about the text in front of you):

| Content informs… | …and serves the reader's… | → Kind | Reader's question |
|---|---|---|---|
| action (doing) | acquisition (study) | **Tutorial** | "Can you teach me to…?" |
| action (doing) | application (work) | **How-to guide** | "How do I…?" |
| cognition (knowing) | application (work) | **Reference** | "What is…?" |
| cognition (knowing) | acquisition (study) | **Explanation** | "Why…?" |

Apply it at any scale — a whole docs site, a page, a paragraph, a sentence. When intuition gives a quick answer but something still feels off, run the compass anyway; intuition is often wrong between neighbours (tutorial ↔ how-to, reference ↔ explanation).

## Writing a new document

1. **Pin the need.** Who is reading, and are they studying or working? What would they type into a search box? If the request is ambiguous ("write docs for X"), infer from context: a newcomer-facing README section is usually a tutorial or quickstart; "document the flags" is reference; "why did we pick Postgres" is explanation. If the material genuinely spans several needs, produce several documents (or clearly separated sections) and cross-link them.
2. **Read the matching reference file** before drafting (see table below). They are short and contain the craft detail — language patterns, anti-patterns, worked analogies.
3. **Gather the facts from the source of truth.** Read the code, CLI `--help`, config schemas, existing docs. Accuracy and completeness ("functional quality") are not something Diátaxis gives you — they come from checking the thing being documented. Never invent flags, outputs, or defaults; if you can run a command to capture real output, do.
4. **Draft in the mode's voice** (cheat sheet below).
5. **Run the blur check** on your draft: for each paragraph, ask the compass questions. Anything that belongs to another kind gets cut to a one-line pointer ("See *Configuration reference* for all options") — or, if it doesn't exist yet, mention to the user that it's a candidate for its own page.

### Cheat sheet

**Tutorial — a lesson.** The reader learns by doing; you are responsible for their success.
- Open with what they'll build ("In this tutorial we will create…"), not "you will learn…".
- Concrete, single path. No options, alternatives, or "you could also". Pick one way.
- Every step yields a visible result; tell them what to expect ("The output should look something like…") and what they should notice.
- First-person plural ("we", "let's"); explicit imperatives ("Now run…").
- Minimal explanation — one clause at most, then link out. Resist teaching by telling.
- It must work every time. Prefer steps you've actually verified; flag likely failure signs.
- End by naming what they accomplished.

**How-to guide — a recipe.** A competent user has a real goal; get them there.
- Title: "How to <achieve goal>" — goal from the user's world, not "Using the X button".
- Brief statement of the problem/scope, any prerequisites, then a sequence of actions.
- Conditional imperatives: "If you need X, do Y." Allow forks for real-world variation.
- No teaching, no background, no exhaustive option lists — link to reference/explanation.
- Start and end at sensible points; the reader joins it to their own work.

**Reference — the map / the label on the packet.** Austere, authoritative description.
- Structure mirrors the structure of the thing (module → class → method; command → subcommand → flag).
- Consistent repeated format per entry (name, type, default, description, example).
- State facts, list options, give warnings ("Must not be used with…"). No instructions on achieving goals, no opinions, no history.
- Short usage examples are fine — they illustrate without instructing.

**Explanation — discussion "about" a topic.** For reflection, away from the keyboard.
- Title should accept an implicit "About…" ("About connection pooling", "Why we use event sourcing").
- Give context: design decisions, history, constraints, trade-offs, alternatives, opinion where warranted.
- Make connections to other concepts. Bound the topic with a real or imagined *why* question.
- No step-by-step instructions, no exhaustive parameter tables — link to them.

## Auditing or restructuring existing docs

1. **Read what's there** (the page, the folder, the site's nav).
2. **Classify at the right grain.** For each page — and for sections/paragraphs within mixed pages — label which kind it is *trying* to be and which kinds it actually contains. Common blurs:
   - Tutorial ↔ how-to: "Getting started" that's really a list of tasks for experts, or a how-to that stops to teach basics.
   - Reference ↔ explanation: API pages with essays on design rationale; concept pages with full option tables.
   - Explanation leaking into tutorials (long "why" digressions mid-lesson).
   - How-tos defined by the machinery ("Using the Settings page") instead of the user's goal.
3. **Report concisely**, e.g.:

   | Page / section | Intended kind | Actually contains | Problem | Suggested change |
   |---|---|---|---|---|

4. **Recommend (or make) small, concrete improvements** — move this paragraph to a new explanation page, retitle this how-to, strip options out of the tutorial into reference. Diátaxis favours iterative improvement: each change should leave the docs better and publishable on its own. Big-bang rewrites are rarely needed.
5. **Let structure emerge.** Don't create empty `tutorials/ how-to/ reference/ explanation/` folders and pour content in. Reorganize top-level navigation only when the content you've cleaned up clearly demands it. If the user explicitly asks for a full restructure, propose the target structure with every existing page mapped into it — no empty placeholders.

When asked to rewrite a muddled page, the usual output is: the page rewritten in its primary mode, plus the extracted material as separate drafts (or a list of where each extracted piece should go), with cross-links.

## Reference files

Read the one(s) relevant to the task; you rarely need all of them. They are the Diátaxis source texts (reStructuredText; ignore Sphinx directives like `.. image::`).

| File | Read when |
|---|---|
| `references/tutorials.rst` | Writing or reviewing a tutorial / quickstart / getting-started |
| `references/how-to-guides.rst` | Writing or reviewing task/goal-oriented guides, troubleshooting |
| `references/reference.rst` | Writing API, CLI, config, schema, or error-code reference |
| `references/explanation.rst` | Writing concept, architecture, background, design-rationale pages |
| `references/tutorials-how-to.rst` | Unsure whether something is a tutorial or a how-to |
| `references/reference-explanation.rst` | Unsure whether something is reference or explanation |
| `references/compass.rst`, `references/map.rst` | Classifying content; explaining the framework to a user; blur patterns |
| `references/how-to-use-diataxis.rst` | Planning an audit, restructure, or ongoing docs work |
| `references/quality.rst` | Critiquing docs quality; functional vs deep quality |
| `references/foundations.rst` | The user wants the theory of *why* there are four kinds |

## Attribution

Reference texts are from *Diátaxis* by Daniele Procida (https://diataxis.fr), licensed CC BY-SA 4.0 (`references/LICENSE.rst`). If you quote them at length in user-facing output, attribute them.
