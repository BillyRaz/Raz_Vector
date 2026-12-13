"""Volume 04 Collection D — Botanical & Ornamental Artwork (15 complete designs)."""
from __future__ import annotations

import math
from core.controls import DesignControls
from core.gradients import GradientStop, RadialGradientDef, linear_from_angle, metallic_gold_gradient
from core.lighting import LightingRig, add_specular_glint
from core.materials import get_material
from core.provenance import ProvenanceRecord
from core.scene import Scene
from core.style import Style
from geometry.craft_motifs import draw_botanical_sprig, draw_eucalyptus_sprig, draw_fern_frond, draw_lily, draw_lotus, draw_ornamental_scroll, draw_ornate_paisley, draw_peony, draw_rose
from geometry.primitives import petal_commands
from geometry.vol4_art import draw_chrysanthemum, draw_lemon_fruit, draw_monstera_leaf


def _scene(controls: DesignControls, preset: str, did: str, title: str, bg: str) -> Scene:
    return Scene(
        width=controls.width, height=controls.height, background=bg, title=title,
        collection="vol4_botanical_ornamental", preset=preset, seamless=False,
        metadata={"volume": "Vol. 04", "engine": "RAZ Vector Studio V2", "category": "Botanical & Ornamental Artwork"},
        provenance=ProvenanceRecord(design_id=did, title=title, collection="vol4_botanical_ornamental", preset=preset, design_parameters=controls.to_dict()),
    )


def build_dark_tropical_foliage(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "dark_tropical_foliage", "VOL4-D-001", "Dark Tropical Monstera and Emerald Foliage", "#071813")
    clip_id = scene.add_clip_rect("art_clip", 0, 0, w, h)
    g_bg = scene.add_gradient(RadialGradientDef("d01_bg", 0.5, 0.5, 0.72, stops=[GradientStop(0.0, "#12382D"), GradientStop(1.0, "#05110D")]))
    g_l1 = scene.add_gradient(linear_from_angle("d01_l1", 40.0, [(0.0, "#2E7D5B"), (0.5, "#19523B"), (1.0, "#0B291D")]))
    g_l2 = scene.add_gradient(linear_from_angle("d01_l2", 140.0, [(0.0, "#419D72"), (0.6, "#1E6649"), (1.0, "#0F3828")]))
    bg = scene.add_layer("Bg", clip_id=clip_id); bg.add_rect(0, 0, w, h, Style(fill=g_bg))
    fol = scene.add_layer("Leaves", clip_id=clip_id)
    for lx, ly, sz, ang, fg_c, vn in ((650, 750, 760, 28, g_l1, "#74C69D"), (3350, 780, 780, 152, g_l1, "#74C69D"), (760, 2250, 820, -32, g_l2, "#95D5B2"), (3240, 2280, 820, -148, g_l2, "#95D5B2"), (2000, 1500, 920, -90, g_l2, "#D8F3DC")):
        draw_monstera_leaf(fol, lx + 18, ly + 22, sz, ang, "#030B08", "#030B08", "#071813")
        draw_monstera_leaf(fol, lx, ly, sz, ang, fg_c, vn, "#071813")
    draw_peony(fol, 1420, 1460, 260, Style(fill="#E05A52", stroke="#FFD29D", stroke_width=5), Style(fill="#F48C72"), Style(fill="#FDE047"))
    draw_peony(fol, 2620, 1560, 230, Style(fill="#E05A52", stroke="#FFD29D", stroke_width=5), Style(fill="#F48C72"), Style(fill="#FDE047"))
    return scene


def build_luxury_peony_floral_panel(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "luxury_peony_floral_panel", "VOL4-D-002", "Luxury Blush Peony and Gold Floral Panel", "#1F0E16")
    g_bg = scene.add_gradient(RadialGradientDef("d02_bg", 0.5, 0.5, 0.72, stops=[GradientStop(0.0, "#3D1B2C"), GradientStop(1.0, "#14080E")]))
    g_gold = scene.add_gradient(metallic_gold_gradient("d02_g", 35.0))
    bg = scene.add_layer("Bg"); bg.add_rect(0, 0, w, h, Style(fill=g_bg))
    fl = scene.add_layer("Peonies")
    for side in (-1, 1):
        draw_eucalyptus_sprig(fl, 2000, 1500, 2000 + side * 1380, 620, -side * 180, 7, 68, Style(stroke=g_gold, stroke_width=9), Style(fill="#386652", stroke=g_gold, stroke_width=4))
        draw_eucalyptus_sprig(fl, 2000, 1500, 2000 + side * 1380, 2380, side * 180, 7, 68, Style(stroke=g_gold, stroke_width=9), Style(fill="#2B5242", stroke=g_gold, stroke_width=4))
    draw_peony(fl, 1320, 1280, 420, Style(fill="#F4B6C2", stroke=g_gold, stroke_width=6), Style(fill="#D6687E"), Style(fill=g_gold))
    draw_peony(fl, 2680, 1680, 380, Style(fill="#E892A5", stroke=g_gold, stroke_width=6), Style(fill="#B84A62"), Style(fill=g_gold))
    draw_peony(fl, 2000, 1480, 520, Style(fill="#FCE1E6", stroke=g_gold, stroke_width=7), Style(fill="#E07C92"), Style(fill=g_gold))
    return scene


def build_ornamental_lotus_garden(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "ornamental_lotus_garden", "VOL4-D-003", "Ornamental Emerald and Rose Lotus Garden", "#0B2426")
    g_bg = scene.add_gradient(linear_from_angle("d03_bg", 90.0, [(0.0, "#144247"), (1.0, "#07181A")]))
    g_gold = scene.add_gradient(metallic_gold_gradient("d03_g", 35.0))
    bg = scene.add_layer("Pond"); bg.add_rect(0, 0, w, h, Style(fill=g_bg))
    for px, py, r in ((980, 2240, 420), (2000, 2360, 520), (3060, 2200, 400)):
        bg.add_ellipse(px, py, r, r * 0.34, Style(fill="#1D5E4C", stroke=g_gold, stroke_width=7))
    fl = scene.add_layer("Lotuses")
    draw_lotus(fl, 980, 1860, 780, 720, Style(fill="#F2A4B4", stroke=g_gold, stroke_width=6), Style(fill="#FCE3E8", stroke=g_gold, stroke_width=5), Style(fill="#1D5E4C"))
    draw_lotus(fl, 3060, 1820, 740, 680, Style(fill="#F2A4B4", stroke=g_gold, stroke_width=6), Style(fill="#FCE3E8", stroke=g_gold, stroke_width=5), Style(fill="#1D5E4C"))
    draw_lotus(fl, 2000, 1620, 1180, 1080, Style(fill="#E87A92", stroke=g_gold, stroke_width=8), Style(fill="#FFF0F3", stroke=g_gold, stroke_width=6), Style(fill=g_gold))
    return scene


def build_victorian_botanical_arrangement(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "victorian_botanical_arrangement", "VOL4-D-004", "Victorian Botanical Rose and Lily Arrangement", "#F5EFE0")
    g_p = scene.add_gradient(get_material("paper").make_gradient("d04_p", 135.0))
    bg = scene.add_layer("Paper"); bg.add_rect(0, 0, w, h, Style(fill=g_p))
    fl = scene.add_layer("Bouquet")
    draw_fern_frond(fl, 1500, 2200, 640, 780, -240, 8, 220, Style(stroke="#2F4F3E", stroke_width=9), Style(fill="#4A735D", stroke="#243D30", stroke_width=3))
    draw_fern_frond(fl, 1500, 2200, 2360, 780, 240, 8, 220, Style(stroke="#2F4F3E", stroke_width=9), Style(fill="#4A735D", stroke="#243D30", stroke_width=3))
    draw_lily(fl, 1080, 1120, 340, Style(fill="#FFFFFF", stroke="#C49A48", stroke_width=6), Style(fill="#F5EADF", stroke="#C49A48", stroke_width=5), Style(stroke="#C49A48", stroke_width=5))
    draw_lily(fl, 1920, 1120, 340, Style(fill="#FFFFFF", stroke="#C49A48", stroke_width=6), Style(fill="#F5EADF", stroke="#C49A48", stroke_width=5), Style(stroke="#C49A48", stroke_width=5))
    draw_rose(fl, 1500, 1680, 460, Style(fill="#B83B52", stroke="#D8A94F", stroke_width=6), Style(fill="#E89AA8"), Style(fill="#7A1D31"))
    return scene


def build_rich_autumn_foliage(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "rich_autumn_foliage", "VOL4-D-005", "Rich Autumn Crimson and Amber Foliage", "#21110C")
    g_bg = scene.add_gradient(RadialGradientDef("d05_bg", 0.5, 0.5, 0.72, stops=[GradientStop(0.0, "#452216"), GradientStop(1.0, "#170A06")]))
    bg = scene.add_layer("Bg"); bg.add_rect(0, 0, w, h, Style(fill=g_bg))
    fl = scene.add_layer("Autumn")
    cols = ["#C2410C", "#D97706", "#991B1B", "#EA580C", "#B45309"]
    for idx, (x0, y0, x1, y1, bend) in enumerate(((420, 2420, 1920, 580, -240), (3580, 2420, 2080, 580, 240), (620, 1120, 3380, 1880, -180))):
        draw_botanical_sprig(fl, x0, y0, x1, y1, bend, 8, 280, Style(stroke="#FDE68A", stroke_width=10), Style(fill=cols[idx], stroke="#FDE68A", stroke_width=5))
    return scene


def build_japanese_chrysanthemum_composition(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "japanese_chrysanthemum_composition", "VOL4-D-006", "Japanese-Inspired Gold and Ivory Chrysanthemums", "#111A2B")
    g_bg = scene.add_gradient(RadialGradientDef("d06_bg", 0.5, 0.5, 0.72, stops=[GradientStop(0.0, "#1E3152"), GradientStop(1.0, "#0A101C")]))
    bg = scene.add_layer("Bg"); bg.add_rect(0, 0, w, h, Style(fill=g_bg))
    fl = scene.add_layer("Chrysanthemums")
    draw_chrysanthemum(fl, 1180, 1280, 560, "#FAF2DF", "#E5C168", "#B82334", "#5C111B")
    draw_chrysanthemum(fl, 2680, 1740, 620, "#F2D27C", "#D98A36", "#9E1F2A", "#4A0D13")
    draw_chrysanthemum(fl, 2560, 820, 360, "#FAF2DF", "#E5C168", "#B82334", "#5C111B")
    return scene


def build_decorative_olive_branches(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "decorative_olive_branches", "VOL4-D-007", "Decorative Mediterranean Olive Branches", "#FAF6EB")
    bg = scene.add_layer("Bg"); bg.add_rect(0, 0, w, h, Style(fill="#FAF6EB"))
    fl = scene.add_layer("Olives")
    for side in (-1.0, 1.0):
        draw_botanical_sprig(fl, 2000, 2460, 2000 + side * 1420, 560, -side * 280, 9, 250, Style(stroke="#52402C", stroke_width=14), Style(fill="#6B8544", stroke="#3B4D23", stroke_width=5))
        for ox, oy in ((2000 + side * 620, 1680), (2000 + side * 980, 1180), (2000 + side * 420, 1980)):
            fl.add_ellipse(ox, oy, 64, 88, Style(fill="#2C381B", stroke="#D4A442", stroke_width=6))
    return scene


def build_art_nouveau_iris(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "art_nouveau_iris", "VOL4-D-008", "Art Nouveau Royal Iris Botanical Illustration", "#132629")
    g_gold = scene.add_gradient(metallic_gold_gradient("d08_g", 35.0))
    bg = scene.add_layer("Bg"); bg.add_rect(0, 0, w, h, Style(fill="#132629"))
    bg.add_circle(w * 0.5, 1180, 780, Style(fill="#F4E6C8", stroke=g_gold, stroke_width=14))
    fl = scene.add_layer("Iris")
    # Graceful sword-like iris leaves & violet-gold iris blossom
    for side in (-1, 1):
        fl.add_path([("M", w * 0.5, h - 220), ("Q", w * 0.5 + side * 520, 2100, w * 0.5 + side * 880, 1180), ("Q", w * 0.5 + side * 320, 2120, w * 0.5, h - 220), ("Z",)], Style(fill="#2E6F5E", stroke=g_gold, stroke_width=6))
    fl.add_line(w * 0.5, h - 220, w * 0.5, 1180, Style(stroke="#2E6F5E", stroke_width=24))
    for ang in (-90, -40, -140, 25, 155, 90):
        fl.add_path(petal_commands(w * 0.5, 1180, 560, 210, ang), Style(fill="#6D28D9" if ang < 0 else "#4C1D95", stroke=g_gold, stroke_width=7))
    fl.add_circle(w * 0.5, 1180, 95, Style(fill="#FACC15", stroke=g_gold, stroke_width=6))
    return scene


def build_tropical_monstera_hibiscus(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "tropical_monstera_hibiscus", "VOL4-D-009", "Tropical Monstera and Coral Hibiscus", "#FCF5EA")
    bg = scene.add_layer("Bg"); bg.add_rect(0, 0, w, h, Style(fill="#FCF5EA"))
    fl = scene.add_layer("Tropical")
    draw_monstera_leaf(fl, 1180, 1520, 920, -25, "#1E6B4C", "#A7F3D0", "#FCF5EA")
    draw_monstera_leaf(fl, 2820, 1480, 920, 155, "#14533A", "#A7F3D0", "#FCF5EA")
    draw_peony(fl, 2000, 1460, 480, Style(fill="#F43F5E", stroke="#FDE047", stroke_width=7), Style(fill="#FB7185"), Style(fill="#FACC15"))
    return scene


def build_gold_ornamental_botanical_border(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "gold_ornamental_botanical_border", "VOL4-D-010", "Gold Ornamental Botanical Luxury Border", "#0D1B18")
    g_gold = scene.add_gradient(metallic_gold_gradient("d10_g", 35.0))
    bg = scene.add_layer("Bg"); bg.add_rect(0, 0, w, h, Style(fill="#0D1B18"))
    fg = scene.add_layer("Border")
    fg.add_rect(180, 180, w - 360, h - 360, Style(stroke=g_gold, stroke_width=14), rx=24)
    for cx, cy, sx, sy in ((220, 220, 1, 1), (w - 220, 220, -1, 1), (220, h - 220, 1, -1), (w - 220, h - 220, -1, -1)):
        draw_eucalyptus_sprig(fg, cx, cy, cx + sx * 980, cy + sy * 120, -sy * 120, 6, 54, Style(stroke=g_gold, stroke_width=8), Style(fill=g_gold))
        draw_eucalyptus_sprig(fg, cx, cy, cx + sx * 120, cy + sy * 920, sx * 120, 6, 54, Style(stroke=g_gold, stroke_width=8), Style(fill=g_gold))
        draw_rose(fg, cx + sx * 180, cy + sy * 180, 210, Style(fill=g_gold, stroke="#FFF2BE", stroke_width=5), Style(fill="#142B26"), Style(fill=g_gold))
    return scene


def build_decorative_wildflower_composition(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "decorative_wildflower_composition", "VOL4-D-011", "Decorative Editorial Wildflower Meadow", "#FAF4E8")
    bg = scene.add_layer("Bg"); bg.add_rect(0, 0, w, h, Style(fill="#FAF4E8"))
    fl = scene.add_layer("Wildflowers")
    stems = [(820, 2650, 960, 780, "#2563EB"), (1540, 2650, 1480, 560, "#E11D48"), (2240, 2650, 2320, 680, "#D97706"), (2980, 2650, 2860, 880, "#7C3AED")]
    for x0, y0, x1, y1, col in stems:
        draw_botanical_sprig(fl, x0, y0, x1, y1, 120, 5, 160, Style(stroke="#3B624E", stroke_width=10), Style(fill="#52806A"))
        draw_lily(fl, x1, y1, 260, Style(fill=col, stroke="#FAF4E8", stroke_width=5), Style(fill="#FDE047"), Style(stroke="#FAF4E8", stroke_width=4))
    return scene


def build_mediterranean_lemon_botanical(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "mediterranean_lemon_botanical", "VOL4-D-012", "Mediterranean Amalfi Lemons and Blossoms", "#FAF5E8")
    rig = LightingRig(direction_deg=315.0)
    g_bg = scene.add_gradient(RadialGradientDef("d12_bg", 0.5, 0.5, 0.75, stops=[GradientStop(0.0, "#FFFDF7"), GradientStop(1.0, "#EFE5CE")]))
    g_lem = scene.add_gradient(linear_from_angle("d12_lem", 135.0, [(0.0, "#FEF08A"), (0.5, "#FACC15"), (1.0, "#CA8A04")]))
    bg = scene.add_layer("Paper"); bg.add_rect(0, 0, w, h, Style(fill=g_bg))
    bg.add_rect(140, 140, w - 280, h - 280, Style(stroke="#1D4E89", stroke_width=14), rx=24)
    bg.add_rect(185, 185, w - 370, h - 370, Style(stroke="#D4A442", stroke_width=5), rx=18)
    bot = scene.add_layer("Citrus")
    bot.add_path([("M", 580, 2240), ("C", 1280, 1680, 2240, 1340, 3360, 780)], Style(stroke="#5C3D28", stroke_width=24))
    draw_botanical_sprig(bot, 920, 1980, 2120, 880, -220, 6, 240, Style(stroke="#4D3321", stroke_width=12), Style(fill="#2D6A4F", stroke="#1B4332", stroke_width=5))
    draw_botanical_sprig(bot, 1840, 1480, 3160, 1960, 180, 6, 220, Style(stroke="#4D3321", stroke_width=12), Style(fill="#40916C", stroke="#1B4332", stroke_width=5))
    draw_lemon_fruit(bot, 1480, 1620, 290, 215, -24, g_lem, "#FFFBEB", "#A16207")
    draw_lemon_fruit(bot, 2280, 1180, 260, 195, 18, g_lem, "#FFFBEB", "#A16207")
    draw_lemon_fruit(bot, 2580, 1820, 240, 180, -35, g_lem, "#FFFBEB", "#A16207")
    for bx, by in ((1120, 1280), (1920, 1860), (2880, 1280)):
        for i in range(5):
            bot.add_path(petal_commands(bx, by, 125, 58, i * 72.0 - 90.0), Style(fill="#FFFFFF", stroke="#D4A442", stroke_width=4))
        bot.add_circle(bx, by, 28, Style(fill="#FACC15"))
    add_specular_glint(bot, 1360, 1520, 48, rig)
    return scene


def build_luxury_magnolia_arrangement(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "luxury_magnolia_arrangement", "VOL4-D-013", "Luxury Ivory Magnolia Floral Arrangement", "#142429")
    g_gold = scene.add_gradient(metallic_gold_gradient("d13_g", 35.0))
    bg = scene.add_layer("Bg"); bg.add_rect(0, 0, w, h, Style(fill="#142429"))
    fl = scene.add_layer("Magnolias")
    fl.add_path([("M", 420, 2480), ("C", 1420, 1860, 2320, 1380, 3580, 620)], Style(stroke="#5C3D28", stroke_width=28))
    for mx, my, mr in ((1280, 1780, 420), (2220, 1320, 520), (3080, 880, 340)):
        for i in range(6):
            fl.add_path(petal_commands(mx, my, mr, mr * 0.44, i * 60.0 - 90.0), Style(fill="#FFF9F2" if i % 2 == 0 else "#F5DCE0", stroke=g_gold, stroke_width=6))
        fl.add_circle(mx, my, mr * 0.16, Style(fill=g_gold))
    return scene


def build_heritage_paisley_botanical(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "heritage_paisley_botanical", "VOL4-D-014", "Heritage Jewel-Tone Paisley Botanical Composition", "#170F26")
    g_gold = scene.add_gradient(metallic_gold_gradient("d14_g", 35.0))
    bg = scene.add_layer("Bg"); bg.add_rect(0, 0, w, h, Style(fill="#170F26"))
    fl = scene.add_layer("Paisley")
    draw_ornate_paisley(fl, 2000, 1520, 880, Style(fill="#B5253B", stroke=g_gold, stroke_width=14), Style(fill="#1E6B68", stroke="#FAF1DC", stroke_width=8), Style(fill=g_gold))
    for side in (-1, 1):
        draw_ornate_paisley(fl, 2000 + side * 1120, 1620, 520, Style(fill="#1E6B68", stroke=g_gold, stroke_width=10), Style(fill="#D97736", stroke="#FAF1DC", stroke_width=6), Style(fill=g_gold), flip_x=(side < 0))
    return scene


def build_baroque_floral_panel(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "baroque_floral_panel", "VOL4-D-015", "Baroque Gold Scrollwork and Floral Panel", "#12101A")
    g_gold = scene.add_gradient(metallic_gold_gradient("d15_g", 35.0))
    bg = scene.add_layer("Bg"); bg.add_rect(0, 0, w, h, Style(fill="#12101A"))
    fl = scene.add_layer("Baroque")
    cx, cy = w * 0.5, h * 0.5
    for side in (-1, 1):
        draw_ornamental_scroll(fl, cx + side * 860, cy - 520, 1120, 520, Style(stroke=g_gold, stroke_width=16), flip_x=(side < 0))
        draw_ornamental_scroll(fl, cx + side * 860, cy + 520, 1120, 520, Style(stroke=g_gold, stroke_width=16), flip_x=(side > 0))
    draw_peony(fl, cx, cy, 480, Style(fill=g_gold, stroke="#FFF2BE", stroke_width=7), Style(fill="#381E2E", stroke=g_gold, stroke_width=5), Style(fill=g_gold))
    return scene


PRESETS = {
    "dark_tropical_foliage": {"builder": build_dark_tropical_foliage, "title": "Dark Tropical Monstera and Emerald Foliage", "default_width": 4000, "default_height": 3000, "seamless": False, "sample": True, "description": "Lush dark-emerald monstera leaves with fenestrations, metallic veins, and coral tropical blossoms."},
    "luxury_peony_floral_panel": {"builder": build_luxury_peony_floral_panel, "title": "Luxury Blush Peony and Gold Floral Panel", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Velvet plum panel adorned with layered blush peonies and metallic gold eucalyptus."},
    "ornamental_lotus_garden": {"builder": build_ornamental_lotus_garden, "title": "Ornamental Emerald and Rose Lotus Garden", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Three tiered rose-pink lotus blossoms floating over emerald lily pads with gold trim."},
    "victorian_botanical_arrangement": {"builder": build_victorian_botanical_arrangement, "title": "Victorian Botanical Rose and Lily Arrangement", "default_width": 3000, "default_height": 3600, "seamless": False, "description": "Classic Victorian botanical bouquet combining crimson rose, white lilies, and fern fronds."},
    "rich_autumn_foliage": {"builder": build_rich_autumn_foliage, "title": "Rich Autumn Crimson and Amber Foliage", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Warm autumn botanical branches in burnt orange, crimson, and amber gold."},
    "japanese_chrysanthemum_composition": {"builder": build_japanese_chrysanthemum_composition, "title": "Japanese-Inspired Gold and Ivory Chrysanthemums", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Multi-tiered ivory and gold Japanese chrysanthemums on deep midnight indigo."},
    "decorative_olive_branches": {"builder": build_decorative_olive_branches, "title": "Decorative Mediterranean Olive Branches", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Symmetrical olive branches with sage foliage and dark olives on warm cream."},
    "art_nouveau_iris": {"builder": build_art_nouveau_iris, "title": "Art Nouveau Royal Iris Botanical Illustration", "default_width": 3000, "default_height": 3800, "seamless": False, "description": "Art Nouveau stylized violet iris flower framed against a golden halo disc."},
    "tropical_monstera_hibiscus": {"builder": build_tropical_monstera_hibiscus, "title": "Tropical Monstera and Coral Hibiscus", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Bold botanical monstera leaves framing a vibrant coral-rose hibiscus centerpiece."},
    "gold_ornamental_botanical_border": {"builder": build_gold_ornamental_botanical_border, "title": "Gold Ornamental Botanical Luxury Border", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Deep forest rectangular frame adorned with metallic gold roses and eucalyptus corners."},
    "decorative_wildflower_composition": {"builder": build_decorative_wildflower_composition, "title": "Decorative Editorial Wildflower Meadow", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Colorful botanical wildflower stems in cobalt, crimson, amber, and violet."},
    "mediterranean_lemon_botanical": {"builder": build_mediterranean_lemon_botanical, "title": "Mediterranean Amalfi Lemons and Blossoms", "default_width": 4000, "default_height": 3000, "seamless": False, "sample": True, "description": "Warm editorial Mediterranean lemon branch with glossy citrus fruit, white blossoms, and cobalt-gold border."},
    "luxury_magnolia_arrangement": {"builder": build_luxury_magnolia_arrangement, "title": "Luxury Ivory Magnolia Floral Arrangement", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Blossoming ivory and blush magnolias along a sweeping branch against dark teal."},
    "heritage_paisley_botanical": {"builder": build_heritage_paisley_botanical, "title": "Heritage Jewel-Tone Paisley Botanical Composition", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Trio of richly ornamented crimson, teal, and gold paisley botanicals on royal indigo."},
    "baroque_floral_panel": {"builder": build_baroque_floral_panel, "title": "Baroque Gold Scrollwork and Floral Panel", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Symmetrical Baroque gold S-scrolls framing a sculpted central gold peony."},
}
