"""Render every slide of a .pptx to PNG for visual QA.

Uses PowerPoint (Windows, via COM) when available — it renders the deck's
real fonts exactly as the audience will see them. Otherwise falls back to
LibreOffice + pdftoppm through the official pptx skill's soffice wrapper.

Usage:
    python render.py deck.pptx out_dir [--width 1280] [--pptx-scripts DIR]
Prints the absolute path of each PNG written.
"""
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


def render_powerpoint(deck: Path, out: Path, width: int) -> bool:
    if os.name != "nt":
        return False
    height = width * 9 // 16
    ps = f"""
$ErrorActionPreference = 'Stop'
$app = New-Object -ComObject PowerPoint.Application
$p = $app.Presentations.Open('{deck}', $true, $false, $false)
foreach ($s in $p.Slides) {{ $s.Export('{out}\\slide-' + ('{{0:D2}}' -f $s.SlideIndex) + '.png', 'PNG', {width}, {height}) }}
$p.Close()
if ($app.Presentations.Count -eq 0) {{ $app.Quit() }}
"""
    res = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps],
                         capture_output=True, text=True)
    return res.returncode == 0


def render_libreoffice(deck: Path, out: Path, scripts: Path | None) -> bool:
    if scripts is None or not shutil.which("pdftoppm"):
        return False
    res = subprocess.run([sys.executable, str(scripts / "office/soffice.py"), "--headless",
                          "--convert-to", "pdf", "--outdir", str(out), str(deck)], cwd=scripts)
    pdf = out / (deck.stem + ".pdf")
    if res.returncode != 0 or not pdf.exists():
        return False
    subprocess.run(["pdftoppm", "-png", "-r", "110", str(pdf), str(out / "slide")], check=True)
    return True


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("deck")
    ap.add_argument("out_dir")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--pptx-scripts")
    args = ap.parse_args()
    deck, out = Path(args.deck).resolve(), Path(args.out_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("slide-*.png"):
        old.unlink()
    ok = render_powerpoint(deck, out, args.width) or render_libreoffice(
        deck, out, Path(args.pptx_scripts) if args.pptx_scripts else None)
    if not ok:
        sys.exit("Could not render: needs PowerPoint (Windows) or LibreOffice + pdftoppm (pass --pptx-scripts)")
    for png in sorted(out.glob("slide-*.png")):
        print(png)


if __name__ == "__main__":
    main()
