"""RAZ Anime Studio - Parametric facial anatomy."""

from core.style import Style
from anime_lineart import ink_curve
from anime_eyes import draw_eye
from anime_shading import (
    shading_group,
    cel_shadow,
    linear_material,
    soft_highlight,
)


# ==========================================
# FACE PROPORTIONS
# ==========================================

FACE_PRESETS = {
    "elegant": {
        "jaw": 0.32,
        "chin": 0.045,
        "cheek": 0.46,
        "eye_y": 0.53,
        "eye_height": 0.20,
        "eye_style": "elegant",
    },
    "youthful": {
        "jaw": 0.39,
        "chin": 0.085,
        "cheek": 0.49,
        "eye_y": 0.55,
        "eye_height": 0.24,
        "eye_style": "cute",
    },
    "mature": {
        "jaw": 0.37,
        "chin": 0.10,
        "cheek": 0.44,
        "eye_y": 0.51,
        "eye_height": 0.19,
        "eye_style": "sharp",
    },
}


SKIN_PALETTES = {
    "porcelain": (
        "#FFF0E4", "#F2CBBB",
        "#D49CA5", "#B77891"
    ),
    "warm": (
        "#FFE2BD", "#E6AD89",
        "#BD826D", "#98596A"
    ),
    "bronze": (
        "#E8B38B", "#C18B69",
        "#985E52", "#754451"
    ),
    "deep": (
        "#BC896B", "#946045",
        "#704436", "#50303B"
    ),
}


# ==========================================
# ANATOMICAL LANDMARKS
# ==========================================

def face_landmarks(
    cx, top, width, height,
    preset="elegant"
):
    config = FACE_PRESETS[preset]

    def P(x, y):
        return (
            cx + x * width,
            top + y * height
        )

    ey = config["eye_y"]

    return {
        "crown": P(0, 0),
        "hairline": P(0, 0.25),
        "left_temple": P(-0.46, 0.36),
        "right_temple": P(0.46, 0.36),
        "left_eye": P(-0.225, ey),
        "right_eye": P(0.225, ey),
        "left_brow": P(-0.225, ey-0.14),
        "right_brow": P(0.225, ey-0.14),
        "left_ear": P(-0.48, 0.59),
        "right_ear": P(0.48, 0.59),
        "nose": P(0, 0.70),
        "mouth": P(0, 0.81),
        "chin": P(0, 1),
        "neck_base": P(0, 1.16),
    }


# ==========================================
# MAIN FACE API
# ==========================================

def draw_face(
    scene, layer, name,
    cx, top,
    width=320,
    height=420,
    preset="elegant",
    skin_tone="porcelain",
    eye_preset=None,
    iris_color="#39BD93",
    iris_light="#B8FFE1",
    iris_dark="#163D46",
    expression="neutral",
    gaze=0.0,
    ink="#352837",
    blush=True,
):
    """Construct an editable anime head."""

    if preset not in FACE_PRESETS:
        raise ValueError("Unknown face preset")

    if skin_tone not in SKIN_PALETTES:
        raise ValueError("Unknown skin palette")

    if expression not in (
        "neutral", "happy", "stern"
    ):
        raise ValueError("Unknown expression")

    if width <= 0 or height <= 0:
        raise ValueError("Invalid face dimensions")

    cfg = FACE_PRESETS[preset]
    light, base, shadow, deep = SKIN_PALETTES[
        skin_tone
    ]

    jaw = cfg["jaw"]
    chin = cfg["chin"]
    cheek = cfg["cheek"]

    def P(x,y):
        return (
            cx + x*width,
            top + y*height
        )

    landmarks = face_landmarks(
        cx,top,width,height,preset
    )

    head = layer.add_group(name)

    # --------------------------------------
    # SKIN MATERIAL
    # --------------------------------------

    skin = linear_material(
        scene,
        name+"_skin",
        [
            (0, light),
            (0.45, base),
            (0.82, shadow),
            (1, base),
        ],
        direction=(0.1,0,0.9,1)
    )

    # --------------------------------------
    # NECK
    # --------------------------------------

    head.add_path([
        ("M", *P(-0.20,0.79)),
        ("C", *P(-0.17,0.95),
         *P(-0.20,1.05), *P(-0.25,1.13)),
        ("Q", *P(0,1.23), *P(0.25,1.13)),
        ("C", *P(0.20,1.05),
         *P(0.17,0.95), *P(0.20,0.79)),
        ("Z",),
    ], Style(
        fill=skin,
        stroke=ink,
        stroke_width=width*0.008
    ), id=name+"_neck")

    head.add_path([
        ("M", *P(-0.18,0.88)),
        ("Q", *P(0,0.95), *P(0.18,0.88)),
        ("L", *P(0.18,1.02)),
        ("Q", *P(0,1.08), *P(-0.18,0.99)),
        ("Z",),
    ], Style(
        fill=deep,
        fill_opacity=0.55
    ), id=name+"_neck_shadow")

    # --------------------------------------
    # EARS
    # --------------------------------------

    for side,label in (
        (-1,"left"), (1,"right")
    ):
        ex,ey = landmarks[label+"_ear"]

        head.add_ellipse(
            ex,ey,
            width*0.065,
            height*0.095,
            Style(
                fill=skin,
                stroke=ink,
                stroke_width=width*0.006
            ),
            id=name+"_"+label+"_ear"
        )

        ink_curve(
            head,
            (ex+side*width*0.02,
             ey-height*0.055),
            (ex+side*width*0.07,ey),
            (ex+side*width*0.015,
             ey+height*0.025),
            (ex,ey+height*0.04),
            color=deep,
            start=0.3,
            peak=width*0.009,
            end=0.1,
            name=name+"_"+label+"_ear_detail"
        )

    # --------------------------------------
    # HEAD SILHOUETTE
    # --------------------------------------

    shape = [
        ("M", *P(0,0)),

        ("C", *P(-0.37,-0.025),
         *P(-0.52,0.20), *P(-0.49,0.43)),

        ("C", *P(-0.51,0.62),
         *P(-cheek,0.70), *P(-jaw,0.82)),

        ("C", *P(-jaw*0.72,0.91),
         *P(-chin,0.995), *P(0,1)),

        ("C", *P(chin,0.995),
         *P(jaw*0.72,0.91), *P(jaw,0.82)),

        ("C", *P(cheek,0.70),
         *P(0.51,0.62), *P(0.49,0.43)),

        ("C", *P(0.52,0.20),
         *P(0.37,-0.025), *P(0,0)),

        ("Z",),
    ]

    head.add_path(
        shape,
        Style(fill=skin),
        id=name+"_head"
    )

    # --------------------------------------
    # CLIPPED FACIAL SHADING
    # --------------------------------------

    shade = shading_group(
        scene,head,
        name+"_face_shade",
        shape
    )

    cel_shadow(
        shade,
        name+"_side_shadow",
        [
            ("M", *P(0.36,0.12)),
            ("C", *P(0.40,0.35),
             *P(0.39,0.66), *P(0.20,0.88)),
            ("Q", *P(0.08,0.98), *P(0,1.03)),
            ("L", *P(0.65,1.10)),
            ("L", *P(0.65,0)),
            ("Z",),
        ],
        shadow,
        opacity=0.58
    )

    hx,hy = P(-0.12,0.35)

    soft_highlight(
        scene,shade,
        name+"_face_light",
        hx,hy,
        width*0.30,
        height*0.33,
        color=light,
        opacity=0.65
    )

    if blush:
        for side,label in (
            (-1,"left"), (1,"right")
        ):
            bx,by = P(side*0.31,0.67)

            soft_highlight(
                scene,shade,
                name+"_"+label+"_blush",
                bx,by,
                width*0.16,
                height*0.075,
                color="#D77791",
                opacity=0.30
            )

    # Reflected rim light.

    ink_curve(
        shade,
        P(0.455,0.48),
        P(0.47,0.64),
        P(0.30,0.87),
        P(0.10,0.96),
        color=light,
        start=0.1,
        peak=width*0.013,
        end=0.1,
        name=name+"_rim_light"
    )

    head.add_path(
        shape,
        Style(
            stroke=ink,
            stroke_width=width*0.008
        ),
        id=name+"_outline"
    )

    # --------------------------------------
    # EYES
    # --------------------------------------

    for side,label in (
        (-1,"left"), (1,"right")
    ):
        ex,ey = landmarks[label+"_eye"]

        draw_eye(
            scene,head,
            name=name+"_"+label+"_eye",
            cx=ex,
            cy=ey,
            width=width*0.36,
            height=height*cfg["eye_height"],
            preset=eye_preset or cfg["eye_style"],
            iris_color=iris_color,
            iris_light=iris_light,
            iris_dark=iris_dark,
            ink=ink,
            mirrored=(side==-1),
            gaze=gaze,
            detail=28
        )

    # --------------------------------------
    # EYEBROWS
    # --------------------------------------

    for side,label in (
        (-1,"left"), (1,"right")
    ):
        bx,by = landmarks[label+"_brow"]

        mood = {
            "neutral": 0,
            "happy": -0.018,
            "stern": 0.025,
        }[expression]

        ink_curve(
            head,
            (bx-side*width*0.14,
             by+height*mood),
            (bx-side*width*0.045,
             by-height*0.035),
            (bx+side*width*0.07,
             by-height*0.025),
            (bx+side*width*0.15,
             by+height*0.005),
            color=ink,
            start=width*0.014,
            peak=width*0.024,
            end=0.1,
            name=name+"_"+label+"_brow"
        )

    # --------------------------------------
    # NOSE
    # --------------------------------------

    head.add_path([
        ("M", *P(0,0.60)),
        ("C", *P(-0.008,0.64),
         *P(-0.035,0.68), *P(-0.045,0.70)),
        ("Q", *P(-0.01,0.72), *P(0.025,0.705)),
    ], Style(
        stroke=deep,
        stroke_width=width*0.005,
        stroke_opacity=0.75
    ), id=name+"_nose_line")

    nx,ny = P(-0.015,0.682)

    head.add_ellipse(
        nx,ny,
        width*0.023,
        height*0.008,
        Style(
            fill=light,
            fill_opacity=0.75
        ),
        id=name+"_nose_highlight"
    )

    # --------------------------------------
    # MOUTH AND EXPRESSIONS
    # --------------------------------------

    corner = {
        "neutral": 0.81,
        "happy": 0.79,
        "stern": 0.825,
    }[expression]

    head.add_path([
        ("M", *P(-0.105,corner)),
        ("Q", *P(-0.045,0.79), *P(0,0.803)),
        ("Q", *P(0.045,0.79), *P(0.105,corner)),
        ("Q", *P(0,0.825), *P(-0.105,corner)),
        ("Z",),
    ], Style(
        fill="#AB637C",
        fill_opacity=0.85
    ), id=name+"_upper_lip")

    head.add_path([
        ("M", *P(-0.105,corner)),
        ("Q", *P(0,0.825), *P(0.105,corner)),
        ("Q", *P(0,0.865), *P(-0.105,corner)),
        ("Z",),
    ], Style(
        fill="#E3A0AD",
        fill_opacity=0.72
    ), id=name+"_lower_lip")

    ink_curve(
        head,
        P(-0.105,corner),
        P(-0.035,0.823),
        P(0.035,0.823),
        P(0.105,corner),
        color=deep,
        start=0.1,
        peak=width*0.006,
        end=0.1,
        name=name+"_mouth_line"
    )

    lx,ly = P(0,0.839)

    head.add_ellipse(
        lx,ly,
        width*0.035,
        height*0.0035,
        Style(
            fill=light,
            fill_opacity=0.65
        ),
        id=name+"_lip_highlight"
    )

    return {
        "group": head,
        "landmarks": landmarks,
        "silhouette": shape,
        "preset": preset,
    }
