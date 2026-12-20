"""Assemble a new deck from template slides, then pack it.

The template is a finished deck, so new decks are built by *selecting* its
slides (by 1-based position in the template), duplicating any that are used
more than once, dropping everything else, and editing the survivors.

Uses the official pptx skill's add_slide.py and clean.py for the package
bookkeeping (pass that skill's scripts/ directory as --pptx-scripts).

Usage:
    python build_deck.py build --template T.pptx --plan plan.json --workdir W --pptx-scripts DIR
    python build_deck.py pack  --workdir W --out deck.pptx

plan.json:
    {"slides": [21, 4, 12, 9, 13, 13, "slideLayout12.xml", 20]}
  Integers are template positions; a "slideLayoutN.xml" string adds an empty
  slide on that layout (it inherits the layout's chrome, e.g. a footer).
  or with labels (ignored by the script, useful for you):
    {"slides": [{"source": 21, "purpose": "cover"}, ...]}

`build` prints a table mapping each output position to the slide file you
must edit inside W/ppt/slides/.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path


# Child scripts print non-ASCII; force UTF-8 so Windows consoles (e.g. GBK) don't break decoding.
CHILD_ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}


def slide_order(root: Path) -> list[tuple[str, str, str]]:
    """[(sldId element, rId, slide file)] in deck order."""
    pres = (root / "ppt/presentation.xml").read_text(encoding="utf-8")
    rels = (root / "ppt/_rels/presentation.xml.rels").read_text(encoding="utf-8")
    rid2file = {}
    for m in re.finditer(r"<Relationship\b[^>]*>", rels):
        el = m.group(0)
        t = re.search(r'Target="(?:/ppt/)?slides/([^"]+)"', el)
        if t:
            rid2file[re.search(r'\bId="([^"]+)"', el).group(1)] = t.group(1)
    lst = re.search(r"<p:sldIdLst>(.*?)</p:sldIdLst>", pres, re.S).group(1)
    out = []
    for el in re.findall(r"<p:sldId\b[^>]*/>", lst):
        rid = re.search(r'r:id="([^"]+)"', el).group(1)
        out.append((el, rid, rid2file[rid]))
    return out


def next_free(dir_: Path, stem: str, ext: str) -> Path:
    n = 1
    while (dir_ / f"{stem}{n}{ext}").exists():
        n += 1
    return dir_ / f"{stem}{n}{ext}"


def add_override(root: Path, part: str, ctype: str) -> None:
    ct = root / "[Content_Types].xml"
    xml = ct.read_text(encoding="utf-8")
    if f'PartName="{part}"' not in xml:
        xml = xml.replace("</Types>", f'<Override PartName="{part}" ContentType="{ctype}"/></Types>')
        ct.write_text(xml, encoding="utf-8")


def clone_charts(root: Path, slide: str) -> None:
    """Give a duplicated slide its own copy of every chart it references, so
    editing its data doesn't also change the source slide."""
    rels_path = root / "ppt/slides/_rels" / f"{slide}.rels"
    rels = rels_path.read_text(encoding="utf-8")
    charts_dir = root / "ppt/charts"
    ct_xml = (root / "[Content_Types].xml").read_text(encoding="utf-8")

    def ctype_of(part: str) -> str:
        m = re.search(rf'PartName="{re.escape(part)}" ContentType="([^"]+)"', ct_xml)
        return m.group(1) if m else ""

    for m in re.finditer(r'<Relationship\b[^>]*Type="[^"]*/relationships/chart"[^>]*>', rels):
        el = m.group(0)
        target = re.search(r'Target="\.\./charts/([^"]+)"', el).group(1)
        new_chart = next_free(charts_dir, "chart", ".xml")
        shutil.copy2(charts_dir / target, new_chart)
        add_override(root, f"/ppt/charts/{new_chart.name}", ctype_of(f"/ppt/charts/{target}"))
        src_crels = charts_dir / "_rels" / f"{target}.rels"
        if src_crels.exists():
            crels = src_crels.read_text(encoding="utf-8")
            for sub in re.findall(r'Target="([^"]+)"', crels):
                src = (charts_dir / sub).resolve()
                if not src.exists():
                    continue
                stem = re.sub(r"\d+$", "", src.stem)
                dst = next_free(src.parent, stem, src.suffix)
                shutil.copy2(src, dst)
                rel_target = sub.rsplit("/", 1)[0] + "/" + dst.name if "/" in sub else dst.name
                crels = crels.replace(f'Target="{sub}"', f'Target="{rel_target}"')
                part = "/" + dst.relative_to(root).as_posix()
                ctype = ctype_of("/" + src.relative_to(root).as_posix())
                if ctype:
                    add_override(root, part, ctype)
            (charts_dir / "_rels" / f"{new_chart.name}.rels").write_text(crels, encoding="utf-8")
        rels = rels.replace(el, el.replace(f"../charts/{target}", f"../charts/{new_chart.name}"))
    rels_path.write_text(rels, encoding="utf-8")


def scrub_template_residue(root: Path, files: list[str]) -> None:
    """Template content hides outside the visible slide too: speaker notes
    and picture alt text (which can even hold the author's file paths).
    Blank the notes text and drop alt text; fill_slots.py sets new alt text
    for images it places."""
    for f in files:
        slide = root / "ppt/slides" / f
        xml = slide.read_text(encoding="utf-8")
        slide.write_text(re.sub(r'\sdescr="[^"]*"', "", xml), encoding="utf-8")
        rels = (root / "ppt/slides/_rels" / f"{f}.rels")
        m = re.search(r'Target="\.\./notesSlides/([^"]+)"', rels.read_text(encoding="utf-8")) if rels.exists() else None
        if not m:
            continue
        notes = root / "ppt/notesSlides" / m.group(1)
        nxml = notes.read_text(encoding="utf-8")
        # Empty every paragraph of the notes body placeholder, keep the slide-number field.
        def blank_body(sp: re.Match) -> str:
            block = sp.group(0)
            if 'type="body"' not in block:
                return block
            return re.sub(r"<a:p>.*?</a:p>|<a:p\b[^>]*/>", "", block, flags=re.S).replace(
                "</p:txBody>", "<a:p><a:endParaRPr lang=\"en-US\"/></a:p></p:txBody>")
        nxml = re.sub(r"<p:sp>.*?</p:sp>", blank_body, nxml, flags=re.S)
        notes.write_text(nxml, encoding="utf-8")


def build(args) -> None:
    template, work = Path(args.template), Path(args.workdir).resolve()
    scripts = Path(args.pptx_scripts)
    plan = json.loads(Path(args.plan).read_text(encoding="utf-8"))["slides"]
    sources = [p["source"] if isinstance(p, dict) else p for p in plan]

    if work.exists():
        shutil.rmtree(work)
    with zipfile.ZipFile(template) as zf:
        zf.extractall(work)

    order = slide_order(work)
    n = len(order)
    bad = [s for s in sources if not (isinstance(s, str) and re.fullmatch(r"slideLayout\d+\.xml", s)
                                      and (work / "ppt/slideLayouts" / s).exists())
           and not (isinstance(s, int) and 1 <= s <= n)]
    if bad:
        sys.exit(f"Error: template has {n} slides; invalid sources {bad}")

    used: set[int] = set()
    files: list[str] = []
    for s in sources:
        src_file = s if isinstance(s, str) else order[s - 1][2]
        if isinstance(s, int) and s not in used:
            used.add(s)
            files.append(src_file)
            continue
        res = subprocess.run(
            [sys.executable, str(scripts / "add_slide.py"), str(work.resolve()), src_file],
            cwd=scripts, capture_output=True, text=True, encoding="utf-8", env=CHILD_ENV)
        if res.returncode != 0:
            sys.exit(f"add_slide.py failed: {res.stderr or res.stdout}")
        new = re.search(r"Created ppt/slides/(slide\d+\.xml)", res.stdout).group(1)
        clone_charts(work, new)
        files.append(new)

    # Rewrite <p:sldIdLst> to exactly the planned order.
    current = {f: el for el, _, f in slide_order(work)}
    pres_path = work / "ppt/presentation.xml"
    pres = pres_path.read_text(encoding="utf-8")
    new_lst = "".join(current[f] for f in files)
    pres = re.sub(r"<p:sldIdLst>.*?</p:sldIdLst>", f"<p:sldIdLst>{new_lst}</p:sldIdLst>", pres, flags=re.S)
    pres_path.write_text(pres, encoding="utf-8")

    res = subprocess.run([sys.executable, str(scripts / "clean.py"), str(work.resolve())],
                         cwd=scripts, capture_output=True, text=True, encoding="utf-8", env=CHILD_ENV)
    if res.returncode != 0:
        sys.exit(f"clean.py failed: {res.stderr or res.stdout}")

    scrub_template_residue(work, files)

    print("Output position -> file to edit (template source)")
    for i, (f, s) in enumerate(zip(files, sources), 1):
        label = plan[i - 1].get("purpose", "") if isinstance(plan[i - 1], dict) else ""
        origin = f"blank on {s}" if isinstance(s, str) else f"template slide {s}"
        print(f"  {i:>2}: ppt/slides/{f}  ({origin}) {label}")


def pack(args) -> None:
    work, out = Path(args.workdir), Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(work / "[Content_Types].xml", "[Content_Types].xml")
        for p in sorted(work.rglob("*")):
            if p.is_file() and p.name != "[Content_Types].xml":
                zf.write(p, p.relative_to(work).as_posix())
    tmp.replace(out)
    print(f"Wrote {out} ({out.stat().st_size / 1e6:.1f} MB)")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("--template", required=True)
    b.add_argument("--plan", required=True)
    b.add_argument("--workdir", required=True)
    b.add_argument("--pptx-scripts", required=True, help="the official pptx skill's scripts/ directory")
    p = sub.add_parser("pack")
    p.add_argument("--workdir", required=True)
    p.add_argument("--out", required=True)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    build(args) if args.cmd == "build" else pack(args)


if __name__ == "__main__":
    main()
