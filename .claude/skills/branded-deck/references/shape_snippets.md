# Native shape snippets for composed slides

Use these on the blank branded canvas (catalog L14), or wherever a layout
needs an extra element. Paste into the slide's `<p:spTree>` after
`<p:grpSpPr>` (later elements draw on top). Replace the `{TOKENS}`:

- `{ID}`: unique integer per slide (start at 10 and count up)
- `{X} {Y} {W} {H}`: EMU (1 in = 914400). Round to integers.
- `{COLOR}` / `{FILL}`: hex from `brand_tokens.json` → `colors` (no `#`)
- `{SZ}`: font size × 100 (24 pt → `2400`)
- `{LATIN}` / `{EA}`: `brand_tokens.json` → `fonts`
- `{LANG}`: `en-US`, `zh-CN`, … matching the text

Escape `&`, `<`, `>` in text. One `<a:p>` per line/bullet.

## Text box (titles, labels, body)

```xml
<p:sp>
  <p:nvSpPr><p:cNvPr id="{ID}" name="Text {ID}"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>
  <p:spPr>
    <a:xfrm><a:off x="{X}" y="{Y}"/><a:ext cx="{W}" cy="{H}"/></a:xfrm>
    <a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/>
  </p:spPr>
  <p:txBody>
    <a:bodyPr wrap="square" lIns="0" tIns="0" rIns="0" bIns="0" anchor="t"><a:normAutofit/></a:bodyPr>
    <a:lstStyle/>
    <a:p>
      <a:pPr algn="l"><a:spcAft><a:spcPts val="600"/></a:spcAft></a:pPr>
      <a:r>
        <a:rPr lang="{LANG}" sz="{SZ}" b="1" dirty="0">
          <a:solidFill><a:srgbClr val="{COLOR}"/></a:solidFill>
          <a:latin typeface="{LATIN}"/><a:ea typeface="{EA}"/>
        </a:rPr>
        <a:t>Text</a:t>
      </a:r>
    </a:p>
  </p:txBody>
</p:sp>
```

For body text drop `b="1"`. For bullets add `marL="228600" indent="-228600"`
to `<a:pPr>` and `<a:buFont typeface="Arial"/><a:buChar char="•"/>` inside it.

## Filled card / pill with centred text

`prst="roundRect"` echoes the template's section pill; `prst="rect"` gives
plain panels. The `adj` value controls corner rounding (the pill uses about
`16667`).

```xml
<p:sp>
  <p:nvSpPr><p:cNvPr id="{ID}" name="Card {ID}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
  <p:spPr>
    <a:xfrm><a:off x="{X}" y="{Y}"/><a:ext cx="{W}" cy="{H}"/></a:xfrm>
    <a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val 16667"/></a:avLst></a:prstGeom>
    <a:solidFill><a:srgbClr val="{FILL}"/></a:solidFill>
    <a:ln><a:noFill/></a:ln>
  </p:spPr>
  <p:txBody>
    <a:bodyPr wrap="square" lIns="137160" tIns="91440" rIns="137160" bIns="91440" anchor="ctr"><a:normAutofit/></a:bodyPr>
    <a:lstStyle/>
    <a:p>
      <a:pPr algn="ctr"/>
      <a:r>
        <a:rPr lang="{LANG}" sz="{SZ}" b="1" dirty="0">
          <a:solidFill><a:srgbClr val="{COLOR}"/></a:solidFill>
          <a:latin typeface="{LATIN}"/><a:ea typeface="{EA}"/>
        </a:rPr>
        <a:t>Label</a:t>
      </a:r>
    </a:p>
  </p:txBody>
</p:sp>
```

For a light card holding dark body text, use `light_neutral` as the fill and
`text` as the colour, with `anchor="t"` and `algn="l"`.

## Number badge (circle)

```xml
<p:sp>
  <p:nvSpPr><p:cNvPr id="{ID}" name="Badge {ID}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>
  <p:spPr>
    <a:xfrm><a:off x="{X}" y="{Y}"/><a:ext cx="{W}" cy="{W}"/></a:xfrm>
    <a:prstGeom prst="ellipse"><a:avLst/></a:prstGeom>
    <a:solidFill><a:srgbClr val="{FILL}"/></a:solidFill><a:ln><a:noFill/></a:ln>
  </p:spPr>
  <p:txBody>
    <a:bodyPr lIns="0" tIns="0" rIns="0" bIns="0" anchor="ctr"/><a:lstStyle/>
    <a:p><a:pPr algn="ctr"/><a:r><a:rPr lang="en-US" sz="{SZ}" b="1" dirty="0"><a:solidFill><a:srgbClr val="{COLOR}"/></a:solidFill><a:latin typeface="{LATIN}"/></a:rPr><a:t>1</a:t></a:r></a:p>
  </p:txBody>
</p:sp>
```

## Thin rule / connector

Echoes the template's stepped divider lines (stats slide) and the footer
rule. For the footer's diamond ends, add
`<a:headEnd type="diamond"/><a:tailEnd type="diamond"/>` inside `<a:ln>`.

```xml
<p:cxnSp>
  <p:nvCxnSpPr><p:cNvPr id="{ID}" name="Rule {ID}"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr>
  <p:spPr>
    <a:xfrm><a:off x="{X}" y="{Y}"/><a:ext cx="{W}" cy="0"/></a:xfrm>
    <a:prstGeom prst="line"><a:avLst/></a:prstGeom>
    <a:ln w="9525"><a:solidFill><a:srgbClr val="{COLOR}"/></a:solidFill></a:ln>
  </p:spPr>
</p:cxnSp>
```

## Composition recipes (13.33 × 7.5 in canvas, content area x 0.55–12.8, y 1.1–6.95)

Size containers to their content. A card with more than ~1 in of empty
space inside looks unfinished, so shrink it and centre the group vertically
in the content area instead.

- **3 pillars:** three cards `w 3.85 in`, gap `0.35 in`, starting `x 0.55`.
  Each has a primary-filled header pill (h 0.8, 20 pt bold) on top of a
  light-neutral card, with body at 18 pt and a KPI/proof line in primary
  bold at the bottom. For 2–3 lines of body, card `h ≈ 3.4` with the group
  at `y 1.7`. For 5+ lines, `h ≈ 4.6` at `y 1.3`.
- **4-step process:** four badges (`w 0.8 in`) on one row at `y 1.8`, with a
  rule joining them; a title + 2-line body text box under each (column width
  2.8 in, gap 0.33 in).
- **2×2 matrix:** four light cards `w 5.95 h 2.55`, gap 0.3, starting
  `x 0.55 y 1.25`; primary text for each quadrant label.
- **Comparison:** two columns `w 5.95`, with a primary pill header on the
  "recommended" side and a light-neutral header on the other.
