"""Experimental continuous-silhouette anime hair."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"vector_studio_v2"))

from core.scene import Scene
from core.style import Style
from anime_face import draw_face
from anime_lineart import ink_curve
from anime_shading import (
    linear_material,
    shading_group,
    cel_shadow
)
from exporters.svg import export_svg
from exporters.raster import render_svg_to_png

OUT = Path("/sdcard/Download/RAZ_Anime_Studio")

scene = Scene(
    width=720,
    height=900,
    background=None,
    title="Continuous Hair Study 005"
)

cx, top = 360, 115
w, h = 340, 420
INK = "#393044"

def P(x,y):
    return cx+x*w, top+y*h

def geometry(commands):
    result = []

    for op,*values in commands:
        coords = []

        for i in range(0,len(values),2):
            coords.extend(P(values[i],values[i+1]))

        result.append((op,*coords))

    return result

def path(layer,name,commands,fill,
         stroke=None,width=0,opacity=1):

    return layer.add_path(
        geometry(commands),
        Style(
            fill=fill,
            stroke=stroke,
            stroke_width=width,
            fill_opacity=opacity
        ),
        id=name
    )

def strand(layer,name,points,
           color="#82778F",weight=2):

    ink_curve(
        layer,
        *[P(*p) for p in points],
        color=color,
        start=0.05,
        peak=weight,
        end=0.05,
        name=name
    )

# ================================
# MATERIALS
# ================================

silver = linear_material(
    scene,"silver_main",
    [
        (0,"#F9F7FF"),
        (0.30,"#E2DFEF"),
        (0.65,"#B4AACD"),
        (1,"#857595")
    ]
)

shadow = linear_material(
    scene,"silver_shadow",
    [
        (0,"#ADA2C3"),
        (0.5,"#81728F"),
        (1,"#51465F")
    ]
)

back_mat = linear_material(
    scene,"back_material",
    [
        (0,"#A39AB9"),
        (0.5,"#50465F"),
        (1,"#796B8C")
    ]
)

# ================================
# BACK HAIR
# ================================

back = scene.add_layer("Back_Hair")

back_shape = [
    ("M",0,-0.13),
    ("C",-0.48,-0.15,-0.65,0.20,-0.60,0.65),
    ("C",-0.54,1.00,-0.78,1.30,-0.73,1.66),
    ("Q",-0.63,1.56,-0.48,1.62),
    ("Q",-0.30,1.49,-0.15,1.69),
    ("Q",0.04,1.55,0.20,1.66),
    ("Q",0.37,1.49,0.53,1.61),
    ("Q",0.64,1.55,0.77,1.65),
    ("C",0.79,1.22,0.52,0.91,0.61,0.55),
    ("C",0.65,0.10,0.43,-0.16,0,-0.13),
    ("Z",)
]

path(
    back,"back_mass",back_shape,
    back_mat,INK,2.5
)

for i,x in enumerate(
    (-0.57,-0.39,-0.18,0.18,0.39,0.57)
):
    strand(
        back,f"back_flow_{i}",
        [
            (x*0.7,0.45),
            (x*0.7,0.92),
            (x*1.3,1.18),
            (x,1.61)
        ],
        color="#A397B5",
        weight=2+i%2
    )

# ================================
# FACE
# ================================

face = scene.add_layer("Face")

draw_face(
    scene,face,"selene",
    cx,top,
    width=w,height=h,
    preset="elegant",
    iris_color="#39BD93"
)

# ================================
# CONTINUOUS FRONT HAIR
# ================================

front = scene.add_layer("Front_Hair")

# Scalp, fringe and side locks are
# part of ONE continuous shape.

shape = [
    ("M",0.04,-0.13),

    ("C",-0.43,-0.17,-0.67,0.08,-0.62,0.46),

    ("C",-0.57,0.81,-0.69,1.15,-0.77,1.60),

    ("C",-0.43,1.48,-0.40,0.98,-0.47,0.67),

    ("C",-0.50,0.56,-0.47,0.46,-0.40,0.38),

    ("Q",-0.23,0.37,-0.10,0.25),

    ("Q",-0.15,0.36,-0.25,0.42),

    ("C",0.02,0.36,0.16,0.24,0.22,0.10),

    ("C",0.34,0.20,0.38,0.36,0.45,0.46),

    ("C",0.53,0.77,0.35,1.15,0.63,1.52),

    ("C",0.65,1.30,0.76,1.06,0.65,0.70),

    ("C",0.72,0.21,0.48,-0.17,0.04,-0.13),

    ("Z",)
]

path(front,"front_mass",shape,silver)

shade = shading_group(
    scene,front,"front_shading",
    geometry(shape)
)

# ================================
# INTERNAL LOCK SHADOWS
# ================================

path(shade,"left_shadow",[
    ("M",0.10,-0.13),
    ("C",-0.27,0.04,-0.35,0.26,-0.53,0.48),
    ("C",-0.49,0.86,-0.64,1.32,-0.77,1.60),
    ("L",-0.85,1.70),
    ("L",-0.85,-0.20),
    ("Z",)
],shadow,opacity=0.70)

path(shade,"right_shadow",[
    ("M",0.23,0.02),
    ("C",0.60,0.35,0.47,0.79,0.56,1.16),
    ("Q",0.59,1.40,0.63,1.52),
    ("L",0.85,1.60),
    ("L",0.85,-0.20),
    ("Z",)
],shadow,opacity=0.82)

path(shade,"fringe_shadow",[
    ("M",0.19,0.04),
    ("C",0.04,0.23,-0.13,0.31,-0.40,0.38),
    ("L",-0.33,0.49),
    ("Q",0.12,0.43,0.25,0.10),
    ("Z",)
],shadow,opacity=0.65)

# ================================
# GROUPED HIGHLIGHTS
# ================================

path(shade,"crown_highlight",[
    ("M",-0.47,0.10),
    ("C",-0.31,-0.03,-0.14,-0.05,0.04,-0.07),
    ("C",-0.13,0.01,-0.27,0.10,-0.38,0.19),
    ("Q",-0.40,0.14,-0.47,0.10),
    ("Z",)
],"#FFFFFF",opacity=0.72)

path(shade,"left_highlight",[
    ("M",-0.54,0.48),
    ("C",-0.49,0.70,-0.57,0.95,-0.61,1.10),
    ("C",-0.55,0.84,-0.58,0.63,-0.58,0.52),
    ("Z",)
],"#FFF9FF",opacity=0.65)

path(shade,"right_highlight",[
    ("M",0.49,0.37),
    ("C",0.57,0.54,0.52,0.72,0.53,0.89),
    ("C",0.60,0.69,0.60,0.53,0.54,0.40),
    ("Z",)
],"#FFF9FF",opacity=0.65)

# ================================
# SELECTIVE INTERNAL LINEART
# ================================

curves = [
    [
        (0.10,-0.10),
        (-0.16,0.02),
        (-0.23,0.27),
        (-0.40,0.38)
    ],
    [
        (0.17,-0.03),
        (0.07,0.15),
        (-0.08,0.30),
        (-0.25,0.40)
    ],
    [
        (0.25,-0.07),
        (0.50,0.06),
        (0.47,0.30),
        (0.54,0.46)
    ],
    [
        (-0.51,0.45),
        (-0.39,0.88),
        (-0.60,1.34),
        (-0.75,1.58)
    ],
    [
        (0.54,0.48),
        (0.69,0.83),
        (0.44,1.15),
        (0.63,1.50)
    ]
]

for i,points in enumerate(curves):
    strand(
        shade,f"flow_{i}",points,
        color="#73657F",weight=2.3
    )

# One exterior outline, not one
# heavy outline around every strand.

path(
    front,"outer_outline",shape,
    None,INK,2.5
)

# ================================
# EXPORT
# ================================

scene.save_json(
    OUT/"Hair_Study_005.scene.json"
)

svg = export_svg(
    scene,
    OUT/"Hair_Study_005.svg",
    include_background=False
)

render_svg_to_png(
    svg,
    OUT/"Hair_Study_005.png",
    width=720,height=900,
    background=None
)

print("Paths:",scene.path_count())
print("Continuous hair experiment complete")
