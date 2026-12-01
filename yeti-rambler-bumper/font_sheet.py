#!/usr/bin/env python3
"""Font options sheet: the name in each bundled font on a strip of the 60 mm band, drawn from
OpenSCAD's own text outlines (so it's exactly what would be extruded).

Each font is scaled so the name is --len long (what you can read from one side of the bottle),
with capitals no taller than --cap-max. Per font it reports the capital height, how far round the
bottle the name goes, and the thinnest stroke (the narrowest part of any letter), which matters
for raised TPU letters.

    python3 font_sheet.py                          # img/font_options.png
    python3 font_sheet.py --group blackletter      # img/font_options_blackletter.png
    python3 font_sheet.py --name Kuraara --len 95 --cap-max 30 --bottle-d 86 --band-h 60

Needs OpenSCAD 2021+, shapely, matplotlib.
"""
import argparse, math, pathlib, re, subprocess, tempfile
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
from shapely.geometry import Polygon
from shapely.ops import unary_union

HERE = pathlib.Path(__file__).resolve().parent
NUM = r"-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?"

# (OpenSCAD font name, file in fonts/, one-line description)
FONTS = [
    ("Alfa Slab One:style=Regular", "AlfaSlabOne-Regular.ttf", "heavy slab serif"),
    ("Roboto Slab:style=Black", "RobotoSlab-Black.ttf", "cleaner slab serif"),
    ("Archivo Black:style=Regular", "ArchivoBlack-Regular.ttf", "heavy grotesque sans"),
    ("Montserrat:style=Black", "Montserrat-Black.ttf", "wide geometric sans"),
    ("Oswald:style=Bold", "Oswald-Bold.ttf", "condensed sans"),
    ("Bebas Neue:style=Regular", "BebasNeue-Regular.ttf", "tall condensed capitals"),
    ("Russo One:style=Regular", "RussoOne-Regular.ttf", "squared, technical"),
    ("Black Ops One:style=Regular", "BlackOpsOne-Regular.ttf", "stencil, military"),
    ("Permanent Marker:style=Regular", "PermanentMarker-Regular.ttf", "hand-lettered marker"),
    ("Kaushan Script:style=Regular", "KaushanScript-Regular.ttf", "brush script"),
]

# Open-licence blackletter (Old English / gothic) fonts
BLACKLETTER = [
    ("UnifrakturCook:style=Bold", "UnifrakturCook-Bold.ttf", "heavy textura"),
    ("Grenze Gotisch:style=Black", "GrenzeGotisch-Black.ttf", "condensed textura"),
    ("Texturina:style=72pt Black", "Texturina-Black.ttf", "textura, easier to read"),
    ("UnifrakturMaguntia:style=Book", "UnifrakturMaguntia-Book.ttf", "classic fraktur"),
    ("Pirata One:style=Regular", "PirataOne-Regular.ttf", "simplified blackletter"),
    ("New Rocker:style=Regular", "NewRocker-Regular.ttf", "decorative rock blackletter"),
]
GROUPS = {"main": (FONTS, "font_options.png"), "blackletter": (BLACKLETTER, "font_options_blackletter.png")}


def svg_rings(text):
    rings = []
    for d in re.findall(r'<path d="([^"]*)"', text):
        for chunk in d.split("M"):
            pts = [(float(x), -float(y)) for x, y in re.findall(rf"({NUM}),({NUM})", chunk)]
            if len(pts) >= 3:
                rings.append(pts)
    return rings


def outline(font, file, text, size, work):
    """The text as shapely geometry, from OpenSCAD's own outlines (even-odd fill)."""
    scad = work / "t.scad"
    scad.write_text(f'use <{HERE / "fonts" / file}>\n$fn = 48;\n'
                    f'text("{text}", size = {size}, font = "{font}", halign = "center", '
                    f'valign = "baseline");\n')
    svg = work / "t.svg"
    r = subprocess.run(["openscad", "-o", str(svg), str(scad)], capture_output=True, text=True)
    if r.returncode or not svg.exists():
        raise RuntimeError(r.stderr[-600:])
    geom = None
    for ring in svg_rings(svg.read_text()):
        p = Polygon(ring).buffer(0)
        geom = p if geom is None else geom.symmetric_difference(p)
    return geom


def thinnest_stroke(g, step=0.05, limit=4.0):
    """Approximate thinnest stroke: twice the erosion radius at which a letter first splits apart
    or loses a part (a stroke that narrow disappears)."""
    n0 = len(getattr(g, "geoms", [g]))
    a0 = g.area
    r = step
    while r < limit:
        e = g.buffer(-r)
        n = len(getattr(e, "geoms", [e])) if not e.is_empty else 0
        if n != n0:
            return 2 * r
        r += step
    return 2 * limit


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="Kuraara")
    ap.add_argument("--len", type=float, default=95.0, help="name length, mm")
    ap.add_argument("--cap-max", type=float, default=30.0, help="tallest capitals allowed, mm")
    ap.add_argument("--bottle-d", type=float, default=86.0, help="bottle diameter, mm")
    ap.add_argument("--band-h", type=float, default=60.0, help="band height, mm")
    ap.add_argument("--group", choices=GROUPS, default="main")
    ap.add_argument("--out", help="default img/<font_options...>.png for the group")
    a = ap.parse_args()
    fonts, fname = GROUPS[a.group]
    a.out = a.out or str(HERE / "img" / fname)

    circ = math.pi * a.bottle_d
    rows = []
    with tempfile.TemporaryDirectory() as tmp:
        work = pathlib.Path(tmp)
        for i, (font, file, desc) in enumerate(fonts, 1):
            h = outline(font, file, "H", 10, work)
            cap10 = h.bounds[3] - h.bounds[1]
            g10 = outline(font, file, a.name, 10, work)
            w10 = g10.bounds[2] - g10.bounds[0]
            size = min(10 * a.len / w10, 10 * a.cap_max / cap10)
            g = outline(font, file, a.name, size, work)
            x0, y0, x1, y1 = g.bounds
            cap = cap10 * size / 10
            rows.append(dict(i=i, font=font, desc=desc, g=g, w=x1 - x0, cx=(x0 + x1) / 2,
                             lo=y0, hi=y1, cap=cap, stroke=thinnest_stroke(g)))
            print(f"{i:2d} {font:34s} cap {cap:5.1f}  {x1 - x0:6.1f} mm  "
                  f"{360 * (x1 - x0) / circ:5.0f}°  thinnest {rows[-1]['stroke']:.1f} mm")

    strip = max(r["w"] for r in rows) + 24
    fig, axes = plt.subplots(len(rows), 1, figsize=(5.4, 2.3 * len(rows)))
    for ax, r in zip(axes, rows):
        ax.add_patch(plt.Rectangle((-strip / 2, 0), strip, a.band_h, fc="#2b2f36", ec="none"))
        base = a.band_h / 2 - r["cap"] / 2         # cap band centred on the band
        for poly in getattr(r["g"], "geoms", [r["g"]]):
            ext = [(x - r["cx"], y + base) for x, y in poly.exterior.coords]
            ax.add_patch(MPoly(ext, fc="#f2c230", ec="none"))
            for hole in poly.interiors:
                ax.add_patch(MPoly([(x - r["cx"], y + base) for x, y in hole.coords],
                                   fc="#2b2f36", ec="none"))
        ax.set_xlim(-strip / 2, strip / 2)
        ax.set_ylim(-1, a.band_h + 1)
        ax.set_aspect("equal")
        ax.axis("off")
        flag = "  ⚠ thin for TPU" if r["stroke"] < 1.4 else ""
        ax.set_title(f"{r['i']}.  {r['font'].split(':')[0]}  ({r['desc']})", loc="left",
                     fontsize=11, fontweight="bold")
        ax.text(strip / 2, -0.5, f"capitals {r['cap']:.0f} mm · {r['w']:.0f} mm long, "
                f"{360 * r['w'] / circ:.0f}° round · thinnest stroke ~{r['stroke']:.1f} mm{flag}",
                ha="right", va="top", fontsize=8, color="#444")
    fig.suptitle(f"\"{a.name}\" on a {a.band_h:g} mm band, about {a.len:g} mm long "
                 f"\n(Ø{a.bottle_d:g} bottle, {circ:.0f} mm round)", fontsize=11, y=0.998)
    fig.tight_layout(rect=(0, 0, 1, 0.99))
    pathlib.Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(a.out, dpi=120)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
