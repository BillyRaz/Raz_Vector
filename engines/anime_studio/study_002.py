"""RAZ Anime Studio - Eye API benchmark."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"vector_studio_v2"))

from core.scene import Scene
from anime_eyes import draw_eye
from exporters.svg import export_svg
from exporters.raster import render_svg_to_png

OUT = Path("/sdcard/Download/RAZ_Anime_Studio")
OUT.mkdir(parents=True,exist_ok=True)

scene = Scene(
    width=1024,
    height=640,
    background=None,
    title="RAZ Anime Eye Study 002"
)

styles = [
    ("elegant", "#39BD93", "#B8FFE1", "#163D46"),
    ("cute", "#9382DF", "#E9CFFF", "#30235E"),
    ("sharp", "#D99C39", "#FFF2A6", "#59341D"),
]

for i,(preset,base,light,dark) in enumerate(styles):

    layer = scene.add_layer(preset)
    y = 120+i*200

    for side,x in enumerate((290,734)):
        draw_eye(
            scene,
            layer,
            name=f"{preset}_{side}",
            cx=x,
            cy=y,
            width=310,
            height=150,
            preset=preset,
            iris_color=base,
            iris_light=light,
            iris_dark=dark,
            mirrored=(side==0),
            detail=32
        )

scene.save_json(OUT/"Eye_Study_002.scene.json")

svg = export_svg(
    scene,
    OUT/"Eye_Study_002.svg",
    include_background=False
)

render_svg_to_png(
    svg,
    OUT/"Eye_Study_002.png",
    width=1024,
    height=640,
    background=None
)

print("ANIME EYE BENCHMARK")
print("Eye presets:",len(styles))
print("Eyes: 6")
print("Paths:",scene.path_count())
print("Gradients:",len(scene.gradients))
print("Clips:",len(scene.clips))
print("Output:",OUT)
