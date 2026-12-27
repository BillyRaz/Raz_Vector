"""RAZ Anime Studio - Procedural hair construction."""

import math

from core.style import Style
from anime_lineart import cubic_point
from anime_shading import (
    linear_material,
    shading_group,
    cel_shadow,
)

HAIR_PALETTES = {
    "silver": (
        "#FFFFFF", "#E2DFF2",
        "#A59AC4", "#514661"
    ),
    "black": (
        "#85829C", "#494355",
        "#302A3F", "#191624"
    ),
    "blonde": (
        "#FFF5CD", "#E8C47C",
        "#B08348", "#705033"
    ),
    "crimson": (
        "#FFD0CF", "#D8798B",
        "#93435F", "#4C243E"
    ),
    "blue": (
        "#D6F4FF", "#83B8E8",
        "#456DAD", "#283954"
    ),
}


def draw_hair_lock(
    scene, layer, name,
    p0, p1, p2, p3,
    width=70,
    palette="silver",
    mode="hybrid",
    ink="#30243E",
    samples=80,
):
    """Generate a tapered lock with flow-aware shading."""

    if palette not in HAIR_PALETTES:
        raise ValueError("Unknown hair palette")

    if mode not in ("cel", "soft", "hybrid"):
        raise ValueError("Unknown shading mode")

    if width <= 0 or samples < 16:
        raise ValueError("Invalid hair geometry")

    light, base, shade, dark = HAIR_PALETTES[palette]

    group = layer.add_group(name)

    points = [
        cubic_point(p0,p1,p2,p3,i/samples)
        for i in range(samples+1)
    ]

    frames = []

    for i,(x,y) in enumerate(points):

        t = i/samples

        a = points[max(0,i-1)]
        b = points[min(samples,i+1)]

        dx = b[0]-a[0]
        dy = b[1]-a[1]

        length = math.hypot(dx,dy)

        if length < 1e-9:
            raise ValueError("Degenerate hair curve")

        nx = -dy/length
        ny = dx/length

        # Full width profile:
        # narrow root, expanded body, pointed tip.

        half = (
            width * 0.5
            * (0.65+0.8*math.sin(math.pi*t))
            * (1-t)**0.65
        )

        frames.append((x,y,nx,ny,half))

    def offset(i, amount):
        x,y,nx,ny,w = frames[i]

        return (
            x+nx*w*amount,
            y+ny*w*amount
        )

    def ribbon(left, right,
               start=0.0, end=1.0,
               tapered=False):

        first = int(samples*start)
        last = int(samples*end)

        ids = list(range(first,last+1))

        def edge(i,amount):
            if tapered:
                u = (i-first)/max(1,last-first)
                mid = (left+right)*0.5
                factor = math.sin(math.pi*u)**0.6
                amount = mid+(amount-mid)*factor

            return offset(i,amount)

        pts = (
            [edge(i,left) for i in ids]
            + [edge(i,right) for i in reversed(ids)]
        )

        return [
            ("M",*pts[0]),
            *[("L",*p) for p in pts[1:]],
            ("Z",)
        ]

    shape = ribbon(-1,1)

    # Main material.

    fill = base

    if mode != "cel":
        fill = linear_material(
            scene,name+"_material",
            [
                (0,light),
                (0.35,base),
                (0.75,shade),
                (1,dark),
            ]
        )

    group.add_path(
        shape,Style(fill=fill),
        id=name+"_silhouette"
    )

    clipped = shading_group(
        scene,group,name+"_shading",shape
    )

    # Shadow following the hair centreline.

    if mode != "soft":

        shadow_fill = shade

        if mode == "hybrid":
            shadow_fill = linear_material(
                scene,name+"_shadow_mat",
                [(0,shade),(1,dark)]
            )

        cel_shadow(
            clipped,name+"_shadow",
            ribbon(0.15,1),
            shadow_fill,
            opacity=0.88
        )

    # Highlights follow the curvature.

    cel_shadow(
        clipped,name+"_highlight",
        ribbon(-0.68,-0.27,0.12,0.74,True),
        light,
        opacity=0.68
    )

    cel_shadow(
        clipped,name+"_reflection",
        ribbon(0.65,0.85,0.38,0.92,True),
        base,
        opacity=0.48
    )

    # Fine tapered strand details.

    for i,amount in enumerate((-0.82,-0.1,0.38)):

        cel_shadow(
            clipped,
            f"{name}_strand_{i}",
            ribbon(
                amount-0.018,
                amount+0.018,
                0.12+i*0.07,
                0.82+i*0.04,
                True
            ),
            dark,
            opacity=0.45
        )

    group.add_path(
        shape,
        Style(
            stroke=ink,
            stroke_width=max(1,width*0.025)
        ),
        id=name+"_outline"
    )

    return group


# ==========================================
# HAIRSTYLE ASSEMBLY
# ==========================================

HAIRSTYLES = {
    "long_wavy": 1.65,
    "short_bob": 1.06,
    "medium": 1.30,
}


def draw_hair(
    scene,layer,name,
    cx,top,width,height,
    hairstyle="long_wavy",
    palette="silver",
    part="back",
    mode="hybrid",
    ink="#30243E"
):
    """Assemble hairstyle around facial coordinates."""

    if hairstyle not in HAIRSTYLES:
        raise ValueError("Unknown hairstyle")

    if part not in ("back","front"):
        raise ValueError("Invalid hair layer")

    light,base,shade,dark = HAIR_PALETTES[palette]

    end = HAIRSTYLES[hairstyle]

    group = layer.add_group(name)

    def P(x,y):
        return (
            cx+x*width,
            top+y*height
        )

    def lock(label,points,w):
        return draw_hair_lock(
            scene,group,name+"_"+label,
            *[P(*p) for p in points],
            width=width*w,
            palette=palette,
            mode=mode,
            ink=ink
        )

    if part == "back":

        material = linear_material(
            scene,name+"_back_material",
            [(0,shade),(0.55,dark),(1,shade)]
        )

        silhouette = [
            ("M",*P(0,-0.10)),
            ("C",*P(-0.43,-0.14),
             *P(-0.64,0.12),*P(-0.61,0.57)),

            ("C",*P(-0.57,0.88),
             *P(-0.78,end-0.15),
             *P(-0.64,end)),

            ("Q",*P(-0.31,end-0.12),
             *P(0,end-0.04)),

            ("Q",*P(0.35,end-0.12),
             *P(0.66,end)),

            ("C",*P(0.78,end-0.22),
             *P(0.54,0.83),*P(0.61,0.54)),

            ("C",*P(0.67,0.12),
             *P(0.42,-0.14),*P(0,-0.10)),
            ("Z",)
        ]

        group.add_path(
            silhouette,
            Style(
                fill=material,
                stroke=ink,
                stroke_width=width*0.009
            ),
            id=name+"_mass"
        )

        for side in (-1,1):

            lock(
                f"outer_{side}",
                [
                    (side*0.45,0.17),
                    (side*0.76,0.53),
                    (side*0.39,end-0.32),
                    (side*0.67,end)
                ],
                0.24
            )

        return group

    # Front scalp and asymmetric fringe.

    material = linear_material(
        scene,name+"_fringe_material",
        [(0,light),(0.45,base),(1,shade)]
    )

    fringe = [
        ("M",*P(-0.56,0.52)),

        ("C",*P(-0.70,0.09),
         *P(-0.35,-0.16),*P(0,-0.11)),

        ("C",*P(0.40,-0.17),
         *P(0.69,0.10),*P(0.56,0.53)),

        ("C",*P(0.45,0.31),
         *P(0.31,0.23),*P(0.16,0.17)),

        ("C",*P(0.12,0.30),
         *P(-0.08,0.38),*P(-0.26,0.41)),

        ("Q",*P(-0.15,0.30),*P(-0.14,0.22)),

        ("Q",*P(-0.34,0.38),*P(-0.56,0.52)),

        ("Z",)
    ]

    group.add_path(
        fringe,
        Style(
            fill=material,
            stroke=ink,
            stroke_width=width*0.008
        ),
        id=name+"_fringe"
    )

    # Independently shaded swept bangs.

    lock(
        "swept_bang",
        [
            (0.08,-0.04),
            (-0.13,0.02),
            (-0.15,0.30),
            (-0.43,0.42)
        ],
        0.28
    )

    lock(
        "right_bang",
        [
            (0.21,-0.035),
            (0.48,0.04),
            (0.44,0.31),
            (0.57,0.49)
        ],
        0.22
    )

    # Side locks leave the central face visible.

    for side in (-1,1):

        lock(
            f"side_lock_{side}",
            [
                (side*0.46,0.20),
                (side*0.69,0.58),
                (side*0.37,end-0.25),
                (side*0.61,end-0.04)
            ],
            0.20
        )

    return group
