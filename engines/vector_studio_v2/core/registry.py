"""Collection and preset registry (loads collections/*/designs.py without shadowing stdlib collections)."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent

COLLECTION_META: dict[str, dict[str, Any]] = {
    "business_finance": {
        "aliases": ["business", "finance", "bf"],
        "display_name": "Business & Finance",
        "pack_name": "RAZ Business & Finance Vector Pack Vol. 01",
        "target_designs": 10,
    },
    "technology_cybersecurity": {
        "aliases": ["technology", "tech", "cyber", "cybersecurity", "tc"],
        "display_name": "Technology & Cybersecurity",
        "pack_name": "RAZ Technology & Cybersecurity Vector Pack Vol. 01",
        "target_designs": 10,
    },
    "abstract_backgrounds": {
        "aliases": ["abstract", "backgrounds", "ab"],
        "display_name": "Abstract Backgrounds",
        "pack_name": "RAZ Abstract Backgrounds Vol. 01",
        "target_designs": 10,
    },
    "decorative_patterns": {
        "aliases": ["decorative", "patterns", "seamless", "dp"],
        "display_name": "Decorative & Seamless Patterns",
        "pack_name": "RAZ Decorative & Seamless Patterns Vol. 01",
        "target_designs": 10,
    },
    "fantasy_scifi_hud": {
        "aliases": ["fantasy", "scifi", "hud", "fs"],
        "display_name": "Fantasy & Sci-Fi HUD",
        "pack_name": "RAZ Fantasy & Sci-Fi HUD Elements Vol. 01",
        "target_designs": 10,
    },
}

_LOADED_PRESETS: dict[str, dict[str, Any]] | None = None


def resolve_collection_name(name: str) -> str:
    key = name.strip().lower()
    if key in COLLECTION_META:
        return key
    for canonical, meta in COLLECTION_META.items():
        if key in meta["aliases"]:
            return canonical
    raise KeyError(f"Unknown collection {name!r}. Available: {', '.join(COLLECTION_META.keys())}")


def _load_designs_module(canonical_name: str):
    designs_path = ROOT_DIR / "collections" / canonical_name / "designs.py"
    spec = importlib.util.spec_from_file_location(f"raz_col_{canonical_name}", designs_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Failed to load collection module: {designs_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def get_all_presets() -> dict[str, dict[str, Any]]:
    global _LOADED_PRESETS
    if _LOADED_PRESETS is None:
        _LOADED_PRESETS = {}
        for canonical in COLLECTION_META:
            mod = _load_designs_module(canonical)
            _LOADED_PRESETS[canonical] = dict(getattr(mod, "PRESETS", {}))
    return _LOADED_PRESETS


def get_preset(collection: str, preset: str) -> tuple[str, dict[str, Any]]:
    canonical = resolve_collection_name(collection)
    presets = get_all_presets()[canonical]
    if preset not in presets:
        raise KeyError(
            f"Unknown preset {preset!r} in {canonical}. Available: {', '.join(presets.keys())}"
        )
    return canonical, presets[preset]
