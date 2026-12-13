"""Provenance record for transparent authorship and marketplace eligibility."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any

from core import __version__


@dataclass
class ProvenanceRecord:
    design_id: str
    title: str
    collection: str
    preset: str
    creation_method: str = "procedural_vector_engine_development_sample"
    design_parameters: dict[str, Any] = field(default_factory=dict)
    generator_version: str = f"RAZ Vector Studio {__version__}"
    artist_modifications: list[str] = field(default_factory=list)
    creation_date: str = field(
        default_factory=lambda: datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    )
    source_dependencies: list[str] = field(
        default_factory=lambda: [
            "Python standard library",
            "RAZ Vector Studio canonical scene graph",
        ]
    )
    human_review_status: str = "pending_human_review"
    marketplace_eligibility_status: str = "internal_development_sample_not_cleared_for_stock_submission"
    eligibility_notes: str = (
        "Generated as an internal development demonstration. Stock marketplaces such as "
        "Shutterstock prohibit AI-generated contributor artwork; human artistic direction, "
        "manual review, and independent marketplace policy verification are required before submission."
    )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ProvenanceRecord":
        valid = {k: v for k, v in data.items() if k in cls.__dataclass_fields__}
        return cls(**valid)
