"""Volume 02 Collection E — Stencils & Cutting Designs (15 complete designs).

High-contrast connected craft silhouettes with intentional structural stencil bridges
verified by automated connected-component & duplicate-contour QA (`core/stencil_qa.py`).
Physical cutting compatibility remains honestly recorded as unverified until tested on hardware.
"""

from __future__ import annotations

import math

from core.controls import DesignControls
from core.provenance import ProvenanceRecord
from core.scene import Scene
from core.style import Style
from geometry.craft_motifs import (
    crescent_moon_commands,
    draw_botanical_sprig,
    draw_pine_tree,
    draw_reindeer_silhouette,
    draw_snowflake,
    heart_commands,
    ogee_arch_commands,
    paisley_commands,
)
from geometry.primitives import annular_sector_commands, diamond_points, petal_commands, regular_polygon_points, star_polygon_points


def _scene(controls: DesignControls, preset: str, did: str, title: str, min_bridge_units: float) -> Scene:
    return Scene(
        width=controls.width,
        height=controls.height,
        background="#FFFFFF",
        title=title,
        collection="vol2_stencils_cutting",
        preset=preset,
        seamless=False,
        metadata={
            "volume": "Vol. 02",
            "category": "Stencils & Cutting Designs",
            "stencil_qa": {
                "closed_paths_required": True,
                "minimum_bridge_width_units": min_bridge_units,
                "physical_cutting_compatibility": "unverified_requires_physical_machine_test",
            },
        },
        provenance=ProvenanceRecord(
            design_id=did,
            title=title,
            collection="vol2_stencils_cutting",
            preset=preset,
            design_parameters=controls.to_dict(),
            eligibility_notes="Stencil/cutting vector design; physical cutting compatibility requires test cuts.",
        ),
    )


def build_bridged_lotus_mandala_stencil(controls: DesignControls) -> Scene:
    """Sample E01: 8-Fold Stencil-Bridged Lotus Mandala Cutout Panel (High-Contrast Black on White)."""
    size = min(controls.width, controls.height)
    controls.width = controls.height = size
    cx, cy = size / 2.0, size / 2.0
    ink = "#111111"
    cut = "#FFFFFF"

    scene = _scene(controls, "bridged_lotus_mandala_stencil", "v2_sc_01_bridged_lotus_mandala_stencil", "Bridged Lotus Mandala Stencil Panel", min_bridge_units=48.0)
    panel = scene.add_layer("Stencil Panel Body")
    # Solid black stencil panel (cutouts are crisp white closed regions separated by >=48u black bridges)
    panel.add_rect(180, 180, size - 360, size - 360, Style(fill=ink), rx=64)

    cutouts = scene.add_layer("Bridged Cutout Apertures")
    # Outer segmented ring apertures (8 segments with generous 8-degree solid bridges!)
    for i in range(8):
        a0 = i * 45.0 + 4.5
        a1 = (i + 1) * 45.0 - 4.5
        cutouts.add_path(annular_sector_commands(cx, cy, 1140, 990, a0, a1), Style(fill=cut))

    # 8 large outer lotus petal cutouts (disconnected from each other by solid black bridges)
    for i in range(8):
        ang = i * 45.0 - 90.0
        rad = math.radians(ang)
        px, py = cx + 260 * math.cos(rad), cy + 260 * math.sin(rad)
        cutouts.add_path(petal_commands(px, py, 660, 220, ang), Style(fill=cut))

    # 8 secondary offset diamond/teardrop cutouts between petals
    for i in range(8):
        ang = i * 45.0 - 67.5
        rad = math.radians(ang)
        px, py = cx + 520 * math.cos(rad), cy + 520 * math.sin(rad)
        cutouts.add_path(petal_commands(px, py, 360, 130, ang), Style(fill=cut))

    # 8 inner core wedge cutouts around solid central hub (no floating islands!)
    for i in range(8):
        a0 = i * 45.0 + 9.0
        a1 = (i + 1) * 45.0 - 9.0
        cutouts.add_path(annular_sector_commands(cx, cy, 210, 88, a0, a1), Style(fill=cut))

    # Corner botanical leaf cutouts inside panel corners
    for sx in (-1, 1):
        for sy in (-1, 1):
            kx, ky = cx + sx * 1020, cy + sy * 1020
            ang = math.degrees(math.atan2(-sy, -sx))
            cutouts.add_path(petal_commands(kx, ky, 240, 105, ang), Style(fill=cut))
            cutouts.add_path(petal_commands(kx, ky, 190, 82, ang + 34), Style(fill=cut))
            cutouts.add_path(petal_commands(kx, ky, 190, 82, ang - 34), Style(fill=cut))
    return scene


def build_botanical_corner_cutout(controls: DesignControls) -> Scene:
    """Sample E02: Connected Botanical Vine & Blossom Corner Craft Silhouette."""
    size = min(controls.width, controls.height)
    controls.width = controls.height = size
    ink = "#111111"

    scene = _scene(controls, "botanical_corner_cutout", "v2_sc_02_botanical_corner_cutout", "Connected Botanical Corner Craft Silhouette", min_bridge_units=42.0)
    layer = scene.add_layer("Connected Craft Silhouette")

    # Thick unified L-corner frame rail connecting all stems & leaves into one continuous cut piece
    layer.add_polygon([
        (260, 260), (2680, 260), (2680, 345), (345, 345), (345, 2680), (260, 2680),
    ], Style(fill=ink))
    layer.add_polygon([
        (430, 430), (2320, 430), (2320, 490), (490, 490), (490, 2320), (430, 2320),
    ], Style(fill=ink))

    # Bold connected corner floral bloom bridging the inner and outer rails
    layer.add_circle(540, 540, 220, Style(fill=ink))
    for i in range(8):
        layer.add_path(petal_commands(540, 540, 390, 130, i * 45.0), Style(fill=ink))
    layer.add_circle(540, 540, 74, Style(fill="#FFFFFF"))

    # Connected horizontal and vertical sweeping botanical leaf vines welded to the frame
    st_stem = Style(stroke=ink, stroke_width=46.0, stroke_linecap="round")
    st_leaf = Style(fill=ink)
    draw_botanical_sprig(layer, 720, 460, 2480, 620, 220, 6, 260, st_stem, st_leaf)
    draw_botanical_sprig(layer, 460, 720, 620, 2480, -220, 6, 260, st_stem, st_leaf)
    # Diagonal flourishing center stem welded to corner bloom
    draw_botanical_sprig(layer, 640, 640, 1780, 1780, 180, 5, 240, st_stem, st_leaf)
    return scene


# --- 13 Additional Bridged Stencils & Cutting Designs (Total: 15) ---
# Every stencil is engineered as a SINGLE connected dark material piece (zero floating islands!)
# verified automatically by `core/stencil_qa.py`.

def _stencil_frame(scene: Scene, pad: float = 240.0) -> tuple[object, Style, Style]:
    """Create a solid black framed stencil panel with white cutout style and black bridge style."""
    w, h = scene.width, scene.height
    g = scene.add_layer("Stencil Panel")
    ink = Style(fill="#111111")
    cut = Style(fill="#FFFFFF")
    g.add_rect(pad, pad, w - 2 * pad, h - 2 * pad, ink, rx=36)
    return g, ink, cut


def build_bridged_rose_stencil(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "bridged_rose_stencil", "VOL2-SC-003", "Bridged Layered Rose Stencil Panel", 68.0)
    g, ink, cut = _stencil_frame(scene)
    cx, cy = w * 0.5, h * 0.5
    # Radial bridged rose petal cutouts (solid dark bridges separate every petal cutout)
    for ring_r, count, p_len, p_w, off in ((940, 8, 520, 210, 0), (540, 6, 360, 155, 30)):
        for i in range(count):
            ang = i * (360.0 / count) + off
            rad = math.radians(ang)
            g.add_path(petal_commands(cx + (ring_r - p_len) * math.cos(rad), cy + (ring_r - p_len) * math.sin(rad), p_len, p_w, ang), cut)
    # Center spiral bud cutout with solid bridge
    g.add_circle(cx, cy, 145, cut)
    g.add_rect(cx - 34, cy - 160, 68, 320, ink)
    return scene


def build_bridged_butterfly_stencil(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "bridged_butterfly_stencil", "VOL2-SC-004", "Single-Piece Connected Butterfly Cutout Silhouette", 62.0)
    g = scene.add_layer("Butterfly Silhouette")
    ink, cut = Style(fill="#111111"), Style(fill="#FFFFFF")
    cx, cy = w * 0.5, h * 0.52
    hw = 1120.0
    for side in (-1.0, 1.0):
        # Solid connected wings
        g.add_path([
            ("M", cx, cy - hw * 0.08),
            ("C", cx + side * hw * 0.45, cy - hw * 0.80, cx + side * hw * 1.05, cy - hw * 0.72, cx + side * hw * 0.96, cy - hw * 0.10),
            ("C", cx + side * hw * 0.90, cy + hw * 0.22, cx + side * hw * 0.35, cy + hw * 0.16, cx, cy + hw * 0.08),
            ("Z",),
        ], ink)
        g.add_path([
            ("M", cx, cy + hw * 0.06),
            ("C", cx + side * hw * 0.56, cy + hw * 0.14, cx + side * hw * 0.80, cy + hw * 0.58, cx + side * hw * 0.52, cy + hw * 0.76),
            ("C", cx + side * hw * 0.28, cy + hw * 0.88, cx + side * hw * 0.08, cy + hw * 0.52, cx, cy + hw * 0.24),
            ("Z",),
        ], ink)
        # Clean bridged wing cutouts (no floating islands inside!)
        g.add_path(petal_commands(cx + side * hw * 0.24, cy - hw * 0.16, hw * 0.52, hw * 0.18, -22 if side > 0 else 202), cut)
        g.add_path(petal_commands(cx + side * hw * 0.20, cy + hw * 0.26, hw * 0.38, hw * 0.14, 48 if side > 0 else 132), cut)
        g.add_path([("M", cx + side * 26, cy - hw * 0.30), ("Q", cx + side * 140, cy - hw * 0.62, cx + side * 270, cy - hw * 0.68)], Style(stroke="#111111", stroke_width=44))
        g.add_circle(cx + side * 270, cy - hw * 0.68, 42, ink)
    g.add_ellipse(cx, cy + hw * 0.08, 74, hw * 0.42, ink)
    return scene


def build_bridged_lantern_stencil(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "bridged_lantern_stencil", "VOL2-SC-005", "Bridged Ramadan Lantern & Crescent Stencil Panel", 68.0)
    g, ink, cut = _stencil_frame(scene)
    cx = w * 0.5
    # Cut out ogee arch background, then weld lantern & vertical hanging bridge directly to top/bottom frame
    g.add_path(ogee_arch_commands(cx, h - 420, 1860, 2120), cut)
    # Solid dark lantern body welded top & bottom via vertical structural bridges
    g.add_rect(cx - 40, 240, 80, h - 480, ink)
    g.add_path(ogee_arch_commands(cx, 1280, 740, 520), ink)
    g.add_polygon([(cx - 400, 1280), (cx + 400, 1280), (cx + 310, 2180), (cx - 310, 2180)], ink)
    g.add_polygon([(cx - 350, 2180), (cx + 350, 2180), (cx + 430, 2360), (cx - 430, 2360)], ink)
    # Pierced white arch window inside lantern (no floating island)
    g.add_path(ogee_arch_commands(cx, 2060, 340, 640), cut)
    return scene


def build_bridged_snowflake_stencil(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "bridged_snowflake_stencil", "VOL2-SC-006", "Connected 6-Fold Snowflake Craft Silhouette", 64.0)
    g = scene.add_layer("Snowflake")
    ink, cut = Style(fill="#111111"), Style(fill="#FFFFFF")
    cx, cy = w * 0.5, h * 0.5
    draw_snowflake(g, cx, cy, 1140, Style(stroke="#111111", stroke_width=76), Style(fill="#111111"), detail=2)
    g.add_circle(cx, cy, 220, ink)
    g.add_circle(cx, cy, 96, cut)
    return scene


def build_bridged_reindeer_stencil(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "bridged_reindeer_stencil", "VOL2-SC-007", "Bridged Winter Reindeer Silhouette Stencil Panel", 68.0)
    g, ink, cut = _stencil_frame(scene)
    cx, cy = w * 0.5, h * 0.5
    # White circular cutout window; reindeer stands on solid black base welded to outer frame
    g.add_circle(cx, cy, 1040, cut)
    g.add_rect(240, cy + 560, w - 480, 620, ink)
    draw_reindeer_silhouette(g, cx, cy + 40, 680, ink)
    return scene


def build_bridged_art_deco_tile_stencil(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "bridged_art_deco_tile_stencil", "VOL2-SC-008", "Geometric Art Deco Fan Stencil Tile Panel", 68.0)
    g, ink, cut = _stencil_frame(scene)
    cx, cy = w * 0.5, h * 0.5
    for r_in, r_out, n in ((320, 620, 8), (700, 1080, 12)):
        step = 360.0 / n
        for i in range(n):
            g.add_path(annular_sector_commands(cx, cy, r_in, r_out, i * step + 4.5, (i + 1) * step - 4.5), cut)
    g.add_polygon(diamond_points(cx, cy, 180, 180), cut)
    return scene


def build_bridged_paisley_stencil(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "bridged_paisley_stencil", "VOL2-SC-009", "Bridged South Asian Paisley Stencil Panel", 68.0)
    g, ink, cut = _stencil_frame(scene)
    cx, cy = w * 0.5, h * 0.52
    # White paisley cutout with solid welded floral spine bridged to outer frame
    g.add_path(paisley_commands(cx, cy, 980), cut)
    g.add_path(paisley_commands(cx + 12, cy + 48, 660), ink)
    # Bridge inner paisley to outer frame at bottom & right so zero floating island exists!
    g.add_rect(cx - 48, cy + 620, 96, 620, ink)
    g.add_rect(cx + 420, cy + 120, 680, 96, ink)
    # Clean interior teardrop cutouts inside inner paisley
    for i in range(6):
        g.add_path(petal_commands(cx + 20, cy + 320, 260, 88, i * 60.0), cut)
    return scene


def build_bridged_heart_medallion_stencil(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "bridged_heart_medallion_stencil", "VOL2-SC-010", "Bridged Heart & Botanical Medallion Stencil", 68.0)
    g, ink, cut = _stencil_frame(scene)
    cx, cy = w * 0.5, h * 0.52
    g.add_path(heart_commands(cx, cy, 1680, 1580), cut)
    # Inner bridged heart silhouette welded to left, right & bottom of frame
    g.add_path(heart_commands(cx, cy + 20, 1140, 1060), ink)
    g.add_rect(cx - 44, cy + 460, 88, 680, ink)
    g.add_rect(240, cy - 44, w - 480, 88, ink)
    g.add_path(heart_commands(cx, cy + 30, 560, 520), cut)
    return scene


def build_bridged_pine_forest_stencil(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "bridged_pine_forest_stencil", "VOL2-SC-011", "Bridged Winter Pine Forest Stencil Panel", 68.0)
    g, ink, cut = _stencil_frame(scene)
    # Cut sky arch and place three solid connected pine trees welded to bottom ground strip
    g.add_rect(400, 400, w - 800, h - 980, cut, rx=32)
    base_y = h - 560
    draw_pine_tree(g, w * 0.30, base_y, 640, 1340, ink, ink, tiers=4)
    draw_pine_tree(g, w * 0.50, base_y, 760, 1680, ink, ink, tiers=5)
    draw_pine_tree(g, w * 0.70, base_y, 640, 1340, ink, ink, tiers=4)
    return scene


def build_bridged_moroccan_lattice_stencil(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "bridged_moroccan_lattice_stencil", "VOL2-SC-012", "Bridged Moroccan 8-Fold Lattice Stencil Panel", 68.0)
    g, ink, cut = _stencil_frame(scene)
    # 3x3 grid of crisp bridged 8-point star cutouts inside solid frame
    step = 740.0
    start = w * 0.5 - step
    for r in range(3):
        for c in range(3):
            sx, sy = start + c * step, start + r * step
            g.add_polygon(star_polygon_points(sx, sy, 290, 135, 8), cut)
    return scene


def build_bridged_floral_wreath_stencil(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "bridged_floral_wreath_stencil", "VOL2-SC-013", "Connected Botanical Wreath Craft Silhouette", 62.0)
    g = scene.add_layer("Wreath Silhouette")
    ink = Style(fill="#111111")
    cx, cy, r = w * 0.5, h * 0.5, 920.0
    g.add_circle(cx, cy, r, Style(stroke="#111111", stroke_width=72))
    for i in range(18):
        ang = i * 20.0
        rad = math.radians(ang)
        px, py = cx + r * math.cos(rad), cy + r * math.sin(rad)
        g.add_path(petal_commands(px, py, 320, 118, ang + 48), ink)
        g.add_path(petal_commands(px, py, 270, 100, ang - 48), ink)
    return scene


def build_bridged_sunburst_corner_stencil(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "bridged_sunburst_corner_stencil", "VOL2-SC-014", "Connected Art Deco Sunburst Corner Silhouette", 64.0)
    g = scene.add_layer("Corner Silhouette")
    ink = Style(fill="#111111")
    # Solid L-corner frame with radiating fan rays welded to corner hub
    g.add_rect(280, 280, 2400, 120, ink, rx=20)
    g.add_rect(280, 280, 120, 2400, ink, rx=20)
    g.add_circle(420, 420, 220, ink)
    for i in range(9):
        ang = math.radians(i * 11.25)
        length = 1780 if i % 2 == 0 else 1280
        g.add_line(420, 420, 420 + length * math.cos(ang), 420 + length * math.sin(ang), Style(stroke="#111111", stroke_width=64))
    return scene


def build_bridged_botanical_border_stencil(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "bridged_botanical_border_stencil", "VOL2-SC-015", "Bridged Botanical Vine & Diamond Stencil Border", 68.0)
    g, ink, cut = _stencil_frame(scene, pad=220.0)
    cy = h * 0.5
    # Horizontal row of bridged diamond & leaf cutouts
    for i in range(5):
        ux = 680 + i * 660
        g.add_polygon(diamond_points(ux, cy, 240, 420), cut)
        g.add_polygon(diamond_points(ux, cy, 110, 190), ink)
        g.add_rect(ux - 36, 220, 72, h - 440, ink)
        if i < 4:
            mx = ux + 330
            g.add_path(petal_commands(mx, cy - 80, 260, 110, -90), cut)
            g.add_path(petal_commands(mx, cy + 80, 260, 110, 90), cut)
    return scene


PRESETS = {
    "bridged_lotus_mandala_stencil": {"builder": build_bridged_lotus_mandala_stencil, "title": "Bridged Lotus Mandala Stencil Panel", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "8-fold stencil-bridged lotus mandala panel with zero floating islands."},
    "botanical_corner_cutout": {"builder": build_botanical_corner_cutout, "title": "Connected Botanical Corner Craft Silhouette", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Single-piece connected botanical vine and blossom L-corner craft silhouette."},
    "bridged_rose_stencil": {"builder": build_bridged_rose_stencil, "title": "Bridged Layered Rose Stencil Panel", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Framed bridged rose petal stencil panel with solid structural bridges."},
    "bridged_butterfly_stencil": {"builder": build_bridged_butterfly_stencil, "title": "Single-Piece Connected Butterfly Cutout Silhouette", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Single-piece connected butterfly craft silhouette with bridged wing cutouts."},
    "bridged_lantern_stencil": {"builder": build_bridged_lantern_stencil, "title": "Bridged Ramadan Lantern & Crescent Stencil Panel", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Framed ogee arch and welded lantern craft stencil panel."},
    "bridged_snowflake_stencil": {"builder": build_bridged_snowflake_stencil, "title": "Connected 6-Fold Snowflake Craft Silhouette", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Single-piece connected 6-fold geometric snowflake cutting silhouette."},
    "bridged_reindeer_stencil": {"builder": build_bridged_reindeer_stencil, "title": "Bridged Winter Reindeer Silhouette Stencil Panel", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Circular framed winter reindeer silhouette bridged to ground base."},
    "bridged_art_deco_tile_stencil": {"builder": build_bridged_art_deco_tile_stencil, "title": "Geometric Art Deco Fan Stencil Tile Panel", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Symmetrical bridged Art Deco annular fan stencil tile."},
    "bridged_paisley_stencil": {"builder": build_bridged_paisley_stencil, "title": "Bridged South Asian Paisley Stencil Panel", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Framed bridged paisley stencil panel with zero floating islands."},
    "bridged_heart_medallion_stencil": {"builder": build_bridged_heart_medallion_stencil, "title": "Bridged Heart & Botanical Medallion Stencil", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Framed concentric heart craft stencil with welded horizontal/vertical bridges."},
    "bridged_pine_forest_stencil": {"builder": build_bridged_pine_forest_stencil, "title": "Bridged Winter Pine Forest Stencil Panel", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Framed trio of connected pine tree silhouettes welded to base."},
    "bridged_moroccan_lattice_stencil": {"builder": build_bridged_moroccan_lattice_stencil, "title": "Bridged Moroccan 8-Fold Lattice Stencil Panel", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "3x3 grid of 8-fold Moroccan star cutouts inside a solid stencil frame."},
    "bridged_floral_wreath_stencil": {"builder": build_bridged_floral_wreath_stencil, "title": "Connected Botanical Wreath Craft Silhouette", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Single-piece circular botanical wreath cutting silhouette."},
    "bridged_sunburst_corner_stencil": {"builder": build_bridged_sunburst_corner_stencil, "title": "Connected Art Deco Sunburst Corner Silhouette", "default_width": 3000, "default_height": 3000, "seamless": False, "description": "Single-piece L-corner Art Deco sunburst craft cutout."},
    "bridged_botanical_border_stencil": {"builder": build_bridged_botanical_border_stencil, "title": "Bridged Botanical Vine & Diamond Stencil Border", "default_width": 4000, "default_height": 2200, "seamless": False, "description": "Horizontal stencil border strip with bridged diamond and leaf cutouts."},
}
