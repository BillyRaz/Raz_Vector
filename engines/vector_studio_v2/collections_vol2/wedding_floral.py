"""Volume 02 Collection F — Wedding & Floral (10 complete designs)."""

from __future__ import annotations

import math

from core.color import mix_hex
from core.controls import DesignControls
from core.provenance import ProvenanceRecord
from core.scene import Group, Scene
from core.style import Style
from geometry.craft_motifs import (
    draw_botanical_sprig,
    draw_eucalyptus_sprig,
    draw_fern_frond,
    draw_floral_rosette,
    draw_lily,
    draw_ornamental_scroll,
    draw_peony,
    draw_rose,
)
from geometry.primitives import diamond_points, petal_commands, regular_polygon_points
from geometry.symmetry import place_seamless_motif


def _scene(controls: DesignControls, preset: str, did: str, title: str, bg: str, seamless: bool = False) -> Scene:
    controls.seamless = seamless
    return Scene(
        width=controls.width,
        height=controls.height,
        background=bg,
        title=title,
        collection="vol2_wedding_floral",
        preset=preset,
        seamless=seamless,
        metadata={"volume": "Vol. 02", "category": "Wedding & Floral"},
        provenance=ProvenanceRecord(
            design_id=did,
            title=title,
            collection="vol2_wedding_floral",
            preset=preset,
            design_parameters=controls.to_dict(),
        ),
    )


def build_botanical_invitation_frame(controls: DesignControls) -> Scene:
    """Sample F01: Luxury Botanical Wedding Invitation Border with Eucalyptus & Rose Clusters."""
    w, h = controls.width, controls.height
    cx, cy = w / 2.0, h / 2.0
    bg = "#FAF6EF"  # warm cotton ivory
    gold = "#C29B59"
    gold_hi = "#DFC086"
    sage_dark = "#456352"
    sage_mid = "#6D8F7A"
    sage_soft = "#A5C0AE"
    blush = "#E5B2B8"
    rose = "#C87D87"

    scene = _scene(controls, "botanical_invitation_frame", "v2_wf_01_botanical_invitation_frame", "Botanical Wedding Invitation Arch Border", bg)

    # Layer 1: Double Hairline Gold Geometric Stationery Frame
    frame = scene.add_layer("Gold Stationery Frame")
    frame.add_rect(280, 220, w - 560, h - 440, Style(stroke=gold, stroke_width=9.0), rx=18)
    frame.add_rect(330, 270, w - 660, h - 540, Style(stroke=gold_hi, stroke_width=5.0), rx=12)
    # Subtle geometric diamond accents at midpoints of top/bottom edges
    for my in (220, h - 220):
        frame.add_polygon(diamond_points(cx, my, 46, 26), Style(fill=bg, stroke=gold, stroke_width=6.0))
        frame.add_polygon(diamond_points(cx, my, 18, 10), Style(fill=gold))

    # Layer 2: Asymmetric Editorial Botanical Eucalyptus & Rose Corner Clusters (Top-Left & Bottom-Right)
    floral = scene.add_layer("Botanical Corner Clusters")
    st_stem = Style(stroke=sage_dark, stroke_width=7.0, stroke_linecap="round")

    # Top-left graceful branches
    draw_botanical_sprig(floral, 340, 340, 1280, 240, -90, 6, 130, st_stem, Style(fill=sage_mid, stroke=bg, stroke_width=2.5))
    draw_botanical_sprig(floral, 340, 340, 260, 1360, 95, 6, 130, st_stem, Style(fill=sage_soft, stroke=sage_dark, stroke_width=2.5))
    draw_botanical_sprig(floral, 420, 420, 980, 560, -60, 4, 110, st_stem, Style(fill=sage_dark))
    draw_floral_rosette(floral, 430, 430, 155, 8, Style(fill=blush, stroke=bg, stroke_width=4.0), Style(fill=rose), Style(fill=gold))
    draw_floral_rosette(floral, 660, 330, 105, 8, Style(fill=bg, stroke=gold, stroke_width=5.0), Style(fill=blush), Style(fill=gold))
    draw_floral_rosette(floral, 340, 690, 96, 8, Style(fill=rose, stroke=bg, stroke_width=3.5), Style(fill=blush), Style(fill=gold))

    # Bottom-right balanced mirror branches
    draw_botanical_sprig(floral, w - 340, h - 340, w - 1280, h - 240, -90, 6, 130, st_stem, Style(fill=sage_mid, stroke=bg, stroke_width=2.5))
    draw_botanical_sprig(floral, w - 340, h - 340, w - 260, h - 1360, 95, 6, 130, st_stem, Style(fill=sage_soft, stroke=sage_dark, stroke_width=2.5))
    draw_botanical_sprig(floral, w - 420, h - 420, w - 980, h - 560, -60, 4, 110, st_stem, Style(fill=sage_dark))
    draw_floral_rosette(floral, w - 430, h - 430, 155, 8, Style(fill=blush, stroke=bg, stroke_width=4.0), Style(fill=rose), Style(fill=gold))
    draw_floral_rosette(floral, w - 660, h - 330, 105, 8, Style(fill=bg, stroke=gold, stroke_width=5.0), Style(fill=blush), Style(fill=gold))
    draw_floral_rosette(floral, w - 340, h - 690, 96, 8, Style(fill=rose, stroke=bg, stroke_width=3.5), Style(fill=blush), Style(fill=gold))
    return scene


def build_monogram_crest_wreath(controls: DesignControls) -> Scene:
    """Sample F02: Minimal Luxury Circular Floral Wedding Monogram Crest (Open Center for Initials)."""
    size = min(controls.width, controls.height)
    controls.width = controls.height = size
    cx, cy = size / 2.0, size / 2.0
    bg = "#FAF7F2"
    gold = "#BD9550"
    sage = "#51705D"
    sage_hi = "#89A995"
    blush = "#E6B4B8"
    ink = "#2E3A34"

    scene = _scene(controls, "monogram_crest_wreath", "v2_wf_02_monogram_crest_wreath", "Luxury Floral Wedding Monogram Crest", bg)

    # Layer 1: Geometric Double Crest Rings & Finials
    crest = scene.add_layer("Geometric Crest Rings")
    R = 880.0
    crest.add_circle(cx, cy, R, Style(stroke=gold, stroke_width=10.0))
    crest.add_circle(cx, cy, R - 46, Style(stroke=mix_hex(bg, gold, 0.5), stroke_width=5.0))
    crest.add_polygon(diamond_points(cx, cy, R * 1.06, R * 1.06), Style(stroke=mix_hex(bg, gold, 0.35), stroke_width=5.0))

    # Layer 2: Symmetrical Left & Right Laurel Leaf Wreath Branches
    laurel = scene.add_layer("Symmetrical Laurel Branches")
    for side in (-1, 1):
        for i in range(13):
            # Sweep from bottom (90 deg) up the left or right side to top (-75 deg)
            t = i / 12.0
            ang_deg = 82.0 - t * 150.0
            rad = math.radians(ang_deg) if side > 0 else math.radians(180.0 - ang_deg)
            px, py = cx + R * math.cos(rad), cy + R * math.sin(rad)
            tan_deg = math.degrees(rad) + (-90.0 if side > 0 else 90.0)
            sz = 148.0 * (1.0 - 0.32 * abs(t - 0.45))
            laurel.add_path(petal_commands(px, py, sz, sz * 0.40, tan_deg + 32), Style(fill=sage, stroke=bg, stroke_width=3.0))
            laurel.add_path(petal_commands(px, py, sz * 0.90, sz * 0.36, tan_deg - 32), Style(fill=sage_hi, stroke=bg, stroke_width=2.5))

    # Layer 3: Top & Bottom Blossom Accents
    blooms = scene.add_layer("Floral Accents")
    draw_floral_rosette(blooms, cx, cy + R, 130, 8, Style(fill=blush, stroke=gold, stroke_width=4.0), Style(fill=bg), Style(fill=gold))
    draw_floral_rosette(blooms, cx - 155, cy + R - 24, 82, 6, Style(fill=bg, stroke=gold, stroke_width=4.0), Style(fill=blush), Style(fill=gold))
    draw_floral_rosette(blooms, cx + 155, cy + R - 24, 82, 6, Style(fill=bg, stroke=gold, stroke_width=4.0), Style(fill=blush), Style(fill=gold))
    blooms.add_polygon(diamond_points(cx, cy - R, 52, 86), Style(fill=gold, stroke=bg, stroke_width=5.0))
    blooms.add_circle(cx, cy - R, 18, Style(fill=bg))
    return scene


# --- 8 Additional Wedding & Floral Production Designs (Total: 10) ---

def build_rose_eucalyptus_arch(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "rose_eucalyptus_arch", "VOL2-WF-003", "Blush Rose & Eucalyptus Wedding Arch Frame", "#FAF7F2")
    g = scene.add_layer("arch")
    gold, sage, sage_l, blush, rose = "#C49A52", "#4E6F5D", "#89A996", "#EAB8C0", "#C46D7C"
    # Clean arched gold stationery border leaving open center for invitation typography
    g.add_path([("M", 360, h - 300), ("L", 360, 1280), ("C", 360, 420, w - 360, 420, w - 360, 1280), ("L", w - 360, h - 300), ("Z",)], Style(stroke=gold, stroke_width=11))
    g.add_path([("M", 410, h - 350), ("L", 410, 1300), ("C", 410, 500, w - 410, 500, w - 410, 1300), ("L", w - 410, h - 350), ("Z",)], Style(stroke=gold, stroke_width=4, stroke_opacity=0.6))
    draw_eucalyptus_sprig(g, 380, 1240, 1180, 560, -140, 6, 56, Style(stroke=sage, stroke_width=8), Style(fill=sage_l, stroke=sage, stroke_width=3))
    draw_eucalyptus_sprig(g, w - 380, h - 340, w - 1220, h - 260, 110, 6, 54, Style(stroke=sage, stroke_width=8), Style(fill=sage_l, stroke=sage, stroke_width=3))
    draw_rose(g, 420, 1120, 210, Style(fill=blush, stroke=gold, stroke_width=4), Style(fill=rose), Style(fill="#9E4858"))
    draw_rose(g, 660, 860, 145, Style(fill="#F7DFE3", stroke=gold, stroke_width=4), Style(fill=blush), Style(fill=rose))
    draw_rose(g, w - 460, h - 360, 190, Style(fill=blush, stroke=gold, stroke_width=4), Style(fill=rose), Style(fill="#9E4858"))
    return scene


def build_peony_lily_bouquet_divider(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "peony_lily_bouquet_divider", "VOL2-WF-004", "Peony, White Lily & Fern Stationery Header", "#FBF8F3")
    g = scene.add_layer("divider")
    gold, sage, blush, plum, ivory = "#C89F54", "#4A6E5A", "#E9B3BD", "#7D3048", "#FFFFFF"
    cx, cy = w * 0.5, h * 0.5
    g.add_line(260, cy, w - 260, cy, Style(stroke=gold, stroke_width=8))
    for side in (-1.0, 1.0):
        draw_fern_frond(g, cx + side * 340, cy, cx + side * 1480, cy - 120, -side * 120, 7, 150, Style(stroke=sage, stroke_width=7), Style(fill=sage))
        draw_lily(g, cx + side * 560, cy, 240, Style(fill=ivory, stroke=gold, stroke_width=6), Style(fill="#F5EADF", stroke=gold, stroke_width=5), Style(stroke=gold, stroke_width=5))
    draw_peony(g, cx, cy, 340, Style(fill=blush, stroke=gold, stroke_width=5), Style(fill="#D68797"), Style(fill=plum))
    return scene


def build_minimal_gold_botanical_card(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "minimal_gold_botanical_card", "VOL2-WF-005", "Minimalist Fine-Line Gold Botanical Card", "#FCFBF8")
    g = scene.add_layer("minimal")
    gold = "#C29747"
    g.add_rect(220, 220, w - 440, h - 440, Style(stroke=gold, stroke_width=8), rx=16)
    draw_fern_frond(g, w * 0.5, h - 420, w * 0.5, 1680, 90, 9, 210, Style(stroke=gold, stroke_width=9), Style(stroke=gold, stroke_width=6))
    draw_lily(g, w * 0.5, 1340, 290, Style(stroke=gold, stroke_width=8), Style(stroke=gold, stroke_width=6), Style(stroke=gold, stroke_width=5))
    return scene


def build_floral_table_number_frame(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "floral_table_number_frame", "VOL2-WF-006", "Geometric Gold Hexagon & Rose Table Number Frame", "#FAF6EE")
    g = scene.add_layer("frame")
    gold, sage, blush, rose = "#C69D52", "#4F705E", "#E8B4BE", "#C46C7B"
    cx, cy = w * 0.5, h * 0.5
    g.add_polygon(regular_polygon_points(cx, cy, 1140, 6, rotation_deg=-90), Style(stroke=gold, stroke_width=14))
    g.add_polygon(regular_polygon_points(cx, cy, 1060, 6, rotation_deg=-90), Style(stroke=gold, stroke_width=5))
    draw_eucalyptus_sprig(g, cx - 540, cy - 820, cx + 520, cy - 960, -90, 5, 52, Style(stroke=sage, stroke_width=8), Style(fill=sage))
    draw_eucalyptus_sprig(g, cx + 540, cy + 820, cx - 520, cy + 960, 90, 5, 52, Style(stroke=sage, stroke_width=8), Style(fill=sage))
    draw_rose(g, cx, cy - 1080, 210, Style(fill=blush, stroke=gold, stroke_width=5), Style(fill=rose), Style(fill="#913D4D"))
    draw_rose(g, cx, cy + 1080, 210, Style(fill=blush, stroke=gold, stroke_width=5), Style(fill=rose), Style(fill="#913D4D"))
    return scene


def build_scrollwork_wedding_banner(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "scrollwork_wedding_banner", "VOL2-WF-007", "Classical Gold Scrollwork Wedding Crest & Divider", "#1B2823")
    g = scene.add_layer("banner")
    gold, cream = "#E2BE68", "#FAF2DC"
    cx, cy = w * 0.5, h * 0.5
    g.add_rect(140, 140, w - 280, h - 280, Style(stroke=gold, stroke_width=9), rx=24)
    for side in (-1.0, 1.0):
        draw_ornamental_scroll(g, cx + side * 880, cy - 420, 920, 420, Style(stroke=gold, stroke_width=13), flip_x=(side < 0))
        draw_ornamental_scroll(g, cx + side * 880, cy + 420, 920, 420, Style(stroke=gold, stroke_width=13), flip_x=(side > 0))
    g.add_ellipse(cx, cy, 860, 540, Style(stroke=gold, stroke_width=12))
    g.add_ellipse(cx, cy, 790, 470, Style(stroke=cream, stroke_width=4, stroke_opacity=0.6))
    return scene


def build_bridal_lily_crescent_wreath(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "bridal_lily_crescent_wreath", "VOL2-WF-008", "Bridal White Lily & Eucalyptus Crescent Wreath", "#FAF8F4")
    g = scene.add_layer("wreath")
    gold, sage, sage_l, ivory = "#C79F54", "#4C6E5C", "#8AA896", "#FFFFFF"
    cx, cy = w * 0.5, h * 0.5
    g.add_circle(cx, cy, 940, Style(stroke=gold, stroke_width=10))
    # Crescent cluster of lilies and foliage along lower-left arc
    draw_eucalyptus_sprig(g, cx - 900, cy - 280, cx + 420, cy + 880, -340, 8, 62, Style(stroke=sage, stroke_width=9), Style(fill=sage_l, stroke=sage, stroke_width=3))
    draw_lily(g, cx - 640, cy + 640, 290, Style(fill=ivory, stroke=gold, stroke_width=6), Style(fill="#F3EAE0", stroke=gold, stroke_width=5), Style(stroke=gold, stroke_width=5))
    draw_lily(g, cx - 880, cy + 220, 220, Style(fill=ivory, stroke=gold, stroke_width=6), Style(fill="#F3EAE0", stroke=gold, stroke_width=5), Style(stroke=gold, stroke_width=5))
    draw_lily(g, cx - 220, cy + 880, 220, Style(fill=ivory, stroke=gold, stroke_width=6), Style(fill="#F3EAE0", stroke=gold, stroke_width=5), Style(stroke=gold, stroke_width=5))
    return scene


def build_garden_peony_corner_card(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "garden_peony_corner_card", "VOL2-WF-009", "Garden Peony & Burgundy Rose Stationery Frame", "#FCF7F4")
    g = scene.add_layer("card")
    gold, burg, blush, sage = "#C99F52", "#6E1D34", "#F0BBC4", "#4A6E5A"
    g.add_rect(220, 220, w - 440, h - 440, Style(stroke=gold, stroke_width=10), rx=18)
    for cx, cy, sx, sy in ((280, 280, 1, 1), (w - 280, h - 280, -1, -1)):
        draw_fern_frond(g, cx, cy, cx + sx * 960, cy + sy * 160, -sy * 80, 6, 130, Style(stroke=sage, stroke_width=7), Style(fill=sage))
        draw_fern_frond(g, cx, cy, cx + sx * 160, cy + sy * 960, sx * 80, 6, 130, Style(stroke=sage, stroke_width=7), Style(fill=sage))
        draw_peony(g, cx + sx * 180, cy + sy * 180, 260, Style(fill=blush, stroke=gold, stroke_width=5), Style(fill="#D68797"), Style(fill=burg))
        draw_rose(g, cx + sx * 420, cy + sy * 120, 150, Style(fill=burg, stroke=gold, stroke_width=4), Style(fill="#9C2D49"), Style(fill=blush))
    return scene


def build_fine_art_bridal_floral_seamless(controls: DesignControls) -> Scene:
    size = controls.width
    scene = _scene(controls, "fine_art_bridal_floral_seamless", "VOL2-WF-010", "Fine-Art Bridal Roses & Lilies — Seamless Pattern", "#FAF6F0", seamless=True)
    clip_id = scene.add_clip_rect("tile_clip", 0, 0, size, size)
    g = scene.add_layer("tile", clip_id=clip_id)
    gold, sage, blush, rose, ivory = "#C79F54", "#5C7E6B", "#EAB8C2", "#C97585", "#FFFFFF"
    cw = size / 3.0
    for r in range(3):
        for c in range(3):
            cx, cy = (c + 0.5) * cw, (r + 0.5) * cw
            place_seamless_motif(g, cx, cy, size, size, 280, lambda grp, x, y: draw_rose(grp, x, y, 210, Style(fill=blush, stroke=gold, stroke_width=5), Style(fill=rose), Style(fill="#9E4858")))
            place_seamless_motif(g, c * cw, r * cw, size, size, 240, lambda grp, x, y: draw_lily(grp, x, y, 185, Style(fill=ivory, stroke=gold, stroke_width=6), Style(fill="#F3E9DE", stroke=gold, stroke_width=4), Style(stroke=gold, stroke_width=4)))
            place_seamless_motif(g, (c + 0.5) * cw, r * cw, size, size, 120, lambda grp, x, y: grp.add_path(petal_commands(x, y, 115, 48, 35), Style(fill=sage)))
    return scene


PRESETS = {
    "botanical_invitation_frame": {"builder": build_botanical_invitation_frame, "title": "Botanical Wedding Invitation Arch Border", "default_width": 3000, "default_height": 4000, "seamless": False, "description": "Portrait wedding invitation frame with gold double border and botanical corners."},
    "monogram_crest_wreath": {"builder": build_monogram_crest_wreath, "title": "Luxury Floral Wedding Monogram Crest", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Symmetrical laurel and blossom circular wedding monogram frame."},
    "rose_eucalyptus_arch": {"builder": build_rose_eucalyptus_arch, "title": "Blush Rose & Eucalyptus Wedding Arch Frame", "default_width": 3000, "default_height": 4000, "seamless": False, "description": "Gold arch stationery frame adorned with blush roses and eucalyptus."},
    "peony_lily_bouquet_divider": {"builder": build_peony_lily_bouquet_divider, "title": "Peony, White Lily & Fern Stationery Header", "default_width": 4000, "default_height": 2200, "seamless": False, "description": "Horizontal floral bouquet divider with peony, white lilies, and ferns."},
    "minimal_gold_botanical_card": {"builder": build_minimal_gold_botanical_card, "title": "Minimalist Fine-Line Gold Botanical Card", "default_width": 3000, "default_height": 4000, "seamless": False, "description": "Minimalist gold-line lily and fern fine-art stationery layout."},
    "floral_table_number_frame": {"builder": build_floral_table_number_frame, "title": "Geometric Gold Hexagon & Rose Table Number Frame", "default_width": 3000, "default_height": 3600, "seamless": False, "description": "Geometric hexagon gold frame with rose clusters for menus or table numbers."},
    "scrollwork_wedding_banner": {"builder": build_scrollwork_wedding_banner, "title": "Classical Gold Scrollwork Wedding Crest & Divider", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Dark emerald and gold baroque S-scrollwork oval wedding crest."},
    "bridal_lily_crescent_wreath": {"builder": build_bridal_lily_crescent_wreath, "title": "Bridal White Lily & Eucalyptus Crescent Wreath", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Asymmetric bridal wreath of white lilies and silver-dollar eucalyptus."},
    "garden_peony_corner_card": {"builder": build_garden_peony_corner_card, "title": "Garden Peony & Burgundy Rose Stationery Frame", "default_width": 3000, "default_height": 4000, "seamless": False, "description": "Editorial peony and burgundy rose corner wedding invitation border."},
    "fine_art_bridal_floral_seamless": {"builder": build_fine_art_bridal_floral_seamless, "title": "Fine-Art Bridal Roses & Lilies — Seamless Pattern", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless ivory, sage, and blush rose & lily bridal envelope liner pattern."},
}
