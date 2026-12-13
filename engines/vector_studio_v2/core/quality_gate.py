"""Permanent Dual-Axis Commercial Quality Gate & Sample-Gate Lock (Section 8 & 9).

Enforces two non-negotiable studio rules in code (not just docs):
1. Technical Quality and Artistic Quality are tracked separately.
   - An asset's `artistic_status` defaults to `PENDING_HUMAN_REVIEW`.
   - A failed artistic review ALWAYS overrides a successful technical QA result.
   - Automated metrics NEVER grant artistic approval.
2. Hard Sample-Gate Production Lock:
   - Any batch run > 24 designs MUST check `require_sample_gate_approval(...)`.
   - Without an explicit studio-owner approval record (`SAMPLE_GATE_APPROVED.json`),
     full production refuses to execute.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class TechnicalGateResult:
    status: str  # PASS | WARN | FAIL
    artboard_mp: float
    actual_artwork_mp: float
    zero_raster: bool
    vector_object_count: int
    svg_vs_eps_mae: float
    issues: list[str] = field(default_factory=list)


@dataclass
class ArtisticGateRecord:
    status: str = "PENDING_HUMAN_REVIEW"  # PENDING_HUMAN_REVIEW | APPROVED | REJECTED
    reviewer: str = "unassigned"
    notes: str = "Awaiting studio-owner visual inspection of sample contact sheet."
    criteria_checklist: dict[str, str] = field(
        default_factory=lambda: {
            "subject_clarity": "PENDING",
            "commercial_usefulness": "PENDING",
            "composition": "PENDING",
            "material_quality": "PENDING",
            "visual_sophistication": "PENDING",
            "color_harmony": "PENDING",
            "distinctiveness": "PENDING",
        }
    )


@dataclass
class DualAxisAssetEvaluation:
    asset_id: str
    intended_commercial_use: str
    technical: TechnicalGateResult
    artistic: ArtisticGateRecord = field(default_factory=ArtisticGateRecord)

    @property
    def combined_status(self) -> str:
        # Artistic failure ALWAYS overrides technical PASS
        if self.artistic.status == "REJECTED":
            return "REJECTED_ARTISTIC"
        if self.technical.status == "FAIL":
            return "FAILED_TECHNICAL"
        if self.artistic.status != "APPROVED":
            return "PENDING_ARTISTIC_ACCEPTANCE"
        return "ACCEPTED_FOR_RELEASE"

    def to_dict(self) -> dict[str, Any]:
        return {
            "asset_id": self.asset_id,
            "intended_commercial_use": self.intended_commercial_use,
            "combined_status": self.combined_status,
            "technical": asdict(self.technical),
            "artistic": asdict(self.artistic),
        }


def evaluate_technical_from_export(export_diag: dict[str, Any], min_objects: int = 25) -> TechnicalGateResult:
    """Evaluate technical quality from `export_for_marketplace_profiles` output."""
    issues: list[str] = []
    bb = export_diag["eps_bbox_diagnostics"]
    ab_mp = float(export_diag["artboard_megapixels"])
    act_mp = float(bb["actual_artwork_megapixels"])
    zero_r = bool(export_diag["zero_embedded_raster"])
    obj_cnt = int(export_diag["vector_object_count"])
    mae = float(export_diag["svg_vs_eps_comparison"]["mean_abs_error"])

    if not bb["gs_valid"]:
        issues.append(f"Ghostscript validation failed: {bb.get('gs_error', '')}")
    if not zero_r:
        issues.append("Embedded raster content detected in vector EPS")
    if ab_mp < 15.0:
        issues.append(f"Artboard area {ab_mp} MP is below Adobe Stock 15 MP minimum")
    if not (4.0 <= act_mp <= 25.0):
        issues.append(f"Actual artwork bbox {act_mp} MP outside Shutterstock 4-25 MP range")
    if obj_cnt < min_objects:
        issues.append(f"Low vector complexity ({obj_cnt} objects < {min_objects} minimum)")
    if mae > 0.08:
        issues.append(f"SVG vs EPS visual divergence high (MAE={mae})")

    status = "FAIL" if issues else ("WARN" if mae > 0.04 else "PASS")
    return TechnicalGateResult(
        status=status,
        artboard_mp=ab_mp,
        actual_artwork_mp=act_mp,
        zero_raster=zero_r,
        vector_object_count=obj_cnt,
        svg_vs_eps_mae=mae,
        issues=issues,
    )


def require_sample_gate_approval(volume_root: str | Path, requested_count: int) -> None:
    """Hard production gate: block batch production > 24 assets until studio owner signs off."""
    if requested_count <= 24:
        return
    approval_file = Path(volume_root) / "SAMPLE_GATE_APPROVED.json"
    if not approval_file.is_file():
        raise PermissionError(
            f"PRODUCTION LOCKED: Cannot generate {requested_count} assets before studio-owner "
            f"artistic acceptance of the 24-asset sample gate. Missing {approval_file}."
        )
    data = json.loads(approval_file.read_text(encoding="utf-8"))
    if not (data.get("approved") is True and data.get("approved_by") == "studio_owner"):
        raise PermissionError(
            f"PRODUCTION LOCKED: {approval_file} does not contain valid studio_owner approval."
        )
