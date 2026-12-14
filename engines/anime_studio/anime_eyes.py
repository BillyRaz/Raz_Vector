"""Reusable native anime eye construction API."""

import math

from core.style import Style
from core.gradients import (
    GradientStop,
    RadialGradientDef,
)

from anime_lineart import ink_curve, cubic_point
from anime_shading import linear_material


PRESETS = {
    "elegant": (0.85, 0.65, 1.0),
    "cute":    (1.25, 1.05, 0.85),
    "sharp":   (0.60, 0.52, 1.4),
}


def draw_eye(
    scene, layer, name,
    cx, cy,
    width=220,
    height=120,
    preset="elegant",
    iris_color="#39BD93",
    iris_light="#B8FFE1",
    iris_dark="#163D46",
    ink="#292238",
    mirrored=False,
    gaze=0.0,
    lashes=True,
    detail=24,
):
    """Build an editable anime eye group."""

    if preset not in PRESETS:
        raise ValueError("Unknown eye preset")

    if width <= 0 or height <= 0:
        raise ValueError("Invalid eye dimensions")

    if not -1 <= gaze <= 1:
        raise ValueError("Gaze must be between -1 and 1")

    upper, lower, tilt = PRESETS[preset]
    direction = -1 if mirrored else 1

    rx = width / 2
    ry = height / 2

    def P(x, y):
        return (
            cx + x*rx*direction,
            cy + y*ry
        )

    eye = layer.add_group(name)

    # Organic eye silhouette.

    p0 = P(-1, 0.10)
    p1 = P(-0.55, -upper)
    p2 = P(0.55, -upper)
    p3 = P(1, -0.16*tilt)

    shape = [
        ("M", *p0),
        ("C", *p1, *p2, *p3),
        ("C", *P(0.55, lower),
         *P(-0.55, lower), *p0),
        ("Z",),
    ]

    sclera = linear_material(
        scene,
        name+"_sclera",
        [
            (0, "#C1B4CA"),
            (0.4, "#F3E7EB"),
            (1, "#FFF9F5"),
        ],
        direction=(0,0,0,1)
    )

    eye.add_path(
        shape,
        Style(fill=sclera),
        id=name+"_white"
    )

    # Clip the iris inside the eyelids.

    clip = name+"_clip"
    scene.add_clip_path(clip, shape)

    inside = eye.add_group(
        name+"_interior",
        clip_id=clip
    )

    ix = cx + gaze*rx*0.35
    iy = cy - ry*0.07

    irx = rx*0.34
    iry = ry*0.88

    grad = name+"_iris_gradient"

    scene.add_gradient(
        RadialGradientDef(
            id=grad,
            cx=0.5,
            cy=0.75,
            r=0.8,
            stops=[
                GradientStop(0, iris_light),
                GradientStop(0.45, iris_color),
                GradientStop(1, iris_dark),
            ]
        )
    )

    inside.add_ellipse(
        ix, iy, irx, iry,
        Style(
            fill=f"url(#{grad})",
            stroke=iris_dark,
            stroke_width=width*0.009
        ),
        id=name+"_iris"
    )

    # Radial iris fibres.

    for i in range(detail):
        a = 2*math.pi*i/detail

        x1 = ix + math.cos(a)*irx*0.50
        y1 = iy + math.sin(a)*iry*0.50

        x2 = ix + math.cos(a)*irx*0.88
        y2 = iy + math.sin(a)*iry*0.88

        inside.add_line(
            x1,y1,x2,y2,
            Style(
                stroke=iris_light if i%2 else iris_dark,
                stroke_width=width*0.003,
                stroke_opacity=0.35
            ),
            id=f"{name}_fiber_{i}"
        )

    # Pupil.

    inside.add_ellipse(
        ix, iy,
        irx*0.32, iry*0.58,
        Style(fill="#15232E"),
        id=name+"_pupil"
    )

    # Upper eyelid cast shadow.

    inside.add_path([
        ("M", *P(-1,-0.5)),
        ("C", *P(-0.5,-0.05),
         *P(0.5,-0.05), *P(1,-0.5)),
        ("L", *P(1,-1.5)),
        ("L", *P(-1,-1.5)),
        ("Z",),
    ], Style(
        fill=iris_dark,
        fill_opacity=0.22
    ), id=name+"_lid_shadow")

    # Catchlights.

    inside.add_ellipse(
        ix-irx*0.35,
        cy-ry*upper*0.35,
        min(irx*0.25, ry*upper*0.23),
        min(iry*0.22, ry*upper*0.23),
        Style(fill="#FFFFFF"),
        id=name+"_catchlight"
    )

    inside.add_circle(
        ix+irx*0.42,
        cy+ry*lower*0.30,
        min(irx*0.12, ry*lower*0.14),
        Style(fill="#FFFFFF",fill_opacity=0.9),
        id=name+"_reflection"
    )

    # Pressure-sensitive upper eyelid.

    ink_curve(
        eye,p0,p1,p2,p3,
        color=ink,
        start=width*0.008,
        peak=width*0.045,
        end=width*0.018,
        name=name+"_upper_lid"
    )

    # Fine lower eyelid.

    ink_curve(
        eye,
        p3,
        P(0.55,lower),
        P(-0.55,lower),
        p0,
        color=ink,
        start=width*0.012,
        peak=width*0.009,
        end=width*0.002,
        name=name+"_lower_lid"
    )


    # Eyelashes attached to the eyelid curve.

    if lashes:
        for i, t in enumerate((0.76, 0.86, 0.94)):
            x, y = cubic_point(p0, p1, p2, p3, t)

            length = width * (0.065 + i*0.012)
            d = direction

            ink_curve(
                eye,
                (x, y),
                (x + d*length*0.35, y-2),
                (x + d*length*0.80,
                 y-length*0.35),
                (x + d*length,
                 y-length*0.85),
                color=ink,
                start=width*0.019,
                peak=width*0.021,
                end=0.0,
                name=f"{name}_lash_{i}"
            )

    return eye
