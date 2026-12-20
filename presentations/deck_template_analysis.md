# Deck Template Analysis: `_templates/deck_template.pptx`

**Purpose:** Design audit of the uploaded template, as groundwork for rebuilding it as a new, clean template.
**Analysed:** 2026-09-27
**Method:** Unpacked the .pptx and read the theme, master, layout and slide XML directly (for exact hex codes, fonts, point sizes and positions). Then exported all 112 slides through PowerPoint and reviewed every one visually. Positions are in inches on the 13.33 × 7.5 in (16:9) canvas.

---

## 0. Read this first: what this file actually is

This file is **not a single-brand house template**, and it contains **no EU MEGA phone branding**. It is a finished 2019 event deck: *"2019年电商内容新纪元 · 茉莉传媒达人闭门分享会"* ("2019 E-commerce Content New Era: Molly Media closed-door creator sharing session"), hosted by **茉莉传媒 / MMG (Moli Media)**, a Chinese e-commerce content agency. All text is in Simplified Chinese.

It stitches together **five visually unrelated decks**:

| Section | Slides | Owner | Visual system |
|---|---|---|---|
| **A. Host deck** | 1–21, plus guest intro slides 60, 73, 87 | 茉莉传媒 / MMG | Purple + "fireworks" cover art, purple footer bar |
| B. Guest 1 | 22–58 | 理想家的家 (Lixiangjia) | Navy-blue frame, white card, light-blue corner brackets |
| C. Break slide | 59 | n/a | Full-bleed stock photo (panda) |
| D. Guest 2 | 61–72 | 扒零猴 (Balinghou) | Dark plum + bronze/gold, thin diagonal lines |
| E. Guest 3 | 74–86 | 茶叶蛋 (Chayedan) | Desaturated grey photography, blue-grey chips |
| F. Guest 4 | 88–112 | 在家 ZAIJIA | Yellow + black, heavy frames. **All 25 slides are flattened screenshots** |

The file carries **3 slide masters, 35 layouts and 4 themes**. Only the host deck (Section A) behaves like a reusable corporate template: it has a consistent footer, palette and slide types. **This report analyses Section A in full as "the template"** and profiles B–F more briefly as reference styles.

> **Before rebuilding:** confirm this is the intended file. If EU MEGA phone has its own deck, that should be the source. If the goal is to adopt this *look* for EU MEGA phone, note that the MMG logo, tagline and cover art are another company's brand assets and must be replaced, not re-embedded (see §6).
>
> Also note: `_context/` is currently empty, so no brand voice or brand identity guide was available to check this against.

---

## 1. Colour system

### 1.1 Theme colours (as defined in the file)

The host deck's master (Master 1, theme "Office 主题") uses the **stock Office 2013 palette**. The brand purple is **not** defined as a theme colour; it is hard-coded on each shape. This is the main reason the file is hard to reuse cleanly.

| Slot | Master 1 / 3 (host deck) | Master 2 (Guest 2, 扒零猴) |
|---|---|---|
| dk1 / lt1 | System black / white | `3A3240` / `FFFFFF` |
| dk2 / lt2 | `44546A` / `E7E6E6` | `27212B` / `FFFFFF` |
| accent1–6 | `5B9BD5` `ED7D31` `A5A5A5` `FFC000` `4472C4` `70AD47` (Office default) | `83573A` `F5BEA2` `BD8A67` (repeated ×2) |
| hlink / folHlink | `0563C1` / `954F72` | `F33B48` / `FFBB00` |

### 1.2 Host deck (MMG): colours actually used

| Role | Hex | Where |
|---|---|---|
| **Primary brand purple** | **`7030A0`** | Footer bar, full-width title bands (S5, S21, S60…), section "pill" (S12, S17), headline numbers and headings (S7, S9). The most-used non-neutral colour in the file (113 uses) |
| Bright violet (secondary) | `B25EEF` | Timeline arc and dots (S7), map pins (S9) |
| Deep magenta-purple | `8D0695` | Callout labels (S8) |
| Gradient background | `8C26AC` → `A231C1` → `CC84E0` | S2 speaker line-up; vertical linear gradient (90°), darkest at top |
| Solid purple background | `8C26AC` | S11 |
| Closing-slide purples | `9702A7`, `C437D3` | S20 triangles and accent lines |
| Closing-slide overlay | `363339` | S20 dark translucent overlay on the photo |
| Cover-art navy (sampled) | ≈ `1C0053` | Fireworks cover background (it's inside the image, not a fill) |
| Map / light neutral | `E8E8E6` | S9 China map |
| Body text | `000000` | Charts and data slides |
| Reverse text | `FFFFFF` | Text on purple |
| Emphasis red | `FF0000`, `C00000` | Highlighted stats in body copy (S14, S18, S19) |
| **Off-system** | `70AD47` (Office green) | Agenda table header (S4). Inconsistent with the purple brand |
| **Off-system** | `5B9BD5` / `ED7D31` (Office blue/orange) | Native charts S13–S16 use theme defaults, not brand purple |

### 1.3 Guest deck palettes (reference only)

| Guest deck | Background | Accents | Text |
|---|---|---|---|
| B. 理想家的家 | `204C8C` navy frame; white `FFFFFF` card | `90B2E6` light-blue brackets, `2D6CC9` heading blue | `204C8C` / black |
| D. 扒零猴 | `27212B` / `3A3240` dark plum | Bronze trio `83573A` `BD8A67` `F5BEA2`; `0E7CDF` (data blue) | `FFFFFF`, `F2F2F2` |
| E. 茶叶蛋 | Greyscale photos (≈ `77818C`), white | `9DB4D5` blue-grey cards, `333F50` / `ADB9CA` chart tones, `F2F2F2` label chips | `595959`, black |
| F. 在家 ZAIJIA | `FED239` yellow (sampled) | Black `000000` thick frames, white | Black |

### 1.4 Usage pattern (host deck)

- **Dark/immersive slides for "moments":** cover (S1, S3), section openers (S5), guest intros (S21, S60, S73, S87) and the closing slide (S20) all use full-bleed dark art. The fireworks image is navy/violet; the closing slide uses a photo under a `363339` overlay.
- **Saturated purple for structure:** full-width `7030A0` bands carry section and guest titles. A rounded purple pill marks internal sub-sections (S12, S17). The same purple runs through the footer on every content slide.
- **White for content and data:** agenda, credentials, charts and trend slides are white with black text. Purple is reserved for **big numbers and headings** (S9: "1 / 2 / 6 / 1500 / 10000" in `7030A0` at 46–54 pt).
- **Red for inline emphasis** in dense body copy.
- The charts don't follow the pattern (they fall back to Office blue/orange). A rebuild should fix this.

---

## 2. Typography

### 2.1 Fonts

| Use | Font | Notes |
|---|---|---|
| **All Chinese text: headers and body** | **Microsoft YaHei (微软雅黑)** | Dominant across the host deck and Guest B. Set explicitly on runs |
| Latin text and numerals | **Arial** | Most-used font by run count (412). Used for numbers, English labels ("MMG Today", "SCALE") and all of Guest D |
| Theme font, Master 1 | Franklin Gothic Medium (major + minor) | Only applies where runs don't override it. It shows up on some Latin text in the placeholders |
| Theme font, Master 3 | Calibri Light / Calibri | Stray runs |
| One-offs (guest decks) | Baoli SC (Mac-only), 华文细黑 STXihei, Gill Sans, Century Gothic, Verdana, 经典综艺体简, 方正静蕾简体 | Inconsistent. Several aren't installed on standard Windows/Office and will be substituted |
| **Display type in images** | Brush-script calligraphy ("新纪元", "电商内容营销专家" on S6), stylised gradient lettering | **Not fonts.** They are baked into images |

**Header vs body:** there is **no typeface contrast**. Headers and body both use Microsoft YaHei (Arial for Latin). Hierarchy comes only from **size, weight and colour**.

### 2.2 Text style pattern

- **Case:** no all-caps styling anywhere (`cap="all"` isn't used). Latin text is typed as-is ("MMG Today", "THANK YOU").
- **Letter-spacing:** the host deck fakes wide tracking by **typing spaces between characters**, e.g. the footer tagline "电 商 内 容 营 销 专 家" and the S20 tagline "打 造 更 幸 福 的 生 活". A rebuild should use real character spacing instead (≈ +300 to +600, i.e. 3–6 pt). Guest decks use `spc=300` (+3 pt) in places and tight `-150` / `-290` on large display type (Guest E).
- **Weight:** titles, section pills, band titles and stat numbers render **bold**. Body copy is regular.
- **Alignment:** band titles and the section pill are centred. Content slides are left-aligned.
- **Colour:** reverse white on purple; purple headings on white; black body.

### 2.3 Sizes (host deck, measured from the XML)

| Element | Size | Example |
|---|---|---|
| Guest-intro name (in purple band) | **115 pt** bold, white | S21 "理想家的家" |
| Section band title | **88 pt** bold, white | S5 "茉莉传媒分享" |
| Closing tagline | 48 pt, white, spaced | S20 |
| Big stat numbers | **46–54 pt** bold, purple | S9 |
| Slide headline (credentials) | **32–36 pt** bold, purple | S7, S9 "公司规模 SCALE" |
| Section pill label | 32 pt bold, white | S12, S17 |
| Speaker label above name | 32 pt, white | S21 "分享嘉宾" |
| Data/chart slide title | **24 pt** bold, black | S13–S16 |
| Agenda table text | 24 pt | S4 |
| Body copy | **16–20 pt** | S7 (18–20), S9 and S13 (16) |
| Footer tagline | 12 pt, white | All footer slides |
| Source note / caption | **10 pt** | S13 "数据来源：…" bottom-right |
| Chart labels | 6–12 pt | Charts S13–S16 |

Master 1 placeholder defaults: title slide 60 pt; subtitle 24/20/18/16 pt by level; date/footer/slide number 12 pt.

---

## 3. Layout patterns

### 3.1 Host deck (MMG): the reusable set

| # | Layout type | Slides | Element positions |
|---|---|---|---|
| **H1** | **Event cover** | 1, 3 | One full-bleed image (0,0 → 13.33×7.5). The logo, event title ("2019年电商内容 / 新纪元") and sub-title are **all baked into the picture**, stacked centre-top. No live text |
| **H2** | **Speaker line-up** | 2 | Purple vertical gradient background. Title centred at the top (y 0.1 in, white, 24 pt). Four circular avatars/logos (≈ 2.5–2.65 in diameter, white circles) in a row across the middle (y ≈ 2.6 in). Speaker brand name (24 pt) and person's name (smaller) centred under each circle (y ≈ 5.8–6.4 in) |
| **H3** | **Agenda table** | 4 | Table at x 1.18, y 1.07, 11.6 × 4.8 in. 3 columns (time / speaker / topic). Header row filled green, full-width merged rows for breaks. Footer bar at the bottom |
| **H4** | **Section / guest divider ("band")** | 5, 21, 60, 73, 87 | Fireworks image full-bleed. Solid `7030A0` rectangle across the full width in the middle third (S5: y 2.75, h 3.29; S21: y 1.88, h 4.08). Big white title centred in the band. On guest intros, a small "分享嘉宾" label sits above the name. The MMG logo shows above the band (baked into the image) |
| **H5** | **Brand statement / hero** | 6 | Full-bleed image: purple panel on the right, calligraphy on the left, with a notched "arrow" edge between them. Live white text on the right: brand name 44 pt with thin rules either side, descriptor 28 pt, two keywords 30 pt. Footer bar |
| **H6** | **Credentials timeline** | 7 | Left 38%: full-height photo with an award-trophy image overlaid and a "2016-2018 MMG Today" headline top-left. Right: purple headline at the top (36 pt), a `B25EEF` arc with dot markers and awards listed down the arc (18–20 pt). Footer bar |
| **H7** | **Proof collage** | 8 | Screenshot collage of ranking tables with purple tag labels. A purple side panel on the right ("2018双11 MMG Milestore") holds a stat plus a grid of brand logos. Footer bar |
| **H8** | **Stats + map** | 9 | Headline top-left (x 0.63, y 0.53). Left column: 5 stat rows, each a big purple number (46–54 pt) plus a 16 pt description, separated by thin lines that step right slightly on each row. Right half: China map with city pins (x 6.4, 7 × 5.6 in). Footer bar |
| **H9** | **Client logo wall** | 10 | Left ~35%: purple panel with a centred statement ("MMG已为 / 1500+品牌 / …", 31–44 pt white). Right: 5 × 4 grid of client logos on white. Footer bar |
| **H10** | **Poster triptych** | 11 | Solid `8C26AC` background, three tall portrait poster images side by side, edge to edge |
| **H11** | **Sub-section pill** | 12, 17 | White slide. One purple rounded rectangle centred (x 3.33, y 2.42, 6.68 × 1.75 in) with a white bold 32 pt label. Footer bar (from the layout) |
| **H12** | **Chart + commentary** | 13–16 | Title top-left (x 1.14, y 0.38, 24 pt). 16 pt commentary paragraph below (y 0.95, full width). Native chart filling the lower 60% (x 1.14, y 2.44, 11.6 × 4.7 in; combo bar + line). 10 pt source note bottom-right (y 6.8). Footer bar |
| **H13** | **Insight + screenshots** | 18 | Title top-left, red sub-heading, 14 pt paragraph, then a row of 4 phone/app screenshots with captions |
| **H14** | **Insight + diagram** | 19 | Title top-left, sub-heading and paragraph, then a wide diagram: purple header tabs, small circle icons and a central funnel graphic |
| **H15** | **Closing / thank-you** | 20 | Lifestyle photo under a dark `363339` overlay. Purple right-triangles on the left and right edges, with thin violet diagonal lines and short bars. White logo top-left (x 0.55, y 0.24, 2.3 × 0.59 in). Spaced tagline centred at 48 pt (y 2.77). Brand name 28 pt in a translucent box below. Three small circle icons at the bottom-centre |

### 3.2 Guest decks: layouts in brief

- **B. 理想家的家 (S22–58):** (a) **Report cover**: white card on a navy frame, title left, lightbulb icon right, presenter and date. (b) **Agenda**: navy block, 2 × 2 numbered list. (c) **Section divider** (S26, 32, 44, 53): split white/navy with a 58 pt title straddling the split. (d) **Content card** (most slides): navy frame ≈ 0.4 in; white card; light-blue L-bracket top-left; platform icon (Taobao/Douyin) plus a 32 pt blue running header; 20–24 pt body. (e) **Thank-you**: split "THANK / YOU".
- **D. 扒零猴 (S61–72)** (the only guest deck built on its own master): (a) **Title**: bronze-gradient outline frame, centred 80 pt title. (b) **Section divider**: large "01–04" number (96 pt, bronze gradient) plus label, framed by diagonal bronze lines. (c) **Content**: hexagon cluster, timeline with numbered circles, three-column cards with pill headers. (d) **Screenshot slide.** (e) **End slide** "THANKS".
- **E. 茶叶蛋 (S74–86):** (a) **Photo title**: desaturated full-bleed photo, left-aligned title plus an English sub-line. (b) **Agenda**: photo left, grey panel right with a numbered list. (c) **Quote divider**: giant quote mark (344 pt) plus title. (d) **Content**: grey label chip top-left, card rows, donut and bar charts. (e) **Thank-you** on photo.
- **F. 在家 ZAIJIA (S88–112):** every slide is **one flattened picture**. The visible layouts are: yellow cover, stat slides with a thick black frame and yellow diagonal arrow, hexagon logo/portrait grids, team portraits in circles, and product-logic slides with a yellow/black diagonal corner. **None of it is editable.**

---

## 4. Decorative elements

### 4.1 Inventory

| Element | Where | Construction |
|---|---|---|
| Fireworks / light-burst cover art with logo and title | S1, S3, S5, S21, S60, S73, S87 | **Raster image.** image2.png (4466 × 2513, 10 MB) on S1/S3; **image8.jpg is only 800 × 450** on the divider slides, stretched to full screen, so it looks soft |
| Brush-calligraphy lockup "电商内容营销专家" + purple arrow panel | S6 | Raster image (image9.jpeg) |
| Purple title band | S5, S21, S60, S73, S87 | Native rectangle `7030A0` |
| Footer bar (logo, diamond-ended line, tagline) | 14 slides | Native group: rectangle, connector with diamond ends, text box, logo PNG |
| Purple vertical gradient | S2 | Native background gradient |
| White circles holding logos/avatars | S2 | Native ellipses plus PNG/JPG images |
| Timeline arc with dots | S7 | Native arc plus small ellipses (`B25EEF`) |
| Trophy / award montage | S7 | Raster (image11.png) |
| China map with teardrop pins and city bubbles | S9 | Native vector group (freeform map + teardrops) |
| Stepped divider lines | S9 | Native connectors |
| Rounded "pill" label | S12, S17 | Native rounded rectangle |
| Diagram with tabs, circle icons and funnel | S19 | Native shapes plus small PNG icons |
| Photo with dark overlay, purple triangles, diagonal lines | S20 | Native triangles/lines over a raster photo |
| Client, partner and platform logos | S8, S10, S11, guest decks | Raster images (third-party marks) |
| Screenshots of dashboards and apps | S8, S14–19, guest decks | Raster |
| Navy frame + light-blue corner bracket | Guest B | Native rect + "corner" preset shape |
| Bronze diagonal lines, hexagons, gradient numerals | Guest D | Native lines, hexagons, gradient text |
| Giant quote mark, desaturated photos | Guest E | Text glyph (344 pt) + raster |
| Yellow diagonal corners, hexagon grids, thick black frames | Guest F | Flattened into slide images |

### 4.2 What I can and can't reproduce

| Element | Verdict | Approach |
|---|---|---|
| Purple bands, pill labels, gradient background, footer bar, diamond-ended rule | ✅ **Reproduce exactly** | Native shapes; exact hex codes and positions are above |
| Timeline arc + dots, stepped stat rows, triangles and diagonal lines on the closing slide | ✅ **Reproduce exactly** | Native arc/ellipse/triangle/line shapes |
| Stat layouts, logo grid frames, circle avatar frames, table, chart + commentary slides | ✅ **Reproduce** | Native, and with charts recoloured to the brand palette |
| Brush calligraphy, gradient/neon event lettering ("新纪元") | ❌ **Cannot recreate from scratch** | Hand-lettered artwork. It's also event-specific, so **substitute** rather than extract |
| Fireworks light-burst background | ⚠️ **Simplify or extract** | Could approximate with a gradient + radial-lines image, but not faithfully. **Extract image2.png**, the high-res version, if the look is wanted, and **crop out the baked-in MMG logo and event title** first. Don't reuse image8.jpg (too low-res) |
| China map with pins | ⚠️ **Extract and re-embed** (if a map is needed) | It's a native vector group, so it can be copied as-is. Rebuilding it by hand isn't worth it. For a European brand you'd likely swap in an EU map |
| Trophy montage, lifestyle photos, stock photography | ⚠️ **Replace** | Stock photography with unknown licensing. Source new images |
| Third-party logos (clients, platforms, partners) | ❌ **Don't reuse** | Other companies' trademarks and content |
| Guest F (ZAIJIA) slides | ❌ **Cannot edit** | Flat images. They can only be re-drawn from scratch as a *style*, not extracted as layouts |
| Fonts | ✅ with caveat | Microsoft YaHei and Arial ship with Windows/Office. YaHei isn't on Mac (it falls back to PingFang). For Latin-script EU content, YaHei's Latin glyphs are weak, so pair it with a proper Latin face |

---

## 5. Recurring elements

### 5.1 Host deck footer (the main recurring element)

- **Appears on:** S4, S6, S7, S8, S9, S10 (placed on each slide) and S12–S19 (inherited from the layout "1_自定义版式" / slideLayout12). That's **14 of the 21 host slides**.
- **Not on:** covers (S1, S3), speaker line-up (S2), band dividers (S5, S21), closing (S20). S11 looks like it has one, but only because it's printed inside the poster images.
- **Geometry:** full-width `7030A0` bar pinned to the bottom edge, **y 7.09 in, height 0.44 in** (≈ 6% of slide height).
  - **Logo** at left: x ≈ 0.36 in, ≈ 1.6 in wide × 0.27 in tall, white.
  - **Rule:** thin white line with **diamond end-caps**, from x ≈ 2.4 in to x ≈ 10.3 in, vertically centred.
  - **Tagline** at right: "电 商 内 容 营 销 专 家" ("E-commerce content marketing expert"), 12 pt, white, wide-tracked, x ≈ 10.6 to 13.1 in.
- **No live slide numbers or dates.** Master 1 has date/footer/number placeholders (bottom, y 6.95 in, 12 pt) but they're switched off on every slide.

### 5.2 Logo placement

Two logo files: **image7.png** (238 × 35 px, white "MMG 茉莉传媒" wordmark, on slide-level footers) and **image1.png** (318 × 47 px, same wordmark, on the layout footer). There's also **image57.png** (344 × 89 px, white "MMG 茉莉传媒 MOLI MEDIA" lockup with English line).

| Slide(s) | Logo position | Approx. size | Live or baked |
|---|---|---|---|
| S1, S3 (cover) | **Top-centre**, ≈ 0.8 in from top | ≈ 2.3 in wide | Baked into the cover image |
| S5, S21, S60, S73, S87 (dividers) | **Top-centre**, above the purple band | ≈ 2.3 in wide | Baked into the image |
| S4, S6–S10, S12–S19 | **Bottom-left, inside the footer bar** | ≈ 1.6 × 0.27 in | Live PNG |
| S20 (closing) | **Top-left**, x 0.55, y 0.24 in | 2.3 × 0.59 in | Live PNG (image57) |
| S2, S11 | No standalone logo (S11 only inside the posters) | — | — |
| Guest decks | No MMG logo. Guest F shows its own "在家" logo top-left on S105–111 and centred on S88 (baked) | — | — |

### 5.3 Other recurring treatments

- **Background:** white on content slides; dark full-bleed art on covers, dividers and closing.
- **Title position:** content-slide titles sit top-left, around x 0.6–1.1 in, y 0.4–0.5 in.
- **Source notes:** 10 pt, bottom-right, just above the footer (data slides).
- **Guest-deck recurring items:** B uses a navy frame, light-blue bracket and platform icon + running header on every content slide. D uses a dark plum background with bronze diagonal lines. F uses a yellow/black diagonal corner and top-left logo.

---

## 6. Rebuild recommendations

1. **Confirm the source.** This is MMG's event deck, not an EU MEGA phone template. Its logo, tagline, cover art and calligraphy belong to MMG and shouldn't carry over into an EU MEGA phone template.
2. **If the host-deck look is the target**, rebuild it natively with **one master** and these layouts: Cover, Section band, Agenda, Statement/hero, Stats, Timeline, Logo wall, Sub-section pill, Chart + commentary, Insight + images, Closing. Put the brand colours into the **theme slots** (accent1 = brand primary, and so on) so charts and tables pick them up automatically.
3. **Fix the inconsistencies:** green table header (S4) and Office blue/orange charts (S13–16) → brand palette. Typed spaces as letter-spacing → real character spacing. Mixed fonts → one CJK face + one Latin face, set in the theme.
4. **Extract only what's worth keeping:**
   - `ppt/media/image2.png` (high-res fireworks), with logo/title cropped out, **only if** the event look is wanted.
   - The S9 map group, if a map slide is needed.
   - Everything else (logos, calligraphy, photos, screenshots, guest slides) should be replaced with EU MEGA phone assets.
5. **Add what's missing:** live slide numbers, a footer placeholder, and an EU MEGA phone logo lockup in light and dark versions. The brand identity guide belongs in `_context/`, which is currently empty.
