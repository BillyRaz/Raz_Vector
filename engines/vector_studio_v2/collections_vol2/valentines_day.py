"""Volume 02 Collection D — Valentine's Day (10 complete designs)."""

from __future__ import annotations

import math

from core.color import mix_hex
from core.controls import DesignControls
from core.provenance import ProvenanceRecord
from core.scene import Group, Scene
from core.style import Style
from geometry.craft_motifs import (
    draw_butterfly,
    draw_eucalyptus_sprig,
    draw_floral_rosette,
    draw_ornamental_scroll,
    draw_peony,
    draw_rose,
    gift_tag_commands,
    heart_commands,
)
from geometry.primitives import diamond_points, petal_commands
from geometry.symmetry import place_seamless_motif


def _scene(controls: DesignControls, preset: str, did: str, title: str, bg: str, seamless: bool = False) -> Scene:
    controls.seamless = seamless
    return Scene(
        width=controls.width,
        height=controls.height,
        background=bg,
        title=title,
        collection="vol2_valentines_day",
        preset=preset,
        seamless=seamless,
        metadata={"volume": "Vol. 02", "category": "Valentine's Day"},
        provenance=ProvenanceRecord(
            design_id=did,
            title=title,
            collection="vol2_valentines_day",
            preset=preset,
            design_parameters=controls.to_dict(),
        ),
    )


def build_floral_heart_wreath(controls: DesignControls) -> Scene:
    """Sample D01: Romantic Botanical Floral Heart Frame on Soft Blush Ivory."""
    w, h = controls.width, controls.height
    cx, cy = w / 2.0, h * 0.50
    bg = "#FFF5F6"
    rose_dark = "#9E1B3B"
    rose_mid = "#D63A5E"
    rose_soft = "#F28CA3"
    sage = "#4D7A63"
    sage_hi = "#7EA88E"
    gold = "#C89B54"

    scene = _scene(controls, "floral_heart_wreath", "v2_vd_01_floral_heart_wreath", "Romantic Floral Heart Wreath Frame", bg)

    # Layer 1: Delicate Greeting Card Double Frame
    frame = scene.add_layer("Greeting Frame")
    frame.add_rect(160, 160, w - 320, h - 320, Style(stroke=gold, stroke_width=7.0), rx=36)
    frame.add_rect(196, 196, w - 392, h - 392, Style(stroke=rose_soft, stroke_width=4.0), rx=26)

    # Layer 2: Double Gold Heart Wireframe Spine
    wreath = scene.add_layer("Floral Heart Wreath")
    wreath.add_path(heart_commands(cx, cy, 1980, 1860), Style(stroke=gold, stroke_width=10.0))
    wreath.add_path(heart_commands(cx, cy, 1840, 1730), Style(stroke=rose_soft, stroke_width=6.0, stroke_dasharray=[22, 16]))

    # Parametric heart curve points for placing botanical leaves & rose clusters evenly around heart
    def heart_pt(t: float, scale: float = 54.0) -> tuple[float, float]:
        x = 16.0 * (math.sin(t) ** 3)
        y = -(13.0 * math.cos(t) - 5.0 * math.cos(2 * t) - 2.0 * math.cos(3 * t) - math.cos(4 * t))
        return (cx + x * scale, cy + y * scale - 60.0)

    # Botanical leaves around the entire heart contour
    for i in range(40):
        t = 2.0 * math.pi * i / 40.0
        px, py = heart_pt(t, 56.0)
        nx, ny = heart_pt(t + 0.08, 56.0)
        ang = math.degrees(math.atan2(ny - py, nx - px))
        wreath.add_path(petal_commands(px, py, 145, 52, ang + 38), Style(fill=sage, stroke=gold, stroke_width=3.0))
        wreath.add_path(petal_commands(px, py, 130, 46, ang - 38), Style(fill=sage_hi))

    # Rose blossom clusters placed symmetrically along the heart curve
    blossom_ts = [0.45, 1.15, 1.85, 2.55, 3.14, 3.73, 4.43, 5.13, 5.83]
    for idx, t in enumerate(blossom_ts):
        px, py = heart_pt(t, 56.0)
        rad = 115 if idx % 2 == 0 else 86
        draw_floral_rosette(
            wreath, px, py, rad, 8,
            Style(fill=rose_dark if idx % 2 == 0 else rose_mid, stroke=bg, stroke_width=4.0),
            Style(fill=rose_soft, stroke=rose_dark, stroke_width=3.0),
            Style(fill=gold),
        )
    # Small heart jewel at top dip
    wreath.add_path(heart_commands(cx, cy - 410, 170, 160), Style(fill=rose_mid, stroke=gold, stroke_width=7.0))
    return scene


def build_romantic_hearts_seamless(controls: DesignControls) -> Scene:
    """Sample D02: Mathematically Seamless Ornamental Hearts & Blossoms Pattern (3000x3000)."""
    size = min(controls.width, controls.height)
    controls.width = controls.height = size
    bg = "#2A0D18"  # deep burgundy velvet
    ruby = "#C92A4C"
    blush = "#F4A3B8"
    gold = "#E3BE74"
    velvet = "#401526"

    scene = _scene(controls, "romantic_hearts_seamless", "v2_vd_02_romantic_hearts_seamless", "Romantic Filigree Hearts — Seamless Pattern", bg, seamless=True)
    clip_id = scene.add_clip_rect("clip_tile_bounds", 0, 0, size, size)
    cells = 2
    cw = size / cells

    trellis = scene.add_layer("Romantic Trellis", clip_id=clip_id)

    def _tr(g: Group, px: float, py: float) -> None:
        g.add_polygon(diamond_points(px, py, cw * 0.5, cw * 0.5), Style(stroke=mix_hex(bg, gold, 0.45), stroke_width=8.0))
        g.add_circle(px, py, cw * 0.30, Style(fill=velvet, stroke=gold, stroke_width=6.0))

    for r in range(cells):
        for c in range(cells):
            place_seamless_motif(trellis, (c + 0.5) * cw, (r + 0.5) * cw, size, size, cw * 0.55, _tr)
            place_seamless_motif(trellis, c * cw, r * cw, size, size, cw * 0.55, _tr)

    hearts = scene.add_layer("Filigree Hearts", clip_id=clip_id)

    def _hero_heart(g: Group, px: float, py: float) -> None:
        g.add_path(heart_commands(px, py, cw * 0.40, cw * 0.38), Style(fill=ruby, stroke=gold, stroke_width=10.0))
        g.add_path(heart_commands(px, py + 8, cw * 0.25, cw * 0.24), Style(fill=blush, stroke=bg, stroke_width=6.0))
        g.add_circle(px, py + 12, 24, Style(fill=gold))

    def _mini_flower(g: Group, px: float, py: float) -> None:
        draw_floral_rosette(g, px, py, cw * 0.14, 6, Style(fill=blush, stroke=gold, stroke_width=6.0), Style(fill=ruby), Style(fill=gold))

    for r in range(cells):
        for c in range(cells):
            place_seamless_motif(hearts, (c + 0.5) * cw, (r + 0.5) * cw, size, size, cw * 0.35, _hero_heart)
            place_seamless_motif(hearts, c * cw, r * cw, size, size, cw * 0.22, _mini_flower)
    return scene


# --- 8 Additional Valentine's Day Production Designs (Total: 10) ---

def build_rose_heart_bouquet(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "rose_heart_bouquet", "VOL2-VD-003", "Crimson Rose & Gold Filigree Heart Bouquet", "#FCF5F5")
    g = scene.add_layer("bouquet")
    crim, blush, sage, gold = "#B8253C", "#F0A8B6", "#3D6B57", "#D4A448"
    cx, cy = w * 0.5, h * 0.5
    g.add_path(heart_commands(cx, cy, 1720, 1620), Style(fill="#FBE8EC", stroke=gold, stroke_width=14))
    g.add_path(heart_commands(cx, cy, 1560, 1460), Style(stroke=crim, stroke_width=6))
    for side in (-1.0, 1.0):
        draw_eucalyptus_sprig(g, cx + side * 420, cy + 520, cx + side * 980, cy - 120, side * 140, 5, 58, Style(stroke=sage, stroke_width=9), Style(fill=sage))
        draw_rose(g, cx + side * 660, cy + 280, 210, Style(fill=crim, stroke=gold, stroke_width=5), Style(fill=blush), Style(fill="#8D182A"))
    draw_rose(g, cx, cy + 720, 260, Style(fill=crim, stroke=gold, stroke_width=6), Style(fill=blush), Style(fill="#8D182A"))
    return scene


def build_minimal_line_hearts_card(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "minimal_line_hearts_card", "VOL2-VD-004", "Minimalist Interlocking Line-Art Hearts Card", "#FDF9F6")
    g = scene.add_layer("minimal")
    rose, gold, ink = "#C4455B", "#CFA148", "#2B2427"
    g.add_rect(160, 160, w - 320, h - 320, Style(stroke=gold, stroke_width=8), rx=20)
    g.add_path(heart_commands(w * 0.44, h * 0.42, 1100, 1040), Style(stroke=rose, stroke_width=16))
    g.add_path(heart_commands(w * 0.56, h * 0.46, 1100, 1040), Style(stroke=ink, stroke_width=12))
    g.add_path(heart_commands(w * 0.50, h * 0.78, 220, 200), Style(fill=rose))
    return scene


def build_peony_valentine_frame(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "peony_valentine_frame", "VOL2-VD-005", "Lush Peony & Heart Greeting Card Frame", "#FDF6F7")
    g = scene.add_layer("frame")
    rose, blush, plum, sage, gold = "#C93B5B", "#F3B6C4", "#5B1B33", "#4B7361", "#D8A94F"
    g.add_rect(220, 220, w - 440, h - 440, Style(stroke=gold, stroke_width=10), rx=24)
    g.add_rect(270, 270, w - 540, h - 540, Style(stroke=rose, stroke_width=5), rx=16)
    for cx, cy, sx, sy in ((320, 320, 1, 1), (w - 320, h - 320, -1, -1)):
        draw_eucalyptus_sprig(g, cx, cy, cx + sx * 920, cy + sy * 120, -sy * 80, 5, 52, Style(stroke=sage, stroke_width=8), Style(fill=sage))
        draw_eucalyptus_sprig(g, cx, cy, cx + sx * 120, cy + sy * 920, sx * 80, 5, 52, Style(stroke=sage, stroke_width=8), Style(fill=sage))
        draw_peony(g, cx + sx * 180, cy + sy * 180, 240, Style(fill=blush, stroke=rose, stroke_width=5), Style(fill=rose), Style(fill=gold))
        draw_peony(g, cx + sx * 420, cy + sy * 90, 150, Style(fill=plum, stroke=gold, stroke_width=4), Style(fill=rose), Style(fill=gold))
    g.add_path(heart_commands(w * 0.5, 245, 160, 150), Style(fill=rose, stroke=gold, stroke_width=6))
    return scene


def build_vintage_scroll_heart_crest(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "vintage_scroll_heart_crest", "VOL2-VD-006", "Vintage Scrollwork & Burgundy Heart Crest", "#2C0E1B")
    g = scene.add_layer("crest")
    gold, cream, rose = "#E6BF63", "#FAF1DE", "#C6334F"
    cx, cy = w * 0.5, h * 0.5
    g.add_rect(120, 120, w - 240, h - 240, Style(stroke=gold, stroke_width=9), rx=24)
    for side in (-1.0, 1.0):
        draw_ornamental_scroll(g, cx + side * 880, cy - 260, 760, 420, Style(stroke=gold, stroke_width=14), flip_x=(side < 0))
        draw_ornamental_scroll(g, cx + side * 820, cy + 320, 680, 360, Style(stroke=gold, stroke_width=12), flip_x=(side > 0))
    g.add_path(heart_commands(cx, cy, 1260, 1180), Style(fill=rose, stroke=gold, stroke_width=14))
    g.add_path(heart_commands(cx, cy, 1020, 940), Style(stroke=cream, stroke_width=6))
    return scene


def build_butterfly_heart_medallion(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "butterfly_heart_medallion", "VOL2-VD-007", "Botanical Butterfly & Heart Medallion", "#FAF4F2")
    g = scene.add_layer("medallion")
    rose, blush, gold, plum = "#C83E59", "#F2BAC6", "#D2A142", "#4E1B30"
    cx, cy = w * 0.5, h * 0.54
    g.add_circle(cx, cy, 1080, Style(stroke=gold, stroke_width=12))
    g.add_path(heart_commands(cx, cy + 120, 1160, 1080), Style(fill=blush, stroke=rose, stroke_width=12))
    draw_butterfly(g, cx, cy - 540, 1040, Style(fill=rose, stroke=gold, stroke_width=8), Style(fill=blush), Style(fill=plum))
    return scene


def build_geometric_heart_mosaic(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "geometric_heart_mosaic", "VOL2-VD-008", "Modern Geometric Diamond & Heart Mosaic", "#FFF8F6")
    g = scene.add_layer("mosaic")
    cols = ["#C92A42", "#E85D75", "#F4A4B4", "#D8A648", "#6B1D35"]
    cx, cy = w * 0.5, h * 0.5
    for idx, sc in enumerate((1.0, 0.80, 0.60, 0.40, 0.22)):
        g.add_path(heart_commands(cx, cy, 2000 * sc, 1880 * sc), Style(fill=cols[idx], stroke="#FFF8F6", stroke_width=14))
    for i in range(12):
        ang = math.radians(i * 30.0)
        g.add_polygon(diamond_points(cx + 1240 * math.cos(ang), cy + 1140 * math.sin(ang), 48, 48), Style(fill=cols[i % len(cols)]))
    return scene


def build_valentine_gift_tags_set(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "valentine_gift_tags_set", "VOL2-VD-009", "Romantic Valentine Gift Tags Trio", "#FAF4F5")
    g = scene.add_layer("tags")
    burg, rose, blush, gold = "#58162B", "#C6314E", "#F4C2CE", "#DFB357"
    for tx, bgc, kind in ((w * 0.21, burg, "heart"), (w * 0.50, rose, "rose"), (w * 0.79, blush, "double")):
        g.add_path(gift_tag_commands(tx, h * 0.5, 960, 2060), Style(fill=bgc, stroke=gold, stroke_width=12))
        g.add_circle(tx, h * 0.5 - 840, 54, Style(fill="#FAF4F5", stroke=gold, stroke_width=10))
        if kind == "heart":
            g.add_path(heart_commands(tx, h * 0.5 - 120, 560, 520), Style(fill=rose, stroke=gold, stroke_width=10))
        elif kind == "rose":
            draw_rose(g, tx, h * 0.5 - 120, 280, Style(fill=blush, stroke=gold, stroke_width=6), Style(fill="#FFFFFF"), Style(fill=burg))
        else:
            g.add_path(heart_commands(tx - 90, h * 0.5 - 140, 380, 360), Style(fill=rose, stroke=gold, stroke_width=8))
            g.add_path(heart_commands(tx + 90, h * 0.5 - 100, 380, 360), Style(fill=burg, stroke=gold, stroke_width=8))
        g.add_line(tx - 240, h * 0.5 + 560, tx + 240, h * 0.5 + 560, Style(stroke=gold, stroke_width=6))
    return scene


def build_botanical_love_seamless(controls: DesignControls) -> Scene:
    size = controls.width
    scene = _scene(controls, "botanical_love_seamless", "VOL2-VD-010", "Blush Roses & Hearts — Seamless Pattern", "#FDF3F5", seamless=True)
    clip_id = scene.add_clip_rect("tile_clip", 0, 0, size, size)
    g = scene.add_layer("tile", clip_id=clip_id)
    rose, blush, sage, gold = "#C83653", "#F0A8B8", "#4D7864", "#D4A246"
    cw = size / 3.0
    for r in range(3):
        for c in range(3):
            cx, cy = (c + 0.5) * cw, (r + 0.5) * cw
            place_seamless_motif(g, cx, cy, size, size, 260, lambda grp, x, y: draw_rose(grp, x, y, 210, Style(fill=rose, stroke=gold, stroke_width=6), Style(fill=blush), Style(fill="#8A1C33")))
            place_seamless_motif(g, c * cw, r * cw, size, size, 180, lambda grp, x, y: grp.add_path(heart_commands(x, y, 220, 200), Style(fill=blush, stroke=rose, stroke_width=8)))
            place_seamless_motif(g, (c + 0.5) * cw, r * cw, size, size, 120, lambda grp, x, y: grp.add_path(petal_commands(x, y, 120, 52, -45), Style(fill=sage)))
    return scene


PRESETS = {
    "floral_heart_wreath": {"builder": build_floral_heart_wreath, "title": "Romantic Floral Heart Wreath Frame", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Botanical heart wreath adorned with rose clusters and sage leaves."},
    "romantic_hearts_seamless": {"builder": build_romantic_hearts_seamless, "title": "Romantic Filigree Hearts — Seamless Pattern", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless burgundy, blush, and gold ornamental heart and blossom tile."},
    "rose_heart_bouquet": {"builder": build_rose_heart_bouquet, "title": "Crimson Rose & Gold Filigree Heart Bouquet", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Layered roses and eucalyptus framing a filigree Valentine heart."},
    "minimal_line_hearts_card": {"builder": build_minimal_line_hearts_card, "title": "Minimalist Interlocking Line-Art Hearts Card", "default_width": 3000, "default_height": 4000, "seamless": False, "description": "Clean minimalist interlocking line-art hearts greeting card layout."},
    "peony_valentine_frame": {"builder": build_peony_valentine_frame, "title": "Lush Peony & Heart Greeting Card Frame", "default_width": 3000, "default_height": 4000, "seamless": False, "description": "Botanical peony and eucalyptus greeting card frame with open center."},
    "vintage_scroll_heart_crest": {"builder": build_vintage_scroll_heart_crest, "title": "Vintage Scrollwork & Burgundy Heart Crest", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Classical gold scrollwork flanking a royal burgundy heart crest."},
    "butterfly_heart_medallion": {"builder": build_butterfly_heart_medallion, "title": "Botanical Butterfly & Heart Medallion", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Decorative butterfly hovering over a blush heart medallion."},
    "geometric_heart_mosaic": {"builder": build_geometric_heart_mosaic, "title": "Modern Geometric Diamond & Heart Mosaic", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Concentric geometric heart mosaic in crimson, rose, and gold."},
    "valentine_gift_tags_set": {"builder": build_valentine_gift_tags_set, "title": "Romantic Valentine Gift Tags Trio", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Three printable Valentine gift tags with hearts and roses."},
    "botanical_love_seamless": {"builder": build_botanical_love_seamless, "title": "Blush Roses & Hearts — Seamless Pattern", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless repeating pattern of roses, hearts, and botanical leaves."},
}
