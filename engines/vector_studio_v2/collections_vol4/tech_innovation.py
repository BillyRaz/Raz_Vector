"""Volume 04 Collection C — Technology & Digital Innovation (15 complete designs)."""
from __future__ import annotations

import math
from core.controls import DesignControls
from core.gradients import GradientStop, RadialGradientDef, linear_from_angle, metallic_gold_gradient, soft_radial_glow
from core.lighting import LightingRig, add_drop_shadow, add_specular_glint
from core.provenance import ProvenanceRecord
from core.scene import Scene
from core.style import Style
from geometry.primitives import diamond_points, regular_polygon_points, star_polygon_points
from geometry.vol4_art import draw_iso_box, draw_iso_cylinder, draw_server_rack, draw_wind_turbine, iso_pt


def _scene(controls: DesignControls, preset: str, did: str, title: str, bg: str) -> Scene:
    return Scene(
        width=controls.width, height=controls.height, background=bg, title=title,
        collection="vol4_tech_innovation", preset=preset, seamless=False,
        metadata={"volume": "Vol. 04", "engine": "RAZ Vector Studio V2", "category": "Technology & Digital Innovation"},
        provenance=ProvenanceRecord(design_id=did, title=title, collection="vol4_tech_innovation", preset=preset, design_parameters=controls.to_dict()),
    )


def _tech_bg(scene: Scene, did: str, c0: str = "#112D52", c1: str = "#050B16", glow_c: str = "#38BDF8"):
    w, h = scene.width, scene.height
    g_bg = scene.add_gradient(RadialGradientDef(f"{did}_bg", 0.5, 0.48, 0.72, stops=[GradientStop(0.0, c0), GradientStop(1.0, c1)]))
    g_gl = scene.add_gradient(soft_radial_glow(f"{did}_gl", glow_c, c1, r=0.48))
    bg = scene.add_layer("Atmosphere")
    bg.add_rect(0, 0, w, h, Style(fill=g_bg))
    bg.add_circle(w * 0.5, h * 0.5, 1300, Style(fill=g_gl, fill_opacity=0.38))
    return bg


def build_cybersecurity_shield_network(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "cybersecurity_shield_network", "VOL4-C-001", "Cybersecurity Shield and Encrypted Network", "#050D1A")
    _tech_bg(scene, "c01")
    rig = LightingRig(direction_deg=315.0, light_color="#7DD3FC")
    g_sh = scene.add_gradient(linear_from_angle("c01_sh", 135.0, [(0.0, "#38BDF8"), (0.5, "#0284C7"), (1.0, "#0C4A6E")]))
    cx, cy = w * 0.5, h * 0.50
    net = scene.add_layer("Circuit Web")
    for i in range(12):
        ang = math.radians(i * 30.0)
        x2, y2 = cx + 1350 * math.cos(ang), cy + 1050 * math.sin(ang)
        net.add_line(cx, cy, x2, y2, Style(stroke="#1D7BA8", stroke_width=6))
        net.add_polygon(regular_polygon_points(x2, y2, 62, 6), Style(fill="#0B233F", stroke="#38BDF8", stroke_width=6))
    fg = scene.add_layer("Security Shield")
    sh = [("M", cx - 560, cy - 620), ("Q", cx, cy - 720, cx + 560, cy - 620), ("L", cx + 520, cy + 80), ("C", cx + 460, cy + 540, cx + 140, cy + 780, cx, cy + 900), ("C", cx - 140, cy + 780, cx - 460, cy + 540, cx - 520, cy + 80), ("Z",)]
    add_drop_shadow(fg, sh, rig)
    fg.add_path(sh, Style(fill=g_sh, stroke="#E0F2FE", stroke_width=14))
    # Padlock core inside shield
    fg.add_path([("M", cx - 140, cy - 80), ("L", cx - 140, cy - 220), ("C", cx - 140, cy - 380, cx + 140, cy - 380, cx + 140, cy - 220), ("L", cx + 140, cy - 80)], Style(stroke="#FFFFFF", stroke_width=34))
    fg.add_rect(cx - 210, cy - 80, 420, 320, Style(fill="#071B33", stroke="#BAE6FD", stroke_width=10), rx=36)
    fg.add_circle(cx, cy + 60, 44, Style(fill="#38BDF8"))
    add_specular_glint(fg, cx - 320, cy - 480, 68, rig)
    return scene


def build_advanced_processor_architecture(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "advanced_processor_architecture", "VOL4-C-002", "Isometric Advanced Processor Chip Architecture", "#06101E")
    _tech_bg(scene, "c02")
    rig = LightingRig(direction_deg=315.0, light_color="#7DD3FC")
    traces = scene.add_layer("Motherboard Traces")
    ox, oy = w * 0.5, h * 0.56
    for i in range(-6, 7):
        off = i * 115
        p_in = iso_pt(ox, oy, 620, off, 0); p_out = iso_pt(ox, oy, 1380, off, 0)
        traces.add_line(p_in[0], p_in[1], p_out[0], p_out[1], Style(stroke="#1D7BA8", stroke_width=8))
        traces.add_circle(p_out[0], p_out[1], 18, Style(fill="#38BDF8"))
        p_in2 = iso_pt(ox, oy, off, 620, 0); p_out2 = iso_pt(ox, oy, off, 1380, 0)
        traces.add_line(p_in2[0], p_in2[1], p_out2[0], p_out2[1], Style(stroke="#1D7BA8", stroke_width=8))
        traces.add_circle(p_out2[0], p_out2[1], 18, Style(fill="#38BDF8"))
    chip = scene.add_layer("Processor Package")
    draw_iso_box(chip, ox, oy, 920, 920, 110, "#103554", "#0A2238", "#0D2B47", stroke_col="#38BDF8", stroke_w=6)
    draw_iso_box(chip, ox, oy - 115, 700, 700, 130, "#1D4D73", "#12324D", "#163F61", stroke_col="#7DD3FC", stroke_w=7)
    draw_iso_box(chip, ox, oy - 250, 420, 420, 80, "#38BDF8", "#0284C7", "#0369A1", stroke_col="#E0F2FE", stroke_w=7)
    for r in range(3):
        for c in range(3):
            p = iso_pt(ox, oy - 330, 80 + c * 118, 80 + r * 118, 0)
            chip.add_circle(p[0], p[1], 26, Style(fill="#E0F2FE", stroke="#0EA5E9", stroke_width=5))
    add_specular_glint(chip, ox, oy - 620, 80, rig)
    return scene


def build_digital_cloud_infrastructure(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "digital_cloud_infrastructure", "VOL4-C-003", "Digital Cloud Computing Infrastructure", "#061121")
    _tech_bg(scene, "c03")
    g_cl = scene.add_gradient(linear_from_angle("c03_cl", 135.0, [(0.0, "#E0F2FE"), (0.5, "#38BDF8"), (1.0, "#0369A1")]))
    cx, cy = w * 0.5, h * 0.40
    fg = scene.add_layer("Cloud & Nodes")
    # Volumetric cloud silhouette above 3 isometric database cylinders
    fg.add_circle(cx - 460, cy + 80, 320, Style(fill=g_cl, stroke="#E0F2FE", stroke_width=8))
    fg.add_circle(cx + 460, cy + 80, 320, Style(fill=g_cl, stroke="#E0F2FE", stroke_width=8))
    fg.add_circle(cx - 120, cy - 160, 400, Style(fill=g_cl, stroke="#E0F2FE", stroke_width=8))
    fg.add_circle(cx + 220, cy - 80, 340, Style(fill=g_cl, stroke="#E0F2FE", stroke_width=8))
    fg.add_rect(cx - 460, cy + 60, 920, 340, Style(fill=g_cl), rx=40)
    for sx in (-780, 0, 780):
        fg.add_line(cx + sx * 0.5, cy + 400, cx + sx, h * 0.72, Style(stroke="#38BDF8", stroke_width=8, stroke_dasharray=[22, 14]))
        for tier in range(3):
            draw_iso_cylinder(fg, cx + sx, h * 0.84 - tier * 105, 220, 78, 72, "#38BDF8", "#0E3B66", "#BAE6FD")
    return scene


def build_global_communication_network(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "global_communication_network", "VOL4-C-004", "Global Satellite and Orbital Network", "#050C1A")
    _tech_bg(scene, "c04")
    cx, cy = w * 0.5, h * 0.50
    g_gl = scene.add_gradient(RadialGradientDef("c04_earth", 0.38, 0.35, 0.65, stops=[GradientStop(0.0, "#38BDF8"), GradientStop(0.55, "#0369A1"), GradientStop(1.0, "#08203E")]))
    fg = scene.add_layer("Globe")
    fg.add_circle(cx, cy, 880, Style(fill=g_gl, stroke="#7DD3FC", stroke_width=12))
    for rx in (280, 560, 820):
        fg.add_ellipse(cx, cy, rx, 880, Style(stroke="#BAE6FD", stroke_width=4, stroke_opacity=0.45))
    for ry in (280, 560):
        fg.add_ellipse(cx, cy, 880, ry, Style(stroke="#BAE6FD", stroke_width=4, stroke_opacity=0.45))
    # Tilted orbital communication arcs + relay nodes
    fg.add_ellipse(cx, cy, 1420, 420, Style(stroke="#FACC15", stroke_width=8))
    fg.add_ellipse(cx, cy, 480, 1180, Style(stroke="#34D399", stroke_width=6))
    for nx, ny in ((cx - 1220, cy - 180), (cx + 1240, cy + 160), (cx - 240, cy - 1020), (cx + 320, cy + 980)):
        fg.add_circle(nx, ny, 48, Style(fill="#FDE047", stroke="#FFFFFF", stroke_width=8))
    return scene


def build_quantum_computing_concept(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "quantum_computing_concept", "VOL4-C-005", "Quantum Computing Bloch Sphere and Qubits", "#0A071A")
    _tech_bg(scene, "c05", "#24144D", "#070412", "#C084FC")
    cx, cy = w * 0.5, h * 0.5
    fg = scene.add_layer("Quantum Core")
    g_core = scene.add_gradient(RadialGradientDef("c05_q", 0.4, 0.4, 0.55, stops=[GradientStop(0.0, "#FFFFFF"), GradientStop(0.4, "#C084FC"), GradientStop(1.0, "#4C1D95")]))
    for r in (980, 740, 500):
        fg.add_circle(cx, cy, r, Style(stroke="#A855F7", stroke_width=6, stroke_opacity=0.55))
    for rx, ry in ((1280, 420), (420, 1120), (1080, 680)):
        fg.add_ellipse(cx, cy, rx, ry, Style(stroke="#38BDF8", stroke_width=8))
    fg.add_circle(cx, cy, 260, Style(fill=g_core, stroke="#F5D0FE", stroke_width=10))
    for i in range(6):
        ang = math.radians(i * 60.0)
        fg.add_circle(cx + 980 * math.cos(ang), cy + 980 * math.sin(ang), 54, Style(fill="#38BDF8", stroke="#FFFFFF", stroke_width=6))
    return scene


def build_data_center_isometric(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "data_center_isometric", "VOL4-C-006", "Isometric Cloud Data Center Server Hall", "#07111F")
    _tech_bg(scene, "c06")
    ox, oy = w * 0.5, h * 0.64
    bg = scene.add_layer("Platform")
    draw_iso_box(bg, ox, oy, 1380, 1380, 85, "#102742", "#09182B", "#0C2038", stroke_col="#2563EB", stroke_w=6)
    racks = scene.add_layer("Server Racks")
    for r in range(3):
        for c in range(3):
            p = iso_pt(ox, oy - 85, 190 + c * 375, 190 + r * 375, 0)
            led = "#22D3EE" if (r + c) % 2 == 0 else "#4ADE80"
            draw_server_rack(racks, p[0], p[1], 1.38, "#1E3A5F", "#38BDF8", led)
    return scene


def build_futuristic_circuit_landscape(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "futuristic_circuit_landscape", "VOL4-C-007", "Futuristic Illuminated Circuit Board Landscape", "#05121B")
    _tech_bg(scene, "c07", "#0D3B4C", "#040D14", "#2DD4BF")
    g_gold = scene.add_gradient(metallic_gold_gradient("c07_g", 35.0))
    fg = scene.add_layer("Circuitry")
    # Perspective receding circuit traces toward glowing horizon
    hy = h * 0.36
    fg.add_line(0, hy, w, hy, Style(stroke="#2DD4BF", stroke_width=8))
    for i in range(-8, 9):
        bx = w * 0.5 + i * 380
        tx = w * 0.5 + i * 95
        fg.add_line(bx, h, tx, hy, Style(stroke="#14B8A6", stroke_width=6))
        if i % 2 == 0:
            fg.add_circle(tx, hy + 280, 26, Style(fill=g_gold, stroke="#FFFFFF", stroke_width=4))
    for r in range(5):
        y = hy + 180 + r * 320
        fg.add_line(0, y, w, y, Style(stroke="#0D9488", stroke_width=4, stroke_opacity=0.6))
    fg.add_circle(w * 0.5, hy, 320, Style(fill="#2DD4BF", fill_opacity=0.25, stroke="#99F6E4", stroke_width=10))
    return scene


def build_neural_network_visualization(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "neural_network_visualization", "VOL4-C-008", "Deep Neural Network Tensor Architecture", "#0B081F")
    _tech_bg(scene, "c08", "#2B1459", "#070514", "#38BDF8")
    fg = scene.add_layer("Tensor Layers")
    cols_x = [640, 1480, 2520, 3360]
    counts = [4, 6, 6, 3]
    pts_per_layer = []
    for lx, n in zip(cols_x, counts):
        span = 1860
        ys = [h * 0.5 - span * 0.5 + i * (span / max(1, n - 1)) for i in range(n)]
        pts_per_layer.append([(lx, y) for y in ys])
    for a, b in zip(pts_per_layer[:-1], pts_per_layer[1:]):
        for p1 in a:
            for p2 in b:
                fg.add_line(p1[0], p1[1], p2[0], p2[1], Style(stroke="#38BDF8", stroke_width=4, stroke_opacity=0.35))
    node_cols = ["#38BDF8", "#A855F7", "#EC4899", "#FACC15"]
    for idx, layer_pts in enumerate(pts_per_layer):
        for px, py in layer_pts:
            fg.add_polygon(regular_polygon_points(px, py, 92, 6), Style(fill="#141033", stroke=node_cols[idx], stroke_width=10))
            fg.add_circle(px, py, 34, Style(fill=node_cols[idx]))
    return scene


def build_digital_identity_protection(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "digital_identity_protection", "VOL4-C-009", "Biometric Digital Identity Protection Shield", "#071324")
    _tech_bg(scene, "c09")
    cx, cy = w * 0.5, h * 0.5
    fg = scene.add_layer("Identity Card")
    fg.add_rect(cx - 1180, cy - 720, 2360, 1440, Style(fill="#0F2542", stroke="#38BDF8", stroke_width=14), rx=64)
    # Biometric portrait silhouette on left + encrypted data bars on right
    fg.add_circle(cx - 560, cy - 140, 220, Style(fill="#1D4ED8", stroke="#7DD3FC", stroke_width=10))
    fg.add_path([("M", cx - 880, cy + 440), ("C", cx - 860, cy + 120, cx - 260, cy + 120, cx - 240, cy + 440), ("Z",)], Style(fill="#1D4ED8", stroke="#7DD3FC", stroke_width=10))
    for i in range(5):
        bw = 920 - i * 110
        fg.add_rect(cx - 40, cy - 380 + i * 175, bw, 74, Style(fill="#38BDF8" if i == 0 else "#1E40AF", stroke="#7DD3FC", stroke_width=4), rx=18)
    return scene


def build_smart_city_infrastructure(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "smart_city_infrastructure", "VOL4-C-010", "Isometric Connected Smart City Skyline", "#071426")
    _tech_bg(scene, "c10")
    ox, oy = w * 0.5, h * 0.72
    city = scene.add_layer("Smart City")
    draw_iso_box(city, ox, oy, 1480, 1480, 75, "#112B4A", "#091A2E", "#0D233D", stroke_col="#38BDF8", stroke_w=5)
    towers = [(200, 220, 260, 260, 740, "#1D4ED8"), (640, 200, 280, 280, 980, "#0284C7"), (1080, 320, 240, 240, 620, "#0D9488"), (340, 760, 280, 260, 560, "#2563EB"), (840, 780, 300, 280, 820, "#0EA5E9")]
    for ix, iy, dx, dy, dz, col in towers:
        p = iso_pt(ox, oy - 75, ix, iy, 0)
        draw_iso_box(city, p[0], p[1], dx, dy, dz, "#BAE6FD", "#0C2D52", col, stroke_col="#7DD3FC", stroke_w=4)
    return scene


def build_satellite_communication_system(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "satellite_communication_system", "VOL4-C-011", "Orbital Satellite Communication Relay System", "#050B18")
    _tech_bg(scene, "c11")
    g_gold = scene.add_gradient(metallic_gold_gradient("c11_g", 35.0))
    cx, cy = w * 0.5, h * 0.48
    sat = scene.add_layer("Satellite")
    # Solar panel wings
    for side in (-1, 1):
        sx = cx + side * 620 - 440
        sat.add_rect(sx, cy - 220, 880, 440, Style(fill="#1D4ED8", stroke="#7DD3FC", stroke_width=10), rx=16)
        for k in range(1, 4):
            sat.add_line(sx + k * 220, cy - 220, sx + k * 220, cy + 220, Style(stroke="#BAE6FD", stroke_width=5))
        sat.add_line(sx, cy, sx + 880, cy, Style(stroke="#BAE6FD", stroke_width=5))
    # Central gold thermal bus + parabolic dish
    sat.add_polygon(regular_polygon_points(cx, cy, 290, 6), Style(fill=g_gold, stroke="#FFF2BE", stroke_width=10))
    sat.add_path([("M", cx - 220, cy + 320), ("Q", cx, cy + 560, cx + 220, cy + 320), ("Z",)], Style(fill="#E2E8F0", stroke="#38BDF8", stroke_width=8))
    for r in (160, 280, 400):
        sat.add_path([("M", cx - r, cy + 560 + r * 0.4), ("Q", cx, cy + 720 + r * 0.7, cx + r, cy + 560 + r * 0.4)], Style(stroke="#38BDF8", stroke_width=8, stroke_opacity=0.85 - r * 0.0012))
    return scene


def build_robotics_automation_concept(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "robotics_automation_concept", "VOL4-C-012", "Industrial Robotics and Automation Precision Arm", "#0B1320")
    _tech_bg(scene, "c12", "#1B3352", "#070C14", "#F59E0B")
    g_gold = scene.add_gradient(metallic_gold_gradient("c12_g", 35.0))
    fg = scene.add_layer("Robotic Arm")
    # Precision mechanical base + articulated arm segments + servo joints
    fg.add_rect(720, 2240, 1120, 260, Style(fill="#1E293B", stroke="#38BDF8", stroke_width=10), rx=28)
    fg.add_polygon([(1040, 2240), (1520, 2240), (1440, 1980), (1120, 1980)], Style(fill="#334155", stroke="#94A3B8", stroke_width=8))
    # Arm links
    fg.add_line(1280, 1980, 1780, 1120, Style(stroke=g_gold, stroke_width=120))
    fg.add_line(1780, 1120, 2760, 1340, Style(stroke="#E2E8F0", stroke_width=95))
    for jx, jy, jr in ((1280, 1980, 135), (1780, 1120, 115), (2760, 1340, 95)):
        fg.add_circle(jx, jy, jr, Style(fill="#0F172A", stroke="#38BDF8", stroke_width=14))
        fg.add_circle(jx, jy, jr * 0.42, Style(fill="#F59E0B"))
    # Gripper claws holding glowing cube
    fg.add_path([("M", 2840, 1280), ("L", 3120, 1180), ("L", 3180, 1320)], Style(stroke="#94A3B8", stroke_width=32))
    fg.add_path([("M", 2840, 1400), ("L", 3120, 1500), ("L", 3180, 1360)], Style(stroke="#94A3B8", stroke_width=32))
    draw_iso_box(fg, 3260, 1440, 220, 220, 220, "#7DD3FC", "#0284C7", "#0369A1", stroke_col="#FFFFFF", stroke_w=5)
    return scene


def build_distributed_computing_architecture(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "distributed_computing_architecture", "VOL4-C-013", "Distributed Mesh Computing Cluster Architecture", "#07101F")
    _tech_bg(scene, "c13")
    cx, cy = w * 0.5, h * 0.52
    fg = scene.add_layer("Cluster")
    nodes = [(cx, cy - 580), (cx + 880, cy - 180), (cx + 620, cy + 560), (cx - 620, cy + 560), (cx - 880, cy - 180)]
    for nx, ny in nodes:
        fg.add_line(cx, cy, nx, ny, Style(stroke="#38BDF8", stroke_width=8, stroke_dasharray=[20, 14]))
        draw_iso_box(fg, nx, ny + 80, 240, 240, 180, "#38BDF8", "#0C2E52", "#154475", stroke_col="#BAE6FD", stroke_w=5)
    draw_iso_box(fg, cx, cy + 120, 340, 340, 260, "#FDE047", "#B45309", "#D97706", stroke_col="#FFFBEB", stroke_w=6)
    return scene


def build_digital_payment_security(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "digital_payment_security", "VOL4-C-014", "Encrypted Digital Payment Card and Vault", "#081426")
    _tech_bg(scene, "c14")
    g_card = scene.add_gradient(linear_from_angle("c14_card", 35.0, [(0.0, "#1D4ED8"), (0.5, "#0284C7"), (1.0, "#0F172A")]))
    g_gold = scene.add_gradient(metallic_gold_gradient("c14_g", 35.0))
    cx, cy = w * 0.5, h * 0.5
    fg = scene.add_layer("Payment")
    fg.add_rect(cx - 1080, cy - 620, 1780, 1120, Style(fill=g_card, stroke="#7DD3FC", stroke_width=12), rx=64)
    fg.add_rect(cx - 920, cy - 260, 280, 210, Style(fill=g_gold, stroke="#FFF2BE", stroke_width=6), rx=24)
    for i in range(4):
        fg.add_rect(cx - 920 + i * 380, cy + 160, 290, 62, Style(fill="#BAE6FD", fill_opacity=0.65), rx=14)
    # Protective emerald security badge overlapping bottom-right
    fg.add_circle(cx + 680, cy + 320, 420, Style(fill="#065F46", stroke="#34D399", stroke_width=16))
    fg.add_polyline([(cx + 500, cy + 320), (cx + 630, cy + 450), (cx + 880, cy + 180)], Style(stroke="#FFFFFF", stroke_width=44))
    return scene


def build_renewable_smart_energy_network(controls: DesignControls) -> Scene:
    w, h = controls.width, controls.height
    scene = _scene(controls, "renewable_smart_energy_network", "VOL4-C-015", "Renewable Smart Energy Wind and Solar Grid", "#071C22")
    _tech_bg(scene, "c15", "#0E4240", "#051418", "#34D399")
    fg = scene.add_layer("Smart Grid")
    # Ground horizon
    fg.add_path([("M", 0, 2180), ("Q", w * 0.5, 1980, w, 2180), ("L", w, h), ("L", 0, h), ("Z",)], Style(fill="#0B2E2A", stroke="#34D399", stroke_width=8))
    for tx, th in ((820, 1280), (1560, 1520), (2280, 1160)):
        draw_wind_turbine(fg, tx, 2140, th, "#CBD5E1", "#F8FAFC", "#34D399")
    # Isometric solar panel array on right
    for i in range(3):
        draw_iso_box(fg, 2820 + i * 280, 2240 - i * 40, 240, 380, 50, "#1D4ED8", "#0F172A", "#1E293B", stroke_col="#38BDF8", stroke_w=5)
    return scene


PRESETS = {
    "cybersecurity_shield_network": {"builder": build_cybersecurity_shield_network, "title": "Cybersecurity Shield and Encrypted Network", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Illuminated digital padlock shield protecting a hexagonal cybersecurity network."},
    "advanced_processor_architecture": {"builder": build_advanced_processor_architecture, "title": "Isometric Advanced Processor Chip Architecture", "default_width": 4000, "default_height": 3000, "seamless": False, "sample": True, "description": "Multi-tier isometric silicon processor chip with glowing core array and radiating circuit board traces."},
    "digital_cloud_infrastructure": {"builder": build_digital_cloud_infrastructure, "title": "Digital Cloud Computing Infrastructure", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Volumetric cloud computing architecture linked to stacked isometric database cylinders."},
    "global_communication_network": {"builder": build_global_communication_network, "title": "Global Satellite and Orbital Network", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Illuminated digital Earth surrounded by orbital satellite communication arcs."},
    "quantum_computing_concept": {"builder": build_quantum_computing_concept, "title": "Quantum Computing Bloch Sphere and Qubits", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Luminous quantum computing sphere with intersecting orbital rings and qubit nodes."},
    "data_center_isometric": {"builder": build_data_center_isometric, "title": "Isometric Cloud Data Center Server Hall", "default_width": 4000, "default_height": 3000, "seamless": False, "sample": True, "description": "Isometric raised-floor data center hosting nine illuminated cloud server racks with telemetry LEDs."},
    "futuristic_circuit_landscape": {"builder": build_futuristic_circuit_landscape, "title": "Futuristic Illuminated Circuit Board Landscape", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Perspective teal and gold circuit board highway converging on a luminous horizon."},
    "neural_network_visualization": {"builder": build_neural_network_visualization, "title": "Deep Neural Network Tensor Architecture", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Multi-layer deep neural network diagram with hexagonal tensor nodes and glowing connections."},
    "digital_identity_protection": {"builder": build_digital_identity_protection, "title": "Biometric Digital Identity Protection Shield", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Encrypted digital identity credential card with biometric profile and verification bars."},
    "smart_city_infrastructure": {"builder": build_smart_city_infrastructure, "title": "Isometric Connected Smart City Skyline", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Isometric futuristic smart city platform with illuminated glass skyscrapers."},
    "satellite_communication_system": {"builder": build_satellite_communication_system, "title": "Orbital Satellite Communication Relay System", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Gold-bus orbital communications satellite with solar wings and parabolic signal waves."},
    "robotics_automation_concept": {"builder": build_robotics_automation_concept, "title": "Industrial Robotics and Automation Precision Arm", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Articulated metallic industrial robotic arm manipulating an isometric data cube."},
    "distributed_computing_architecture": {"builder": build_distributed_computing_architecture, "title": "Distributed Mesh Computing Cluster Architecture", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Isometric central coordinator node linked to five distributed edge compute nodes."},
    "digital_payment_security": {"builder": build_digital_payment_security, "title": "Encrypted Digital Payment Card and Vault", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Metallic-chip digital payment card protected by an emerald security verification seal."},
    "renewable_smart_energy_network": {"builder": build_renewable_smart_energy_network, "title": "Renewable Smart Energy Wind and Solar Grid", "default_width": 4000, "default_height": 3000, "seamless": False, "description": "Clean renewable energy smart grid combining wind turbines and isometric solar arrays."},
}
