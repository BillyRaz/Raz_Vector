"""RAZ Volume 03 - Original Art Deco packaging frame."""

from core.scene import Scene
from core.style import Style
from core.provenance import ProvenanceRecord
from exporters.svg import export_svg
from exporters.eps import export_eps
from pathlib import Path
import math

W, H = 4000, 3000
BG = "#102820"
GOLD = "#D7B674"

scene = Scene(
    width=W,
    height=H,
    background=BG,
    title="Luxury Emerald Art Deco Frame",
    collection="vol3_packaging",
    preset="emerald_art_deco",
    seamless=False,
    metadata={"volume": "Vol. 03"},
    provenance=ProvenanceRecord(
        design_id="VOL3-D-001",
        title="Luxury Emerald Art Deco Frame",
        collection="vol3_packaging",
        preset="emerald_art_deco",
        design_parameters={"width": W, "height": H},
    ),
)

g = scene.add_layer("Geometric Ornament")

def stroke(width=12):
    return Style(
        stroke=GOLD,
        stroke_width=width,
        stroke_linejoin="miter"
    )

# Architectural outer borders
for margin, sw in [(160, 16), (220, 7), (280, 12)]:
    g.add_rect(
        margin, margin,
        W-2*margin, H-2*margin,
        stroke(sw)
    )

# Symmetric stepped corner ornaments
for sx in (1, -1):
    for sy in (1, -1):
        x = 300 if sx == 1 else W-300
        y = 300 if sy == 1 else H-300

        for i in range(7):
            a = i * 70
            b = 490 - i * 70
            g.add_polyline(
                [
                    (x+sx*a, y),
                    (x+sx*a, y+sy*b),
                    (x, y+sy*b)
                ],
                stroke(10)
            )

# Double octagonal central frame
for inset, sw in [(0, 20), (100, 8)]:
    l, r = 900+inset, 3100-inset
    t, b = 650+inset, 2350-inset
    c = 350

    points = [
        (l+c,t), (r-c,t),
        (r,t+c), (r,b-c),
        (r-c,b), (l+c,b),
        (l,b-c), (l,t+c)
    ]
    g.add_polygon(points, stroke(sw))

# Symmetrical fan ornaments
for sy in (1, -1):
    y = 650 if sy == 1 else 2350

    for i in range(9):
        dx = (i-4)*100
        g.add_line(
            2000, y,
            2000+dx,
            y-sy*(330-abs(i-4)*30),
            stroke(8)
        )

# Diamond decorations
for y in (980, 2020):
    g.add_polygon(
        [(2000,y-100),(2070,y),
         (2000,y+100),(1930,y)],
        Style(fill=GOLD)
    )

# Side accent motifs
for x in (560, 3440):
    for y in (1350, 1500, 1650):
        g.add_polygon(
            [(x,y-50),(x+50,y),
             (x,y+50),(x-50,y)],
            Style(fill=GOLD)
        )

# Export using the existing RAZ backend
root = Path(__file__).resolve().parents[1]
out = root / "output_vol3"
name = "vol3_d_001_emerald_art_deco"

svg = export_svg(scene, out/"svg"/f"{name}.svg")
eps = export_eps(scene, out/"eps"/f"{name}.eps")

print("SVG:", svg)
print("EPS:", eps.path)
print("Vector paths:", eps.path_count)
print("Warnings:", eps.warnings)
print("Unsupported effects:", eps.unsupported_effects)
