"""Volume 02 Collection A — Christmas & Winter (20 complete designs)."""

from __future__ import annotations

import math

from core.color import mix_hex
from core.controls import DesignControls
from core.provenance import ProvenanceRecord
from core.scene import Group, Scene
from core.style import Style
from geometry.craft_motifs import (
    crescent_moon_commands,
    draw_gift_box,
    draw_pine_tree,
    draw_reindeer_silhouette,
    draw_snowflake,
    draw_snowman,
)
from geometry.typography import text_to_path_commands
from geometry.primitives import diamond_points, petal_commands, star_polygon_points
from geometry.symmetry import place_seamless_motif


def _scene(controls: DesignControls, preset: str, did: str, title: str, bg: str, seamless: bool = False) -> Scene:
    controls.seamless = seamless
    return Scene(
        width=controls.width,
        height=controls.height,
        background=bg,
        title=title,
        collection="vol2_christmas_winter",
        preset=preset,
        seamless=seamless,
        metadata={"volume": "Vol. 02", "category": "Christmas & Winter"},
        provenance=ProvenanceRecord(
            design_id=did,
            title=title,
            collection="vol2_christmas_winter",
            preset=preset,
            design_parameters=controls.to_dict(),
        ),
    )


def build_festive_ornament_wreath(controls: DesignControls) -> Scene:
    """Sample A01: Luxury Holiday Pine Wreath, Ribbon Bow & Suspended Filigree Ornaments."""
    w, h = controls.width, controls.height
    cx, cy = w / 2.0, h / 2.0
    bg = "#0C211B"  # deep forest evergreen
    pine_dark = "#153B2E"
    pine_mid = "#1F5B44"
    pine_hi = "#34805F"
    crimson = "#C42838"
    crimson_hi = "#E84A5A"
    gold = "#D4A84F"
    gold_hi = "#F5DB93"
    ivory = "#FBF6EC"

    scene = _scene(controls, "festive_ornament_wreath", "v2_cw_01_festive_ornament_wreath", "Festive Pine Wreath & Gold Filigree Ornaments", bg)
    clip_id = scene.add_clip_rect("clip_artboard", 0, 0, w, h)

    # Layer 1: Subtle luxury holiday card border & snow stars
    frame = scene.add_layer("Holiday Card Border", clip_id=clip_id)
    frame.add_rect(140, 140, w - 280, h - 280, Style(stroke=gold, stroke_width=8.0), rx=36)
    frame.add_rect(175, 175, w - 350, h - 350, Style(stroke=mix_hex(bg, gold, 0.35), stroke_width=4.0), rx=26)
    for sx, sy, sr in ((460, 440, 110), (3540, 440, 110), (460, 2560, 110), (3540, 2560, 110), (760, 720, 62), (3240, 720, 62)):
        draw_snowflake(frame, sx, sy, sr, Style(stroke=mix_hex(bg, ivory, 0.35), stroke_width=5.0, stroke_linecap="round"))

    # Layer 2: Layered Evergreen Pine Wreath
    wreath = scene.add_layer("Evergreen Pine Wreath", clip_id=clip_id)
    R = 860.0
    wreath.add_circle(cx, cy, R, Style(stroke=pine_dark, stroke_width=130.0))
    for i in range(36):
        ang = i * 10.0
        rad = math.radians(ang)
        bx = cx + R * math.cos(rad)
        by = cy + R * math.sin(rad)
        # Outer & inner layered pine needles
        col = pine_mid if i % 2 == 0 else pine_hi
        wreath.add_path(petal_commands(bx, by, 210, 64, ang + 52), Style(fill=pine_dark, stroke=gold, stroke_width=3.0))
        wreath.add_path(petal_commands(bx, by, 185, 56, ang + 28), Style(fill=col))
        wreath.add_path(petal_commands(bx, by, 165, 48, ang - 22), Style(fill=pine_hi if i % 3 == 0 else pine_mid))

    # Layer 3: Holly Berries & Gold Star Accents on Wreath
    berries = scene.add_layer("Holly Berries & Accents", clip_id=clip_id)
    for i in range(12):
        ang = math.radians(i * 30.0 + 15.0)
        bx, by = cx + R * math.cos(ang), cy + R * math.sin(ang)
        for dx, dy in ((-22, -16), (22, -14), (0, 20)):
            berries.add_circle(bx + dx, by + dy, 24, Style(fill=crimson, stroke=crimson_hi, stroke_width=4.0))
            berries.add_circle(bx + dx - 7, by + dy - 7, 7, Style(fill=ivory))
        # Gold starburst between berry clusters
        ang2 = math.radians(i * 30.0)
        gx, gy = cx + (R + 40) * math.cos(ang2), cy + (R + 40) * math.sin(ang2)
        berries.add_polygon(star_polygon_points(gx, gy, 54, 20, 8), Style(fill=gold_hi, stroke=gold, stroke_width=4.0))

    # Layer 4: Crimson Ribbon Bow at Top + Suspended Center Filigree Ornament
    orn = scene.add_layer("Ribbon Bow & Center Ornament", clip_id=clip_id)
    bow_y = cy - R - 20
    # Ribbon tails
    orn.add_polygon([(cx - 45, bow_y + 20), (cx - 190, bow_y + 340), (cx - 110, bow_y + 300), (cx - 55, bow_y + 350), (cx + 10, bow_y + 30)], Style(fill=crimson, stroke=gold, stroke_width=5.0))
    orn.add_polygon([(cx + 45, bow_y + 20), (cx + 190, bow_y + 340), (cx + 110, bow_y + 300), (cx + 55, bow_y + 350), (cx - 10, bow_y + 30)], Style(fill=crimson, stroke=gold, stroke_width=5.0))
    # Bow loops
    orn.add_path(petal_commands(cx, bow_y, 330, 175, -165), Style(fill=crimson_hi, stroke=gold, stroke_width=7.0))
    orn.add_path(petal_commands(cx, bow_y, 330, 175, -15), Style(fill=crimson_hi, stroke=gold, stroke_width=7.0))
    orn.add_circle(cx, bow_y, 58, Style(fill=crimson, stroke=gold_hi, stroke_width=8.0))

    # Suspended central gold/crimson bauble inside wreath
    orn.add_line(cx, bow_y + 60, cx, cy - 260, Style(stroke=gold_hi, stroke_width=8.0))
    orn.add_rect(cx - 54, cy - 300, 108, 66, Style(fill=gold, stroke=gold_hi, stroke_width=5.0), rx=14)
    orn.add_circle(cx, cy + 40, 290, Style(fill=crimson, stroke=gold_hi, stroke_width=12.0))
    orn.add_circle(cx, cy + 40, 245, Style(stroke=gold, stroke_width=5.0, stroke_dasharray=[18, 12]))
    draw_snowflake(orn, cx, cy + 40, 185, Style(stroke=gold_hi, stroke_width=10.0, stroke_linecap="round"), Style(fill=ivory))
    return scene


def build_winter_snowflake_seamless(controls: DesignControls) -> Scene:
    """Sample A02: Mathematically Seamless Winter Snowflakes & Frost Stars Tile (3000x3000)."""
    size = min(controls.width, controls.height)
    controls.width = controls.height = size
    bg = "#0B1D36"  # winter midnight blue
    ice = "#E6F4FF"
    frost = "#7CC4FA"
    gold = "#E6C775"
    deep = "#143054"

    scene = _scene(controls, "winter_snowflake_seamless", "v2_cw_02_winter_snowflake_seamless", "Winter Snowflakes & Frost Stars — Seamless Tile", bg, seamless=True)
    clip_id = scene.add_clip_rect("clip_tile_bounds", 0, 0, size, size)
    cells = 2
    cw = size / cells

    bg_l = scene.add_layer("Winter Lattice", clip_id=clip_id)

    def _lat(g: Group, px: float, py: float) -> None:
        g.add_polygon(diamond_points(px, py, cw * 0.5, cw * 0.5), Style(stroke=deep, stroke_width=8.0))
        g.add_circle(px, py, cw * 0.34, Style(fill=mix_hex(bg, deep, 0.55), stroke=mix_hex(bg, frost, 0.3), stroke_width=4.0))

    for r in range(cells):
        for c in range(cells):
            place_seamless_motif(bg_l, (c + 0.5) * cw, (r + 0.5) * cw, size, size, cw * 0.55, _lat)
            place_seamless_motif(bg_l, c * cw, r * cw, size, size, cw * 0.55, _lat)

    flakes = scene.add_layer("Crystalline Snowflakes", clip_id=clip_id)

    def _big_flake(g: Group, px: float, py: float) -> None:
        draw_snowflake(g, px, py, cw * 0.28, Style(stroke=ice, stroke_width=12.0, stroke_linecap="round"), Style(fill=gold), detail=2)
        g.add_polygon(star_polygon_points(px, py, cw * 0.08, cw * 0.035, 6), Style(fill=frost))

    def _small_flake(g: Group, px: float, py: float) -> None:
        draw_snowflake(g, px, py, cw * 0.16, Style(stroke=frost, stroke_width=9.0, stroke_linecap="round"), Style(fill=ice), detail=1)
        g.add_circle(px, py, 16, Style(fill=gold))

    for r in range(cells):
        for c in range(cells):
            place_seamless_motif(flakes, (c + 0.5) * cw, (r + 0.5) * cw, size, size, cw * 0.35, _big_flake)
            place_seamless_motif(flakes, c * cw, r * cw, size, size, cw * 0.22, _small_flake)
            place_seamless_motif(flakes, (c + 0.5) * cw, r * cw, size, size, 60, lambda g, x, y: g.add_polygon(star_polygon_points(x, y, 42, 14, 4), Style(fill=gold)))
            place_seamless_motif(flakes, c * cw, (r + 0.5) * cw, size, size, 60, lambda g, x, y: g.add_polygon(star_polygon_points(x, y, 42, 14, 4), Style(fill=gold)))
    return scene


# --- 18 Additional Christmas & Winter Production Designs (Total: 20) ---

def build_hanging_ornaments_trio(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "hanging_ornaments_trio", "VOL2-CW-003", "Luxury Hanging Christmas Ornaments Trio", "#0D241E")
    g = scene.add_layer("ornaments")
    gold, cream, red, teal, navy = "#E2BE63", "#FBF4E2", "#B82936", "#1F6E66", "#163A32"
    g.add_rect(120, 120, w - 240, h - 240, Style(stroke=gold, stroke_width=8), rx=24)
    specs = [
        (w * 0.27, h * 0.50, 320, red, "round"),
        (w * 0.50, h * 0.58, 360, teal, "onion"),
        (w * 0.73, h * 0.48, 300, "#8B1D2C", "teardrop"),
    ]
    for ox, oy, r, col, kind in specs:
        g.add_line(ox, 120, ox, oy - r - 60, Style(stroke=gold, stroke_width=8))
        g.add_rect(ox - 54, oy - r - 66, 108, 72, Style(fill=gold, stroke=cream, stroke_width=6), rx=12)
        if kind == "round":
            g.add_circle(ox, oy, r, Style(fill=col, stroke=gold, stroke_width=10))
            g.add_line(ox - r * 0.96, oy - r * 0.22, ox + r * 0.96, oy - r * 0.22, Style(stroke=gold, stroke_width=8))
            g.add_line(ox - r * 0.96, oy + r * 0.22, ox + r * 0.96, oy + r * 0.22, Style(stroke=gold, stroke_width=8))
            for k in range(-2, 3):
                g.add_polygon(diamond_points(ox + k * 105, oy, 36, 48), Style(fill=gold))
        elif kind == "onion":
            g.add_path([
                ("M", ox, oy - r),
                ("C", ox + r * 0.45, oy - r * 0.55, ox + r * 1.12, oy - r * 0.05, ox + r * 0.86, oy + r * 0.58),
                ("C", ox + r * 0.65, oy + r * 0.96, ox + r * 0.18, oy + r * 1.02, ox, oy + r * 1.18),
                ("C", ox - r * 0.18, oy + r * 1.02, ox - r * 0.65, oy + r * 0.96, ox - r * 0.86, oy + r * 0.58),
                ("C", ox - r * 1.12, oy - r * 0.05, ox - r * 0.45, oy - r * 0.55, ox, oy - r),
                ("Z",),
            ], Style(fill=col, stroke=gold, stroke_width=10))
            draw_snowflake(g, ox, oy + 40, r * 0.52, Style(stroke=cream, stroke_width=8), Style(fill=gold), detail=2)
        else:
            g.add_path([
                ("M", ox, oy - r),
                ("C", ox + r * 0.92, oy - r * 0.50, ox + r * 0.85, oy + r * 0.50, ox, oy + r * 1.15),
                ("C", ox - r * 0.85, oy + r * 0.50, ox - r * 0.92, oy - r * 0.50, ox, oy - r),
                ("Z",),
            ], Style(fill=col, stroke=gold, stroke_width=10))
            g.add_polygon(star_polygon_points(ox, oy + 10, r * 0.42, r * 0.17, 8), Style(fill=gold))
    for sx, sy, sr in ((w * 0.16, h * 0.25, 36), (w * 0.84, h * 0.25, 36), (w * 0.38, h * 0.22, 26), (w * 0.62, h * 0.22, 26)):
        g.add_polygon(star_polygon_points(sx, sy, sr, sr * 0.35, 4), Style(fill=gold))
    return scene


def build_crystal_snowflake_grid(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "crystal_snowflake_grid", "VOL2-CW-004", "Six-Piece Crystalline Snowflake Collection", "#0E2038")
    g = scene.add_layer("snowflakes")
    ice, white, gold = "#87CEFA", "#F2FAFF", "#E5C672"
    g.add_rect(120, 120, w - 240, h - 240, Style(stroke=ice, stroke_width=6, stroke_opacity=0.45), rx=24)
    positions = [
        (w * 0.22, h * 0.32), (w * 0.50, h * 0.32), (w * 0.78, h * 0.32),
        (w * 0.22, h * 0.68), (w * 0.50, h * 0.68), (w * 0.78, h * 0.68),
    ]
    for idx, (cx, cy) in enumerate(positions):
        r = 350.0
        g.add_circle(cx, cy, r * 1.12, Style(stroke=ice, stroke_width=4, stroke_opacity=0.28))
        st_main = Style(stroke=white if idx % 2 == 0 else ice, stroke_width=12)
        st_acc = Style(fill=gold if idx % 3 == 0 else white)
        draw_snowflake(g, cx, cy, r, st_main, st_acc, detail=2)
        if idx % 2 == 1:
            g.add_polygon(star_polygon_points(cx, cy, r * 0.36, r * 0.18, 6), Style(fill=ice, stroke=white, stroke_width=6))
        else:
            g.add_circle(cx, cy, r * 0.22, Style(stroke=gold, stroke_width=8))
    return scene


def build_nordic_pine_forest(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "nordic_pine_forest", "VOL2-CW-005", "Nordic Winter Pine Forest Silhouette", "#F4F0E8")
    g = scene.add_layer("forest")
    dark, mid, sage, gold = "#1B332C", "#2E5247", "#5E8477", "#C89B3C"
    g.add_rect(110, 110, w - 220, h - 220, Style(stroke=dark, stroke_width=8), rx=16)
    g.add_path(crescent_moon_commands(w * 0.78, h * 0.27, 150, 128, 56, -24), Style(fill=gold))
    for sx, sy, sr in ((w * 0.22, h * 0.24, 34), (w * 0.38, h * 0.19, 24), (w * 0.56, h * 0.26, 30), (w * 0.66, h * 0.18, 20)):
        g.add_polygon(star_polygon_points(sx, sy, sr, sr * 0.36, 4), Style(fill=gold))
    base_y = h - 280
    # Back row
    for tx, tw, th in ((w * 0.22, 420, 1080), (w * 0.42, 480, 1220), (w * 0.62, 440, 1120), (w * 0.80, 380, 980)):
        draw_pine_tree(g, tx, base_y, tw, th, Style(fill=sage), Style(fill=mid), tiers=4)
    # Front row
    for tx, tw, th in ((w * 0.31, 520, 1340), (w * 0.52, 560, 1480), (w * 0.72, 480, 1260)):
        draw_pine_tree(g, tx, base_y, tw, th, Style(fill=dark), Style(fill="#3B2A20"), tiers=5, star_style=Style(fill=gold))
    g.add_line(220, base_y, w - 220, base_y, Style(stroke=dark, stroke_width=12))
    return scene


def build_gold_pine_tree_card(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "gold_pine_tree_card", "VOL2-CW-006", "Festive Pine Tree & Gifts Greeting Card Layout", "#102820")
    g = scene.add_layer("card")
    gold, cream, red, pine = "#E3BC5E", "#FAF3E0", "#BD2B38", "#1F5E45"
    g.add_rect(120, 120, w - 240, h - 240, Style(stroke=gold, stroke_width=10), rx=28)
    g.add_rect(160, 160, w - 320, h - 320, Style(stroke=gold, stroke_width=4, stroke_opacity=0.65), rx=18)
    # Left focal tree & gifts; right side clean negative space for customer holiday text
    tx = w * 0.33
    base_y = h - 360
    draw_pine_tree(g, tx, base_y, 920, 1820, Style(fill=pine, stroke=gold, stroke_width=10), Style(fill="#5B3A24", stroke=gold, stroke_width=8), tiers=5, star_style=Style(fill=gold))
    for bx, by in ((tx - 110, base_y - 1180), (tx + 95, base_y - 1020), (tx - 180, base_y - 780), (tx + 170, base_y - 680), (tx - 70, base_y - 520), (tx + 240, base_y - 440)):
        g.add_circle(bx, by, 38, Style(fill=red, stroke=gold, stroke_width=6))
    draw_gift_box(g, tx - 260, base_y, 240, 220, Style(fill=red, stroke=gold, stroke_width=8), Style(fill="#9E1E2B", stroke=gold, stroke_width=8), Style(fill=gold))
    draw_gift_box(g, tx + 260, base_y, 210, 190, Style(fill="#1D5C63", stroke=gold, stroke_width=8), Style(fill="#15474D", stroke=gold, stroke_width=8), Style(fill=cream))
    # Subtle right-side greeting text frame
    g.add_rect(w * 0.56, 360, w * 0.34, h - 720, Style(stroke=gold, stroke_width=5, stroke_opacity=0.45), rx=24)
    draw_snowflake(g, w * 0.73, 520, 95, Style(stroke=gold, stroke_width=7), detail=1)
    return scene


def build_leaping_reindeer_night(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "leaping_reindeer_night", "VOL2-CW-007", "Twin Reindeer Silhouettes Under Starry Winter Arch", "#0B1B2E")
    g = scene.add_layer("reindeer")
    gold, cream, frost = "#E8C568", "#F7F1E1", "#7EB8DA"
    g.add_circle(w * 0.5, h * 0.52, 1140, Style(fill="#132B47", stroke=gold, stroke_width=12))
    g.add_circle(w * 0.5, h * 0.52, 1080, Style(stroke=gold, stroke_width=4, stroke_opacity=0.55))
    draw_reindeer_silhouette(g, w * 0.37, h * 0.56, 480, Style(fill=gold), flip_x=False)
    draw_reindeer_silhouette(g, w * 0.63, h * 0.56, 480, Style(fill=gold), flip_x=True)
    draw_snowflake(g, w * 0.50, h * 0.25, 165, Style(stroke=cream, stroke_width=9), Style(fill=gold), detail=2)
    for sx, sy, sr in ((w * 0.32, h * 0.28, 36), (w * 0.68, h * 0.28, 36), (w * 0.24, h * 0.44, 24), (w * 0.76, h * 0.44, 24)):
        g.add_polygon(star_polygon_points(sx, sy, sr, sr * 0.36, 4), Style(fill=frost))
    return scene


def build_minimal_reindeer_crest(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "minimal_reindeer_crest", "VOL2-CW-008", "Scandinavian Minimal Reindeer Medallion Crest", "#FAF5EB")
    g = scene.add_layer("crest")
    red, pine, gold = "#A8202D", "#1E4738", "#D4A544"
    cx, cy = w * 0.5, h * 0.5
    g.add_circle(cx, cy, 1080, Style(stroke=red, stroke_width=18))
    g.add_circle(cx, cy, 1020, Style(stroke=gold, stroke_width=7))
    draw_reindeer_silhouette(g, cx, cy + 70, 620, Style(fill=red))
    for i in range(12):
        ang = math.radians(i * 30.0)
        g.add_polygon(diamond_points(cx + 1050 * math.cos(ang), cy + 1050 * math.sin(ang), 28, 28), Style(fill=pine))
    return scene


def build_holly_berry_wreath(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "holly_berry_wreath", "VOL2-CW-009", "Classic Holly & Crimson Berry Wreath Frame", "#FAF6EE")
    g = scene.add_layer("wreath")
    pine, leaf2, red, gold = "#194D38", "#2B7555", "#C42333", "#D8AC4A"
    cx, cy, r = w * 0.5, h * 0.5, 920.0
    g.add_circle(cx, cy, r, Style(stroke=gold, stroke_width=10))
    for i in range(28):
        ang = i * (360.0 / 28.0)
        rad = math.radians(ang)
        px, py = cx + r * math.cos(rad), cy + r * math.sin(rad)
        st = Style(fill=pine if i % 2 == 0 else leaf2, stroke="#103627", stroke_width=4)
        g.add_path(petal_commands(px, py, 240, 96, ang + 48), st)
        g.add_path(petal_commands(px, py, 210, 84, ang - 48), st)
        if i % 2 == 0:
            for d_ang in (-10, 0, 10):
                ba = math.radians(ang + d_ang)
                g.add_circle(cx + (r + (28 if d_ang == 0 else -18)) * math.cos(ba), cy + (r + (28 if d_ang == 0 else -18)) * math.sin(ba), 24, Style(fill=red, stroke=gold, stroke_width=4))
    return scene


def build_festive_gift_boxes_set(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "festive_gift_boxes_set", "VOL2-CW-010", "Festive Holiday Gift Boxes Trio Illustration", "#FAF3E8")
    g = scene.add_layer("gifts")
    red, pine, navy, gold, cream = "#B92836", "#1F5B44", "#1B3B5C", "#E2B857", "#FFFDF7"
    base_y = h - 520
    g.add_line(340, base_y, w - 340, base_y, Style(stroke=gold, stroke_width=10))
    draw_gift_box(g, w * 0.27, base_y, 640, 620, Style(fill=pine, stroke=gold, stroke_width=10), Style(fill="#154533", stroke=gold, stroke_width=10), Style(fill=red))
    draw_gift_box(g, w * 0.51, base_y, 760, 860, Style(fill=red, stroke=gold, stroke_width=10), Style(fill="#931C28", stroke=gold, stroke_width=10), Style(fill=gold))
    draw_gift_box(g, w * 0.75, base_y, 580, 520, Style(fill=navy, stroke=gold, stroke_width=10), Style(fill="#122840", stroke=gold, stroke_width=10), Style(fill=cream, stroke=gold, stroke_width=6))
    for sx, sy, sr in ((w * 0.22, 620, 48), (w * 0.50, 420, 64), (w * 0.78, 660, 48), (w * 0.36, 520, 32), (w * 0.65, 500, 32)):
        g.add_polygon(star_polygon_points(sx, sy, sr, sr * 0.34, 4), Style(fill=gold))
    return scene


def build_jolly_snowman_winter(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "jolly_snowman_winter", "VOL2-CW-011", "Jolly Winter Snowman & Pine Trees Scene", "#13293D")
    g = scene.add_layer("snowman")
    snow, hat, scarf, carrot, dark, pine, gold = "#F5FAFF", "#1A222B", "#C82838", "#E67E22", "#222A33", "#1F5A48", "#E3C069"
    base_y = h - 340
    g.add_path([("M", 0, base_y), ("Q", w * 0.5, base_y - 160, w, base_y), ("L", w, h), ("L", 0, h), ("Z",)], Style(fill="#DFEEF8"))
    draw_pine_tree(g, w * 0.20, base_y + 20, 560, 1320, Style(fill=pine), Style(fill="#4A3222"), tiers=4)
    draw_pine_tree(g, w * 0.80, base_y + 20, 520, 1220, Style(fill=pine), Style(fill="#4A3222"), tiers=4)
    draw_snowman(g, w * 0.50, base_y + 40, 1780, Style(fill=snow, stroke="#C4D8E8", stroke_width=10), Style(fill=hat, stroke=gold, stroke_width=8), Style(fill=scarf), Style(fill=carrot), Style(fill=dark))
    for fx, fy, fr in ((420, 440, 95), (960, 340, 75), (3040, 380, 90), (3540, 520, 80)):
        draw_snowflake(g, fx, fy, fr, Style(stroke=snow, stroke_width=7), detail=1)
    return scene


def build_christmas_bells_ribbon(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "christmas_bells_ribbon", "VOL2-CW-012", "Golden Christmas Bells & Crimson Bow", "#142B22")
    g = scene.add_layer("bells")
    gold, gold_d, red, pine, cream = "#E8C15A", "#BA8F2E", "#C42535", "#246B4C", "#FFF6DC"
    cx, cy = w * 0.5, h * 0.52
    g.add_rect(120, 120, w - 240, h - 240, Style(stroke=gold, stroke_width=8), rx=24)
    # Twin symmetrical bells
    for side in (-1.0, 1.0):
        bx = cx + side * 360
        by = cy + 60
        g.add_path([
            ("M", bx - side * 90, by - 480),
            ("C", bx + side * 260, by - 380, bx + side * 420, by + 120, bx + side * 480, by + 340),
            ("L", bx - side * 320, by + 440),
            ("C", bx - side * 300, by + 160, bx - side * 260, by - 260, bx - side * 90, by - 480),
            ("Z",),
        ], Style(fill=gold, stroke=cream, stroke_width=10))
        g.add_circle(bx + side * 65, by + 410, 72, Style(fill=gold_d, stroke=cream, stroke_width=8))
    # Holly leaves & crimson bow at crown
    for ang in (-140, -110, -70, -40):
        g.add_path(petal_commands(cx, cy - 460, 360, 130, ang), Style(fill=pine, stroke=gold, stroke_width=7))
    for side in (-1.0, 1.0):
        g.add_path([
            ("M", cx, cy - 460),
            ("C", cx + side * 220, cy - 720, cx + side * 520, cy - 620, cx + side * 420, cy - 360),
            ("C", cx + side * 320, cy - 260, cx + side * 120, cy - 340, cx, cy - 460),
            ("Z",),
        ], Style(fill=red, stroke=gold, stroke_width=8))
    g.add_circle(cx, cy - 460, 74, Style(fill=red, stroke=gold, stroke_width=8))
    return scene


def build_holiday_decorative_border(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "holiday_decorative_border", "VOL2-CW-013", "Festive Pine, Berry & Star Greeting Card Border", "#FCF8F0")
    g = scene.add_layer("border")
    pine, red, gold = "#1C543D", "#BF2635", "#D6A844"
    g.add_rect(180, 180, w - 360, h - 360, Style(stroke=gold, stroke_width=12), rx=20)
    g.add_rect(230, 230, w - 460, h - 460, Style(stroke=pine, stroke_width=6), rx=14)
    # Corner pine & berry clusters leaving generous clean center space
    for cx, cy, sx, sy in ((230, 230, 1, 1), (w - 230, 230, -1, 1), (230, h - 230, 1, -1), (w - 230, h - 230, -1, -1)):
        for ang_off in (10, 35, 60, 80):
            ang = math.degrees(math.atan2(sy * math.sin(math.radians(ang_off)), sx * math.cos(math.radians(ang_off))))
            g.add_path(petal_commands(cx, cy, 340, 100, ang), Style(fill=pine, stroke=gold, stroke_width=6))
        g.add_circle(cx + sx * 90, cy + sy * 90, 42, Style(fill=red, stroke=gold, stroke_width=6))
        g.add_circle(cx + sx * 155, cy + sy * 65, 32, Style(fill=red, stroke=gold, stroke_width=5))
        g.add_circle(cx + sx * 65, cy + sy * 155, 32, Style(fill=red, stroke=gold, stroke_width=5))
    for x in (w * 0.5,):
        g.add_polygon(star_polygon_points(x, 205, 64, 24, 8), Style(fill=gold))
        g.add_polygon(star_polygon_points(x, h - 205, 64, 24, 8), Style(fill=gold))
    return scene


def build_winter_card_arch_layout(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "winter_card_arch_layout", "VOL2-CW-014", "Luxury Winter Arch Greeting Card Frame", "#FBF7EE")
    g = scene.add_layer("arch_card")
    pine, gold, red = "#163F30", "#CFA042", "#B52534"
    g.add_rect(120, 120, w - 240, h - 240, Style(stroke=gold, stroke_width=10), rx=20)
    # Clean arch framing generous central negative space for holiday typography
    g.add_path([
        ("M", 360, h - 280),
        ("L", 360, 1180),
        ("C", 360, 460, w - 360, 460, w - 360, 1180),
        ("L", w - 360, h - 280),
        ("Z",),
    ], Style(stroke=pine, stroke_width=14))
    g.add_line(w * 0.5, 640, w * 0.5, 920, Style(stroke=gold, stroke_width=8))
    g.add_circle(w * 0.5, 1060, 145, Style(fill=red, stroke=gold, stroke_width=10))
    draw_snowflake(g, w * 0.5, 1060, 95, Style(stroke="#FAF4E4", stroke_width=7), detail=1)
    draw_pine_tree(g, 520, h - 320, 260, 540, Style(fill=pine), Style(fill="#523622"), tiers=4)
    draw_pine_tree(g, w - 520, h - 320, 260, 540, Style(fill=pine), Style(fill="#523622"), tiers=4)
    return scene


def build_candy_cane_seamless(controls: DesignControls) -> Scene:
    size = controls.width
    scene = _scene(controls, "candy_cane_seamless", "VOL2-CW-015", "Festive Holly & Star Candy — Seamless Tile", "#17382C", seamless=True)
    clip_id = scene.add_clip_rect("tile_clip", 0, 0, size, size)
    g = scene.add_layer("pattern", clip_id=clip_id)
    red, cream, gold, pine = "#C92A38", "#FAF4E6", "#E3BA59", "#286D52"
    cw = size / 3.0
    for r in range(3):
        for c in range(3):
            cx, cy = (c + 0.5) * cw, (r + 0.5) * cw
            def _holly(grp: Group, x: float, y: float) -> None:
                for a in (-35, 35, 145, 215):
                    grp.add_path(petal_commands(x, y, 180, 72, a), Style(fill=pine, stroke=gold, stroke_width=6))
                for dx, dy in ((0, -24), (-26, 18), (26, 18)):
                    grp.add_circle(x + dx, y + dy, 28, Style(fill=red, stroke=cream, stroke_width=5))
            place_seamless_motif(g, cx, cy, size, size, 220, _holly)
            place_seamless_motif(g, c * cw, r * cw, size, size, 120, lambda grp, x, y: grp.add_polygon(star_polygon_points(x, y, 74, 28, 8), Style(fill=gold)))
            place_seamless_motif(g, (c + 0.5) * cw, r * cw, size, size, 80, lambda grp, x, y: grp.add_circle(x, y, 26, Style(fill=cream)))
    return scene


def build_nordic_sweater_seamless(controls: DesignControls) -> Scene:
    size = controls.width
    scene = _scene(controls, "nordic_sweater_seamless", "VOL2-CW-016", "Nordic Geometric Winter Knit — Seamless Tile", "#7C1826", seamless=True)
    clip_id = scene.add_clip_rect("tile_clip", 0, 0, size, size)
    g = scene.add_layer("knit", clip_id=clip_id)
    cream, gold, navy = "#FAF2E3", "#E6BE62", "#1A2E44"
    cw = size / 4.0
    for r in range(4):
        for c in range(4):
            cx, cy = (c + 0.5) * cw, (r + 0.5) * cw
            if (r + c) % 2 == 0:
                place_seamless_motif(g, cx, cy, size, size, 260, lambda grp, x, y: draw_snowflake(grp, x, y, 210, Style(stroke=cream, stroke_width=14), Style(fill=gold), detail=2))
            else:
                def _dia(grp: Group, x: float, y: float) -> None:
                    grp.add_polygon(diamond_points(x, y, 210, 210), Style(fill=navy, stroke=cream, stroke_width=12))
                    grp.add_polygon(diamond_points(x, y, 105, 105), Style(fill=gold))
                place_seamless_motif(g, cx, cy, size, size, 240, _dia)
            place_seamless_motif(g, c * cw, r * cw, size, size, 90, lambda grp, x, y: grp.add_polygon(diamond_points(x, y, 52, 52), Style(fill=cream)))
    return scene


def build_festive_baubles_seamless(controls: DesignControls) -> Scene:
    size = controls.width
    scene = _scene(controls, "festive_baubles_seamless", "VOL2-CW-017", "Gold & Crimson Holiday Baubles — Seamless Tile", "#0F2420", seamless=True)
    clip_id = scene.add_clip_rect("tile_clip", 0, 0, size, size)
    g = scene.add_layer("baubles", clip_id=clip_id)
    gold, red, teal, cream = "#E4BD60", "#B92636", "#1D6B63", "#FAF3E0"
    cw = size / 3.0
    for r in range(3):
        for c in range(3):
            cx, cy = (c + 0.5) * cw, (r + 0.5) * cw
            col = red if (r + c) % 2 == 0 else teal
            def _orb(grp: Group, x: float, y: float, col=col) -> None:
                grp.add_rect(x - 36, y - 246, 72, 48, Style(fill=gold), rx=8)
                grp.add_circle(x, y, 210, Style(fill=col, stroke=gold, stroke_width=10))
                grp.add_polygon(star_polygon_points(x, y, 108, 42, 8), Style(fill=gold))
            place_seamless_motif(g, cx, cy, size, size, 260, _orb)
            place_seamless_motif(g, c * cw, r * cw, size, size, 120, lambda grp, x, y: draw_snowflake(grp, x, y, 88, Style(stroke=cream, stroke_width=8), detail=1))
    return scene


def build_new_year_2027_starburst(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "new_year_2027_starburst", "VOL2-CW-018", "New Year 2027 Art Deco Gold Starburst", "#0B0E17")
    g = scene.add_layer("ny2027")
    gold, champagne = "#E7C266", "#FAF1D6"
    g.add_rect(120, 120, w - 240, h - 240, Style(stroke=gold, stroke_width=10), rx=20)
    g.add_rect(165, 165, w - 330, h - 330, Style(stroke=gold, stroke_width=4), rx=12)
    # Radiating firework starbursts behind 2027
    for bx, by, br in ((w * 0.24, h * 0.30, 320), (w * 0.76, h * 0.30, 320), (w * 0.50, h * 0.78, 220)):
        for i in range(16):
            ang = math.radians(i * 22.5)
            r_in = br * 0.22
            r_out = br if i % 2 == 0 else br * 0.62
            g.add_line(bx + r_in * math.cos(ang), by + r_in * math.sin(ang), bx + r_out * math.cos(ang), by + r_out * math.sin(ang), Style(stroke=gold, stroke_width=7))
        g.add_circle(bx, by, 24, Style(fill=champagne))
    # Pure-vector outlined "2027" typography (ZERO <text> elements!)
    cmds = text_to_path_commands("2027", w * 0.5, h * 0.48, size=820.0, font_family="DejaVu Serif", bold=True)
    g.add_path(cmds, Style(fill=gold, stroke=champagne, stroke_width=10))
    g.add_line(w * 0.24, h * 0.66, w * 0.76, h * 0.66, Style(stroke=gold, stroke_width=8))
    return scene


def build_new_year_2027_wreath_badge(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "new_year_2027_wreath_badge", "VOL2-CW-019", "Minimalist 2027 Gold Laurel Emblem", "#FAF6ED")
    g = scene.add_layer("badge")
    dark, gold = "#18222B", "#D2A23E"
    cx, cy = w * 0.5, h * 0.5
    g.add_circle(cx, cy, 1080, Style(stroke=gold, stroke_width=14))
    g.add_circle(cx, cy, 1020, Style(stroke=dark, stroke_width=6))
    for i in range(14):
        ang = -155 + i * 10.5
        rad = math.radians(ang)
        g.add_path(petal_commands(cx + 960 * math.cos(rad), cy + 960 * math.sin(rad), 130, 52, ang - 40), Style(fill=gold))
        rad2 = math.radians(180 - ang)
        g.add_path(petal_commands(cx + 960 * math.cos(rad2), cy + 960 * math.sin(rad2), 130, 52, (180 - ang) + 40), Style(fill=gold))
    cmds = text_to_path_commands("2027", cx, cy, size=560.0, font_family="DejaVu Serif", bold=True)
    g.add_path(cmds, Style(fill=dark))
    g.add_polygon(star_polygon_points(cx, cy - 520, 88, 34, 8), Style(fill=gold))
    g.add_polygon(star_polygon_points(cx, cy + 520, 68, 26, 8), Style(fill=gold))
    return scene


def build_minimal_winter_ornament_set(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "minimal_winter_ornament_set", "VOL2-CW-020", "Minimal Holiday Clipart Icon Collection (6-Piece)", "#FAF5EC")
    g = scene.add_layer("icons")
    pine, red, gold, navy, snow = "#1E5640", "#BF2836", "#DDA942", "#1A324D", "#FFFFFF"
    cells = [
        (w * 0.22, h * 0.30), (w * 0.50, h * 0.30), (w * 0.78, h * 0.30),
        (w * 0.22, h * 0.72), (w * 0.50, h * 0.72), (w * 0.78, h * 0.72),
    ]
    for cx, cy in cells:
        g.add_rect(cx - 420, cy - 420, 840, 840, Style(stroke=gold, stroke_width=6, stroke_opacity=0.45), rx=44)
    # 1. Pine tree
    draw_pine_tree(g, cells[0][0], cells[0][1] + 320, 440, 640, Style(fill=pine), Style(fill="#5A3923"), tiers=4, star_style=Style(fill=gold))
    # 2. Gift box
    draw_gift_box(g, cells[1][0], cells[1][1] + 290, 460, 480, Style(fill=red), Style(fill="#9A1E2A"), Style(fill=gold))
    # 3. Snowflake
    draw_snowflake(g, cells[2][0], cells[2][1], 290, Style(stroke=navy, stroke_width=14), Style(fill=gold), detail=2)
    # 4. Snowman
    draw_snowman(g, cells[3][0], cells[3][1] + 320, 640, Style(fill=snow, stroke=navy, stroke_width=10), Style(fill=navy), Style(fill=red), Style(fill="#E67E22"), Style(fill=navy))
    # 5. Reindeer
    draw_reindeer_silhouette(g, cells[4][0], cells[4][1] + 30, 310, Style(fill=red))
    # 6. Bauble
    bx, by = cells[5]
    g.add_rect(bx - 52, by - 310, 104, 66, Style(fill=gold), rx=10)
    g.add_circle(bx, by + 20, 260, Style(fill=navy, stroke=gold, stroke_width=12))
    g.add_polygon(star_polygon_points(bx, by + 20, 120, 46, 8), Style(fill=gold))
    return scene


PRESETS = {
    "festive_ornament_wreath": {"builder": build_festive_ornament_wreath, "title": "Festive Pine Wreath & Gold Filigree Ornaments", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Holiday pine wreath with crimson berries, bow, and suspended filigree ornament."},
    "winter_snowflake_seamless": {"builder": build_winter_snowflake_seamless, "title": "Winter Snowflakes & Frost Stars — Seamless Tile", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless 6-fold crystalline snowflake and frost star winter repeat pattern."},
    "hanging_ornaments_trio": {"builder": build_hanging_ornaments_trio, "title": "Luxury Hanging Christmas Ornaments Trio", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Three ornate hanging holiday baubles (round, onion, teardrop) with gold filigree."},
    "crystal_snowflake_grid": {"builder": build_crystal_snowflake_grid, "title": "Six-Piece Crystalline Snowflake Collection", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Six distinct geometric vector snowflakes on deep winter navy."},
    "nordic_pine_forest": {"builder": build_nordic_pine_forest, "title": "Nordic Winter Pine Forest Silhouette", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Layered Scandinavian pine tree silhouettes under winter stars and crescent moon."},
    "gold_pine_tree_card": {"builder": build_gold_pine_tree_card, "title": "Festive Pine Tree & Gifts Greeting Card Layout", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Holiday tree with gifts and clean framed negative space for greeting text."},
    "leaping_reindeer_night": {"builder": build_leaping_reindeer_night, "title": "Twin Reindeer Silhouettes Under Starry Winter Arch", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Symmetrical golden reindeer silhouettes beneath crystalline snowflake."},
    "minimal_reindeer_crest": {"builder": build_minimal_reindeer_crest, "title": "Scandinavian Minimal Reindeer Medallion Crest", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Clean red-and-cream Scandinavian reindeer circular crest."},
    "holly_berry_wreath": {"builder": build_holly_berry_wreath, "title": "Classic Holly & Crimson Berry Wreath Frame", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Circular holly leaf and crimson berry holiday wreath with center text space."},
    "festive_gift_boxes_set": {"builder": build_festive_gift_boxes_set, "title": "Festive Holiday Gift Boxes Trio Illustration", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Three wrapped Christmas gift boxes with ribbons, bows, and golden sparkles."},
    "jolly_snowman_winter": {"builder": build_jolly_snowman_winter, "title": "Jolly Winter Snowman & Pine Trees Scene", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Festive vector snowman with top hat, scarf, pine trees, and falling snowflakes."},
    "christmas_bells_ribbon": {"builder": build_christmas_bells_ribbon, "title": "Golden Christmas Bells & Crimson Bow", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Twin golden holiday bells crowned with holly leaves and a crimson bow."},
    "holiday_decorative_border": {"builder": build_holiday_decorative_border, "title": "Festive Pine, Berry & Star Greeting Card Border", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Ornate holiday rectangular frame with corner holly clusters and clean center."},
    "winter_card_arch_layout": {"builder": build_winter_card_arch_layout, "title": "Luxury Winter Arch Greeting Card Frame", "default_width": 3000, "default_height": 4000, "seamless": False, "description": "Vertical holiday greeting card arch with hanging bauble and generous text area."},
    "candy_cane_seamless": {"builder": build_candy_cane_seamless, "title": "Festive Holly & Star Candy — Seamless Tile", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless Christmas holly, crimson berry, and gold star repeat pattern."},
    "nordic_sweater_seamless": {"builder": build_nordic_sweater_seamless, "title": "Nordic Geometric Winter Knit — Seamless Tile", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless Fair-Isle inspired winter snowflake and diamond knit repeat."},
    "festive_baubles_seamless": {"builder": build_festive_baubles_seamless, "title": "Gold & Crimson Holiday Baubles — Seamless Tile", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless holiday ornament bauble and frost star wrapping paper tile."},
    "new_year_2027_starburst": {"builder": build_new_year_2027_starburst, "title": "New Year 2027 Art Deco Gold Starburst", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Pure-vector outlined 2027 celebratory artwork with gold firework starbursts."},
    "new_year_2027_wreath_badge": {"builder": build_new_year_2027_wreath_badge, "title": "Minimalist 2027 Gold Laurel Emblem", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Pure-vector outlined 2027 emblem framed in minimalist gold laurel leaves."},
    "minimal_winter_ornament_set": {"builder": build_minimal_winter_ornament_set, "title": "Minimal Holiday Clipart Icon Collection (6-Piece)", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Six clean holiday vector clipart icons: tree, gift, snowflake, snowman, reindeer, bauble."},
}
