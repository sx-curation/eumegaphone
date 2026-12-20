---
name: branded-deck
description: Build on-brand strategy and campaign presentation decks (.pptx) from the project's branded PowerPoint template, choosing a mix of the template's own layouts to fit the story and matching its colours, fonts, spacing and style exactly. Use this whenever the user asks for a deck, slides, presentation, pitch, proposal, strategy deck, campaign plan, launch plan, QBR, marketing review or "turn this into slides" for this project, even if they don't mention the template or branding. Extends the official pptx skill.
---

# Branded deck builder

Builds new decks by **selecting and refilling slides of the branded
template**, not by drawing slides from scratch. The template's art, footer,
colour usage and type scale carry over automatically; your job is the story,
the layout choice for each beat, and content that fits each slot.

This skill defines the workflow only. Everything brand-specific is read at
runtime:

| What | Where |
|---|---|
| Template deck (source of all slides) | `assets/deck_template.pptx` |
| Layouts, their slots, capacities, what not to use | `references/layout_catalog.md` |
| Colours, fonts, sizes, spacing (machine-readable) | `references/brand_tokens.json` |
| Full design audit (the why behind the tokens) | `references/template_analysis.md` (read when a judgement call isn't covered above) |
| Native shape XML for composed slides | `references/shape_snippets.md` (only when using the blank canvas) |
| Brand voice, positioning, audience, products | the project's context folder (e.g. `_context/`) |

If the project keeps a newer template or analysis elsewhere (e.g.
`_templates/`), prefer the project copy and tell the user the bundled one is
stale.

## Step 0: Load the foundations

1. Invoke the official **pptx** skill (listed as `pptx`,
   `anthropic-skills:pptx` or `document-skills:pptx`). Note the base
   directory it prints: its `scripts/` folder is `PPTX_SCRIPTS` below. Its
   rules on XML editing, validation and QA apply here too.
2. Read the project's brand voice/context files. All slide copy follows them.
   If the context folder is empty, say so once and write in a clear,
   confident, plain register.
3. Read `references/layout_catalog.md` and `references/brand_tokens.json`.

Dependencies: `pip install defusedxml lxml python-pptx pillow "markitdown[pptx]"`
if imports fail.

## Step 1: Shape the story before touching slides

Work out the audience, the decision or action the deck should drive, and the
chapters. If the user gave only a topic, draft a sensible storyline and state
your assumptions rather than stalling. Ask only if a missing fact would change
the whole deck (e.g. which campaign, which market).

Write a slide-by-slide outline: **one message per slide**, written as the
takeaway ("Short video drives 3× the store visits of image posts"), not a
topic label ("Channel performance"). Titles carry the argument; body copy
supports it.

Don't invent data. Use the user's numbers. Where a slide needs a figure you
don't have, write a clearly marked placeholder like `[XX%]` and list every
placeholder in your final message.

## Step 2: Map each beat to a layout

Use the "Choosing layouts for a story" table in the catalog. Rules of thumb:

- Open with the cover layout; close with the closing layout.
- Mark chapters with the divider layout (big moments) or the section pill
  (lighter).
- Vary the layouts: no layout three times in a row, and every content slide
  has a visual element (chart, stats, images, shapes), not just text.
- Check each slot's capacity against your copy *now*. If content doesn't
  fit, split the slide or choose another layout; don't plan to shrink text
  below the body size.
- Use only what the catalog allows. The "Do not use" slides carry stale
  baked-in text, third-party material or a different visual system.

Write `plan.json` in a scratch/work directory (never inside the skill or
the project's template folders):

```json
{"slides": [
  {"source": 21, "purpose": "cover"},
  {"source": 4,  "purpose": "agenda"},
  {"source": 21, "purpose": "divider: 01 Market"},
  {"source": 9,  "purpose": "market by the numbers"},
  {"source": "slideLayout12.xml", "purpose": "three strategic pillars"},
  {"source": 20, "purpose": "close"}
]}
```

## Step 3: Build the skeleton

```bash
python <skill>/scripts/build_deck.py build --template <skill>/assets/deck_template.pptx \
  --plan plan.json --workdir work --pptx-scripts "$PPTX_SCRIPTS"
```

This unpacks the template, keeps the planned slides in order, duplicates
repeats (with independent chart copies), removes everything else, and prints
which `ppt/slides/slideN.xml` is at each position. Then list the slots:

```bash
python <skill>/scripts/inspect_slides.py work          # every slide, in deck order
```

## Step 4: Fill the slots

Put all text, table, image and delete edits in one `edits.json` and apply it
with the brand fonts:

```bash
python <skill>/scripts/fill_slots.py work edits.json --tokens <skill>/references/brand_tokens.json
```

See the docstring at the top of `scripts/fill_slots.py` for every operation
(text, run-level emphasis, table, image swap, add image, delete, move/resize).
Key points:

- **Replace or delete every piece of template content** on a slide you use:
  text, screenshots, third-party logos, photos. Leftover template content is
  the most common and most embarrassing defect. The catalog lists which
  pictures are third-party.
- Keep the brand chrome as it is: footer group, logos, cover/closing art and
  decorative shapes.
- Mirror each text box's paragraph structure (inspect shows `(empty)` spacer
  paragraphs; include `""` for them) so each line inherits the right style.
- Pass `"size"` only when the catalog says to (long or Latin titles, dense
  tables). Otherwise the template's size is the brand size.
- Colours in edits come from `brand_tokens.json` → `colors`. Never use
  colours outside it.
- For the blank canvas (`slideLayout12.xml`), write native shapes into the
  slide XML from `references/shape_snippets.md`, using the tokens and the
  composition recipes there.

Pack, then set chart data (charts are edited in the packed file):

```bash
python <skill>/scripts/build_deck.py pack --workdir work --out <output>.pptx
python <skill>/scripts/chart_data.py <output>.pptx charts.json   # only if the deck has charts
```

Always pass `"colors"` (the token `chart_series`) for every chart; the
template's charts are off-brand until recoloured.

Speaker notes: the build blanks the template's notes and alt text (both hold
old content). If the deck will be presented, write talking points per slide:

```bash
python <skill>/scripts/notes.py <output>.pptx notes.json    # {"1": "text", "4": "text"}
```

Save the deck where the project keeps finished presentations (check the
project's conventions, e.g. a `presentations/` folder), with a descriptive
filename.

## Step 5: QA (required)

1. **Validate:** `python "$PPTX_SCRIPTS/office/validate.py" <output>.pptx --original <skill>/assets/deck_template.pptx`
2. **Leftover-content check:** run `markitdown <output>.pptx` (redirect to a
   UTF-8 file on Windows), and compare it against your copy. Any text you
   didn't write is template residue. Fix it. Expected, and fine: the footer
   tagline and other text inside brand chrome, and picture *shape names*
   shown as image labels. Everything else in the template's language should
   be gone when the deck is in another language.
3. **Render and look:**
   `python <skill>/scripts/render.py <output>.pptx renders --pptx-scripts "$PPTX_SCRIPTS"`,
   then view every PNG. Check for: text overflowing its box or wrapping
   badly; text colliding with the footer or art; leftover template images;
   empty regions where you deleted something; off-palette colours; the same
   layout repeated back to back.
4. Fix, re-pack, re-render only what changed. One or two rounds is normal.

## Step 6: Report

Tell the user where the deck is saved, list its slides (position → layout →
message) in a compact table, and list any `[placeholders]` or images they
need to supply. Mention assumptions you made about the storyline.

## When the template changes

The catalog and tokens describe one specific template. If the user swaps in
a new template, re-derive `layout_catalog.md` and `brand_tokens.json` from it
(inspect_slides.py plus a visual render) before building decks, and replace
`template_analysis.md` with a fresh audit.
