"""Volume 04 Collection E — Business & Finance (15 complete designs)."""
from __future__ import annotations

import math
from core.controls import DesignControls
from core.gradients import GradientStop, RadialGradientDef, linear_from_angle, metallic_gold_gradient
from core.lighting import LightingRig, add_specular_glint
from core.provenance import ProvenanceRecord
from core.scene import Scene
from core.style import Style
from geometry.primitives import regular_polygon_points
from geometry.vol4_art import draw_iso_box, draw_iso_cylinder, draw_wind_turbine, iso_pt


def _scene(controls: DesignControls, preset: str, did: str, title: str, bg: str) -> Scene:
    return Scene(
        width=controls.width, height=controls.height, background=bg, title=title,
        collection="vol4_business_finance", preset=preset, seamless=False,
        metadata={"volume": "Vol. 04", "engine": "RAZ Vector Studio V2", "category": "Business & Finance"},
        provenance=ProvenanceRecord(design_id=did, title=title, collection="vol4_business_finance", preset=preset, design_parameters=controls.to_dict()),
    )


def _biz_bg(scene: Scene, did: str, c0: str = "#16305C", c1: str = "#071022"):
    g_bg = scene.add_gradient(RadialGradientDef(f"{did}_bg", 0.5, 0.45, 0.72, stops=[GradientStop(0.0, c0), GradientStop(1.0, c1)]))
    bg = scene.add_layer("Backdrop")
    bg.add_rect(0, 0, scene.width, scene.height, Style(fill=g_bg))
    return bg


def build_isometric_digital_banking(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "isometric_digital_banking", "VOL4-E-001", "Isometric Digital Banking and Gold Vault", "#0B162C")
    bg = _biz_bg(scene, "e01")
    rig = LightingRig(direction_deg=315.0)
    g_gold = scene.add_gradient(metallic_gold_gradient("e01_gold", 35.0))
    ox, oy = w * 0.5, h * 0.68
    draw_iso_box(bg, ox, oy, 1320, 1320, 80, "#1E3A5F", "#10243E", "#152D4D", stroke_col="#60A5FA", stroke_w=5)
    bank = scene.add_layer("Bank")
    draw_iso_box(bank, ox - 50, oy - 85, 680, 580, 500, "#DBEAFE", "#93C5FD", "#60A5FA", stroke_col="#1E3A8A", stroke_w=5)
    draw_iso_box(bank, ox - 85, oy - 590, 750, 650, 80, "#EFF6FF", "#BFDBFE", "#93C5FD", stroke_col="#1E3A8A", stroke_w=5)
    vp = iso_pt(ox - 50, oy - 85, 680, 290, 250)
    bank.add_circle(vp[0], vp[1], 105, Style(fill="#1E3A8A", stroke=g_gold, stroke_width=12))
    bank.add_circle(vp[0], vp[1], 44, Style(fill=g_gold))
    coins = scene.add_layer("Coins")
    for cx, cy, count in ((ox + 780, oy - 20, 6), (ox + 1020, oy + 80, 4), (ox - 780, oy + 40, 5)):
        for k in range(count):
            draw_iso_cylinder(coins, cx, cy - k * 58, 135, 66, 44, g_gold, "#9E7222", "#FFF0B8")
    add_specular_glint(coins, ox + 780, oy - 390, 68, rig)
    return scene


def build_investment_growth_wealth(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "investment_growth_wealth", "VOL4-E-002", "Investment Growth and Wealth Management", "#081726")
    _biz_bg(scene, "e02", "#12384F", "#06111C")
    g_gold = scene.add_gradient(metallic_gold_gradient("e02_g", 35.0))
    fg = scene.add_layer("Growth")
    heights = [380, 620, 880, 1180, 1520]
    for i, bh in enumerate(heights):
        draw_iso_box(fg, 860 + i * 540, 2420, 240, 240, bh, "#34D399" if i < 4 else g_gold, "#065F46" if i < 4 else "#9E7222", "#10B981" if i < 4 else "#D4AF5A", stroke_col="#ECFDF5", stroke_w=5)
    # Sweeping golden growth trend arrow
    fg.add_path([("M", 680, 1880), ("C", 1480, 1680, 2240, 1180, 3180, 540)], Style(stroke=g_gold, stroke_width=28))
    fg.add_polygon([(3240, 490), (2980, 520), (3140, 740)], Style(fill=g_gold, stroke="#FFF2BE", stroke_width=6))
    return scene


def build_international_shipping_logistics(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "international_shipping_logistics", "VOL4-E-003", "International Container Shipping and Logistics", "#0A2239")
    g_sea = scene.add_gradient(linear_from_angle("e03_sea", 135.0, [(0.0, "#114B72"), (0.55, "#0B3252"), (1.0, "#061A2E")]))
    bg = scene.add_layer("Ocean"); bg.add_rect(0, 0, w, h, Style(fill=g_sea))
    for dy in (-140, 0, 140, 280):
        bg.add_line(240, 1860 + dy, 3760, 1180 + dy, Style(stroke="#38BDF8", stroke_width=4, stroke_opacity=0.22))
    ship = scene.add_layer("Cargo Vessel")
    ox, oy = 1800, 1920
    draw_iso_box(ship, ox, oy, 1520, 540, 210, "#1E293B", "#B91C1C", "#991B1B", stroke_col="#F8FAFC", stroke_w=5)
    p_br = iso_pt(ox, oy - 210, 120, 70, 0)
    draw_iso_box(ship, p_br[0], p_br[1], 220, 400, 420, "#F8FAFC", "#CBD5E1", "#94A3B8", stroke_col="#1E293B", stroke_w=5)
    palette = [("#EA580C", "#C2410C", "#FB923C"), ("#0284C7", "#0369A1", "#38BDF8"), ("#16A34A", "#15803D", "#4ADE80"), ("#EAB308", "#CA8A04", "#FDE047")]
    for row in range(3):
        for col_i in range(2):
            for tier in range(2):
                p = iso_pt(ox, oy - 210 - tier * 124, 460 + row * 310, 50 + col_i * 230, 0)
                c_mid, c_sh, c_hi = palette[(row + col_i + tier) % len(palette)]
                draw_iso_box(ship, p[0], p[1], 280, 200, 116, c_hi, c_sh, c_mid, stroke_col="#0F172A", stroke_w=4)
    return scene


def build_ecommerce_fulfillment_center(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "ecommerce_fulfillment_center", "VOL4-E-004", "Isometric E-Commerce Fulfillment Warehouse", "#0D1B2A")
    _biz_bg(scene, "e04")
    ox, oy = w * 0.5, h * 0.68
    fg = scene.add_layer("Warehouse")
    draw_iso_box(fg, ox, oy, 1380, 1280, 75, "#1E293B", "#0F172A", "#162032", stroke_col="#38BDF8", stroke_w=5)
    # Isometric warehouse building + stacked cardboard shipping parcels
    draw_iso_box(fg, ox - 80, oy - 80, 740, 620, 460, "#E2E8F0", "#94A3B8", "#CBD5E1", stroke_col="#1E293B", stroke_w=5)
    for k in range(4):
        p = iso_pt(ox, oy - 80, 860 + (k % 2) * 210, 220 + (k // 2) * 210, 0)
        draw_iso_box(fg, p[0], p[1], 180, 180, 160, "#FBBF24", "#B45309", "#D97706", stroke_col="#78350F", stroke_w=4)
    return scene


def build_digital_payment_ecosystem(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "digital_payment_ecosystem", "VOL4-E-005", "Contactless Digital Payment Ecosystem", "#0B162C")
    _biz_bg(scene, "e05")
    g_gold = scene.add_gradient(metallic_gold_gradient("e05_g", 35.0))
    cx, cy = w * 0.5, h * 0.52
    fg = scene.add_layer("Terminal")
    # Smartphone / POS terminal + floating contactless card + gold coin stack
    fg.add_rect(cx - 420, cy - 780, 840, 1560, Style(fill="#1E293B", stroke="#38BDF8", stroke_width=14), rx=68)
    fg.add_rect(cx - 350, cy - 640, 700, 1180, Style(fill="#0F2542", stroke="#60A5FA", stroke_width=6), rx=28)
    fg.add_circle(cx, cy - 120, 210, Style(fill="#10B981", stroke="#A7F3D0", stroke_width=12))
    fg.add_polyline([(cx - 95, cy - 120), (cx - 25, cy - 50), (cx + 110, cy - 195)], Style(stroke="#FFFFFF", stroke_width=28))
    fg.add_rect(cx + 340, cy - 420, 960, 600, Style(fill="#1D4ED8", stroke=g_gold, stroke_width=12), rx=44)
    fg.add_rect(cx + 440, cy - 220, 180, 130, Style(fill=g_gold), rx=16)
    return scene


def build_business_analytics_workspace(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "business_analytics_workspace", "VOL4-E-006", "Executive Business Analytics Isometric Workspace", "#0A1628")
    _biz_bg(scene, "e06")
    ox, oy = w * 0.5, h * 0.66
    fg = scene.add_layer("Workspace")
    # Isometric executive desk + widescreen monitor + rising 3D bar blocks
    draw_iso_box(fg, ox, oy, 1280, 780, 85, "#E2E8F0", "#64748B", "#94A3B8", stroke_col="#1E293B", stroke_w=5)
    p_m = iso_pt(ox, oy - 85, 220, 120, 0)
    draw_iso_box(fg, p_m[0], p_m[1], 840, 80, 520, "#38BDF8", "#0F172A", "#1E3A8A", stroke_col="#BAE6FD", stroke_w=6)
    for i, bh in enumerate((160, 260, 380)):
        pb = iso_pt(ox, oy - 85, 280 + i * 240, 420, 0)
        draw_iso_box(fg, pb[0], pb[1], 140, 140, bh, "#34D399", "#065F46", "#10B981", stroke_col="#ECFDF5", stroke_w=4)
    return scene


def build_renewable_energy_investment(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "renewable_energy_investment", "VOL4-E-007", "Green Renewable Energy Investment Concept", "#071E1E")
    _biz_bg(scene, "e07", "#0E4540", "#051414")
    g_gold = scene.add_gradient(metallic_gold_gradient("e07_g", 35.0))
    fg = scene.add_layer("Green Finance")
    draw_wind_turbine(fg, 1240, 2320, 1540, "#CBD5E1", "#F8FAFC", "#34D399")
    draw_wind_turbine(fg, 1940, 2320, 1220, "#CBD5E1", "#F8FAFC", "#34D399")
    for k in range(7):
        draw_iso_cylinder(fg, 2880, 2320 - k * 82, 220, 96, 62, g_gold, "#9E7222", "#FFF0B8")
    return scene


def build_financial_risk_management(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "financial_risk_management", "VOL4-E-008", "Financial Risk Management Shield and Scales", "#0C1526")
    _biz_bg(scene, "e08")
    g_gold = scene.add_gradient(metallic_gold_gradient("e08_g", 35.0))
    cx, cy = w * 0.5, h * 0.54
    fg = scene.add_layer("Scales")
    # Balanced gold justice/risk scales
    fg.add_rect(cx - 320, cy + 720, 640, 110, Style(fill=g_gold, stroke="#FFF2BE", stroke_width=8), rx=24)
    fg.add_rect(cx - 42, cy - 640, 84, 1380, Style(fill=g_gold))
    fg.add_rect(cx - 980, cy - 520, 1960, 54, Style(fill=g_gold, stroke="#FFF2BE", stroke_width=6), rx=16)
    for side in (-1, 1):
        px = cx + side * 860
        fg.add_line(px, cy - 490, px - 240, cy + 120, Style(stroke="#BAE6FD", stroke_width=8))
        fg.add_line(px, cy - 490, px + 240, cy + 120, Style(stroke="#BAE6FD", stroke_width=8))
        fg.add_path([("M", px - 280, cy + 120), ("Q", px, cy + 360, px + 280, cy + 120), ("Z",)], Style(fill=g_gold, stroke="#FFF2BE", stroke_width=8))
    return scene


def build_commercial_real_estate_concept(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "commercial_real_estate_concept", "VOL4-E-009", "Isometric Commercial Real Estate Development", "#0B192C")
    _biz_bg(scene, "e09")
    ox, oy = w * 0.5, h * 0.72
    fg = scene.add_layer("Real Estate")
    draw_iso_box(fg, ox, oy, 1460, 1460, 75, "#1E3A5F", "#0F243D", "#152E4D", stroke_col="#60A5FA", stroke_w=5)
    for ix, iy, dx, dy, dz, col in ((220, 220, 380, 380, 1080, "#2563EB"), (780, 260, 360, 360, 820, "#0284C7"), (420, 780, 420, 360, 620, "#0D9488")):
        p = iso_pt(ox, oy - 75, ix, iy, 0)
        draw_iso_box(fg, p[0], p[1], dx, dy, dz, "#E0F2FE", "#0F2A4D", col, stroke_col="#BAE6FD", stroke_w=5)
    return scene


def build_startup_business_development(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "startup_business_development", "VOL4-E-010", "Startup Launch Rocket and Blueprint Growth", "#0A1428")
    _biz_bg(scene, "e10")
    g_gold = scene.add_gradient(metallic_gold_gradient("e10_g", 35.0))
    cx, cy = w * 0.5, h * 0.48
    fg = scene.add_layer("Startup Rocket")
    # Rocket body, nose cone, fins, and glowing exhaust
    fg.add_path([("M", cx, cy - 820), ("C", cx + 320, cy - 320, cx + 300, cy + 280, cx + 210, cy + 560), ("L", cx - 210, cy + 560), ("C", cx - 300, cy + 280, cx - 320, cy - 320, cx, cy - 820), ("Z",)], Style(fill="#F8FAFC", stroke="#38BDF8", stroke_width=12))
    fg.add_polygon([(cx - 210, cy + 220), (cx - 480, cy + 620), (cx - 180, cy + 560)], Style(fill="#EA580C", stroke="#FDE047", stroke_width=8))
    fg.add_polygon([(cx + 210, cy + 220), (cx + 480, cy + 620), (cx + 180, cy + 560)], Style(fill="#EA580C", stroke="#FDE047", stroke_width=8))
    fg.add_circle(cx, cy - 120, 150, Style(fill="#0284C7", stroke=g_gold, stroke_width=14))
    fg.add_path([("M", cx - 140, cy + 580), ("Q", cx, cy + 1140, cx + 140, cy + 580), ("Z",)], Style(fill="#FACC15", stroke="#FB923C", stroke_width=10))
    return scene


def build_supply_chain_infrastructure(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "supply_chain_infrastructure", "VOL4-E-011", "Global Supply Chain Connected Infrastructure", "#091829")
    _biz_bg(scene, "e11")
    fg = scene.add_layer("Supply Chain")
    hubs = [(840, 1680, "#EA580C", "Factory"), (2000, 1280, "#0284C7", "Hub"), (3160, 1680, "#10B981", "Retail")]
    fg.add_path([("M", 840, 1680), ("Q", 1420, 1180, 2000, 1280), ("Q", 2580, 1180, 3160, 1680)], Style(stroke="#38BDF8", stroke_width=14, stroke_dasharray=[28, 18]))
    for hx, hy, col, _ in hubs:
        draw_iso_box(fg, hx, hy + 240, 380, 380, 320, "#F8FAFC", "#1E293B", col, stroke_col="#BAE6FD", stroke_w=6)
    return scene


def build_insurance_asset_protection(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "insurance_asset_protection", "VOL4-E-012", "Insurance Umbrella and Asset Protection", "#08192B")
    _biz_bg(scene, "e12")
    g_gold = scene.add_gradient(metallic_gold_gradient("e12_g", 35.0))
    cx, cy = w * 0.5, h * 0.44
    fg = scene.add_layer("Protection")
    # Protective emerald-blue umbrella canopy over isometric home/vault
    fg.add_path([("M", cx - 1080, cy + 160), ("C", cx - 980, cy - 680, cx + 980, cy - 680, cx + 1080, cy + 160), ("Q", cx + 540, cy - 20, cx, cy + 160), ("Q", cx - 540, cy - 20, cx - 1080, cy + 160), ("Z",)], Style(fill="#0284C7", stroke="#BAE6FD", stroke_width=14))
    fg.add_path([("M", cx, cy - 480), ("L", cx, cy + 880), ("C", cx, cy + 1040, cx - 220, cy + 1040, cx - 220, cy + 880)], Style(stroke="#E5C168", stroke_width=28))
    draw_iso_box(fg, cx + 380, cy + 1080, 460, 420, 340, "#FDE047", "#B45309", "#D97706", stroke_col="#FFFBEB", stroke_w=6)
    return scene


def build_modern_retail_commerce(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "modern_retail_commerce", "VOL4-E-013", "Modern Boutique Retail Commerce Illustration", "#131726")
    _biz_bg(scene, "e13", "#252D4A", "#0B0E18")
    g_gold = scene.add_gradient(metallic_gold_gradient("e13_g", 35.0))
    cx, cy = w * 0.5, h * 0.56
    fg = scene.add_layer("Retail")
    # Boutique shopping bags in jewel tones with gold handles
    for bx, by, bw, bh, col in ((cx - 640, cy - 320, 620, 820, "#B8253C"), (cx + 120, cy - 180, 560, 680, "#1E6B68"), (cx - 260, cy - 460, 680, 960, "#1D4ED8")):
        fg.add_path([("M", bx + bw * 0.28, by), ("C", bx + bw * 0.28, by - 260, bx + bw * 0.72, by - 260, bx + bw * 0.72, by)], Style(stroke=g_gold, stroke_width=24))
        fg.add_rect(bx, by, bw, bh, Style(fill=col, stroke=g_gold, stroke_width=12), rx=24)
    return scene


def build_global_financial_connectivity(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "global_financial_connectivity", "VOL4-E-014", "Global Financial Markets Connectivity Globe", "#071224")
    _biz_bg(scene, "e14")
    g_gold = scene.add_gradient(metallic_gold_gradient("e14_g", 35.0))
    cx, cy = w * 0.5, h * 0.5
    fg = scene.add_layer("Finance Globe")
    fg.add_circle(cx, cy, 860, Style(fill="#112D52", stroke=g_gold, stroke_width=14))
    fg.add_ellipse(cx, cy, 420, 860, Style(stroke="#60A5FA", stroke_width=6))
    fg.add_ellipse(cx, cy, 860, 380, Style(stroke="#60A5FA", stroke_width=6))
    for i in range(6):
        ang = math.radians(i * 60.0)
        draw_iso_cylinder(fg, cx + 1120 * math.cos(ang), cy + 860 * math.sin(ang), 140, 66, 48, g_gold, "#9E7222", "#FFF0B8")
    return scene


def build_project_management_strategy(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "project_management_strategy", "VOL4-E-015", "Strategic Roadmap and Milestone Leadership", "#0B1526")
    _biz_bg(scene, "e15")
    g_gold = scene.add_gradient(metallic_gold_gradient("e15_g", 35.0))
    fg = scene.add_layer("Roadmap")
    # Winding illuminated strategic roadmap with 4 isometric milestone beacons
    fg.add_path([("M", 460, 2280), ("C", 1180, 2120, 1420, 1280, 2000, 1380), ("C", 2680, 1500, 2860, 820, 3480, 680)], Style(stroke="#38BDF8", stroke_width=32))
    for idx, (mx, my) in enumerate(((780, 2080), (1540, 1460), (2480, 1260), (3320, 740))):
        col = g_gold if idx == 3 else "#34D399"
        fg.add_circle(mx, my, 120, Style(fill=col, stroke="#FFFFFF", stroke_width=10))
        fg.add_circle(mx, my, 46, Style(fill="#0B1526"))
    return scene


PRESETS = {
    "isometric_digital_banking": {"builder": build_isometric_digital_banking, "title": "Isometric Digital Banking and Gold Vault", "default_width": 4000, "default_height": 3000, "seamless": False, "sample": True, "description": "Isometric digital banking headquarters with vault door and stacked metallic gold coin reserves."},
    "investment_growth_wealth": {"builder": build_investment_growth_wealth, "title": "Investment Growth and Wealth Management", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Ascending isometric emerald and gold financial growth columns with upward trend arrow."},
    "international_shipping_logistics": {"builder": build_international_shipping_logistics, "title": "International Container Shipping and Logistics", "default_width": 4000, "default_height": 3000, "seamless": False, "sample": True, "description": "Isometric ocean cargo ship carrying stacked multi-colored intermodal shipping containers."},
    "ecommerce_fulfillment_center": {"builder": build_ecommerce_fulfillment_center, "title": "Isometric E-Commerce Fulfillment Warehouse", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Isometric logistics fulfillment warehouse with stacked shipping parcels on a dispatch dock."},
    "digital_payment_ecosystem": {"builder": build_digital_payment_ecosystem, "title": "Contactless Digital Payment Ecosystem", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Mobile payment terminal with verified checkout checkmark and floating chip card."},
    "business_analytics_workspace": {"builder": build_business_analytics_workspace, "title": "Executive Business Analytics Isometric Workspace", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Isometric executive desk with widescreen display and 3D analytics columns."},
    "renewable_energy_investment": {"builder": build_renewable_energy_investment, "title": "Green Renewable Energy Investment Concept", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Clean energy wind turbines paired with an ascending stack of metallic gold coins."},
    "financial_risk_management": {"builder": build_financial_risk_management, "title": "Financial Risk Management Shield and Scales", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Balanced metallic gold scales representing portfolio risk management and compliance."},
    "commercial_real_estate_concept": {"builder": build_commercial_real_estate_concept, "title": "Isometric Commercial Real Estate Development", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Isometric modern commercial skyscrapers arranged on a blue architectural plot."},
    "startup_business_development": {"builder": build_startup_business_development, "title": "Startup Launch Rocket and Blueprint Growth", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Launching stylized startup rocket symbolizing rapid venture growth and innovation."},
    "supply_chain_infrastructure": {"builder": build_supply_chain_infrastructure, "title": "Global Supply Chain Connected Infrastructure", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Three interconnected isometric factory, hub, and retail nodes along a logistics route."},
    "insurance_asset_protection": {"builder": build_insurance_asset_protection, "title": "Insurance Umbrella and Asset Protection", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Protective blue umbrella sheltering a golden isometric asset vault."},
    "modern_retail_commerce": {"builder": build_modern_retail_commerce, "title": "Modern Boutique Retail Commerce Illustration", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Trio of luxury jewel-toned boutique shopping bags with metallic gold handles."},
    "global_financial_connectivity": {"builder": build_global_financial_connectivity, "title": "Global Financial Markets Connectivity Globe", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "International financial globe orbited by six metallic gold reserve coin stacks."},
    "project_management_strategy": {"builder": build_project_management_strategy, "title": "Strategic Roadmap and Milestone Leadership", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Illuminated winding strategic business roadmap leading to a golden goal milestone."},
}
