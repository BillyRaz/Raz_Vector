"""Collection B — Technology & Cybersecurity (10 distinct commercial compositions)."""

from __future__ import annotations

import math

from core.color import mix_hex
from core.controls import DesignControls
from core.provenance import ProvenanceRecord
from core.scene import Scene
from core.style import Style
from geometry.curves import catmull_rom_to_cubic
from geometry.primitives import (
    annular_sector_commands,
    chamfered_rect_points,
    diamond_points,
    regular_polygon_points,
    shield_commands,
)
from geometry.typography import text_to_path_commands
from palettes import get_palette


def _make_scene(controls: DesignControls, preset: str, design_id: str, title: str) -> tuple[Scene, object, str]:
    pal = get_palette(controls.palette)
    bg = controls.background_color or pal.background
    scene = Scene(
        width=controls.width,
        height=controls.height,
        background=bg,
        title=title,
        collection="technology_cybersecurity",
        preset=preset,
        seamless=False,
        metadata={"category": "Technology & Cybersecurity", "palette": pal.name},
        provenance=ProvenanceRecord(
            design_id=design_id,
            title=title,
            collection="technology_cybersecurity",
            preset=preset,
            design_parameters=controls.to_dict(),
        ),
    )
    return scene, pal, bg


# 1. Cyber Shield Core (Hero)
def build_cyber_shield_core(controls: DesignControls) -> Scene:
    scene, pal, bg = _make_scene(controls, "cyber_shield_core", "tc_01_cyber_shield_core", "Cybersecurity Shield & Circuit Network Core")
    w, h = scene.width, scene.height
    cx, cy = w / 2.0, h / 2.0
    sw = max(6.0, controls.stroke_width * controls.shape_scale)
    trace_dim = mix_hex(bg, pal.primary, 0.22)
    trace_mid = mix_hex(bg, pal.primary, 0.45)

    circuit = scene.add_layer("PCB Circuit Topology")
    for r in (520, 760, 1020, 1280):
        circuit.add_circle(cx, cy, r, Style(stroke=trace_dim, stroke_width=3.0))

    trace_defs = [
        (-520, -340, -1080, -340, -1240, -500, -1720, -500),
        (-560, -190, -1220, -190, -1340, -310, -1780, -310),
        (-580, -60, -1480, -60, -1580, -160, -1820, -160),
        (-580, 60, -1420, 60, -1540, 180, -1820, 180),
        (-560, 190, -1180, 190, -1320, 330, -1760, 330),
        (-520, 340, -1040, 340, -1220, 520, -1700, 520),
        (-420, -490, -860, -490, -1060, -690, -1580, -690),
        (-420, 490, -880, 490, -1080, 690, -1600, 690),
    ]
    for idx, td in enumerate(trace_defs):
        col = pal.primary if idx % 3 == 0 else (pal.secondary if idx % 3 == 1 else trace_mid)
        st_tr = Style(stroke=col, stroke_width=sw * (0.72 if idx % 2 == 0 else 0.48), stroke_linecap="round", stroke_linejoin="round")
        for sx in (1.0, -1.0):
            pts = [(cx + sx * td[i], cy + td[i + 1]) for i in range(0, len(td), 2)]
            circuit.add_polyline(pts, st_tr)
            ex, ey = pts[-1]
            circuit.add_circle(ex, ey, 22, Style(fill=bg, stroke=col, stroke_width=sw * 0.65))
            circuit.add_circle(ex, ey, 9, Style(fill=pal.highlight if idx % 3 == 0 else col))

    nodes_layer = scene.add_layer("Network Nodes")
    for nx, ny in ((cx - 1340, cy - 690), (cx + 1340, cy - 690), (cx - 1340, cy + 690), (cx + 1340, cy + 690)):
        nodes_layer.add_polygon(chamfered_rect_points(nx - 170, ny - 110, 340, 220, 34), Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw * 0.65))
        for r_idx in range(3):
            ry = ny - 64 + r_idx * 52
            nodes_layer.add_rect(nx - 120, ry, 240, 28, Style(fill=bg, stroke=trace_mid, stroke_width=3.0), rx=8)
            nodes_layer.add_circle(nx - 96, ry + 14, 7, Style(fill=pal.accent if r_idx == 0 else pal.primary))

    rings = scene.add_layer("Telemetry Rings")
    for r_out, r_in, a0, a1, col in ((860, 825, -55, 40, pal.primary), (860, 825, 125, 220, pal.primary), (860, 825, 58, 108, pal.accent), (860, 825, 238, 288, pal.accent)):
        rings.add_path(annular_sector_commands(cx, cy, r_out, r_in, a0, a1), Style(fill=col))
    rings.add_polygon(regular_polygon_points(cx, cy, 650, 6, rotation_deg=-90), Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw * 1.1, stroke_linejoin="round"))

    shield = scene.add_layer("Cyber Shield Core")
    shield.add_path(shield_commands(cx, cy + 16, 620, 720), Style(fill=mix_hex(bg, pal.secondary, 0.35), stroke=pal.primary, stroke_width=sw * 1.35, stroke_linejoin="round"))
    shield.add_path(shield_commands(cx, cy + 16, 510, 600), Style(fill=mix_hex(pal.surface, pal.primary, 0.18), stroke=pal.highlight, stroke_width=sw * 0.55, stroke_linejoin="round"))
    shield.add_rect(cx - 78, cy - 185, 156, 160, Style(stroke=pal.highlight, stroke_width=sw * 2.1), rx=78)
    shield.add_rect(cx - 126, cy - 52, 252, 210, Style(fill=pal.primary, stroke=pal.highlight, stroke_width=sw * 0.75), rx=32)
    shield.add_circle(cx, cy + 32, 30, Style(fill=bg))
    shield.add_polygon([(cx - 16, cy + 44), (cx + 16, cy + 44), (cx + 24, cy + 114), (cx - 24, cy + 114)], Style(fill=bg))
    shield.add_circle(cx, cy + 32, 11, Style(fill=pal.accent))
    return scene


# 2. Zero-Trust Mesh Network Topology
def build_zero_trust_network(controls: DesignControls) -> Scene:
    scene, pal, bg = _make_scene(controls, "zero_trust_network", "tc_02_zero_trust_network", "Zero-Trust Mesh Network Topology")
    w, h = scene.width, scene.height
    cx, cy = w / 2, h / 2
    sw = max(6.0, controls.stroke_width * 0.85)
    dim = mix_hex(bg, pal.primary, 0.25)

    net = scene.add_layer("Mesh Topology")
    for r, dash in ((420, []), (780, [22, 16]), (1160, [14, 14])):
        net.add_circle(cx, cy, r, Style(stroke=dim, stroke_width=4.0, stroke_dasharray=dash))

    outer_nodes = []
    for i in range(8):
        ang = math.radians(i * 45.0 - 90.0)
        nx, ny = cx + 1160 * math.cos(ang), cy + 1020 * math.sin(ang)
        outer_nodes.append((nx, ny))
    inner_nodes = []
    for i in range(4):
        ang = math.radians(i * 90.0 + 45.0)
        inner_nodes.append((cx + 580 * math.cos(ang), cy + 520 * math.sin(ang)))

    # Mesh links
    for i, (x0, y0) in enumerate(outer_nodes):
        x1, y1 = outer_nodes[(i + 1) % 8]
        net.add_line(x0, y0, x1, y1, Style(stroke=pal.secondary, stroke_width=sw * 0.5))
        ix, iy = inner_nodes[i // 2]
        net.add_line(x0, y0, ix, iy, Style(stroke=pal.primary, stroke_width=sw * 0.55))
    for ix, iy in inner_nodes:
        net.add_line(cx, cy, ix, iy, Style(stroke=pal.highlight, stroke_width=sw * 0.75))

    # Draw nodes
    for i, (nx, ny) in enumerate(outer_nodes):
        net.add_polygon(regular_polygon_points(nx, ny, 140, 6), Style(fill=pal.surface, stroke=pal.primary if i % 2 == 0 else pal.accent, stroke_width=sw * 0.8))
        net.add_circle(nx, ny, 44, Style(fill=pal.primary if i % 2 == 0 else pal.accent))
    for ix, iy in inner_nodes:
        net.add_polygon(chamfered_rect_points(ix - 110, iy - 110, 220, 220, 36), Style(fill=pal.surface, stroke=pal.highlight, stroke_width=sw * 0.8))
        net.add_circle(ix, iy, 36, Style(fill=pal.secondary, stroke=pal.highlight, stroke_width=6.0))

    # Central Policy Engine
    core = scene.add_layer("Zero-Trust Core")
    core.add_polygon(regular_polygon_points(cx, cy, 290, 8, rotation_deg=22.5), Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw * 1.2))
    core.add_path(shield_commands(cx, cy, 240, 280), Style(fill=pal.primary, stroke=pal.highlight, stroke_width=sw * 0.6))
    core.add_path(text_to_path_commands("ZT", cx, cy + 4, size=86, bold=True), Style(fill=bg))
    return scene


# 3. Silicon Processor Die & Multi-Core Architecture
def build_microchip_processor_die(controls: DesignControls) -> Scene:
    scene, pal, bg = _make_scene(controls, "microchip_processor_die", "tc_03_microchip_processor_die", "Multi-Core Silicon Processor Architecture")
    w, h = scene.width, scene.height
    cx, cy = w / 2, h / 2
    sw = max(6.0, controls.stroke_width * 0.8)

    pins = scene.add_layer("Package Pins & Buses")
    # 14 pins on each of the 4 sides
    for i in range(-6, 7):
        off = i * 110
        col = pal.primary if i % 2 == 0 else pal.secondary
        # Top & Bottom pins
        for sy in (-1, 1):
            pins.add_rect(cx + off - 18, cy + sy * 820 - (0 if sy > 0 else 280), 36, 280, Style(fill=col), rx=8)
            pins.add_circle(cx + off, cy + sy * 1160, 22, Style(fill=bg, stroke=col, stroke_width=7.0))
        # Left & Right pins
        for sx in (-1, 1):
            pins.add_rect(cx + sx * 820 - (0 if sx > 0 else 360), cy + off - 18, 360, 36, Style(fill=col), rx=8)
            pins.add_circle(cx + sx * 1240, cy + off, 22, Style(fill=bg, stroke=col, stroke_width=7.0))

    die = scene.add_layer("Processor Die")
    die.add_polygon(chamfered_rect_points(cx - 820, cy - 820, 1640, 1640, 96), Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw * 1.4))
    die.add_polygon(chamfered_rect_points(cx - 720, cy - 720, 1440, 1440, 64), Style(fill=bg, stroke=pal.secondary, stroke_width=sw * 0.7))

    # 4 Symmetric Compute Core Clusters
    for sx in (-1, 1):
        for sy in (-1, 1):
            kx, ky = cx + sx * 350, cy + sy * 350
            die.add_rect(kx - 260, ky - 260, 520, 520, Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw * 0.8), rx=28)
            for rr in range(3):
                for cc in range(3):
                    die.add_rect(kx - 196 + cc * 140, ky - 196 + rr * 140, 112, 112, Style(fill=pal.accent if (rr == 1 and cc == 1) else mix_hex(bg, pal.primary, 0.25), stroke=pal.primary, stroke_width=4.0), rx=12)

    # Central L3 Interconnect Hub
    die.add_polygon(regular_polygon_points(cx, cy, 210, 8, rotation_deg=22.5), Style(fill=bg, stroke=pal.highlight, stroke_width=sw * 1.1))
    die.add_path(text_to_path_commands("NPU", cx, cy + 4, size=82, bold=True), Style(fill=pal.highlight))
    return scene


# 4. Cloud Infrastructure & Datacenter Stack
def build_cloud_server_cluster(controls: DesignControls) -> Scene:
    scene, pal, bg = _make_scene(controls, "cloud_server_cluster", "tc_04_cloud_server_cluster", "Cloud Infrastructure & Server Cluster")
    w, h = scene.width, scene.height
    cx = w / 2
    sw = max(6.0, controls.stroke_width * 0.9)

    links = scene.add_layer("Fiber Uplinks")
    for tx in (860, 2000, 3140):
        links.add_polyline([(tx, 1420), (tx, 1160), (cx, 1160), (cx, 960)], Style(stroke=pal.primary, stroke_width=sw * 0.8, stroke_linejoin="round"))
        links.add_circle(tx, 1160, 20, Style(fill=pal.accent))

    # Upper geometric cloud canopy
    cloud = scene.add_layer("Cloud Canopy")
    cloud.add_circle(cx - 340, 740, 230, Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw * 1.1))
    cloud.add_circle(cx + 340, 770, 200, Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw * 1.1))
    cloud.add_circle(cx, 580, 310, Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw * 1.1))
    cloud.add_rect(cx - 360, 620, 720, 350, Style(fill=pal.surface))
    cloud.add_line(cx - 360, 970, cx + 360, 970, Style(stroke=pal.primary, stroke_width=sw * 1.1, stroke_linecap="round"))
    cloud.add_path(text_to_path_commands("CLOUD CORE", cx, 750, size=74, bold=True), Style(fill=pal.highlight))

    # 3 Datacenter Server Blade Racks
    racks = scene.add_layer("Server Blade Towers")
    for idx, (rx, label) in enumerate(((460, "CLUSTER A"), (1600, "CLUSTER B"), (2740, "CLUSTER C"))):
        racks.add_polygon(chamfered_rect_points(rx, 1420, 800, 1240, 44), Style(fill=pal.surface, stroke=pal.primary if idx == 1 else pal.secondary, stroke_width=sw))
        for b in range(5):
            by = 1520 + b * 204
            racks.add_rect(rx + 64, by, 672, 148, Style(fill=bg, stroke=mix_hex(bg, pal.primary, 0.4), stroke_width=5.0), rx=20)
            racks.add_circle(rx + 132, by + 74, 22, Style(fill=pal.accent if b == 0 else pal.primary))
            racks.add_rect(rx + 190, by + 56, 320, 16, Style(fill=pal.highlight if b == 0 else pal.secondary), rx=8)
            racks.add_rect(rx + 190, by + 84, 210, 12, Style(fill=mix_hex(bg, pal.primary, 0.45)), rx=6)
            for v in range(3):
                racks.add_rect(rx + 560 + v * 46, by + 40, 22, 68, Style(fill=pal.surface), rx=6)
        racks.add_path(text_to_path_commands(label, rx + 400, 2750, size=42, bold=True), Style(fill=pal.highlight))
    return scene


# 5. Biometric Identity & Encryption Vault
def build_biometric_auth_scanner(controls: DesignControls) -> Scene:
    scene, pal, bg = _make_scene(controls, "biometric_auth_scanner", "tc_05_biometric_auth_scanner", "Biometric Identity & Encryption Scanner")
    w, h = scene.width, scene.height
    cx, cy = w / 2, h / 2
    sw = max(6.0, controls.stroke_width * 0.9)

    layer = scene.add_layer("Biometric Core")
    # Corner scanner frame brackets
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx, by = cx + sx * 860, cy + sy * 860
            layer.add_polyline([(bx - sx * 220, by), (bx, by), (bx, by - sy * 220)], Style(stroke=pal.primary, stroke_width=sw * 1.4, stroke_linecap="round", stroke_linejoin="round"))

    # Concentric segmented biometric fingerprint arcs
    for i in range(9):
        r = 140 + i * 76
        col = pal.primary if i % 2 == 0 else pal.secondary
        layer.add_path(annular_sector_commands(cx, cy, r + 18, r, -155 + i * 12, -10 + i * 7), Style(fill=col))
        layer.add_path(annular_sector_commands(cx, cy, r + 18, r, 25 + i * 9, 170 - i * 8), Style(fill=pal.highlight if i == 4 else col))

    # Horizontal laser scan bar
    layer.add_line(cx - 980, cy, cx + 980, cy, Style(stroke=pal.accent, stroke_width=sw * 1.1, stroke_linecap="round"))
    layer.add_rect(cx - 980, cy - 28, 1960, 56, Style(fill=mix_hex(bg, pal.accent, 0.20)))
    layer.add_circle(cx - 980, cy, 24, Style(fill=pal.accent))
    layer.add_circle(cx + 980, cy, 24, Style(fill=pal.accent))

    # Side authentication status modules
    for sx, lbl, val in ((-1, "IDENTITY", "VERIFIED"), (1, "CIPHER", "AES-256")):
        px = cx + sx * 1440
        layer.add_polygon(chamfered_rect_points(px - 280, cy - 220, 560, 440, 40), Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw * 0.8))
        layer.add_path(text_to_path_commands(lbl, px, cy - 80, size=38, bold=True), Style(fill=pal.muted))
        layer.add_path(text_to_path_commands(val, px, cy + 30, size=56, bold=True), Style(fill=pal.accent if sx < 0 else pal.primary))
    return scene


# 6. Next-Gen Firewall & Threat Defense Wall
def build_firewall_packet_filter(controls: DesignControls) -> Scene:
    scene, pal, bg = _make_scene(controls, "firewall_packet_filter", "tc_06_firewall_packet_filter", "Next-Gen Firewall & Packet Defense")
    w, h = scene.width, scene.height
    cx, cy = w / 2, h / 2
    sw = max(6.0, controls.stroke_width * 0.9)

    layer = scene.add_layer("Firewall Barrier")
    # Central vertical hexagonal shield barrier wall
    for row in range(7):
        hy = 380 + row * 370
        for col_dx in (-150, 150):
            layer.add_polygon(regular_polygon_points(cx + col_dx, hy, 165, 6), Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw * 0.85))
    layer.add_path(shield_commands(cx, cy, 520, 620), Style(fill=bg, stroke=pal.highlight, stroke_width=sw * 1.4))
    layer.add_path(text_to_path_commands("WAF", cx, cy + 8, size=110, bold=True), Style(fill=pal.primary))

    # Left side: Blocked threat vectors (accent/magenta)
    for i in range(6):
        ty = 520 + i * 390
        layer.add_line(260, ty, cx - 440, ty, Style(stroke=pal.accent, stroke_width=sw * 0.9, stroke_dasharray=[28, 18], stroke_linecap="round"))
        layer.add_polygon(diamond_points(cx - 440, ty, 44, 44), Style(fill=pal.accent))
        layer.add_circle(340, ty, 36, Style(fill=pal.surface, stroke=pal.accent, stroke_width=sw * 0.7))

    # Right side: Verified clean data streams (primary/cyan)
    for i in range(6):
        ty = 520 + i * 390
        layer.add_line(cx + 440, ty, w - 260, ty, Style(stroke=pal.primary, stroke_width=sw * 0.9, stroke_linecap="round"))
        layer.add_circle(w - 340, ty, 36, Style(fill=pal.primary, stroke=pal.highlight, stroke_width=sw * 0.5))
    return scene


# 7. Quantum Data Visualization Console
def build_quantum_data_matrix(controls: DesignControls) -> Scene:
    scene, pal, bg = _make_scene(controls, "quantum_data_matrix", "tc_07_quantum_data_matrix", "Telemetry & Data Visualization Console")
    w, h = scene.width, scene.height
    sw = max(6.0, controls.stroke_width * 0.75)

    layer = scene.add_layer("Telemetry Panels")
    # Top-left: Dual Waveform Oscilloscope
    layer.add_polygon(chamfered_rect_points(180, 180, 2240, 1180, 44), Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw))
    pts_a = [(280 + i * 110, 770 + 280 * math.sin(i * 0.55) * math.cos(i * 0.18)) for i in range(19)]
    pts_b = [(280 + i * 110, 770 + 220 * math.cos(i * 0.42)) for i in range(19)]
    layer.add_path(catmull_rom_to_cubic(pts_a, False, 0.55), Style(stroke=pal.primary, stroke_width=sw * 1.1, stroke_linecap="round"))
    layer.add_path(catmull_rom_to_cubic(pts_b, False, 0.55), Style(stroke=pal.accent, stroke_width=sw * 0.9, stroke_linecap="round"))

    # Top-right: Radar Sweep Display
    layer.add_polygon(chamfered_rect_points(2520, 180, 1300, 1180, 44), Style(fill=pal.surface, stroke=pal.secondary, stroke_width=sw))
    rcx, rcy = 3170, 770
    for rr in (140, 280, 420):
        layer.add_circle(rcx, rcy, rr, Style(stroke=mix_hex(bg, pal.primary, 0.35), stroke_width=4.0))
    layer.add_path(annular_sector_commands(rcx, rcy, 420, 0, -55, 10), Style(fill=mix_hex(bg, pal.primary, 0.35)))
    layer.add_line(rcx, rcy, rcx + 420 * math.cos(math.radians(-55)), rcy + 420 * math.sin(math.radians(-55)), Style(stroke=pal.highlight, stroke_width=sw))

    # Bottom-left: Spectrum Frequency Bars
    layer.add_polygon(chamfered_rect_points(180, 1460, 1780, 1360, 44), Style(fill=pal.surface, stroke=pal.secondary, stroke_width=sw))
    for i in range(16):
        bh = 220 + 780 * abs(math.sin(i * 0.45 + 0.5))
        bx = 290 + i * 98
        layer.add_rect(bx, 2660 - bh, 64, bh, Style(fill=pal.accent if bh > 800 else pal.primary), rx=10)

    # Bottom-right: 4 Radial Core Gauges
    layer.add_polygon(chamfered_rect_points(2060, 1460, 1760, 1360, 44), Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw))
    for idx, (gx, gy, pct, col) in enumerate(((2520, 1860, 0.82, pal.primary), (3360, 1860, 0.64, pal.accent), (2520, 2440, 0.91, pal.highlight), (3360, 2440, 0.74, pal.secondary))):
        layer.add_circle(gx, gy, 210, Style(stroke=mix_hex(bg, pal.primary, 0.25), stroke_width=24.0))
        layer.add_path(annular_sector_commands(gx, gy, 224, 194, -90, -90 + 360 * pct), Style(fill=col))
        layer.add_path(text_to_path_commands(f"{int(pct*100)}%", gx, gy + 6, size=62, bold=True), Style(fill=pal.highlight))
    return scene


# 8. Architectural PCB Circuit Board Pattern
def build_circuit_board_architectural(controls: DesignControls) -> Scene:
    scene, pal, bg = _make_scene(controls, "circuit_board_architectural", "tc_08_circuit_board_architectural", "Architectural PCB Circuit Board Topology")
    w, h = scene.width, scene.height
    clip_id = scene.add_clip_rect("clip_pcb", 0, 0, w, h)
    sw = max(6.0, controls.stroke_width * 0.75)

    layer = scene.add_layer("PCB Layout", clip_id=clip_id)
    # 3 IC packages + routed parallel bus traces
    ics = [(960, 960, 420), (2000, 1500, 560), (3040, 2040, 420)]
    for i in range(18):
        y = 220 + i * 150
        col = pal.primary if i % 3 == 0 else (pal.secondary if i % 3 == 1 else mix_hex(bg, pal.primary, 0.35))
        bend_x = 1200 + (i % 5) * 380
        dy = 140 if i % 2 == 0 else -140
        layer.add_polyline([(120, y), (bend_x, y), (bend_x + abs(dy), y + dy), (w - 120, y + dy)], Style(stroke=col, stroke_width=sw * 0.65, stroke_linecap="round", stroke_linejoin="round"))
        layer.add_circle(120, y, 18, Style(fill=bg, stroke=col, stroke_width=6.0))
        layer.add_circle(w - 120, y + dy, 18, Style(fill=bg, stroke=col, stroke_width=6.0))

    for ix, iy, sz in ics:
        layer.add_polygon(chamfered_rect_points(ix - sz / 2, iy - sz / 2, sz, sz, 36), Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw * 1.1))
        layer.add_rect(ix - sz * 0.32, iy - sz * 0.32, sz * 0.64, sz * 0.64, Style(fill=bg, stroke=pal.accent, stroke_width=sw * 0.55), rx=18)
        layer.add_circle(ix, iy, sz * 0.14, Style(fill=pal.primary))
    return scene


# 9. Satellite Communications & Orbital Relay
def build_satellite_comms_relay(controls: DesignControls) -> Scene:
    scene, pal, bg = _make_scene(controls, "satellite_comms_relay", "tc_09_satellite_comms_relay", "Orbital Satellite Communication Relay")
    w, h = scene.width, scene.height
    cx, cy = w / 2, h * 0.58
    sw = max(6.0, controls.stroke_width * 0.85)

    layer = scene.add_layer("Orbital Network")
    # Tilted orbital ellipses
    for rx, ry, col in ((1450, 520, pal.primary), (1180, 680, pal.secondary), (880, 880, mix_hex(bg, pal.primary, 0.3))):
        layer.add_ellipse(cx, cy, rx, ry, Style(stroke=col, stroke_width=sw * 0.6, stroke_dasharray=[24, 16]))

    # Planetary horizon sphere
    layer.add_circle(cx, cy, 480, Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw * 1.2))
    layer.add_ellipse(cx, cy, 220, 480, Style(stroke=pal.secondary, stroke_width=sw * 0.6))
    layer.add_line(cx - 480, cy, cx + 480, cy, Style(stroke=pal.secondary, stroke_width=sw * 0.6))

    # 3 Geometric Satellites with solar wings
    for sx, sy in ((cx - 1220, cy - 360), (cx, cy - 920), (cx + 1220, cy - 360)):
        layer.add_line(sx, sy, cx, cy, Style(stroke=pal.accent, stroke_width=sw * 0.5, stroke_dasharray=[14, 14]))
        layer.add_rect(sx - 230, sy - 46, 150, 92, Style(fill=pal.secondary, stroke=pal.highlight, stroke_width=5.0), rx=8)
        layer.add_rect(sx + 80, sy - 46, 150, 92, Style(fill=pal.secondary, stroke=pal.highlight, stroke_width=5.0), rx=8)
        layer.add_polygon(regular_polygon_points(sx, sy, 84, 6), Style(fill=pal.surface, stroke=pal.primary, stroke_width=sw * 0.9))
        layer.add_circle(sx, sy, 28, Style(fill=pal.accent))
    return scene


# 10. AI Neural Network & Inference Pipeline
def build_ai_neural_pipeline(controls: DesignControls) -> Scene:
    scene, pal, bg = _make_scene(controls, "ai_neural_pipeline", "tc_10_ai_neural_pipeline", "Neural Network & AI Inference Architecture")
    w, h = scene.width, scene.height
    sw = max(6.0, controls.stroke_width * 0.75)

    layer = scene.add_layer("Neural Graph")
    cols_spec = [
        (560, 4, pal.secondary, "INPUT"),
        (1460, 6, pal.primary, "ENCODE"),
        (2540, 6, pal.primary, "ATTEND"),
        (3440, 3, pal.accent, "OUTPUT"),
    ]
    nodes_by_col = []
    for lx, count, col, lbl in cols_spec:
        pts = []
        span = 1900
        y0 = (h - span) / 2
        for i in range(count):
            ny = h / 2 if count == 1 else y0 + span * i / (count - 1)
            pts.append((lx, ny))
        nodes_by_col.append((pts, col, lbl))

    # Draw smooth cubic Bézier synapses between adjacent layers
    for ci in range(len(nodes_by_col) - 1):
        pts_a, _, _ = nodes_by_col[ci]
        pts_b, _, _ = nodes_by_col[ci + 1]
        for ia, (x0, y0) in enumerate(pts_a):
            for ib, (x1, y1) in enumerate(pts_b):
                mid_x = (x0 + x1) / 2
                strong = (ia + ib) % 3 == 0
                scol = pal.primary if strong else mix_hex(bg, pal.secondary, 0.35)
                layer.add_path([("M", x0, y0), ("C", mid_x, y0, mid_x, y1, x1, y1)], Style(stroke=scol, stroke_width=sw * (0.55 if strong else 0.28)))

    # Draw neuron nodes & layer headers
    for pts, col, lbl in nodes_by_col:
        layer.add_path(text_to_path_commands(lbl, pts[0][0], 260, size=42, bold=True), Style(fill=pal.highlight))
        for nx, ny in pts:
            layer.add_circle(nx, ny, 76, Style(fill=pal.surface, stroke=col, stroke_width=sw * 0.95))
            layer.add_circle(nx, ny, 34, Style(fill=col))
    return scene


PRESETS = {
    "cyber_shield_core": {"builder": build_cyber_shield_core, "title": "Cybersecurity Shield & Circuit Network Core", "default_palette": "cyberpunk_neon", "default_width": 4000, "default_height": 3000, "description": "Precision cyber shield emblem with PCB circuit topology and telemetry rings."},
    "zero_trust_network": {"builder": build_zero_trust_network, "title": "Zero-Trust Mesh Network Topology", "default_palette": "cyberpunk_neon", "default_width": 4000, "default_height": 3000, "description": "Segmented zero-trust perimeter with 8 gateway nodes and policy core."},
    "microchip_processor_die": {"builder": build_microchip_processor_die, "title": "Multi-Core Silicon Processor Architecture", "default_palette": "cyberpunk_neon", "default_width": 4000, "default_height": 3000, "description": "Detailed 4-cluster silicon die with 52 package pins and L3 hub."},
    "cloud_server_cluster": {"builder": build_cloud_server_cluster, "title": "Cloud Infrastructure & Server Cluster", "default_palette": "ocean_blue", "default_width": 4000, "default_height": 3000, "description": "Geometric cloud canopy linked to 3 redundant datacenter blade racks."},
    "biometric_auth_scanner": {"builder": build_biometric_auth_scanner, "title": "Biometric Identity & Encryption Scanner", "default_palette": "cyberpunk_neon", "default_width": 4000, "default_height": 3000, "description": "Concentric geometric biometric scanner with laser bar and status panels."},
    "firewall_packet_filter": {"builder": build_firewall_packet_filter, "title": "Next-Gen Firewall & Packet Defense", "default_palette": "cyberpunk_neon", "default_width": 4000, "default_height": 3000, "description": "Hexagonal WAF barrier deflecting threats while passing clean streams."},
    "quantum_data_matrix": {"builder": build_quantum_data_matrix, "title": "Telemetry & Data Visualization Console", "default_palette": "cyberpunk_neon", "default_width": 4000, "default_height": 3000, "description": "Multi-panel dark telemetry wall with oscilloscopes, radar, and gauges."},
    "circuit_board_architectural": {"builder": build_circuit_board_architectural, "title": "Architectural PCB Circuit Board Topology", "default_palette": "emerald_cream", "default_width": 4000, "default_height": 3000, "description": "Full-bleed 45-degree routed motherboard traces and IC packages."},
    "satellite_comms_relay": {"builder": build_satellite_comms_relay, "title": "Orbital Satellite Communication Relay", "default_palette": "ocean_blue", "default_width": 4000, "default_height": 3000, "description": "Orbital communication network with 3 solar-wing relay satellites."},
    "ai_neural_pipeline": {"builder": build_ai_neural_pipeline, "title": "Neural Network & AI Inference Architecture", "default_palette": "cyberpunk_neon", "default_width": 4000, "default_height": 3000, "description": "4-stage neural graph with smooth cubic Bézier weighted synapses."},
}
