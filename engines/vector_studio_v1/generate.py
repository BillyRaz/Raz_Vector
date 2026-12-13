import math
from pathlib import Path

OUT = Path("output")
OUT.mkdir(exist_ok=True)

W, H = 3200, 2000

PALETTE = [
    "#071525",
    "#123451",
    "#176B87",
    "#35B9BB",
    "#A5E8DD",
]

eps = [
    "%!PS-Adobe-3.0 EPSF-3.0",
    f"%%BoundingBox: 0 0 {W} {H}",
    f"%%HiResBoundingBox: 0 0 {W} {H}",
    "%%LanguageLevel: 2",
    "%%Pages: 1",
    "%%EndComments",
]

def color(hex_color):
    h = hex_color.lstrip("#")
    rgb = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    eps.append("%.5f %.5f %.5f setrgbcolor" % tuple(rgb))

def polygon(points, fill):
    color(fill)
    eps.append("newpath")
    x, y = points[0]
    eps.append(f"{x:.3f} {y:.3f} moveto")
    for x, y in points[1:]:
        eps.append(f"{x:.3f} {y:.3f} lineto")
    eps.append("closepath fill")

# Full-size background
polygon([(0,0), (W,0), (W,H), (0,H)], PALETTE[0])

# Layered mathematical waves
for layer in range(4):
    points = [(0, 0)]
    base = 1350 - layer * 260

    for x in range(0, W + 1, 10):
        y = (
            base
            + 160 * math.sin(x / 460 + layer * 0.6)
            + 75 * math.cos(x / 230 + layer * 0.3)
        )
        points.append((x, y))

    points.append((W, 0))
    polygon(points, PALETTE[layer + 1])

eps.extend(["showpage", "%%EOF"])

path = OUT / "Ocean_Waves_001.eps"
path.write_text("\n".join(eps) + "\n")

print("RAZ VECTOR STUDIO")
print(f"Created: {path.resolve()}")
print(f"Dimensions: {W} x {H}")
print(f"Artwork area: {W * H / 1e6:.2f} MP")
print(f"Size: {path.stat().st_size / 1024:.2f} KB")
