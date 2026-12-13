"""Explicit Production Output Profiles (A–F) for RAZ Vector Studio V2."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class OutputProfile:
    id: str
    code: str
    name: str
    description: str
    formats: tuple[str, ...]
    allow_native_gradients: bool
    allow_transparency: bool
    require_pure_vector_eps: bool
    unity_manifest: bool
    qa_checks: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


PROFILES: dict[str, OutputProfile] = {
    "stock_pure_vector": OutputProfile(
        id="stock_pure_vector",
        code="A",
        name="Profile A — Stock Pure Vector",
        description="Editable SVG + pure-vector EPS Level 2 (documented vector-band gradient approximations, zero raster), Ghostscript QA, provenance & eligibility report.",
        formats=("json", "svg", "eps", "png_full", "png_transparent", "jpg"),
        allow_native_gradients=True,
        allow_transparency=False,
        require_pure_vector_eps=True,
        unity_manifest=False,
        qa_checks=("eps_syntax", "ghostscript", "vector_integrity", "svg_eps_consistency", "visual_qa", "provenance"),
    ),
    "premium_vector": OutputProfile(
        id="premium_vector",
        code="B",
        name="Profile B — Premium Vector",
        description="Advanced SVG 1.1 with native multi-stop linear/radial gradients, layered 2D lighting/shading, editable JSON source, and high-res PNG previews.",
        formats=("json", "svg", "png_full", "png_transparent", "jpg"),
        allow_native_gradients=True,
        allow_transparency=True,
        require_pure_vector_eps=False,
        unity_manifest=False,
        qa_checks=("vector_integrity", "visual_qa", "contrast_audit", "provenance"),
    ),
    "game_ui": OutputProfile(
        id="game_ui",
        code="C",
        name="Profile C — Game UI",
        description="Transparent PNG sprites with padding, 9-slice border definitions, consistent design tokens, uGUI/UI Toolkit USS export, and Unity importer manifest.",
        formats=("json", "svg", "png_transparent", "png_full", "unity_manifest", "uss"),
        allow_native_gradients=True,
        allow_transparency=True,
        require_pure_vector_eps=False,
        unity_manifest=True,
        qa_checks=("sprite_padding", "contrast_audit", "visual_qa", "provenance"),
    ),
    "game_textures": OutputProfile(
        id="game_textures",
        code="D",
        name="Profile D — Game Textures",
        description="Seamless procedural albedo, height map, mathematically derived Sobel normal map, derived roughness map, and packed channel masks (explicitly disclosed as procedural, not physically measured).",
        formats=("albedo_png", "height_png", "normal_png", "roughness_png", "mask_packed_png", "unity_manifest"),
        allow_native_gradients=False,
        allow_transparency=False,
        require_pure_vector_eps=False,
        unity_manifest=True,
        qa_checks=("seamless_continuity", "visual_qa", "provenance"),
    ),
    "game_vfx": OutputProfile(
        id="game_vfx",
        code="E",
        name="Profile E — Game VFX",
        description="Transparent/emissive VFX sprites, rune/dissolve/distortion masks, and NxM flipbook sprite sheets with frame-layout metadata for Unity URP.",
        formats=("json", "svg", "png_transparent", "emission_png", "flipbook_png", "unity_manifest"),
        allow_native_gradients=True,
        allow_transparency=True,
        require_pure_vector_eps=False,
        unity_manifest=True,
        qa_checks=("sprite_padding", "visual_qa", "provenance"),
    ),
    "motion_graphics": OutputProfile(
        id="motion_graphics",
        code="F",
        name="Profile F — Motion Graphics",
        description="Keyframe & easing curve procedural animations, loopable PNG image sequences, and FFmpeg 1080p MP4/WebM assembly (Python+Cairo+FFmpeg default, optional EffectCraft).",
        formats=("frames_png", "mp4_1080p", "flipbook_png", "manifest_json"),
        allow_native_gradients=True,
        allow_transparency=True,
        require_pure_vector_eps=False,
        unity_manifest=False,
        qa_checks=("frame_continuity", "visual_qa", "provenance"),
    ),
}


def get_profile(profile_id: str) -> OutputProfile:
    key = profile_id.strip().lower()
    if key not in PROFILES:
        raise KeyError(f"Unknown profile {profile_id!r}. Available: {list(PROFILES)}")
    return PROFILES[key]


def list_profiles() -> list[dict[str, Any]]:
    return [p.to_dict() for p in PROFILES.values()]
