"""Python automation layer for VectorCraft's Rust engine (vectorcraft-cli & control protocol).

Uses the precompiled `vectorcraft-cli` binary (v0.24.1) from the AppImage without
rebuilding the Rust workspace on Steam Deck. Supports:
- Headless batch document creation, geometry manipulation, and multi-format export
  via `vectorcraft-cli run --commands -` (JSON-lines batch protocol).
- Live GUI control over localhost TCP (`vectorcraft --control <port>`).
- Batch SVG -> VectorCraft native (.vectorcraft, .svg, .eps Level 2, .png, .jpg) pipeline.
"""

from __future__ import annotations

import json
import socket
import subprocess
from pathlib import Path
from typing import Any, Sequence

from core.vectorcraft import ensure_vectorcraft_cli


class VectorCraftBatch:
    """Builds and executes a headless batch of VectorCraft engine commands."""

    def __init__(self, input_file: str | Path | None = None) -> None:
        self.input_file = Path(input_file) if input_file else None
        self.steps: list[dict[str, Any]] = []

    def cmd(self, command_id: str, params: dict[str, Any] | None = None) -> "VectorCraftBatch":
        self.steps.append({"command": command_id, "params": params or {}})
        return self

    # --- Document & layer helpers ---

    def new_document(
        self,
        name: str,
        width: float = 4000.0,
        height: float = 3000.0,
        units: str = "Points",
        color_mode: str = "rgb",
        background: str = "transparent",
    ) -> "VectorCraftBatch":
        return self.cmd(
            "file.new",
            {
                "name": name,
                "width": float(width),
                "height": float(height),
                "units": units,
                "colorMode": color_mode,
                "backgroundContents": background,
            },
        )

    def new_layer(self, name: str) -> "VectorCraftBatch":
        return self.cmd("layer.new", {"name": name})

    # --- Geometry manipulation helpers ---

    def add_rectangle(
        self,
        x: float,
        y: float,
        width: float,
        height: float,
        corner_radius: float = 0.0,
    ) -> "VectorCraftBatch":
        params: dict[str, Any] = {
            "x": float(x),
            "y": float(y),
            "width": float(width),
            "height": float(height),
        }
        if corner_radius > 0:
            params["radius"] = float(corner_radius)
        return self.cmd("shape.rectangle", params)

    def add_ellipse(self, cx: float, cy: float, rx: float, ry: float | None = None) -> "VectorCraftBatch":
        ry_val = rx if ry is None else ry
        return self.cmd(
            "shape.ellipse",
            {
                "x": float(cx - rx),
                "y": float(cy - ry_val),
                "width": float(rx * 2.0),
                "height": float(ry_val * 2.0),
            },
        )

    def add_polygon(self, cx: float, cy: float, radius: float, sides: int = 6) -> "VectorCraftBatch":
        return self.cmd(
            "shape.polygon",
            {"cx": float(cx), "cy": float(cy), "radius": float(radius), "sides": int(sides)},
        )

    def add_star(
        self,
        cx: float,
        cy: float,
        outer_radius: float,
        inner_radius: float,
        points: int = 5,
    ) -> "VectorCraftBatch":
        return self.cmd(
            "shape.star",
            {
                "cx": float(cx),
                "cy": float(cy),
                "radius1": float(outer_radius),
                "radius2": float(inner_radius),
                "points": int(points),
            },
        )

    def add_line(self, x1: float, y1: float, x2: float, y2: float) -> "VectorCraftBatch":
        return self.cmd(
            "shape.line",
            {"x1": float(x1), "y1": float(y1), "x2": float(x2), "y2": float(y2)},
        )

    def set_fill(self, hex_color: str) -> "VectorCraftBatch":
        return self.cmd("paint.setFill", {"color": hex_color})

    def set_stroke(self, hex_color: str, width: float = 2.0) -> "VectorCraftBatch":
        return self.cmd("paint.setStroke", {"color": hex_color, "width": float(width)})

    # --- Export helpers ---

    def export_svg(self, path: str | Path, outline_text: bool = True, decimals: int = 3) -> "VectorCraftBatch":
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        return self.cmd(
            "document.export",
            {
                "path": str(p.resolve()),
                "format": "svg",
                "outlineText": outline_text,
                "decimals": decimals,
            },
        )

    def export_eps(
        self,
        path: str | Path,
        level: int = 2,
        preview_format: str = "none",
        thumbnails: bool = False,
        cmyk: bool = False,
        use_artboards: bool = True,
        artboard: int = 0,
    ) -> "VectorCraftBatch":
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        return self.cmd(
            "document.exportEps",
            {
                "path": str(p.resolve()),
                "level": int(level),
                "previewFormat": preview_format,
                "thumbnails": bool(thumbnails),
                "cmykPostScript": bool(cmyk),
                "useArtboards": bool(use_artboards),
                "artboard": int(artboard),
            },
        )

    def export_png(
        self,
        path: str | Path,
        width: int | None = None,
        background: str = "transparent",
    ) -> "VectorCraftBatch":
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        params: dict[str, Any] = {
            "path": str(p.resolve()),
            "format": "png",
            "background": background,
        }
        if width:
            params["width"] = int(width)
        return self.cmd("document.export", params)

    def export_jpg(
        self,
        path: str | Path,
        width: int | None = None,
        quality: int = 94,
    ) -> "VectorCraftBatch":
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        params: dict[str, Any] = {
            "path": str(p.resolve()),
            "format": "jpg",
            "quality": int(quality),
        }
        if width:
            params["width"] = int(width)
        return self.cmd("document.export", params)

    def export_vectorcraft(self, path: str | Path) -> "VectorCraftBatch":
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        return self.cmd(
            "document.export",
            {"path": str(p.resolve()), "format": "vectorcraft"},
        )

    def execute(self) -> list[dict[str, Any]]:
        """Run all queued commands headlessly via `vectorcraft-cli run --commands -`."""
        cli = ensure_vectorcraft_cli()
        if cli is None:
            raise RuntimeError("Precompiled vectorcraft-cli binary not found")

        cmd = [str(cli), "run"]
        if self.input_file is not None:
            cmd.extend(["--in", str(self.input_file.resolve())])
        cmd.extend(["--commands", "-"])

        payload = "\n".join(json.dumps(s) for s in self.steps) + "\n"
        proc = subprocess.run(cmd, input=payload, capture_output=True, text=True)
        if proc.returncode != 0:
            raise RuntimeError(
                f"vectorcraft-cli run failed ({proc.returncode}): {proc.stderr.strip() or proc.stdout.strip()}"
            )
        results: list[dict[str, Any]] = []
        for line in proc.stdout.splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                results.append(json.loads(line))
            except json.JSONDecodeError:
                results.append({"raw": line})
        return results


class VectorCraftControlClient:
    """Live JSON-lines TCP client for `vectorcraft --control <port>` (127.0.0.1)."""

    def __init__(self, host: str = "127.0.0.1", port: int = 7979, timeout: float = 15.0) -> None:
        self.host = host
        self.port = port
        self.timeout = timeout
        self._req_id = 0

    def request(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        self._req_id += 1
        msg = json.dumps({"id": self._req_id, "method": method, "params": params or {}}) + "\n"
        with socket.create_connection((self.host, self.port), timeout=self.timeout) as sock:
            sock.sendall(msg.encode("utf-8"))
            chunks: list[bytes] = []
            while True:
                data = sock.recv(65536)
                if not data:
                    break
                chunks.append(data)
                if b"\n" in data:
                    break
        raw = b"".join(chunks).decode("utf-8").strip().splitlines()[0]
        return json.loads(raw)

    def execute_command(self, command_id: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        return self.request("engine.execute", {"command": command_id, "params": params or {}})


def batch_export_via_vectorcraft(
    svg_master: str | Path,
    out_eps: str | Path | None = None,
    out_svg: str | Path | None = None,
    out_png: str | Path | None = None,
    out_jpg: str | Path | None = None,
    out_vc: str | Path | None = None,
    preview_width: int = 1600,
    eps_level: int = 2,
) -> dict[str, Any]:
    """Import an SVG master into VectorCraft's Rust engine and batch-export requested formats."""
    batch = VectorCraftBatch(input_file=svg_master)
    if out_vc:
        batch.export_vectorcraft(out_vc)
    if out_svg:
        batch.export_svg(out_svg)
    if out_eps:
        batch.export_eps(out_eps, level=eps_level, preview_format="none", thumbnails=False, use_artboards=True)
    if out_png:
        batch.export_png(out_png, width=preview_width, background="transparent")
    if out_jpg:
        batch.export_jpg(out_jpg, width=preview_width, quality=94)

    results = batch.execute()
    return {"steps": len(results), "results": results}
