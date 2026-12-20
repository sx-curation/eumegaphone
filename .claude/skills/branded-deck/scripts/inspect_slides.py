"""List every shape on one or more slides of an unpacked deck, with the
identifiers fill_slots.py needs (shape id + name), position, and the text of
each paragraph. Shapes nested inside groups are listed with indentation.

Usage:
    python inspect_slides.py <unpacked_dir>                      # all slides, in deck order
    python inspect_slides.py <unpacked_dir> slide21.xml slide4.xml
"""
import re
import sys
from pathlib import Path

from lxml import etree

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}
EMU = 914400
SHAPE_TAGS = {"sp", "pic", "grpSp", "graphicFrame", "cxnSp"}


def deck_order(root: Path) -> list[str]:
    pres = (root / "ppt/presentation.xml").read_text(encoding="utf-8")
    rels = (root / "ppt/_rels/presentation.xml.rels").read_text(encoding="utf-8")
    rid2file = {}
    for m in re.finditer(r"<Relationship\b[^>]*>", rels):
        el = m.group(0)
        t = re.search(r'Target="(?:/ppt/)?slides/([^"]+)"', el)
        if t:
            rid2file[re.search(r'\bId="([^"]+)"', el).group(1)] = t.group(1)
    return [rid2file[r] for r in re.findall(r'<p:sldId\b[^>]*r:id="([^"]+)"', pres)]


def layout_name(root: Path, slide: str) -> str:
    rels = (root / "ppt/slides/_rels" / f"{slide}.rels").read_text(encoding="utf-8")
    lay = re.search(r"slideLayouts/(slideLayout\d+\.xml)", rels).group(1)
    return lay


def describe(el, depth: int, out: list[str]) -> None:
    tag = etree.QName(el).localname
    nv = el.find(".//p:cNvPr", NS)
    sid, name = (nv.get("id"), nv.get("name")) if nv is not None else ("?", "?")
    pos = ""
    xfrm = el.find("./p:spPr/a:xfrm", NS)
    if xfrm is None:
        xfrm = el.find("./p:grpSpPr/a:xfrm", NS)
    if xfrm is None:
        xfrm = el.find("./p:xfrm", NS)
    if xfrm is not None and depth == 0:
        off, ext = xfrm.find("a:off", NS), xfrm.find("a:ext", NS)
        if off is not None and ext is not None:
            pos = " @x={:.2f} y={:.2f} w={:.2f} h={:.2f}in".format(
                int(off.get("x")) / EMU, int(off.get("y")) / EMU,
                int(ext.get("cx")) / EMU, int(ext.get("cy")) / EMU)
    ph = el.find(".//p:nvPr/p:ph", NS)
    phs = f" [placeholder {ph.get('type', 'body')}]" if ph is not None else ""
    kind = tag
    if tag == "graphicFrame":
        kind = "table" if el.find(".//a:tbl", NS) is not None else "chart/graphic"
    if tag == "pic":
        kind = "picture"
    out.append(f"{'  ' * depth}- {kind} id={sid} name='{name}'{pos}{phs}")
    if tag == "sp":
        for i, p in enumerate(el.findall("./p:txBody/a:p", NS)):
            text = "".join(t.text or "" for t in p.findall(".//a:t", NS))
            sizes = sorted({r.get("sz") for r in p.findall(".//a:rPr", NS) if r.get("sz")})
            sz = f" ({'/'.join(str(int(s) // 100) for s in sizes)}pt)" if sizes else ""
            out.append(f"{'  ' * depth}    p{i}{sz}: {text if text.strip() else '(empty)'}")
    if kind == "table":
        for ri, tr in enumerate(el.findall(".//a:tr", NS)):
            cells = ["".join(t.text or "" for t in tc.findall(".//a:t", NS)) for tc in tr.findall("a:tc", NS)]
            out.append(f"{'  ' * depth}    row{ri}: " + " | ".join(cells))
    if tag == "grpSp":
        for child in el:
            if etree.QName(child).localname in SHAPE_TAGS:
                describe(child, depth + 1, out)


def main() -> None:
    root = Path(sys.argv[1])
    slides = sys.argv[2:] or deck_order(root)
    order = deck_order(root)
    for s in slides:
        tree = etree.parse(str(root / "ppt/slides" / s))
        pos = order.index(s) + 1 if s in order else "-"
        out = [f"=== deck position {pos}: {s}  (layout {layout_name(root, s)})"]
        for child in tree.find(".//p:spTree", NS):
            if etree.QName(child).localname in SHAPE_TAGS:
                describe(child, 0, out)
        print("\n".join(out))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
