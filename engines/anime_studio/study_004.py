"""RAZ Anime Studio - Hairstyle benchmark."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(
    0,str(HERE.parent/"vector_studio_v2")
)

from core.scene import Scene
from anime_face import draw_face
from anime_hair import draw_hair
from exporters.svg import export_svg
from exporters.raster import render_svg_to_png

OUT = Path("/sdcard/Download/RAZ_Anime_Studio")
OUT.mkdir(parents=True,exist_ok=True)

scene = Scene(
    width=1440,
    height=900,
    background=None,
    title="RAZ Anime Hair Study 004"
)

characters = [
    ("Selene",240,"elegant","long_wavy","silver"),
    ("Luna",720,"youthful","short_bob","crimson"),
    ("Nyra",1200,"mature","medium","black"),
]

for name,x,face,style,color in characters:

    w = 300
    h = 420
    top = 125

    back = scene.add_layer(name+"_back_hair")

    draw_hair(
        scene,back,name+"_back",
        x,top,w,h,
        hairstyle=style,
        palette=color,
        part="back"
    )

    face_layer = scene.add_layer(name+"_face")

    draw_face(
        scene,face_layer,name+"_face",
        x,top,
        width=w,height=h,
        preset=face
    )

    front = scene.add_layer(name+"_front_hair")

    draw_hair(
        scene,front,name+"_front",
        x,top,w,h,
        hairstyle=style,
        palette=color,
        part="front"
    )

    print("Built:",name,style,color)

scene.save_json(
    OUT/"Hairstyle_Study_004.scene.json"
)

svg = export_svg(
    scene,
    OUT/"Hairstyle_Study_004.svg",
    include_background=False
)

render_svg_to_png(
    svg,
    OUT/"Hairstyle_Study_004.png",
    width=1440,
    height=900,
    background=None
)

print("\nRAZ ANIME STUDIO")
print("Characters:",len(characters))
print("Layers:",len(scene.layers))
print("Paths:",scene.path_count())
print("Gradients:",len(scene.gradients))
print("Clips:",len(scene.clips))
print("Output:",OUT)
