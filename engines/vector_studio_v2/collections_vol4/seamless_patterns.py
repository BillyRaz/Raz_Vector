"""Volume 04 Collection G — Premium Seamless Patterns (10 complete designs, all 3x3 verified)."""
from __future__ import annotations

import math
from core.controls import DesignControls
from core.gradients import metallic_copper_gradient, metallic_gold_gradient
from core.provenance import ProvenanceRecord
from core.scene import Group, Scene
from core.style import Style
from geometry.craft_motifs import draw_ajrak_star, draw_lotus, draw_ornate_paisley, draw_peony, draw_rose
from geometry.primitives import diamond_points, petal_commands, star_polygon_points
from geometry.symmetry import place_seamless_motif
from geometry.vol4_art import draw_monstera_leaf, draw_seigaiha_fan


def _scene(controls: DesignControls, preset: str, did: str, title: str, bg: str) -> Scene:
    controls.seamless = True
    return Scene(
        width=controls.width, height=controls.height, background=bg, title=title,
        collection="vol4_seamless_patterns", preset=preset, seamless=True,
        metadata={"volume": "Vol. 04", "engine": "RAZ Vector Studio V2", "category": "Premium Seamless Patterns"},
        provenance=ProvenanceRecord(design_id=did, title=title, collection="vol4_seamless_patterns", preset=preset, design_parameters=controls.to_dict()),
    )


def build_emerald_art_deco_textile(controls: DesignControls) -> Scene:
    size = controls.width
    scene = _scene(controls, "emerald_art_deco_textile", "VOL4-G-001", "Luxury Emerald and Gold Art Deco Fan - Seamless", "#0B241D")
    clip_id = scene.add_clip_rect("tile_clip", 0, 0, size, size)
    g_gold = scene.add_gradient(metallic_gold_gradient("g01_gold", 35.0))
    layer = scene.add_layer("Art Deco Repeat", clip_id=clip_id)
    cw = size / 3.0
    def _fan(grp: Group, cx: float, cy: float) -> None:
        for r in (cw * 0.48, cw * 0.36, cw * 0.24):
            grp.add_circle(cx, cy, r, Style(fill="#11362C", stroke=g_gold, stroke_width=8))
        for i in range(7):
            ang = math.radians(-150 + i * 20.0)
            grp.add_line(cx, cy, cx + cw * 0.48 * math.cos(ang), cy + cw * 0.48 * math.sin(ang), Style(stroke=g_gold, stroke_width=7))
        grp.add_polygon(diamond_points(cx, cy, cw * 0.10, cw * 0.10), Style(fill=g_gold))
    for r in range(3):
        for c in range(3):
            place_seamless_motif(layer, (c + 0.5) * cw, (r + 0.5) * cw, size, size, cw * 0.52, _fan)
            place_seamless_motif(layer, c * cw, r * cw, size, size, cw * 0.52, _fan)
    return scene


def build_rich_botanical_damask(controls: DesignControls) -> Scene:
    size = controls.width
    scene = _scene(controls, "rich_botanical_damask", "VOL4-G-002", "Rich Burgundy and Gold Botanical Damask - Seamless", "#2A0B18")
    clip_id = scene.add_clip_rect("tile_clip", 0, 0, size, size)
    g_gold = scene.add_gradient(metallic_gold_gradient("g02_gold", 35.0))
    layer = scene.add_layer("Damask", clip_id=clip_id)
    cw = size / 2.0
    def _damask(grp: Group, x: float, y: float) -> None:
        grp.add_polygon(diamond_points(x, y, cw * 0.46, cw * 0.48), Style(fill="#3D1023", stroke=g_gold, stroke_width=10))
        draw_lotus(grp, x, y + 35, cw * 0.42, cw * 0.38, Style(fill=g_gold, stroke="#FFF2BE", stroke_width=4), Style(fill="#5B1834", stroke=g_gold, stroke_width=4), Style(fill=g_gold))
    for r in range(2):
        for c in range(2):
            place_seamless_motif(layer, (c + 0.5) * cw, (r + 0.5) * cw, size, size, cw * 0.5, _damask)
            place_seamless_motif(layer, c * cw, r * cw, size, size, cw * 0.35, lambda grp, x, y: draw_rose(grp, x, y, 220, Style(fill="#7A1D3D", stroke=g_gold, stroke_width=6), Style(fill=g_gold), Style(fill="#2A0B18")))
    return scene


def build_gold_geometric_lattice(controls: DesignControls) -> Scene:
    size = controls.width
    scene = _scene(controls, "gold_geometric_lattice", "VOL4-G-003", "Gold Geometric Ornamental Lattice - Seamless", "#101624")
    clip_id = scene.add_clip_rect("tile_clip", 0, 0, size, size)
    g_gold = scene.add_gradient(metallic_gold_gradient("g03_gold", 45.0))
    layer = scene.add_layer("Lattice", clip_id=clip_id)
    cw = size / 3.0
    for r in range(3):
        for c in range(3):
            place_seamless_motif(layer, (c + 0.5) * cw, (r + 0.5) * cw, size, size, 480, lambda grp, x, y: draw_ajrak_star(grp, x, y, 400, Style(fill="#1A263D", stroke=g_gold, stroke_width=10), Style(fill=g_gold), Style(fill="#101624")))
            place_seamless_motif(layer, c * cw, r * cw, size, size, 220, lambda grp, x, y: grp.add_polygon(diamond_points(x, y, 165, 165), Style(fill="#253654", stroke=g_gold, stroke_width=8)))
    return scene


def build_mediterranean_ceramic_repeat(controls: DesignControls) -> Scene:
    size = controls.width
    scene = _scene(controls, "mediterranean_ceramic_repeat", "VOL4-G-004", "Mediterranean Cobalt and Ochre Ceramic - Seamless", "#FAF5E8")
    clip_id = scene.add_clip_rect("tile_clip", 0, 0, size, size)
    layer = scene.add_layer("Ceramic", clip_id=clip_id)
    cobalt, sky, ochre, cream = "#163B70", "#3B82F6", "#D99B26", "#FAF5E8"
    cw = size / 3.0
    for r in range(3):
        for c in range(3):
            place_seamless_motif(layer, (c + 0.5) * cw, (r + 0.5) * cw, size, size, 460, lambda grp, x, y: draw_ajrak_star(grp, x, y, 380, Style(fill=cobalt, stroke=ochre, stroke_width=10), Style(fill=ochre), Style(fill=cream)))
            place_seamless_motif(layer, c * cw, r * cw, size, size, 240, lambda grp, x, y: grp.add_polygon(star_polygon_points(x, y, 195, 86, 8), Style(fill=sky, stroke=cobalt, stroke_width=8)))
    return scene


def build_japanese_wave_textile(controls: DesignControls) -> Scene:
    size = controls.width
    scene = _scene(controls, "japanese_wave_textile", "VOL4-G-005", "Japanese Seigaiha Indigo and Gold Wave - Seamless", "#0E1F3A")
    clip_id = scene.add_clip_rect("tile_clip", 0, 0, size, size)
    g_gold = scene.add_gradient(metallic_gold_gradient("g05_gold", 45.0))
    layer = scene.add_layer("Seigaiha Waves", clip_id=clip_id)
    cols, rows = 4, 4
    cw, rh = size / cols, size / rows
    wave_cols = ["#16345E", "#1F4B7A", "#2C699A", "#E5C168"]
    for r in range(rows):
        for c in range(cols):
            cx = (c * cw + (cw * 0.5 if r % 2 == 1 else 0.0)) % size
            cy = r * rh
            place_seamless_motif(layer, cx, cy, size, size, cw * 0.62, lambda grp, x, y: draw_seigaiha_fan(grp, x, y, cw * 0.56, wave_cols, g_gold))
    return scene


def build_tropical_botanical_repeat(controls: DesignControls) -> Scene:
    size = controls.width
    scene = _scene(controls, "tropical_botanical_repeat", "VOL4-G-006", "Premium Dark Tropical Botanical - Seamless", "#092019")
    clip_id = scene.add_clip_rect("tile_clip", 0, 0, size, size)
    layer = scene.add_layer("Tropical", clip_id=clip_id)
    cw = size / 2.0
    for r in range(2):
        for c in range(2):
            ang = 32 if (r + c) % 2 == 0 else -148
            place_seamless_motif(layer, (c + 0.5) * cw, (r + 0.5) * cw, size, size, 580, lambda grp, x, y, a=ang: draw_monstera_leaf(grp, x, y, 480, a, "#1F6E50", "#95D5B2", "#092019"))
            place_seamless_motif(layer, c * cw, r * cw, size, size, 280, lambda grp, x, y: draw_peony(grp, x, y, 220, Style(fill="#E05A52", stroke="#FFD29D", stroke_width=5), Style(fill="#F48C72"), Style(fill="#FDE047")))
    return scene


def build_navy_copper_geometric_textile(controls: DesignControls) -> Scene:
    size = controls.width
    scene = _scene(controls, "navy_copper_geometric_textile", "VOL4-G-007", "Ornamental Navy and Copper Geometric - Seamless", "#0B162C")
    clip_id = scene.add_clip_rect("tile_clip", 0, 0, size, size)
    g_cop = scene.add_gradient(metallic_copper_gradient("g07_cop", 35.0))
    layer = scene.add_layer("Geometric", clip_id=clip_id)
    cw = size / 4.0
    for r in range(4):
        for c in range(4):
            place_seamless_motif(layer, (c + 0.5) * cw, (r + 0.5) * cw, size, size, 360, lambda grp, x, y: grp.add_polygon(diamond_points(x, y, 320, 320), Style(fill="#14294D", stroke=g_cop, stroke_width=12)))
            place_seamless_motif(layer, c * cw, r * cw, size, size, 160, lambda grp, x, y: grp.add_polygon(diamond_points(x, y, 130, 130), Style(fill=g_cop)))
    return scene


def build_layered_heritage_floral_pattern(controls: DesignControls) -> Scene:
    size = controls.width
    scene = _scene(controls, "layered_heritage_floral_pattern", "VOL4-G-008", "Layered Heritage Paisley and Rose - Seamless", "#1A1228")
    clip_id = scene.add_clip_rect("tile_clip", 0, 0, size, size)
    g_gold = scene.add_gradient(metallic_gold_gradient("g08_gold", 35.0))
    layer = scene.add_layer("Heritage", clip_id=clip_id)
    cw = size / 2.0
    for r in range(2):
        for c in range(2):
            fl = (r + c) % 2 == 1
            place_seamless_motif(layer, (c + 0.5) * cw, (r + 0.5) * cw, size, size, 520, lambda grp, x, y, f=fl: draw_ornate_paisley(grp, x, y, 460, Style(fill="#B5253B", stroke=g_gold, stroke_width=10), Style(fill="#1E6B68", stroke="#FAF1DC", stroke_width=6), Style(fill=g_gold), flip_x=f))
            place_seamless_motif(layer, c * cw, r * cw, size, size, 280, lambda grp, x, y: draw_rose(grp, x, y, 220, Style(fill="#D97736", stroke=g_gold, stroke_width=6), Style(fill="#FAF1DC"), Style(fill="#B5253B")))
    return scene


def build_sophisticated_abstract_curved_textile(controls: DesignControls) -> Scene:
    size = controls.width
    scene = _scene(controls, "sophisticated_abstract_curved_textile", "VOL4-G-009", "Sophisticated Teal and Gold Curved - Seamless", "#0F2930")
    clip_id = scene.add_clip_rect("tile_clip", 0, 0, size, size)
    g_gold = scene.add_gradient(metallic_gold_gradient("g09_gold", 35.0))
    layer = scene.add_layer("Curves", clip_id=clip_id)
    cw = size / 3.0
    for r in range(3):
        for c in range(3):
            place_seamless_motif(layer, (c + 0.5) * cw, (r + 0.5) * cw, size, size, 480, lambda grp, x, y: grp.add_ellipse(x, y, 420, 260, Style(fill="#17444F", stroke=g_gold, stroke_width=10)))
            place_seamless_motif(layer, c * cw, r * cw, size, size, 260, lambda grp, x, y: grp.add_circle(x, y, 165, Style(fill="#205C6B", stroke=g_gold, stroke_width=8)))
    return scene


def build_black_gold_architectural_pattern(controls: DesignControls) -> Scene:
    size = controls.width
    scene = _scene(controls, "black_gold_architectural_pattern", "VOL4-G-010", "Luxury Black and Gold Architectural - Seamless", "#0B0C10")
    clip_id = scene.add_clip_rect("tile_clip", 0, 0, size, size)
    g_gold = scene.add_gradient(metallic_gold_gradient("g10_gold", 35.0))
    layer = scene.add_layer("Architectural", clip_id=clip_id)
    cw = size / 3.0
    for r in range(3):
        for c in range(3):
            def _arch(grp: Group, x: float, y: float) -> None:
                grp.add_rect(x - 360, y - 360, 720, 720, Style(fill="#14161E", stroke=g_gold, stroke_width=12))
                grp.add_rect(x - 240, y - 240, 480, 480, Style(fill="#0B0C10", stroke=g_gold, stroke_width=8))
                grp.add_polygon(diamond_points(x, y, 150, 150), Style(fill=g_gold))
            place_seamless_motif(layer, (c + 0.5) * cw, (r + 0.5) * cw, size, size, 420, _arch)
    return scene


PRESETS = {
    "emerald_art_deco_textile": {"builder": build_emerald_art_deco_textile, "title": "Luxury Emerald and Gold Art Deco Fan - Seamless", "default_width": 3000, "default_height": 3000, "seamless": True, "sample": True, "description": "Seamless luxury emerald and metallic gold Art Deco scalloped fan textile repeat."},
    "rich_botanical_damask": {"builder": build_rich_botanical_damask, "title": "Rich Burgundy and Gold Botanical Damask - Seamless", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless royal burgundy and gold damask repeat with lotus diamonds and rose medallions."},
    "gold_geometric_lattice": {"builder": build_gold_geometric_lattice, "title": "Gold Geometric Ornamental Lattice - Seamless", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless midnight navy and metallic gold 8-fold star lattice pattern."},
    "mediterranean_ceramic_repeat": {"builder": build_mediterranean_ceramic_repeat, "title": "Mediterranean Cobalt and Ochre Ceramic - Seamless", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless Mediterranean cobalt blue, ochre gold, and ivory ceramic tile repeat."},
    "japanese_wave_textile": {"builder": build_japanese_wave_textile, "title": "Japanese Seigaiha Indigo and Gold Wave - Seamless", "default_width": 3000, "default_height": 3000, "seamless": True, "sample": True, "description": "Seamless Japanese-inspired Seigaiha concentric wave textile in royal indigo and gold."},
    "tropical_botanical_repeat": {"builder": build_tropical_botanical_repeat, "title": "Premium Dark Tropical Botanical - Seamless", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless dark emerald tropical monstera leaf and coral blossom textile."},
    "navy_copper_geometric_textile": {"builder": build_navy_copper_geometric_textile, "title": "Ornamental Navy and Copper Geometric - Seamless", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless interlocking deep navy and brushed metallic copper diamond textile."},
    "layered_heritage_floral_pattern": {"builder": build_layered_heritage_floral_pattern, "title": "Layered Heritage Paisley and Rose - Seamless", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless jewel-tone heritage paisley and sculpted rose fabric repeat."},
    "sophisticated_abstract_curved_textile": {"builder": build_sophisticated_abstract_curved_textile, "title": "Sophisticated Teal and Gold Curved - Seamless", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless modern teal and metallic gold interlocking curved medallion textile."},
    "black_gold_architectural_pattern": {"builder": build_black_gold_architectural_pattern, "title": "Luxury Black and Gold Architectural - Seamless", "default_width": 3000, "default_height": 3000, "seamless": True, "description": "Seamless obsidian and metallic gold stepped architectural geometric repeat."},
}
