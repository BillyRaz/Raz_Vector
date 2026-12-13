"""SCAFFOLD — new V1 collection preset.

Copy this file to ``engines/vector_studio_v1/collections/<collection>/designs.py``
(or append one builder + one PRESETS entry to an existing collection) and replace
every ``TODO``. Do not copy it in as-is; an empty preset is rejected by review.

Rules enforced by the engine and the studio standards:

* Build a ``core.scene.Scene``. Never emit raw SVG strings.
* Clip every layer to the artboard so EPS painted bounds match ``%%BoundingBox``.
* Use a locked palette (``palettes.get_palette``). No stray hex values.
* Compose in depth layers: background -> midground -> foreground -> lighting.
* No raster elements, no ``<image>``, no embedded data URIs.
* Seamless presets must pass the edge-continuity check (``seamless=True``).
* Keep the builder deterministic: derive all randomness from ``controls.seed``.

After adding: ``python3 raz_vector.py presets`` must list it, and
``python3 raz_vector.py generate --collection <c> --preset <p>` must pass QA.
"""

from __future__ import annotations

import math
import random

from core.color import mix_hex
from core.controls import DesignControls
from core.provenance import ProvenanceRecord
from core.scene import Scene
from core.style import Style
from palettes import get_palette


def _make_scene(
    controls: DesignControls,
    preset: str,
    design_id: str,
    title: str,
) -> tuple[Scene, object, str, str]:
    """Shared scene bootstrap: palette, background, artboard clip, provenance."""
    pal = get_palette(controls.palette)
    bg = controls.background_color or pal.background
    scene = Scene(
        width=controls.width,
        height=controls.height,
        background=bg,
        title=title,
        collection="TODO_collection_key",          # must match COLLECTION_META
        preset=preset,
        seamless=False,                             # True for repeating tiles
        metadata={"category": "TODO Category", "palette": pal.name},
        provenance=ProvenanceRecord(
            design_id=design_id,
            title=title,
            collection="TODO_collection_key",
            preset=preset,
            design_parameters=controls.to_dict(),
        ),
    )
    clip_id = scene.add_clip_rect("clip_artboard", 0, 0, scene.width, scene.height)
    return scene, pal, bg, clip_id


def build_todo_design(controls: DesignControls) -> Scene:
    """TODO: describe the composition in one sentence.

    Art-direction checklist before you consider this done:
      1. three+ value/depth layers
      2. one dominant motif, one supporting ornament, one accent detail
      3. consistent light direction
      4. deliberate negative space
      5. readable silhouette at thumbnail size
    """
    scene, pal, bg, clip_id = _make_scene(
        controls,
        "todo_design",
        "ab_00_todo_design",
        "TODO — Descriptive Human Title",
    )
    w, h = scene.width, scene.height

    # Deterministic randomness only.
    rng = random.Random(controls.seed)

    # --- background layer -------------------------------------------------
    back = scene.add_layer("Atmosphere", clip_id=clip_id)
    back.add_rect(
        0, 0, w, h,
        Style(fill=mix_hex(bg, pal.surface, 0.25)),
    )

    # --- midground: primary motif ----------------------------------------
    mid = scene.add_layer("Primary Motif", clip_id=clip_id)
    for i in range(6):
        t = i / 5.0
        radius = min(w, h) * (0.12 + 0.22 * t)
        mid.add_circle(
            w * 0.5, h * 0.5, radius,
            Style(
                fill=None,
                stroke=mix_hex(pal.primary, pal.highlight, t),
                stroke_width=max(2.0, controls.stroke_width * (1.0 - 0.5 * t)),
            ),
        )

    # --- foreground ornament ---------------------------------------------
    fore = scene.add_layer("Ornament", clip_id=clip_id)
    for k in range(12):
        angle = math.tau * k / 12
        x = w * 0.5 + math.cos(angle) * min(w, h) * 0.34
        y = h * 0.5 + math.sin(angle) * min(w, h) * 0.34
        fore.add_circle(x, y, 6 + rng.uniform(0, 4), Style(fill=pal.accent))

    # --- lighting ---------------------------------------------------------
    light = scene.add_layer("Lighting", clip_id=clip_id)
    light.add_circle(
        w * 0.68, h * 0.30, min(w, h) * 0.18,
        Style(fill=mix_hex(pal.surface, pal.highlight, 0.55)),
    )

    return scene


# Registry entry consumed by core/registry.py. Keys shown in the CLI.
PRESETS = {
    "todo_design": {
        "builder": build_todo_design,
        "title": "TODO — Descriptive Human Title",
        "default_palette": "corporate_blue",
        "default_width": 4000,
        "default_height": 3000,
        "description": "One sentence a marketplace buyer would understand.",
    },
}
