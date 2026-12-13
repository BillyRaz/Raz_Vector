"""Volume 02 Collection C — Ramadan & Eid (15 complete designs).

Culturally respectful Islamic architectural & ornamental geometry with ZERO
Arabic lettering to avoid any malformed script issues.
"""

from __future__ import annotations

import math

from core.color import mix_hex
from core.controls import DesignControls
from core.provenance import ProvenanceRecord
from core.scene import Group, Scene
from core.style import Style
from geometry.craft_motifs import (
    crescent_moon_commands,
    cusped_arch_commands,
    draw_ajrak_star,
    draw_moroccan_lantern,
    draw_ottoman_lantern,
    gift_tag_commands,
    ogee_arch_commands,
)
from geometry.primitives import diamond_points, petal_commands, regular_polygon_points, star_polygon_points
from geometry.symmetry import place_seamless_motif


def _scene(controls: DesignControls, preset: str, did: str, title: str, bg: str, seamless: bool = False) -> Scene:
    controls.seamless = seamless
    return Scene(
        width=controls.width,
        height=controls.height,
        background=bg,
        title=title,
        collection="vol2_ramadan_eid",
        preset=preset,
        seamless=seamless,
        metadata={"volume": "Vol. 02", "category": "Ramadan & Eid", "arabic_text": "none (pure ornamental geometry)"},
        provenance=ProvenanceRecord(
            design_id=did,
            title=title,
            collection="vol2_ramadan_eid",
            preset=preset,
            design_parameters=controls.to_dict(),
        ),
    )


def build_ramadan_lantern_arch(controls: DesignControls) -> Scene:
    """Sample C01: Ornate Islamic Ogee Arch, Suspended Brass Fanoos Lantern & Crescent Moon."""
    w, h = controls.width, controls.height
    cx = w / 2.0
    bg = "#08142B"  # deep midnight indigo
    arch_bg = "#102447"
    gold = "#D4A64A"
    gold_hi = "#FCE39A"
    amber = "#F2A93B"
    teal = "#1E6F78"

    scene = _scene(controls, "ramadan_lantern_arch", "v2_re_01_ramadan_lantern_arch", "Ramadan Lantern (Fanoos) & Islamic Ogee Arch", bg)
    clip_id = scene.add_clip_rect("clip_artboard", 0, 0, w, h)

    # Layer 1: Outer Card Frame & Corner 8-Fold Rub el Hizb Stars
    bg_l = scene.add_layer("Architectural Frame", clip_id=clip_id)
    bg_l.add_rect(140, 140, w - 280, h - 280, Style(stroke=gold, stroke_width=8.0), rx=24)
    bg_l.add_rect(172, 172, w - 344, h - 344, Style(stroke=mix_hex(bg, gold, 0.4), stroke_width=4.0), rx=16)

    for sx, sy in ((380, 380), (w - 380, 380), (380, h - 380), (w - 380, h - 380)):
        bg_l.add_polygon(regular_polygon_points(sx, sy, 125, 4, 0), Style(fill=arch_bg, stroke=gold, stroke_width=6.0))
        bg_l.add_polygon(regular_polygon_points(sx, sy, 125, 4, 45), Style(fill=arch_bg, stroke=gold, stroke_width=6.0))
        bg_l.add_circle(sx, sy, 42, Style(fill=teal, stroke=gold_hi, stroke_width=5.0))

    # Layer 2: Pointed Islamic Ogee Arch Window
    arch_l = scene.add_layer("Islamic Ogee Arch", clip_id=clip_id)
    arch_l.add_path(ogee_arch_commands(cx, h - 220, 2100, 2480), Style(fill=arch_bg, stroke=gold, stroke_width=14.0))
    arch_l.add_path(ogee_arch_commands(cx, h - 255, 1960, 2340), Style(stroke=gold_hi, stroke_width=5.0))

    # Starry night accents & hanging crescent garlands inside arch
    for sx, sy, sr in ((cx - 560, 780, 44), (cx + 560, 780, 44), (cx - 720, 1140, 32), (cx + 720, 1140, 32), (cx - 420, 560, 28), (cx + 420, 560, 28)):
        arch_l.add_line(sx, 240, sx, sy - sr, Style(stroke=mix_hex(arch_bg, gold, 0.5), stroke_width=3.5))
        arch_l.add_polygon(star_polygon_points(sx, sy, sr, sr * 0.38, 8), Style(fill=gold_hi))

    # Layer 3: Suspended Brass Fanoos (Ramadan Lantern) with Warm Luminous Core
    lantern = scene.add_layer("Suspended Fanoos Lantern", clip_id=clip_id)
    # Chain from arch apex
    lantern.add_line(cx, 320, cx, 780, Style(stroke=gold_hi, stroke_width=10.0))
    for cy_link in range(400, 760, 64):
        lantern.add_ellipse(cx, cy_link, 18, 28, Style(stroke=gold, stroke_width=6.0))

    # Warm glow halos behind lantern glass
    l_cy = 1520.0
    for gr, mt in ((460, 0.14), (340, 0.28), (240, 0.48)):
        lantern.add_circle(cx, l_cy, gr, Style(fill=mix_hex(arch_bg, amber, mt)))

    # Lantern dome cupola
    lantern.add_path(ogee_arch_commands(cx, 1140, 440, 340), Style(fill=gold, stroke=gold_hi, stroke_width=8.0))
    lantern.add_circle(cx, 780, 38, Style(fill=gold_hi, stroke=gold, stroke_width=6.0))
    lantern.add_rect(cx - 260, 1130, 520, 46, Style(fill=gold, stroke=gold_hi, stroke_width=6.0), rx=14)

    # Lantern hexagonal glass body (3 visible facets)
    lantern.add_polygon([(cx - 230, 1176), (cx + 230, 1176), (cx + 185, 1860), (cx - 185, 1860)], Style(fill=gold_hi, stroke=gold, stroke_width=12.0))
    lantern.add_polygon([(cx - 115, 1176), (cx + 115, 1176), (cx + 95, 1860), (cx - 95, 1860)], Style(fill="#FFF7D6", stroke=gold, stroke_width=8.0))
    # Decorative arched lattice inside central glass pane
    lantern.add_path(ogee_arch_commands(cx, 1820, 155, 520), Style(stroke=amber, stroke_width=7.0))
    lantern.add_polygon(star_polygon_points(cx, 1520, 72, 28, 8), Style(fill=amber, stroke=gold, stroke_width=4.0))

    # Lantern base pedestal & finial
    lantern.add_rect(cx - 220, 1860, 440, 48, Style(fill=gold, stroke=gold_hi, stroke_width=6.0), rx=12)
    lantern.add_polygon([(cx - 170, 1908), (cx + 170, 1908), (cx + 240, 2040), (cx - 240, 2040)], Style(fill=teal, stroke=gold, stroke_width=8.0))
    lantern.add_polygon([(cx - 46, 2040), (cx + 46, 2040), (cx, 2170)], Style(fill=gold_hi))

    # Glowing crescent moon flanking right upper sky
    lantern.add_path(crescent_moon_commands(cx + 520, 1180, 160, 134, 62, -26), Style(fill=gold_hi, stroke=gold, stroke_width=5.0))
    return scene


def build_eid_mosque_silhouette(controls: DesignControls) -> Scene:
    """Sample C02: Serene Eid Greeting Card Frame with Mosque Domes, Twin Minarets & Crescent."""
    w, h = controls.width, controls.height
    cx = w / 2.0
    bg = "#0B2428"  # deep royal teal
    sky_mid = "#123A40"
    gold = "#D9AE56"
    gold_hi = "#FCE5A2"
    sil = "#07181B"

    scene = _scene(controls, "eid_mosque_silhouette", "v2_re_02_eid_mosque_silhouette", "Eid Mosque Silhouette & Crescent Moon Frame", bg)
    clip_id = scene.add_clip_rect("clip_artboard", 0, 0, w, h)

    # Layer 1: Atmospheric Night Sky & Crescent Moon
    sky = scene.add_layer("Crescent Night Sky", clip_id=clip_id)
    sky.add_circle(cx, h * 0.42, 1180, Style(fill=sky_mid))
    sky.add_circle(cx, h * 0.42, 860, Style(fill=mix_hex(sky_mid, gold, 0.14)))
    sky.add_path(crescent_moon_commands(cx, 760, 270, 224, 105, -42), Style(fill=gold_hi, stroke=gold, stroke_width=6.0))
    sky.add_polygon(star_polygon_points(cx + 215, 670, 68, 26, 8), Style(fill=gold_hi))

    for sx, sy, sr in ((620, 520, 32), (1080, 380, 24), (2920, 420, 28), (3380, 560, 34), (820, 860, 22), (3180, 860, 22)):
        sky.add_polygon(star_polygon_points(sx, sy, sr, sr * 0.38, 8), Style(fill=gold_hi))

    # Layer 2: Symmetrical Mosque Dome & Twin Minarets Silhouette
    mosque = scene.add_layer("Mosque Silhouette", clip_id=clip_id)
    base_y = h - 220
    # Main central dome
    mosque.add_path(ogee_arch_commands(cx, base_y - 340, 1020, 760), Style(fill=sil, stroke=gold, stroke_width=8.0))
    mosque.add_line(cx, base_y - 1100, cx, base_y - 1260, Style(stroke=gold_hi, stroke_width=9.0))
    mosque.add_path(crescent_moon_commands(cx, base_y - 1300, 56, 46, 20, -8), Style(fill=gold_hi))

    # Flanking secondary domes
    for sx in (-660, 660):
        mosque.add_path(ogee_arch_commands(cx + sx, base_y - 260, 540, 420), Style(fill=sil, stroke=gold, stroke_width=6.0))
        mosque.add_line(cx + sx, base_y - 680, cx + sx, base_y - 780, Style(stroke=gold, stroke_width=6.0))
        mosque.add_circle(cx + sx, base_y - 796, 18, Style(fill=gold_hi))

    # Twin slender minarets
    for sx in (-1240, 1240):
        mx = cx + sx
        mosque.add_rect(mx - 76, base_y - 1120, 152, 1120, Style(fill=sil, stroke=gold, stroke_width=6.0))
        mosque.add_rect(mx - 108, base_y - 980, 216, 46, Style(fill=gold), rx=10)
        mosque.add_rect(mx - 102, base_y - 680, 204, 42, Style(fill=gold), rx=10)
        mosque.add_path(ogee_arch_commands(mx, base_y - 1120, 176, 260), Style(fill=sil, stroke=gold_hi, stroke_width=7.0))
        mosque.add_line(mx, base_y - 1380, mx, base_y - 1500, Style(stroke=gold_hi, stroke_width=7.0))
        mosque.add_circle(mx, base_y - 1516, 20, Style(fill=gold_hi))

    # Lower mosque arcade with glowing arched windows
    mosque.add_rect(200, base_y - 360, w - 400, 360, Style(fill=sil, stroke=gold, stroke_width=8.0))
    for wx in range(440, w - 380, 312):
        mosque.add_path(ogee_arch_commands(wx, base_y - 40, 160, 230), Style(fill=mix_hex(sil, gold, 0.35), stroke=gold, stroke_width=5.0))

    # Layer 3: Ornate Outer Card Border
    border = scene.add_layer("Greeting Frame Border", clip_id=clip_id)
    border.add_rect(140, 140, w - 280, h - 280, Style(stroke=gold, stroke_width=10.0), rx=28)
    border.add_rect(176, 176, w - 352, h - 352, Style(stroke=gold_hi, stroke_width=4.0), rx=20)
    return scene


# --- 13 Additional Ramadan & Eid Production Designs (Total: 15, ZERO Arabic text) ---

def build_hanging_triple_lanterns(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "hanging_triple_lanterns", "VOL2-RE-003", "Hanging Triple Ramadan Lanterns & Starry Sky", "#0B162C")
    g = scene.add_layer("lanterns")
    gold, cream, teal, amber = "#E4BE62", "#FFF6DC", "#1E7874", "#F4D078"
    g.add_rect(120, 120, w - 240, h - 240, Style(stroke=gold, stroke_width=8), rx=24)
    # Three distinct hanging lanterns across upper half; clean negative space below for customer greeting text
    specs = [(w * 0.25, 420, 320, 680, "moroccan"), (w * 0.50, 260, 380, 820, "ottoman"), (w * 0.75, 460, 320, 680, "moroccan")]
    for lx, top_y, lw, lh, kind in specs:
        g.add_line(lx, 120, lx, top_y, Style(stroke=gold, stroke_width=8))
        if kind == "moroccan":
            draw_moroccan_lantern(g, lx, top_y, lw, lh, Style(fill=gold, stroke=cream, stroke_width=5), Style(fill=teal, stroke=gold, stroke_width=6), Style(fill=cream))
        else:
            draw_ottoman_lantern(g, lx, top_y, lw, lh, Style(fill=gold, stroke=cream, stroke_width=5), Style(fill="#194B5C", stroke=gold, stroke_width=6), Style(fill=amber))
    g.add_path(crescent_moon_commands(w * 0.14, 420, 110, 90, 42, -16), Style(fill=gold))
    for sx, sy, sr in ((w * 0.86, 380, 44), (w * 0.37, 300, 30), (w * 0.63, 320, 30)):
        g.add_polygon(star_polygon_points(sx, sy, sr, sr * 0.36, 8), Style(fill=cream))
    # Subtle ornamental divider framing lower negative space
    g.add_line(w * 0.24, h - 420, w * 0.76, h - 420, Style(stroke=gold, stroke_width=5, stroke_opacity=0.6))
    g.add_polygon(diamond_points(w * 0.50, h - 420, 36, 22), Style(fill=gold))
    return scene


def build_ottoman_lantern_medallion(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "ottoman_lantern_medallion", "VOL2-RE-004", "Ottoman Lantern Inside Mughal Cusped Arch", "#0E2B2A")
    g = scene.add_layer("arch")
    gold, cream, deep = "#E3BC60", "#FFF4D6", "#164644"
    g.add_path(cusped_arch_commands(w * 0.5, h - 220, 2100, 2460, cusps=5), Style(fill=deep, stroke=gold, stroke_width=14))
    g.add_path(cusped_arch_commands(w * 0.5, h - 270, 1940, 2300, cusps=5), Style(stroke=gold, stroke_width=5, stroke_opacity=0.65))
    g.add_line(w * 0.5, 480, w * 0.5, 760, Style(stroke=gold, stroke_width=10))
    draw_ottoman_lantern(g, w * 0.5, 760, 680, 1380, Style(fill=gold, stroke=cream, stroke_width=7), Style(fill="#1D6660", stroke=gold, stroke_width=9), Style(fill=cream))
    for cx, cy in ((380, 380), (w - 380, 380), (380, h - 380), (w - 380, h - 380)):
        draw_ajrak_star(g, cx, cy, 170, Style(stroke=gold, stroke_width=6), Style(fill=gold), Style(fill=deep))
    return scene


def build_crescent_star_burst(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "crescent_star_burst", "VOL2-RE-005", "Royal Emerald Crescent Moon & 8-Fold Star", "#0C2922")
    g = scene.add_layer("crescent")
    gold, cream = "#E8C366", "#FFF5D8"
    cx, cy = w * 0.5, h * 0.5
    g.add_circle(cx, cy, 1140, Style(stroke=gold, stroke_width=10, stroke_opacity=0.45))
    g.add_circle(cx, cy, 1060, Style(stroke=gold, stroke_width=5, stroke_opacity=0.35))
    g.add_path(crescent_moon_commands(cx - 120, cy, 680, 560, 250, -70), Style(fill=gold, stroke=cream, stroke_width=8))
    draw_ajrak_star(g, cx + 320, cy - 110, 240, Style(fill=gold, stroke=cream, stroke_width=6), Style(fill=cream), Style(fill="#0C2922"))
    for ang in range(0, 360, 30):
        rad = math.radians(ang)
        g.add_polygon(star_polygon_points(cx + 1100 * math.cos(rad), cy + 1100 * math.sin(rad), 32, 12, 4), Style(fill=gold))
    return scene


def build_crescent_floral_wreath(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "crescent_floral_wreath", "VOL2-RE-006", "Golden Crescent Moon & Botanical Laurel Crest", "#101E36")
    g = scene.add_layer("wreath")
    gold, cream, teal = "#E4BF62", "#FAF1D6", "#2B6E73"
    cx, cy = w * 0.5, h * 0.5
    g.add_path(crescent_moon_commands(cx, cy, 860, 740, 260, -140), Style(fill=gold, stroke=cream, stroke_width=8))
    # Botanical leaves cradling lower-left outer arc
    for i in range(11):
        ang = 110 + i * 15
        rad = math.radians(ang)
        px, py = cx + 920 * math.cos(rad), cy + 920 * math.sin(rad)
        g.add_path(petal_commands(px, py, 160, 62, ang - 45), Style(fill=teal, stroke=gold, stroke_width=5))
    g.add_polygon(star_polygon_points(cx + 240, cy - 120, 150, 58, 8), Style(fill=cream, stroke=gold, stroke_width=6))
    return scene


def build_ramadan_greeting_card_arch(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "ramadan_greeting_card_arch", "VOL2-RE-007", "Ramadan Greeting Card Arch with Text Space", "#FAF5E8")
    g = scene.add_layer("card")
    navy, gold, teal = "#12243D", "#CFA140", "#1E6B68"
    g.add_rect(120, 120, w - 240, h - 240, Style(stroke=gold, stroke_width=12), rx=24)
    g.add_path(ogee_arch_commands(w * 0.5, h - 260, w - 560, h - 560), Style(fill="#FFFFFF", stroke=navy, stroke_width=14))
    g.add_path(ogee_arch_commands(w * 0.5, h - 300, w - 640, h - 640), Style(stroke=gold, stroke_width=6))
    # Lanterns & crescent neatly positioned in upper arch apex, leaving huge clean center for customer text
    g.add_line(w * 0.5, 420, w * 0.5, 620, Style(stroke=gold, stroke_width=8))
    draw_moroccan_lantern(g, w * 0.5, 620, 290, 560, Style(fill=gold, stroke=navy, stroke_width=6), Style(fill=teal, stroke=gold, stroke_width=6), Style(fill="#FFF6DA"))
    g.add_path(crescent_moon_commands(w * 0.28, 1080, 125, 102, 48, -18), Style(fill=gold, stroke=navy, stroke_width=5))
    g.add_polygon(star_polygon_points(w * 0.72, 1080, 88, 34, 8), Style(fill=gold, stroke=navy, stroke_width=5))
    return scene


def build_eid_greeting_card_mosque(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "eid_greeting_card_mosque", "VOL2-RE-008", "Eid Vertical Greeting Card with Mosque Horizon", "#0D2036")
    g = scene.add_layer("card")
    gold, cream, dome_col = "#E6C163", "#FFF6DD", "#153354"
    g.add_rect(120, 120, w - 240, h - 240, Style(stroke=gold, stroke_width=10), rx=24)
    # Clean crescent at top, huge open sky in center for customer text, mosque along bottom
    g.add_path(crescent_moon_commands(w * 0.5, 620, 210, 175, 76, -28), Style(fill=gold))
    g.add_polygon(star_polygon_points(w * 0.5 + 145, 580, 62, 24, 8), Style(fill=cream))
    by = h - 260
    g.add_path(ogee_arch_commands(w * 0.5, by, 1080, 760), Style(fill=dome_col, stroke=gold, stroke_width=10))
    for side in (-1.0, 1.0):
        g.add_path(ogee_arch_commands(w * 0.5 + side * 660, by, 480, 440), Style(fill=dome_col, stroke=gold, stroke_width=8))
        mx = w * 0.5 + side * 1020
        g.add_rect(mx - 65, by - 960, 130, 960, Style(fill=dome_col, stroke=gold, stroke_width=8))
        g.add_path(ogee_arch_commands(mx, by - 960, 140, 240), Style(fill=gold))
    return scene


def build_eid_gift_tags_trio(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "eid_gift_tags_trio", "VOL2-RE-009", "Printable Eid Gift Tags Trio (3 Ornamental Designs)", "#F8F3E6")
    g = scene.add_layer("tags")
    navy, teal, emerald, gold, cream = "#11223B", "#174B4C", "#123C30", "#E2BB5B", "#FFF7E2"
    cols = [(w * 0.21, navy, "lantern"), (w * 0.50, teal, "crescent"), (w * 0.79, emerald, "star")]
    for tx, col, motif in cols:
        g.add_path(gift_tag_commands(tx, h * 0.5, 960, 2100), Style(fill=col, stroke=gold, stroke_width=12))
        g.add_circle(tx, h * 0.5 - 860, 56, Style(fill="#F8F3E6", stroke=gold, stroke_width=10))
        g.add_rect(tx - 410, h * 0.5 - 660, 820, 1600, Style(stroke=gold, stroke_width=5, stroke_opacity=0.65), rx=20)
        if motif == "lantern":
            draw_moroccan_lantern(g, tx, h * 0.5 - 560, 340, 680, Style(fill=gold), Style(fill="#1D6D69", stroke=gold, stroke_width=6), Style(fill=cream))
        elif motif == "crescent":
            g.add_path(crescent_moon_commands(tx - 20, h * 0.5 - 240, 220, 182, 82, -26), Style(fill=gold))
            g.add_polygon(star_polygon_points(tx + 120, h * 0.5 - 280, 68, 26, 8), Style(fill=cream))
        else:
            draw_ajrak_star(g, tx, h * 0.5 - 220, 250, Style(fill=gold, stroke=cream, stroke_width=5), Style(fill=cream), Style(fill=col))
        # Clean lower box for gift recipient name
        g.add_line(tx - 260, h * 0.5 + 540, tx + 260, h * 0.5 + 540, Style(stroke=gold, stroke_width=5))
        g.add_line(tx - 260, h * 0.5 + 680, tx + 260, h * 0.5 + 680, Style(stroke=gold, stroke_width=5))
    return scene


def build_mughal_cusped_arch_frame(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "mughal_cusped_arch_frame", "VOL2-RE-010", "Mughal Multifoil Cusped Arch Invitation Frame", "#FAF6EC")
    g = scene.add_layer("frame")
    teal, gold, navy = "#185956", "#D2A241", "#142640"
    g.add_rect(120, 120, w - 240, h - 240, Style(stroke=gold, stroke_width=10), rx=20)
    g.add_path(cusped_arch_commands(w * 0.5, h - 260, w - 620, h - 620, cusps=7), Style(fill="#FFFFFF", stroke=teal, stroke_width=14))
    g.add_path(cusped_arch_commands(w * 0.5, h - 310, w - 720, h - 720, cusps=7), Style(stroke=gold, stroke_width=6))
    for cx, cy in ((340, 340), (w - 340, 340), (340, h - 340), (w - 340, h - 340)):
        draw_ajrak_star(g, cx, cy, 130, Style(fill=navy, stroke=gold, stroke_width=6), Style(fill=gold), Style(fill="#FAF6EC"))
    return scene


def build_islamic_girih_star_panel(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "islamic_girih_star_panel", "VOL2-RE-011", "12-Fold Islamic Geometric Star Medallion", "#0C1A30")
    g = scene.add_layer("girih")
    gold, teal, lapis, cream = "#E6C163", "#1C7470", "#19365E", "#FFF5D8"
    cx, cy = w * 0.5, h * 0.5
    g.add_circle(cx, cy, 1180, Style(fill=lapis, stroke=gold, stroke_width=14))
    for rot in (0, 30, 60):
        pts = []
        for i in range(4):
            a = math.radians(rot + i * 90 + 45)
            pts.append((cx + 1040 * math.cos(a), cy + 1040 * math.sin(a)))
        g.add_polygon(pts, Style(stroke=gold, stroke_width=10))
    g.add_polygon(star_polygon_points(cx, cy, 980, 560, 12), Style(fill=teal, stroke=gold, stroke_width=10))
    g.add_polygon(star_polygon_points(cx, cy, 620, 310, 12), Style(fill=lapis, stroke=cream, stroke_width=8))
    g.add_polygon(star_polygon_points(cx, cy, 340, 150, 12), Style(fill=gold, stroke=cream, stroke_width=6))
    g.add_circle(cx, cy, 110, Style(fill=cream, stroke=gold, stroke_width=6))
    return scene


def build_minimal_crescent_arch(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "minimal_crescent_arch", "VOL2-RE-012", "Minimalist Gold Arch & Crescent Emblem", "#FCF9F2")
    g = scene.add_layer("minimal")
    gold, charcoal = "#CFA144", "#1F2933"
    cx = w * 0.5
    g.add_path(ogee_arch_commands(cx, h - 340, 1840, 2240), Style(stroke=gold, stroke_width=12))
    g.add_path(ogee_arch_commands(cx, h - 380, 1740, 2120), Style(stroke=charcoal, stroke_width=5))
    g.add_line(cx, 540, cx, 980, Style(stroke=gold, stroke_width=7))
    g.add_path(crescent_moon_commands(cx, 1220, 280, 236, 100, -34), Style(fill=gold))
    g.add_polygon(star_polygon_points(cx + 165, 1160, 74, 28, 8), Style(fill=charcoal))
    return scene


def build_islamic_geometric_seamless(controls: DesignControls) -> Scene:
    size = controls.width
    scene = _scene(controls, "islamic_geometric_seamless", "VOL2-RE-013", "8-Fold Islamic Star Lattice — Seamless Tile", "#0F223D", seamless=True)
    clip_id = scene.add_clip_rect("tile_clip", 0, 0, size, size)
    g = scene.add_layer("tile", clip_id=clip_id)
    gold, teal, cream = "#E5BE62", "#1B6B68", "#FAF2DC"
    cw = size / 3.0
    for r in range(3):
        for c in range(3):
            place_seamless_motif(g, (c + 0.5) * cw, (r + 0.5) * cw, size, size, 420, lambda grp, x, y: draw_ajrak_star(grp, x, y, 360, Style(fill=teal, stroke=gold, stroke_width=10), Style(fill=gold), Style(fill=cream)))
            place_seamless_motif(g, c * cw, r * cw, size, size, 220, lambda grp, x, y: grp.add_polygon(star_polygon_points(x, y, 165, 72, 8), Style(fill="#18365C", stroke=gold, stroke_width=8)))
    return scene


def build_ramadan_lanterns_seamless(controls: DesignControls) -> Scene:
    size = controls.width
    scene = _scene(controls, "ramadan_lanterns_seamless", "VOL2-RE-014", "Ramadan Lanterns & Crescents — Seamless Tile", "#0D1A2F", seamless=True)
    clip_id = scene.add_clip_rect("tile_clip", 0, 0, size, size)
    g = scene.add_layer("tile", clip_id=clip_id)
    gold, teal, cream = "#E4BE62", "#1E7470", "#FFF5D6"
    cw = size / 3.0
    for r in range(3):
        for c in range(3):
            cx, cy = (c + 0.5) * cw, (r + 0.5) * cw
            place_seamless_motif(g, cx, cy, size, size, 320, lambda grp, x, y: draw_moroccan_lantern(grp, x, y - 240, 240, 480, Style(fill=gold), Style(fill=teal, stroke=gold, stroke_width=7), Style(fill=cream)))
            place_seamless_motif(g, c * cw, r * cw, size, size, 160, lambda grp, x, y: grp.add_path(crescent_moon_commands(x, y, 110, 90, 42, -16), Style(fill=gold)))
            place_seamless_motif(g, (c + 0.5) * cw, r * cw, size, size, 90, lambda grp, x, y: grp.add_polygon(star_polygon_points(x, y, 58, 22, 8), Style(fill=cream)))
    return scene


def build_royal_arabesque_tile_seamless(controls: DesignControls) -> Scene:
    size = controls.width
    scene = _scene(controls, "royal_arabesque_tile_seamless", "VOL2-RE-015", "Royal Teal & Gold Star-Cross — Seamless Tile", "#113B3E", seamless=True)
    clip_id = scene.add_clip_rect("tile_clip", 0, 0, size, size)
    g = scene.add_layer("tile", clip_id=clip_id)
    gold, navy, cream = "#E6C163", "#122642", "#FAF4E2"
    cw = size / 4.0
    for r in range(4):
        for c in range(4):
            cx, cy = (c + 0.5) * cw, (r + 0.5) * cw
            place_seamless_motif(g, cx, cy, size, size, 340, lambda grp, x, y: grp.add_polygon(star_polygon_points(x, y, 280, 155, 8), Style(fill=navy, stroke=gold, stroke_width=10)))
            place_seamless_motif(g, cx, cy, size, size, 160, lambda grp, x, y: grp.add_polygon(star_polygon_points(x, y, 130, 56, 8), Style(fill=gold)))
            place_seamless_motif(g, c * cw, r * cw, size, size, 140, lambda grp, x, y: grp.add_polygon(diamond_points(x, y, 110, 110), Style(fill=cream, stroke=gold, stroke_width=8)))
    return scene


PRESETS = {
    "ramadan_lantern_arch": {"builder": build_ramadan_lantern_arch, "title": "Ramadan Lantern (Fanoos) & Islamic Ogee Arch", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Islamic ogee arch framing a glowing brass fanoos lantern and crescent moon."},
    "eid_mosque_silhouette": {"builder": build_eid_mosque_silhouette, "title": "Eid Mosque Silhouette & Crescent Moon Frame", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Symmetrical Eid greeting card with mosque domes, twin minarets, and crescent sky."},
    "hanging_triple_lanterns": {"builder": build_hanging_triple_lanterns, "title": "Hanging Triple Ramadan Lanterns & Starry Sky", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Moroccan and Ottoman hanging lanterns with clean lower text space."},
    "ottoman_lantern_medallion": {"builder": build_ottoman_lantern_medallion, "title": "Ottoman Lantern Inside Mughal Cusped Arch", "default_width": 3000, "default_height": 3400, "seamless": False, "description": "Glowing bulbous Ottoman lantern framed by a Mughal cusped arch."},
    "crescent_star_burst": {"builder": build_crescent_star_burst, "title": "Royal Emerald Crescent Moon & 8-Fold Star", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Luxury gold crescent moon paired with an 8-fold Islamic geometric star."},
    "crescent_floral_wreath": {"builder": build_crescent_floral_wreath, "title": "Golden Crescent Moon & Botanical Laurel Crest", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Golden crescent moon cradled by botanical leaves and 8-pointed star."},
    "ramadan_greeting_card_arch": {"builder": build_ramadan_greeting_card_arch, "title": "Ramadan Greeting Card Arch with Text Space", "default_width": 3000, "default_height": 4000, "seamless": False, "description": "Portrait greeting card arch with lantern crown and generous text space."},
    "eid_greeting_card_mosque": {"builder": build_eid_greeting_card_mosque, "title": "Eid Vertical Greeting Card with Mosque Horizon", "default_width": 3000, "default_height": 4000, "seamless": False, "description": "Portrait Eid card with crescent moon, open central sky, and mosque domes."},
    "eid_gift_tags_trio": {"builder": build_eid_gift_tags_trio, "title": "Printable Eid Gift Tags Trio (3 Ornamental Designs)", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Three printable Eid gift tags with lantern, crescent, and 8-fold star."},
    "mughal_cusped_arch_frame": {"builder": build_mughal_cusped_arch_frame, "title": "Mughal Multifoil Cusped Arch Invitation Frame", "default_width": 3000, "default_height": 4000, "seamless": False, "description": "Scalloped Mughal architectural arch frame with open center for text."},
    "islamic_girih_star_panel": {"builder": build_islamic_girih_star_panel, "title": "12-Fold Islamic Geometric Star Medallion", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Symmetrical 12-fold geometric star medallion in lapis, teal, and gold."},
    "minimal_crescent_arch": {"builder": build_minimal_crescent_arch, "title": "Minimalist Gold Arch & Crescent Emblem", "default_width": 3000, "default_height": 3600, "seamless": False, "description": "Clean ivory-and-gold minimalist arch with suspended crescent moon."},
    "islamic_geometric_seamless": {"builder": build_islamic_geometric_seamless, "title": "8-Fold Islamic Star Lattice — Seamless Tile", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless 8-fold Islamic geometric star tile in navy, teal, and gold."},
    "ramadan_lanterns_seamless": {"builder": build_ramadan_lanterns_seamless, "title": "Ramadan Lanterns & Crescents — Seamless Tile", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless repeating pattern of Moroccan lanterns, crescents, and stars."},
    "royal_arabesque_tile_seamless": {"builder": build_royal_arabesque_tile_seamless, "title": "Royal Teal & Gold Star-Cross — Seamless Tile", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless ornamental star-and-diamond geometric tile pattern."},
}
