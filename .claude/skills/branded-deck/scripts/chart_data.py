"""Replace the data of native charts in a packed .pptx and recolour their
series. Updates both the chart XML and the embedded workbook, so the chart
stays editable in PowerPoint ("Edit Data" shows the new numbers).

Usage:
    python chart_data.py deck.pptx charts.json [-o out.pptx]   # default: edit in place

charts.json:
  [{"slide": 5,                         # 1-based position in the deck
    "shape": "图表 1",                   # optional; default = first chart on the slide
    "categories": ["Q1", "Q2", "Q3"],
    "series": [{"name": "Reach (M)", "values": [1.2, 2.4, 3.1]},
               {"name": "CTR %",     "values": [0.8, 1.1, 1.4]}],
    "colors": ["7030A0", "B25EEF"],     # optional; applied to series in order
    "number_format": "0.0"}]            # optional

Series fill the chart's plots in order (for a bar+line combo, the bar plot's
series come first). Keep the template chart's series count per plot unless
you intend to change the chart's structure.
"""
import argparse
import json
import sys

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.chart.plot import LinePlot, XyPlot


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("deck")
    ap.add_argument("edits")
    ap.add_argument("-o", "--out")
    args = ap.parse_args()
    prs = Presentation(args.deck)
    edits = json.load(open(args.edits, encoding="utf-8"))
    for e in edits:
        slide = prs.slides[e["slide"] - 1]
        charts = [s for s in slide.shapes if s.has_chart and (not e.get("shape") or s.name == e["shape"])]
        if not charts:
            sys.exit(f"Error: no chart on slide {e['slide']} matching {e.get('shape')!r}")
        chart = charts[0].chart
        data = CategoryChartData(number_format=e.get("number_format", "General"))
        data.categories = e["categories"]
        for s in e["series"]:
            if len(s["values"]) != len(e["categories"]):
                sys.exit(f"Error: series {s['name']!r} has {len(s['values'])} values for {len(e['categories'])} categories")
            data.add_series(s["name"], s["values"])
        chart.replace_data(data)
        colors = e.get("colors") or []
        i = 0
        for plot in chart.plots:
            is_line = isinstance(plot, (LinePlot, XyPlot))
            for series in plot.series:
                if i < len(colors):
                    rgb = RGBColor.from_string(colors[i].lstrip("#").upper())
                    if is_line:
                        series.format.line.color.rgb = rgb
                        if series.marker is not None:
                            series.marker.format.fill.solid()
                            series.marker.format.fill.fore_color.rgb = rgb
                            series.marker.format.line.color.rgb = rgb
                    else:
                        series.format.fill.solid()
                        series.format.fill.fore_color.rgb = rgb
                i += 1
    prs.save(args.out or args.deck)
    print(f"Updated {len(edits)} chart(s) -> {args.out or args.deck}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
