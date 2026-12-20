"""Apply content edits to slides of an unpacked deck while keeping the
template's formatting (paragraph + run properties are cloned from the text
already in the shape).

Usage:
    python fill_slots.py <unpacked_dir> edits.json [--tokens brand_tokens.json]

edits.json is a list of operations. Every op names a slide file and a shape,
by "shape" (the name shown by inspect_slides.py) or "id" (use id when names
repeat on a slide). Shapes inside groups are found too.

  Text — replace all paragraphs; each new paragraph clones the formatting of
  the paragraph at the same index (or the last one):
    {"slide": "slide21.xml", "shape": "矩形 2", "text": ["Title line"]}
  Optional on text ops: "size": 60 (pt), "color": "FFFFFF", "bold": true,
  "align": "l"|"ctr"|"r", "autofit": true (shrink text on overflow),
  "keep_indent": true (reuse each template paragraph's leading spaces, e.g.
  a list that follows a curve), "wrap": true (wrap text inside the box;
  some template boxes are single-line), "space_after": 12 (pt after each
  paragraph).
  A paragraph can be a list of runs for inline emphasis:
    {"text": [[{"t": "Reach "}, {"t": "3.2M", "color": "7030A0", "b": true}]]}

  Table — header row + body rows. Body rows are cloned from the first body
  row, extra template rows are removed:
    {"slide": "slide4.xml", "shape": "表格 5",
     "rows": [["Time", "Topic"], ["09:00", "Kick-off"]],
     "header_fill": "7030A0", "header_color": "FFFFFF"}

  Image — swap a picture's image, cropping to fill its frame:
    {"slide": "slide7.xml", "shape": "图片 2", "image": "C:/path/photo.jpg", "alt": "Creator filming at night"}
  "alt" (recommended) sets the picture's alt text for screen readers.

  Add a new picture (no "shape" needed), cropped to fill the box (inches):
    {"slide": "slide9.xml", "add_image": "C:/path/map.png", "x": 6.4, "y": 1.0, "w": 6.4, "h": 5.6}

  Delete a shape (or group):   {"slide": ..., "shape": ..., "delete": true}
  Move / resize (inches):      {"slide": ..., "shape": ..., "x": 1, "y": 2, "w": 5, "h": 1}

--tokens: a JSON file with {"fonts": {"latin": "...", "ea": "..."}}. When
given, every run written by a text/table op gets those typefaces, so Latin
text never falls back to an off-brand theme font.
"""
import argparse
import copy
import json
import re
import shutil
import sys
from pathlib import Path

from lxml import etree

A = "http://schemas.openxmlformats.org/drawingml/2006/main"
P = "http://schemas.openxmlformats.org/presentationml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS = {"a": A, "p": P, "r": R}
EMU = 914400
FILL_TAGS = {"noFill", "solidFill", "gradFill", "blipFill", "pattFill", "grpFill"}
SHAPE_TAGS = {"sp", "pic", "grpSp", "graphicFrame", "cxnSp"}
IMAGE_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image"


def q(tag: str) -> str:
    pre, local = tag.split(":")
    return f"{{{NS[pre]}}}{local}"


def find_shape(tree, op: dict):
    matches = []
    for el in tree.iter():
        if not isinstance(el.tag, str) or etree.QName(el).localname not in SHAPE_TAGS:
            continue
        nv = el.find("./*/p:cNvPr", NS)
        if nv is None:
            continue
        if ("id" in op and nv.get("id") == str(op["id"])) or ("id" not in op and nv.get("name") == op.get("shape")):
            matches.append(el)
    if not matches:
        sys.exit(f"Error: {op['slide']}: no shape {op.get('shape') or op.get('id')!r} (run inspect_slides.py)")
    if len(matches) > 1:
        ids = [m.find("./*/p:cNvPr", NS).get("id") for m in matches]
        sys.exit(f"Error: {op['slide']}: shape name {op['shape']!r} is not unique (ids {ids}); use \"id\"")
    return matches[0]


def set_fill(parent, hex_color: str, before_tags=("ln",)) -> None:
    for child in list(parent):
        if etree.QName(child).localname in FILL_TAGS:
            parent.remove(child)
    fill = etree.Element(q("a:solidFill"))
    etree.SubElement(fill, q("a:srgbClr")).set("val", hex_color.lstrip("#").upper())
    idx = 0
    for i, child in enumerate(parent):
        if etree.QName(child).localname in before_tags:
            idx = i + 1
    parent.insert(idx, fill)


def set_fonts(rpr, fonts: dict) -> None:
    for tag in ("latin", "ea"):
        for old in rpr.findall(f"a:{tag}", NS):
            rpr.remove(old)
    # Schema order: ... fills, effects, highlight, uLn*, latin, ea, cs, sym, hlink*, rtl, extLst
    idx = len(rpr)
    for i, child in enumerate(rpr):
        if etree.QName(child).localname in {"cs", "sym", "hlinkClick", "hlinkMouseOver", "rtl", "extLst"}:
            idx = i
            break
    for tag in ("ea", "latin"):
        if fonts.get(tag):
            el = etree.Element(q(f"a:{tag}"))
            el.set("typeface", fonts[tag])
            rpr.insert(idx, el)


def make_run(base_rpr, spec: dict, op: dict, fonts: dict):
    r = etree.Element(q("a:r"))
    rpr = copy.deepcopy(base_rpr) if base_rpr is not None else etree.Element(q("a:rPr"))
    rpr.tag = q("a:rPr")
    size = spec.get("size", op.get("size"))
    if size:
        rpr.set("sz", str(int(float(size) * 100)))
    bold = spec.get("b", op.get("bold"))
    if bold is not None:
        rpr.set("b", "1" if bold else "0")
    color = spec.get("color", op.get("color"))
    if color:
        set_fill(rpr, color)
    if fonts:
        set_fonts(rpr, fonts)
    r.append(rpr)
    t = etree.SubElement(r, q("a:t"))
    t.text = spec["t"]
    if spec["t"] != spec["t"].strip():
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    return r


def template_index(i: int, n_old: int, texty: list[int]) -> int:
    """Which existing paragraph new paragraph i copies its formatting from:
    the same index if that paragraph had text, else the nearest earlier
    paragraph with text (empty spacer paragraphs carry no useful styling)."""
    if not texty:
        return min(i, n_old - 1)
    if i in texty:
        return i
    earlier = [t for t in texty if t <= i]
    return earlier[-1] if earlier else texty[0]


def fill_paragraphs(tx_body, paragraphs: list, op: dict, fonts: dict) -> None:
    old = tx_body.findall("a:p", NS)
    if not old:
        old = [etree.SubElement(tx_body, q("a:p"))]
    templates = []
    for p in old:
        ppr = p.find("a:pPr", NS)
        rpr = p.find("a:r/a:rPr", NS)
        if rpr is None:
            rpr = p.find("a:endParaRPr", NS)
        templates.append((ppr, rpr, p.find("a:endParaRPr", NS)))
    # Prefer a template paragraph that actually had text for formatting.
    texty = [i for i, p in enumerate(old) if "".join(t.text or "" for t in p.findall(".//a:t", NS)).strip()]
    indents = [re.match(r"\s*", "".join(t.text or "" for t in p.findall(".//a:t", NS))).group(0) for p in old]
    for p in old:
        tx_body.remove(p)
    for i, para in enumerate(paragraphs):
        if op.get("keep_indent") and isinstance(para, str) and i < len(indents):
            para = indents[i] + para.lstrip()
        ppr, rpr, end = templates[template_index(i, len(old), texty)]
        p = etree.SubElement(tx_body, q("a:p"))
        ppr = copy.deepcopy(ppr) if ppr is not None else etree.Element(q("a:pPr"))
        if op.get("align"):
            ppr.set("algn", op["align"])
        if op.get("space_after") is not None:
            for old_spc in ppr.findall("a:spcAft", NS):
                ppr.remove(old_spc)
            spc = etree.Element(q("a:spcAft"))
            etree.SubElement(spc, q("a:spcPts")).set("val", str(int(float(op["space_after"]) * 100)))
            # pPr children order: lnSpc, spcBef, spcAft, bu*, tabLst, defRPr, extLst
            after = [c for c in ppr if etree.QName(c).localname in {"lnSpc", "spcBef"}]
            ppr.insert(ppr.index(after[-1]) + 1 if after else 0, spc)
        if len(ppr) or ppr.attrib:
            p.append(ppr)
        runs = para if isinstance(para, list) else [{"t": para}]
        for spec in runs:
            if spec["t"]:
                p.append(make_run(rpr, spec, op, fonts))
        if end is not None:
            end = copy.deepcopy(end)
            if op.get("size"):
                end.set("sz", str(int(float(op["size"]) * 100)))
            p.append(end)
    if op.get("wrap"):
        tx_body.find("a:bodyPr", NS).set("wrap", "square")
    if op.get("autofit"):
        body_pr = tx_body.find("a:bodyPr", NS)
        for child in list(body_pr):
            if etree.QName(child).localname in {"noAutofit", "spAutoFit", "normAutofit"}:
                body_pr.remove(child)
        body_pr.insert(0, etree.Element(q("a:normAutofit")))


def op_text(shape, op, fonts):
    tx = shape.find("p:txBody", NS)
    if tx is None:
        sys.exit(f"Error: {op['slide']}: shape {op.get('shape') or op.get('id')!r} has no text body")
    fill_paragraphs(tx, op["text"], op, fonts)


def op_table(shape, op, fonts):
    tbl = shape.find(".//a:tbl", NS)
    rows = tbl.findall("a:tr", NS)
    ncols = len(tbl.findall("a:tblGrid/a:gridCol", NS))
    header, body = op["rows"][0], op["rows"][1:]
    body_tpl = copy.deepcopy(rows[1] if len(rows) > 1 else rows[0])
    for r in rows[1:]:
        tbl.remove(r)
    for spec in [header] + body:
        if len(spec) != ncols:
            sys.exit(f"Error: {op['slide']}: table has {ncols} columns, row {spec} has {len(spec)}")
    for tr in [rows[0]] + [copy.deepcopy(body_tpl) for _ in body]:
        if tr is not rows[0]:
            tbl.append(tr)
    all_rows = tbl.findall("a:tr", NS)
    for ri, (tr, spec) in enumerate(zip(all_rows, [header] + body)):
        for tc, value in zip(tr.findall("a:tc", NS), spec):
            for attr in ("gridSpan", "hMerge", "vMerge", "rowSpan"):
                tc.attrib.pop(attr, None)
            cell_op = dict(op)
            if ri == 0 and op.get("header_color"):
                cell_op["color"] = op["header_color"]
            fill_paragraphs(tc.find("a:txBody", NS), value if isinstance(value, list) else [value], cell_op, fonts)
            if ri == 0 and op.get("header_fill"):
                tcpr = tc.find("a:tcPr", NS)
                if tcpr is None:
                    tcpr = etree.SubElement(tc, q("a:tcPr"))
                set_fill(tcpr, op["header_fill"], before_tags=("lnL", "lnR", "lnT", "lnB", "lnTlToBr", "lnBlToTr", "cell3D"))


def op_add_image(root: Path, slide: str, tree, op):
    sp_tree = tree.find(".//p:spTree", NS)
    ids = [int(e.get("id")) for e in tree.iter(q("p:cNvPr")) if e.get("id", "").isdigit()]
    new_id = max(ids, default=1) + 1
    pic = etree.fromstring(
        f'<p:pic xmlns:p="{P}" xmlns:a="{A}" xmlns:r="{R}">'
        f'<p:nvPicPr><p:cNvPr id="{new_id}" name="Picture {new_id}"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>'
        f'<p:blipFill><a:blip r:embed="rIdX"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
        f'<p:spPr><a:xfrm><a:off x="{int(float(op["x"]) * EMU)}" y="{int(float(op["y"]) * EMU)}"/>'
        f'<a:ext cx="{int(float(op["w"]) * EMU)}" cy="{int(float(op["h"]) * EMU)}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>')
    sp_tree.append(pic)
    op_image(root, slide, pic, {"image": op["add_image"], "alt": op.get("alt")})


def op_image(root: Path, slide: str, shape, op):
    from PIL import Image
    src = Path(op["image"])
    media = root / "ppt/media"
    n = 1
    while (media / f"image{n}{src.suffix.lower()}").exists():
        n += 1
    dst = media / f"image{n}{src.suffix.lower()}"
    shutil.copy2(src, dst)
    ext = src.suffix.lower().lstrip(".")
    ct = root / "[Content_Types].xml"
    cts = ct.read_text(encoding="utf-8")
    if f'Extension="{ext}"' not in cts:
        mime = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "gif": "image/gif", "svg": "image/svg+xml"}[ext]
        ct.write_text(cts.replace("<Default ", f'<Default Extension="{ext}" ContentType="{mime}"/><Default ', 1), encoding="utf-8")
    rels_path = root / "ppt/slides/_rels" / f"{slide}.rels"
    rels = rels_path.read_text(encoding="utf-8")
    used = {int(x) for x in re.findall(r'Id="rId(\d+)"', rels)}
    rid = f"rId{max(used, default=0) + 1}"
    rels = rels.replace("</Relationships>", f'<Relationship Id="{rid}" Type="{IMAGE_REL}" Target="../media/{dst.name}"/></Relationships>')
    rels_path.write_text(rels, encoding="utf-8")
    if op.get("alt"):
        shape.find("./*/p:cNvPr", NS).set("descr", op["alt"])
    blip = shape.find(".//a:blip", NS)
    blip.set(q("r:embed"), rid)
    for ext_el in blip.findall("a:extLst", NS):  # drop HD-photo / artistic effects tied to the old image
        blip.remove(ext_el)
    blip_fill = blip.getparent()
    for old in blip_fill.findall("a:srcRect", NS):
        blip_fill.remove(old)
    ext_box = shape.find(".//a:xfrm/a:ext", NS)
    if ext_box is not None and ext != "svg":
        iw, ih = Image.open(dst).size
        fw, fh = int(ext_box.get("cx")), int(ext_box.get("cy"))
        img_ratio, frame_ratio = iw / ih, fw / fh
        rect = etree.Element(q("a:srcRect"))
        if img_ratio > frame_ratio:  # too wide: crop left/right
            cut = int((1 - frame_ratio / img_ratio) / 2 * 100000)
            rect.set("l", str(cut)); rect.set("r", str(cut))
        elif img_ratio < frame_ratio:  # too tall: crop top/bottom
            cut = int((1 - img_ratio / frame_ratio) / 2 * 100000)
            rect.set("t", str(cut)); rect.set("b", str(cut))
        blip.addnext(rect)


def op_geometry(shape, op):
    xfrm = shape.find("./p:spPr/a:xfrm", NS)
    if xfrm is None:
        xfrm = shape.find("./p:grpSpPr/a:xfrm", NS)
    if xfrm is None:
        xfrm = shape.find("./p:xfrm", NS)
    off, ext = xfrm.find("a:off", NS), xfrm.find("a:ext", NS)
    for key, el, attr in (("x", off, "x"), ("y", off, "y"), ("w", ext, "cx"), ("h", ext, "cy")):
        if key in op:
            el.set(attr, str(int(float(op[key]) * EMU)))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("workdir")
    ap.add_argument("edits")
    ap.add_argument("--tokens")
    args = ap.parse_args()
    root = Path(args.workdir)
    ops = json.loads(Path(args.edits).read_text(encoding="utf-8"))
    fonts = json.loads(Path(args.tokens).read_text(encoding="utf-8")).get("fonts", {}) if args.tokens else {}

    trees = {}
    for op in ops:
        slide = op["slide"]
        if slide not in trees:
            trees[slide] = etree.parse(str(root / "ppt/slides" / slide))
        if "add_image" in op:
            op_add_image(root, slide, trees[slide], op)
            continue
        shape = find_shape(trees[slide], op)
        if op.get("delete"):
            shape.getparent().remove(shape)
            continue
        if "text" in op:
            op_text(shape, op, fonts)
        if "rows" in op:
            op_table(shape, op, fonts)
        if "image" in op:
            op_image(root, slide, shape, op)
        if any(k in op for k in ("x", "y", "w", "h")):
            op_geometry(shape, op)
    for slide, tree in trees.items():
        tree.write(str(root / "ppt/slides" / slide), xml_declaration=True, encoding="UTF-8", standalone=True)
    print(f"Applied {len(ops)} edit(s) to {len(trees)} slide(s)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
