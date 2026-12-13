"""Versioned integration bridge to RAZ Vector Studio V2.

Reuses V2's canonical Scene, Gradient, 2D Lighting, Material, Color System,
Composition, Geometry, and SVG Exporter APIs WITHOUT duplicating V2 or
modifying Stable V1. Records an independently verifiable SHA-256 baseline
of consumed V2 modules.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any

GAME_ENGINE_VERSION = "1.1.0"
V2_INTEGRATION_CONTRACT_VERSION = "1.0.0"

# Resolve sibling engines inside this repository unless the operator overrides.
_ENGINE_ROOT = Path(__file__).resolve().parent.parent          # engines/game_art_studio
_ENGINES_ROOT = _ENGINE_ROOT.parent                            # engines/
V2_ROOT = Path(os.environ.get("RAZ_VECTOR_V2_ROOT", _ENGINES_ROOT / "vector_studio_v2")).resolve()
V1_ROOT = Path(os.environ.get("RAZ_VECTOR_V1_ROOT", _ENGINES_ROOT / "vector_studio_v1")).resolve()
V1_CHECKPOINT_ROOT = Path(
    os.environ.get("RAZ_VECTOR_V1_CHECKPOINT", str(V1_ROOT))
).resolve()

REQUIRED_V2_MODULES = [
    "core/scene.py",
    "core/style.py",
    "core/color.py",
    "core/color_system.py",
    "core/gradients.py",
    "core/lighting.py",
    "core/materials.py",
    "core/composition.py",
    "core/transform.py",
    "exporters/svg.py",
    "geometry/primitives.py",
    "geometry/curves.py",
]


def ensure_v2_on_path() -> Path:
    """Ensure V2 root is importable without polluting Stable V1."""
    if not V2_ROOT.is_dir():
        raise RuntimeError(f"RAZ Vector Studio V2 not found at {V2_ROOT}")
    v2_str = str(V2_ROOT)
    if v2_str not in sys.path:
        sys.path.insert(0, v2_str)
    return V2_ROOT


def compute_v2_baseline() -> dict[str, Any]:
    """Compute SHA-256 hashes of all consumed V2 modules for rollback/drift detection."""
    hashes: dict[str, str] = {}
    missing: list[str] = []
    for rel in REQUIRED_V2_MODULES:
        p = V2_ROOT / rel
        if p.is_file():
            hashes[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
        else:
            missing.append(rel)
    return {
        "game_engine_version": GAME_ENGINE_VERSION,
        "v2_contract_version": V2_INTEGRATION_CONTRACT_VERSION,
        "v2_root": str(V2_ROOT),
        "v1_root": str(V1_ROOT),
        "v1_checkpoint_exists": V1_CHECKPOINT_ROOT.is_dir(),
        "missing_modules": missing,
        "module_sha256": hashes,
        "status": "OK" if not missing else "BROKEN",
    }


def save_v2_baseline(out_path: str | Path) -> Path:
    """Persist the V2 integration baseline manifest."""
    p = Path(out_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(compute_v2_baseline(), indent=2), encoding="utf-8")
    return p


def verify_v2_baseline(baseline_path: str | Path) -> dict[str, Any]:
    """Verify current V2 modules match the recorded baseline."""
    p = Path(baseline_path)
    if not p.is_file():
        return {"status": "NO_BASELINE", "drifted": []}
    recorded = json.loads(p.read_text(encoding="utf-8"))
    current = compute_v2_baseline()
    drifted = []
    for rel, old_hash in recorded.get("module_sha256", {}).items():
        if current["module_sha256"].get(rel) != old_hash:
            drifted.append(rel)
    return {
        "status": "OK" if (not drifted and not current["missing_modules"]) else "DRIFT",
        "drifted": drifted,
        "missing": current["missing_modules"],
    }


# Mount V2 and re-export curated APIs
ensure_v2_on_path()

from core.scene import ClipPathDef, Group, PathNode, Scene as _V2Scene  # noqa: E402


def PathCmd(op: str, coords: tuple[float, ...] | list[float] = ()) -> tuple[Any, ...]:
    """Construct a V2-compatible path command tuple, e.g. ('M', x, y) or ('Z',)."""
    return (op, *coords)


class Scene(_V2Scene):
    """Thin game-studio subclass of V2 Scene adding layer lookup convenience."""

    def get_layer(self, name: str) -> Group:
        for g in self.layers:
            if g.name == name:
                return g
        return self.add_layer(name)

from core.style import Style  # noqa: E402
from core.transform import Transform  # noqa: E402
from core.color import Color  # noqa: E402
from core.color_system import (  # noqa: E402
    PalettePreset,
    contrast_ratio,
    derive_tone_ramp,
    ensure_contrast,
    generate_harmony,
    mix_hex,
    validate_ui_contrast,
)
from core.gradients import (  # noqa: E402
    GradientDef,
    GradientStop,
    LinearGradientDef,
    RadialGradientDef,
    linear_from_angle,
    metallic_copper_gradient,
    metallic_gold_gradient,
    metallic_silver_gradient,
    soft_radial_glow,
)
from core.lighting import (  # noqa: E402
    LightingRig,
    add_bevel_and_rim,
    add_contact_shadow,
    add_drop_shadow,
    add_inner_edge_shading,
    add_specular_glint,
)
from core.materials import MATERIAL_PRESETS, get_material  # noqa: E402
from core.composition import CompositionGrid  # noqa: E402
from exporters.svg import export_svg  # noqa: E402

__all__ = [
    "GAME_ENGINE_VERSION",
    "V2_INTEGRATION_CONTRACT_VERSION",
    "V2_ROOT",
    "V1_ROOT",
    "V1_CHECKPOINT_ROOT",
    "compute_v2_baseline",
    "save_v2_baseline",
    "verify_v2_baseline",
    "Scene",
    "Group",
    "PathCmd",
    "PathNode",
    "ClipPathDef",
    "Style",
    "Transform",
    "Color",
    "PalettePreset",
    "contrast_ratio",
    "derive_tone_ramp",
    "ensure_contrast",
    "generate_harmony",
    "mix_hex",
    "validate_ui_contrast",
    "GradientDef",
    "GradientStop",
    "LinearGradientDef",
    "RadialGradientDef",
    "linear_from_angle",
    "metallic_gold_gradient",
    "metallic_silver_gradient",
    "metallic_copper_gradient",
    "soft_radial_glow",
    "LightingRig",
    "add_drop_shadow",
    "add_contact_shadow",
    "add_bevel_and_rim",
    "add_specular_glint",
    "add_inner_edge_shading",
    "MATERIAL_PRESETS",
    "get_material",
    "CompositionGrid",
    "export_svg",
]
