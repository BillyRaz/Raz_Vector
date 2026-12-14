"""RAZ Anime Studio - Facial anatomy benchmark."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

sys.path.insert(
    0,str(HERE.parent/"vector_studio_v2")
)

from core.scene import Scene
from anime_face import draw_face
from exporters.svg import export_svg
from exporters.raster import render_svg_to_png

OUT = Path("/sdcard/Download/RAZ_Anime_Studio")
OUT.mkdir(parents=True,exist_ok=True)

scene = Scene(
    width=1200,
    height=640,
    background=None,
    title="RAZ Anime Face Study 003"
)

presets = [
    ("elegant",200),
    ("youthful",600),
    ("mature",1000),
]

for preset,x in presets:

    layer = scene.add_layer(preset)

    result = draw_face(
        scene,layer,
        name=preset,
        cx=x,
        top=65,
        width=300,
        height=440,
        preset=preset,
        skin_tone="porcelain",
        iris_color="#39BD93",
        iris_light="#B8FFE1",
        iris_dark="#163D46",
        expression="neutral",
        blush=True
    )

    print("Built:",preset)
    print("Landmarks:",len(result["landmarks"]))

scene.save_json(
    OUT/"Face_Study_003.scene.json"
)

svg = export_svg(
    scene,
    OUT/"Face_Study_003.svg",
    include_background=False
)

render_svg_to_png(
    svg,
    OUT/"Face_Study_003.png",
    width=1200,
    height=640,
    background=None
)

print("\nRAZ ANIME STUDIO")
print("Face presets:",len(presets))
print("Layers:",len(scene.layers))
print("Paths:",scene.path_count())
print("Gradients:",len(scene.gradients))
print("Clips:",len(scene.clips))
print("Output:",OUT)
