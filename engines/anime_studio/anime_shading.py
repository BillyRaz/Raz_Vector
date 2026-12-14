"""Native clipped anime shading operations."""

from core.style import Style
from core.gradients import (
    GradientStop,
    LinearGradientDef,
    RadialGradientDef
)


def shading_group(scene, layer, name, silhouette):
    """Restrict shading to an artwork silhouette."""
    clip_id = name + "_clip"
    scene.add_clip_path(clip_id, silhouette)
    return layer.add_group(name, clip_id=clip_id)


def cel_shadow(layer, name, commands,
               color, opacity=1.0):
    return layer.add_path(
        commands,
        Style(fill=color, fill_opacity=opacity),
        id=name
    )


def linear_material(scene, name, stops,
                    direction=(0,0,1,1)):
    x1,y1,x2,y2 = direction

    scene.add_gradient(
        LinearGradientDef(
            id=name,
            x1=x1,y1=y1,x2=x2,y2=y2,
            stops=[GradientStop(*s) for s in stops]
        )
    )

    return f"url(#{name})"


def soft_highlight(scene, layer, name,
                   x,y,rx,ry,
                   color="#FFFFFF",opacity=0.5):

    scene.add_gradient(
        RadialGradientDef(
            id=name,
            stops=[
                GradientStop(0,color,opacity),
                GradientStop(0.45,color,opacity*0.6),
                GradientStop(1,color,0)
            ]
        )
    )

    return layer.add_ellipse(
        x,y,rx,ry,
        Style(fill=f"url(#{name})"),
        id=name+"_shape"
    )
