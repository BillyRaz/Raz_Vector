"""RAZ Anime Studio - Hair and Shading Study."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "vector_studio_v2"))

from core.scene import Scene
from core.style import Style
from anime_lineart import ink_curve
from anime_shading import (
    shading_group,
    cel_shadow,
    linear_material,
    soft_highlight,
)
from exporters.svg import export_svg
from exporters.raster import render_svg_to_png

OUT = Path("/sdcard/Download/RAZ_Anime_Studio")
OUT.mkdir(parents=True, exist_ok=True)

scene = Scene(
    width=960,
    height=560,
    background=None,
    title="Anime Hair Shading Study 001"
)

INK = "#30243E"

# Translate local vector geometry.

def shift(commands, dx, dy=0):
    result = []

    for cmd in commands:
        values = [
            v + (dx if i % 2 == 0 else dy)
            for i,v in enumerate(cmd[1:])
        ]
        result.append((cmd[0], *values))

    return result


# Organic hair-lock silhouette.

HAIR = [
    ("M", 90, 65),
    ("C", 20, 160, 70, 255, 145, 300),
    ("C", 220, 345, 245, 400, 210, 490),
    ("C", 320, 410, 285, 325, 210, 255),
    ("C", 150, 195, 130, 125, 190, 65),
    ("C", 155, 40, 115, 40, 90, 65),
    ("Z",),
]

SHADOW = [
    ("M", 190, 45),
    ("C", 95, 145, 135, 235, 195, 290),
    ("C", 265, 360, 250, 430, 210, 490),
    ("L", 340, 510),
    ("L", 340, 30),
    ("Z",),
]

HIGHLIGHT = [
    ("M", 100, 80),
    ("C", 45, 165, 100, 245, 155, 280),
    ("C", 115, 215, 85, 145, 120, 85),
    ("Q", 110, 75, 100, 80),
    ("Z",),
]

for index, mode in enumerate(
    ["cel", "soft", "hybrid"]
):
    dx = index * 320

    layer = scene.add_layer(mode)
    shape = shift(HAIR, dx)

    # Base material.

    if mode == "cel":
        base = "#C8B9E4"
    else:
        base = linear_material(
            scene,
            mode+"_base",
            [
                (0.0, "#FFF8FF"),
                (0.30, "#DED5F3"),
                (0.65, "#A998CB"),
                (1.0, "#62547D"),
            ],
            direction=(0,0,0.85,1)
        )

    layer.add_path(
        shape,
        Style(fill=base),
        id=mode+"_base_shape"
    )

    # All shading is clipped to the hair.

    shade = shading_group(
        scene, layer, mode+"_shade", shape
    )

    if mode == "cel":
        cel_shadow(
            shade,
            mode+"_shadow",
            shift(SHADOW, dx),
            "#796591"
        )

    elif mode == "hybrid":
        shadow_material = linear_material(
            scene,
            "hybrid_shadow_material",
            [
                (0, "#A28ABB"),
                (0.5, "#79618F"),
                (1, "#413650"),
            ]
        )

        cel_shadow(
            shade,
            mode+"_shadow",
            shift(SHADOW, dx),
            shadow_material
        )

    if mode != "cel":
        soft_highlight(
            scene, shade,
            mode+"_gloss",
            dx+113, 150, 75, 115,
            color="#FFFFFF",
            opacity=0.7
        )

    # Directional anime highlight shape.

    cel_shadow(
        shade,
        mode+"_highlight",
        shift(HIGHLIGHT, dx),
        "#FFF5FF",
        opacity=0.85 if mode=="cel" else 0.55
    )

    # Outer silhouette.

    layer.add_path(
        shape,
        Style(
            stroke=INK,
            stroke_width=3.5
        ),
        id=mode+"_outline"
    )

    # Variable-width internal lineart.

    for i in range(4):
        offset = i * 7

        ink_curve(
            shade,
            (dx+104+offset, 76),
            (dx+45+offset, 160),
            (dx+100+offset, 245),
            (dx+178+offset, 308),
            color="#78678F",
            start=0.1,
            peak=2.0+i*0.45,
            end=0.05,
            name=f"{mode}_strand_{i}"
        )

    print("Built:", mode)

# Native scene and vector export.

scene.save_json(OUT/"Hair_Study_001.scene.json")

svg = export_svg(
    scene,
    OUT/"Hair_Study_001.svg",
    include_background=False
)

render_svg_to_png(
    svg,
    OUT/"Hair_Study_001.png",
    width=960,
    height=560,
    background=None
)

print("\nRAZ ANIME STUDIO")
print("Layers:", len(scene.layers))
print("Paths:", scene.path_count())
print("Gradients:", len(scene.gradients))
print("Clipping masks:", len(scene.clips))
print("Output:", OUT)
