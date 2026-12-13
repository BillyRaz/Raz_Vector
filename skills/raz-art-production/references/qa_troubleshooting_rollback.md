# Quality Gates, Troubleshooting & Stable Fallback

## Quality Gates
1. **Technical QA (`core/validator.py`):** EPS Level 2 syntax, Ghostscript rendering, pure-vector geometry, `bbox_within_declared`, SVG↔EPS visual consistency, seamless continuity.
2. **Visual QA (`core/visual_qa.py`):** Dynamic luminance range (`p95-p05`), edge density balance, sprite outer-border padding check, seamless border difference. Always follow with direct visual inspection of rendered contact sheets!
3. **Stencil QA (`core/stencil_qa.py`):** 8-connected foreground component count (1-piece bridged check) + duplicate vector contour audit.

## Troubleshooting
- **Ghostscript bbox overflow:** Clip artwork to artboard via `scene.add_clip_rect("clip_bounds", 0, 0, w, h)` and assign `clip_id` to layers.
- **Low contrast warning in Visual QA:** Run `core.color_system.ensure_contrast(fg, bg, min_ratio=4.5)` or add rim lighting (`LightingRig.rim_strength`).
- **Steam Deck storage caution:** Never duplicate `output/`, `output_vol2/`, `releases/`, or `runtime/bin/`; symlink `runtime/` read-only.

## Stable Fallback & Recovery
- Stable V1 lives untouched at `engines/vector_studio_v1`.
- Independent verified source checkpoint lives at `engines/vector_studio_v1` (`sha256sum -c CHECKSUMS.sha256`).
- Experimental V2 (`engines/vector_studio_v2`) can be removed cleanly without affecting V1.
