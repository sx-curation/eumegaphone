# Layout catalog: `assets/deck_template.pptx`

Every layout that may be used in a new deck, keyed by **template slide
position** (the number you put in `plan.json`). Shape names are exact; pass
them to `fill_slots.py` as `"shape"`. Sizes are the template's own. When you
fill a slot, stay within its capacity or reduce the size as noted, and never
go below the body minimum in `brand_tokens.json`.

Capacities are given as CJK characters / Latin characters. Latin text is
roughly twice as many characters for the same width.

**Brand chrome, never edited:** the footer group at the bottom of footer
slides (bar, logo, diamond rule, tagline), logos baked into cover/closing
art, the closing slide's logo picture, and decorative shapes (arcs, dots,
rules, triangles). The footer tagline stays in the template's language even
in decks written in another language. That's the brand's own lockup.

## Contents
- [Choosing layouts for a story](#choosing-layouts-for-a-story)
- [L1 Cover / Section divider (21)](#l1-cover--section-divider--slide-21)
- [L2 Agenda table (4)](#l2-agenda-table--slide-4)
- [L3 Section pill (12)](#l3-section-pill--slide-12)
- [L4 Positioning hero (6)](#l4-positioning-hero--slide-6)
- [L5 Milestone arc (7)](#l5-milestone-arc--slide-7)
- [L6 Key stats + visual (9)](#l6-key-stats--visual--slide-9)
- [L7 Statement + logo wall (10)](#l7-statement--logo-wall--slide-10)
- [L8 Chart + commentary (13–16)](#l8-chart--commentary--slides-1316)
- [L9 Text insight (13 variant)](#l9-text-insight--slide-13-variant)
- [L10 Insight + four visuals (18)](#l10-insight--four-visuals--slide-18)
- [L11 Creative triptych (11)](#l11-creative-triptych--slide-11)
- [L12 Team / partner grid (2)](#l12-team--partner-grid--slide-2)
- [L13 Closing (20)](#l13-closing--slide-20)
- [L14 Blank branded canvas (slideLayout12.xml)](#l14-blank-branded-canvas--slidelayout12xml)
- [Do not use](#do-not-use)

---

## Choosing layouts for a story

| Story beat | Layout |
|---|---|
| Open the deck | L1 |
| What we'll cover | L2 |
| Start a chapter | L1 (big moment) or L3 (lighter, inside a chapter) |
| Who we are / the brand's promise | L4 (once per deck at most) |
| Track record, roadmap, campaign phases over time | L5 |
| Market sizing, results, KPIs, "by the numbers" | L6 |
| Social proof: clients, partners, channels | L7 |
| Evidence from data: benchmarks, trends, performance | L8 |
| Findings, recommendations, strategic pillars in prose | L9 |
| Creative examples, channel mockups, case visuals | L10 |
| Key visuals / posters / campaign creative | L11 |
| Team, speakers, partners with faces or logos | L12 |
| Close, sign-off, call to action | L13 |
| Anything the above can't hold (cards, process, comparison, 2×2) | L14 |

A typical strategy/campaign deck: L1 → L2 → (L1 or L3 → 2–4 content
layouts) × each chapter → L13. Rotate layouts; don't use the same one
three times in a row. Strategy decks lean on L6/L8/L9; campaign decks lean
on L5/L10/L11.

---

## L1 Cover / Section divider (slide 21)

Dark light-burst art, full-width primary band across the middle, brand logo
baked into the art above the band. Slides 60, 73 and 87 are identical copies.
Use 21 and let the build script duplicate it.

| Slot | Shape | Template | Capacity |
|---|---|---|---|
| Eyebrow (deck type, "Part 02", date, client) | `文本框 4` | 32 pt white, centred | ≤ 10 CJK / ~24 Latin |
| Title | `矩形 2` | 115 pt bold white, centred | ≤ 6 CJK at 115 pt |

- Longer or Latin titles: widen and re-centre both slots so the pair sits
  in the middle of the band:
  - eyebrow `{"x": 0.67, "w": 12.0, "y": 2.75, "align": "ctr"}`
  - title `{"size": 60, "x": 0.67, "w": 12.0, "y": 3.45, "h": 1.3, "align": "ctr"}`.
    60 pt fits ~28 Latin characters on one line; 66 pt fits ~24.
  - Two-line title: 48 pt, `"y": 3.35, "h": 2.2`.
  Always pass `"align": "ctr"` when you move or resize these boxes, because
  the template centres them by box position, not paragraph alignment.
- Don't add a logo: the art already carries it.

## L2 Agenda table (slide 4)

White slide, 3-column native table, footer bar.

| Slot | Shape | Template | Capacity |
|---|---|---|---|
| Table | `表格 5` (table op) | 24 pt; header row + body rows | 1 header + ≤ 7 body rows at 24 pt |

- Always pass `"header_fill"` = primary and `"header_color"` = text_on_primary:
  the template's green header is off-brand.
- Any 3 columns work, e.g. `No. | Chapter | What we'll cover`.
- 8–10 rows: add `"size": 18`.
- There's no title slot. The table stands alone; that's the template's style.

## L3 Section pill (slide 12)

White slide, one primary rounded rectangle centred, footer bar. Slide 17
is identical.

| Slot | Shape | Template | Capacity |
|---|---|---|---|
| Label | `文本框 2` (inside group `组合 3`) | 32 pt bold white | ≤ 14 CJK / ~28 Latin, one line |

Use for chapter breaks that shouldn't feel as heavy as L1, or for one-line
"big statement" beats.

## L4 Positioning hero (slide 6)

Full-bleed brand art (primary panel on the right, brand calligraphy lockup
on the left), footer bar.

| Slot | Shape | Template | Capacity |
|---|---|---|---|
| Brand / proposition name | `文本框 9` | 44 pt white | ≤ 6 CJK / ~14 Latin |
| Descriptor | `矩形 2` | 28 pt white | ≤ 10 CJK / ~22 Latin |
| Two keywords | `矩形 1` | 30 pt white, separated by 5 spaces | 2 × ≤ 4 CJK / ~10 Latin |

The art carries the brand's own tagline, so this slide is about the brand
itself. Use it once, for positioning or "about us", never for a client's
product.

## L5 Milestone arc (slide 7)

Left 38%: full-height photo with an award montage and a two-line headline.
Right: headline, then 7 items following a secondary-colour arc with dots.
Footer bar.

| Slot | Shape | Template | Capacity |
|---|---|---|---|
| Left headline | `文本框 3` | 2 paragraphs, 36 pt white bold | line 1 period ("2024–2026"), line 2 ≤ 12 Latin |
| Right headline | `文本框 9` | 36 pt primary bold, **one line only**; a second line collides with the first arc item | ≤ 14 CJK / ~26 Latin at 36 pt (use `"size": 30` for up to ~32 Latin) |
| Arc items | `文本框 7` | 7 paragraphs, 18 pt | exactly 7 items, each ≤ 22 CJK / ~45 Latin |
| Left photo | `图片 2` (image op) | 5.09 × 7.48 in | swap for a brand/campaign photo |
| Award montage | `图片 13` | third-party trophies | replace with own visual or delete |

- Pass `"keep_indent": true` on `文本框 7` so the items keep following the arc.
- For fewer than 7 items, delete the spare dots, bottom-up: `椭圆 35`,
  `椭圆 14`, `椭圆 19`. Reliable down to 5 items; below that, use L14.

## L6 Key stats + visual (slide 9)

Headline top-left; five rows of big primary numbers with descriptions on
stepped rules down the left half; China map on the right. Footer bar.

| Row (top→bottom) | Number shape | Size | Description shape |
|---|---|---|---|
| 1 | `文本框 21` | 54 pt | `矩形 26` |
| 2 | `文本框 24` | 54 pt | `矩形 27` |
| 3 | `文本框 30` | 54 pt | `矩形 32` |
| 4 | `文本框 22` | 46 pt | `矩形 28` |
| 5 | `文本框 23` | 46 pt | `矩形 29` |

| Other slot | Shape | Template | Capacity |
|---|---|---|---|
| Headline | `文本框 105` | 32 pt primary bold | ≤ 10 CJK / ~22 Latin |
| Map | group `组合 10` | China map with pins | delete unless the story is about China |

- In the template the number boxes overlap the description boxes, which
  only works for 1–2 digit numbers. For anything longer, give every row the
  same geometry so numbers end where descriptions begin. Number box
  `{"x": 0.35, "w": 2.1, "align": "r", "size": 40}` fits ~6 characters
  ("3.2M", "68%", "[3.1x]"); keep each row's original `y`. Description box
  `{"x": 2.6, "w": 3.9, "wrap": true}`. Descriptions are single-line boxes in
  the template, so `wrap` is required or long text runs off the slide.
- Descriptions: 16 pt, ≤ 2 lines (~40 CJK / ~60 Latin).
- After deleting the map, put a visual in the right half with `add_image`
  (`"x": 7.0, "y": 1.1, "w": 5.8, "h": 5.5`), or leave it as white space.

## L7 Statement + logo wall (slide 10)

Primary panel on the left 42% with a three-line statement; 20 client logos
on white to the right. Footer bar.

| Slot | Shape | Template | Capacity |
|---|---|---|---|
| Statement | `矩形 17` | 3 paragraphs: lead-in 32 pt / claim 44 pt / support 31 pt, white | lead-in ≤ 8 CJK, claim ≤ 8 CJK / ~14 Latin, support ≤ 12 CJK / ~26 Latin |
| Logos | 20 pictures `图片 4`…`图片 29` and `圆角矩形 71` | third-party logos | replace or delete **all** of them |

The logos belong to other companies, so never ship them. Swap in logos the
user supplies (image op, shape by shape), or delete them all and place a
supplied image with `add_image` (`"x": 5.8, "y": 0.8, "w": 7.0, "h": 5.9`).

## L8 Chart + commentary (slides 13–16)

Title top-left, commentary paragraph(s), native chart in the lower 60%,
source note bottom-right, footer bar.

| Source slide | Chart type | Structure |
|---|---|---|
| 13 | Stacked column | 5 categories × 3 series |
| 14 | Column + line combo | 8 categories; 1 bar series + 1 line series |
| 15 | Column + line combo | 5 categories; 1 bar + 1 line |
| 16 | Column + line combo | 4 categories; 1 bar + 1 line |

| Slot | Shape (13 / 14–16) | Template | Capacity |
|---|---|---|---|
| Title | `文本框 4` | 24 pt bold | one line, ≤ 20 CJK / ~45 Latin |
| Commentary | `文本框 3` | 16 pt (slide 14 mixes 12/24 pt) | ≤ 5 short paragraphs on 13; ≤ 2 on 14–16 |
| Source note | `文本框 5` | 10 pt | one line; always cite the data source |
| Chart | `图表 1` (13, 15, 16) / `图表 2` (14) | native | via `chart_data.py` |

- Category counts can change freely. Keep the series-per-plot structure.
- Always pass `"colors"` from `chart_series`. The template charts use Office
  default blue/orange, which is off-brand.
- The commentary box on 13 is tall (1.72 in). With short commentary, move
  the chart up (`"y": 1.9, "h": 5.0` on the chart via a geometry op).

## L9 Text insight (slide 13 variant)

Slide 13 with its chart deleted. Use for recommendations, strategic pillars
or findings in prose.

- Delete `图表 1`. Resize `文本框 3` to line up with the title:
  `{"x": 1.14, "y": 1.25, "w": 11.4, "h": 5.4, "wrap": true, "size": 20, "space_after": 18}`.
- 3–6 paragraphs. Start each paragraph with a bold lead phrase
  (run list: first run `"b": true`). Four short paragraphs at 20 pt fill
  only the top half, so either write fuller paragraphs (2 lines each) or
  choose L14 cards instead.
- Use `文本框 5` for a source or delete it.
- If three or more slides in a row would be L9, convert one to L14 cards or
  L10 so the deck doesn't turn into a wall of text.

## L10 Insight + four visuals (slide 18)

Title top-left, highlighted headline plus explanation, four portrait image
slots with captions. Footer bar.

| Slot | Shape | Template | Capacity |
|---|---|---|---|
| Title | `文本框 1` | 24 pt bold | ≤ 16 CJK / ~36 Latin |
| Headline + body | `文本框 2` | p0 headline (emphasis colour), p1 empty spacer, p2–p3 body | pass `["headline", "", "body", "body"]` to keep the structure |
| Images | `图片 20`, `Picture 7`, `图片 53`, `图片 8` | portrait ≈ 2.2 × 3.8 in | phone screenshots, mockups, KV crops |
| Captions | `文本框 3`, `文本框 4`, `文本框 5`, `文本框 6` | 14 pt, one line | ≤ 14 CJK / ~28 Latin |

The template images are third-party screenshots, so replace all four.
For 2–3 visuals, delete the unused image + caption pairs from the right and
re-centre the rest with geometry ops.

## L11 Creative triptych (slide 11)

Solid purple background, three full-height portrait image slots, no text.

| Slot | Shape | Frame |
|---|---|---|
| Left | `图片 4` | 4.22 × 7.5 in |
| Middle | `图片 6` | 4.22 × 7.5 in |
| Right | `图片 10` | 3.15 × 7.5 in (narrower in the template) |

Replace all three. To even out the third slot:
`{"shape": "图片 10", "x": 9.80, "w": 3.15}` keeps the template look;
`"x": 9.62, "w": 3.7` gives near-equal thirds. There's no footer on this
slide; that matches the template.

## L12 Team / partner grid (slide 2)

Purple gradient background, centred title, four round portraits/logos with
name + role.

| Slot | Picture | Name (24 pt) | Role |
|---|---|---|---|
| 1 (inside group `组合 3`) | `图片 9` | `文本框 15` | `文本框 19` |
| 2 | `图片 4` (on white circle `椭圆 7`) | `文本框 13` | `文本框 2` |
| 3 | `图片 11` (on white circle `椭圆 12`) | `文本框 14` | `文本框 17` |
| 4 | `图片 6` (ellipse-cropped photo) | `文本框 16` | `文本框 18` |

| Other slot | Shape | Template |
|---|---|---|
| Title | `标题 1` | white, centred |

- Slots 2–3 are logos on white circles; slots 1 and 4 are photos. For four
  headshots, replace all four pictures (image op crops to fill) and delete
  `椭圆 7` / `椭圆 12` if the white ring looks wrong.
- Names ≤ 6 CJK / ~14 Latin; roles ≤ 8 CJK / ~18 Latin.

## L13 Closing (slide 20)

Photo under a dark overlay, primary triangles on both edges, logo top-left,
spaced tagline centred, brand name in a translucent box.

| Slot | Shape | Template | Capacity |
|---|---|---|---|
| Tagline / CTA | `文本框 42` | 48 pt white, spaced | ≤ 8 CJK (typed with spaces between) / ~30 Latin (no extra spaces) |
| Sign-off | `文本框 3` | 28 pt white | ≤ 6 CJK / ~16 Latin |
| Background photo | `图片 2` | stock lifestyle photo | may be swapped for a brand photo (image op) |

Keep the logo `图片 23` and all the geometric shapes.

## L14 Blank branded canvas (`slideLayout12.xml`)

A white slide carrying the footer bar from the layout. Put
`"slideLayout12.xml"` in the plan and build the content with native shapes
from `shape_snippets.md`. Follow the title convention: 24 pt bold black at
`x 0.52, y 0.30`, and keep everything above `y 6.95`.

Good uses: 3–4 column pillar cards, process/phase steps, 2×2 matrices,
before/after comparisons, channel mix grids.

---

## Do not use

| Slides | Why |
|---|---|
| 1, 3 | Old event title is baked into the cover art. Use L1 instead |
| 5 | Its band is too short: the old event subtitle shows above it |
| 8 | Collage of third-party ranking screenshots; nothing reusable |
| 19 | Bespoke dense diagram for one topic. Rebuild similar ideas on L14 |
| 22–112 | Guest-speaker decks with their own unrelated visual systems (navy, plum/bronze, grey photo, yellow/black). Mixing them in breaks brand consistency. Slides 88–112 are also flat images |
