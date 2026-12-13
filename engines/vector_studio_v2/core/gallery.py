"""Offline local HTML gallery generator (zero frameworks, zero external CDNs)."""

from __future__ import annotations

import html
import json
import os
from pathlib import Path
from typing import Any


def _badge(status: str) -> str:
    s = str(status).upper()
    if s in ("PASS", "APPROVED", "VERIFIED"):
        cls = "ok"
    elif s in ("WARN", "UNVERIFIED", "PENDING_HUMAN_REVIEW", "SKIPPED"):
        cls = "warn"
    else:
        cls = "fail"
    return f'<span class="badge {cls}">{html.escape(str(status))}</span>'


def build_offline_gallery(root_dir: str | Path) -> Path:
    """Scan output/reports/*.json and build gallery/index.html."""
    root = Path(root_dir).resolve()
    reports_dir = root / "output" / "reports"
    gallery_dir = root / "gallery"
    gallery_dir.mkdir(parents=True, exist_ok=True)

    cards_html: list[str] = []
    report_files = sorted(reports_dir.glob("*_report.json")) if reports_dir.is_dir() else []

    for rpt_path in report_files:
        try:
            rpt: dict[str, Any] = json.loads(rpt_path.read_text(encoding="utf-8"))
        except Exception:
            continue

        stem = rpt_path.stem.replace("_report", "")
        title = rpt.get("design_title", stem)
        collection = rpt.get("collection", "unknown")
        preset = rpt.get("preset", "custom")
        statuses = rpt.get("statuses", {})
        prov = rpt.get("provenance") or {}
        review_status = prov.get("human_review_status", "pending_human_review")
        elig_status = prov.get("marketplace_eligibility_status", "unverified")

        # Locate preview image relative to gallery/index.html
        preview_candidates = [
            root / "output" / "previews" / f"{stem}.jpg",
            root / "output" / "png" / f"{stem}_full.png",
            root / "output" / "png" / f"{stem}.png",
        ]
        img_rel = ""
        for cand in preview_candidates:
            if cand.is_file():
                img_rel = os.path.relpath(cand, gallery_dir)
                break

        tiled_path = root / "output" / "png" / f"{stem}_3x3_tile.png"
        tiled_html = ""
        if tiled_path.is_file():
            t_rel = os.path.relpath(tiled_path, gallery_dir)
            tiled_html = (
                f'<div class="tile-wrap"><div class="sublabel">3×3 Seamless Tile Preview</div>'
                f'<img src="{html.escape(t_rel)}" alt="3x3 tile" loading="lazy"></div>'
            )

        svg_rel = os.path.relpath(root / "output" / "masters" / f"{stem}.svg", gallery_dir)
        eps_rel = os.path.relpath(root / "output" / "eps" / f"{stem}.eps", gallery_dir)
        rpt_rel = os.path.relpath(rpt_path, gallery_dir)

        status_rows = "".join(
            f"<tr><td>{html.escape(k.replace('_', ' '))}</td><td>{_badge(v)}</td></tr>"
            for k, v in statuses.items()
        )
        seamless_st = rpt.get("seamless_continuity", {}).get("status", "NOT_APPLICABLE")
        if seamless_st != "NOT_APPLICABLE":
            status_rows += f"<tr><td>seamless edge continuity</td><td>{_badge(seamless_st)}</td></tr>"

        cards_html.append(f"""
        <article class="card" data-collection="{html.escape(collection)}">
          <div class="preview">
            {f'<img src="{html.escape(img_rel)}" alt="{html.escape(title)}" loading="lazy">' if img_rel else '<div class="no-img">No preview</div>'}
          </div>
          <div class="body">
            <div class="meta-top">
              <span class="tag">{html.escape(collection)}</span>
              <span class="tag muted">{html.escape(preset)}</span>
            </div>
            <h2>{html.escape(title)}</h2>
            <table class="status-table">{status_rows}</table>
            <div class="prov">
              <div><strong>Human Review:</strong> {_badge(review_status)}</div>
              <div><strong>Marketplace Eligibility:</strong> <span class="small">{html.escape(elig_status)}</span></div>
            </div>
            {tiled_html}
            <div class="links">
              <a href="{html.escape(svg_rel)}">SVG Master</a>
              <a href="{html.escape(eps_rel)}">EPS Vector</a>
              <a href="{html.escape(rpt_rel)}">JSON Report</a>
            </div>
          </div>
        </article>
        """)

    # Contact sheet banner if present
    cs_path = root / "output" / "previews" / "contact_sheet_all.png"
    cs_html = ""
    if cs_path.is_file():
        cs_rel = os.path.relpath(cs_path, gallery_dir)
        cs_html = f"""
        <section class="sheet-section">
          <h2>Combined Development Contact Sheet</h2>
          <img class="sheet-img" src="{html.escape(cs_rel)}" alt="Combined Contact Sheet">
        </section>
        """

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>RAZ Vector Studio — Offline Gallery</title>
  <style>
    :root {{
      --bg: #0c0f14; --panel: #141923; --border: #232c3d;
      --text: #edf2f7; --muted: #8b9bb4; --accent: #2cc5c0;
      --ok: #1f8a5b; --warn: #b7791f; --fail: #c53030;
    }}
    * {{ box-sizing: border-box; }}
    body {{ margin: 0; font-family: system-ui, -apple-system, 'DejaVu Sans', sans-serif; background: var(--bg); color: var(--text); padding: 24px; }}
    header {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; border-bottom: 1px solid var(--border); padding-bottom: 16px; margin-bottom: 24px; }}
    header h1 {{ margin: 0; font-size: 1.6rem; letter-spacing: 0.03em; }}
    header p {{ margin: 4px 0 0; color: var(--muted); font-size: 0.92rem; }}
    .filters {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 20px; }}
    .filters button {{ background: var(--panel); color: var(--text); border: 1px solid var(--border); padding: 6px 14px; border-radius: 6px; cursor: pointer; font-size: 0.85rem; }}
    .filters button.active {{ border-color: var(--accent); color: var(--accent); }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(380px, 1fr)); gap: 20px; }}
    .card {{ background: var(--panel); border: 1px solid var(--border); border-radius: 10px; overflow: hidden; display: flex; flex-direction: column; }}
    .preview {{ background: #07090d; aspect-ratio: 4 / 3; display: flex; align-items: center; justify-content: center; overflow: hidden; }}
    .preview img {{ width: 100%; height: 100%; object-fit: contain; }}
    .body {{ padding: 16px; display: flex; flex-direction: column; gap: 10px; }}
    .meta-top {{ display: flex; gap: 6px; }}
    .tag {{ background: #1c2536; color: var(--accent); padding: 2px 8px; border-radius: 4px; font-size: 0.75rem; text-transform: uppercase; }}
    .tag.muted {{ color: var(--muted); }}
    h2 {{ margin: 0; font-size: 1.1rem; }}
    .status-table {{ width: 100%; border-collapse: collapse; font-size: 0.82rem; }}
    .status-table td {{ padding: 4px 0; border-bottom: 1px solid #1d2433; }}
    .status-table td:last-child {{ text-align: right; }}
    .badge {{ display: inline-block; padding: 2px 7px; border-radius: 4px; font-size: 0.72rem; font-weight: 600; }}
    .badge.ok {{ background: rgba(31,138,91,0.22); color: #68d391; }}
    .badge.warn {{ background: rgba(183,121,31,0.22); color: #f6ad55; }}
    .badge.fail {{ background: rgba(197,48,48,0.22); color: #fc8181; }}
    .prov {{ font-size: 0.8rem; color: var(--muted); display: flex; flex-direction: column; gap: 4px; }}
    .tile-wrap img {{ width: 100%; border-radius: 6px; border: 1px solid var(--border); margin-top: 4px; }}
    .sublabel {{ font-size: 0.78rem; color: var(--muted); }}
    .links {{ display: flex; gap: 10px; margin-top: 6px; }}
    .links a {{ color: var(--accent); text-decoration: none; font-size: 0.82rem; border: 1px solid var(--border); padding: 4px 10px; border-radius: 5px; }}
    .links a:hover {{ border-color: var(--accent); }}
    .sheet-section {{ margin-top: 32px; background: var(--panel); border: 1px solid var(--border); border-radius: 10px; padding: 16px; }}
    .sheet-img {{ width: 100%; max-width: 1400px; display: block; margin-top: 12px; border-radius: 6px; }}
  </style>
</head>
<body>
  <header>
    <div>
      <h1>RAZ VECTOR STUDIO — OFFLINE GALLERY</h1>
      <p>Local-first procedural vector artwork, validation reports, and human approval tracking ({len(cards_html)} designs)</p>
    </div>
  </header>
  <div class="filters">
    <button class="active" onclick="filterCol('all', this)">All ({len(cards_html)})</button>
    <button onclick="filterCol('business_finance', this)">Business &amp; Finance</button>
    <button onclick="filterCol('technology_cybersecurity', this)">Tech &amp; Cyber</button>
    <button onclick="filterCol('abstract_backgrounds', this)">Abstract</button>
    <button onclick="filterCol('decorative_patterns', this)">Decorative &amp; Seamless</button>
    <button onclick="filterCol('fantasy_scifi_hud', this)">Fantasy &amp; Sci-Fi HUD</button>
  </div>
  <main class="grid">
    {''.join(cards_html) if cards_html else '<p>No generated designs found yet. Run <code>python3 raz_vector.py generate ...</code></p>'}
  </main>
  {cs_html}
  <script>
    function filterCol(col, btn) {{
      document.querySelectorAll('.filters button').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      document.querySelectorAll('.card').forEach(c => {{
        c.style.display = (col === 'all' || c.dataset.collection === col) ? 'flex' : 'none';
      }});
    }}
  </script>
</body>
</html>
"""
    index_path = gallery_dir / "index.html"
    index_path.write_text(page, encoding="utf-8")
    return index_path
