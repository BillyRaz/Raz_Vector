"""Raster preview exporters (PNG transparent, PNG full, high-quality JPEG, EPS render).

Uses installed system tools without heavy dependencies:
- rsvg-convert (librsvg + cairo) for crisp SVG -> PNG rendering
- Ghostscript (gs) for EPS -> PNG rendering
- cjpeg / ffmpeg for high-quality JPEG encoding
"""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path


def render_svg_to_png(
    svg_path: str | Path,
    png_path: str | Path,
    width: int | None = None,
    height: int | None = None,
    background: str | None = None,
) -> Path:
    """Render an SVG file to PNG via rsvg-convert."""
    rsvg = shutil.which("rsvg-convert")
    if not rsvg:
        raise RuntimeError("rsvg-convert is not installed")

    out = Path(png_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    cmd = [rsvg, "-f", "png", "-o", str(out)]
    if width:
        cmd.extend(["-w", str(int(width))])
    if height:
        cmd.extend(["-h", str(int(height))])
    if background and background.lower() not in ("none", "transparent"):
        cmd.extend(["-b", background])
    cmd.append(str(svg_path))

    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"rsvg-convert failed ({proc.returncode}): {proc.stderr.strip()}")
    return out


def render_eps_to_png(
    eps_path: str | Path,
    png_path: str | Path,
    width: int,
    height: int,
    transparent: bool = False,
) -> Path:
    """Render an EPS file to exact pixel dimensions via Ghostscript."""
    gs = shutil.which("gs")
    if not gs:
        raise RuntimeError("Ghostscript (gs) is not installed")

    out = Path(png_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    device = "pngalpha" if transparent else "png16m"
    # Read EPS BoundingBox to compute exact DPI scaling to width x height
    dpi_flag: list[str] = ["-dEPSFitPage"]
    try:
        head = Path(eps_path).read_text(encoding="latin-1", errors="ignore")[:4096]
        import re
        m = re.search(r"^%%BoundingBox:\s*(-?\d+)\s+(-?\d+)\s+(-?\d+)\s+(-?\d+)", head, re.MULTILINE)
        if m:
            bx0, by0, bx1, by1 = (int(g) for g in m.groups())
            ew, eh = bx1 - bx0, by1 - by0
            if ew > 0 and eh > 0:
                rx = 72.0 * float(width) / float(ew)
                ry = 72.0 * float(height) / float(eh)
                dpi_flag = [f"-r{rx:.6f}x{ry:.6f}"]
    except Exception:
        pass

    cmd = [
        gs,
        "-dSAFER",
        "-dBATCH",
        "-dNOPAUSE",
        "-dQUIET",
        "-dEPSCrop",
        f"-sDEVICE={device}",
        "-dGraphicsAlphaBits=4",
        "-dTextAlphaBits=4",
        *dpi_flag,
        f"-g{int(width)}x{int(height)}",
        f"-sOutputFile={out}",
        str(eps_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"Ghostscript render failed ({proc.returncode}): {proc.stderr.strip()}")
    return out


def png_to_jpeg(
    png_path: str | Path,
    jpg_path: str | Path,
    quality: int = 95,
) -> Path:
    """Convert PNG to high-quality JPEG using ffmpeg or cjpeg."""
    out = Path(jpg_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        # ffmpeg mjpeg q:v 2 is very high quality (1..31, lower=better)
        qscale = max(1, min(10, round((100 - quality) / 5) + 1))
        cmd = [
            ffmpeg,
            "-y",
            "-loglevel",
            "error",
            "-i",
            str(png_path),
            "-q:v",
            str(qscale),
            str(out),
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode == 0 and out.exists():
            return out

    # Fallback: Cairo PNG -> PPM -> cjpeg
    cjpeg = shutil.which("cjpeg")
    if cjpeg:
        import cairo

        surf = cairo.ImageSurface.create_from_png(str(png_path))
        w, h = surf.get_width(), surf.get_height()
        stride = surf.get_stride()
        data = bytes(surf.get_data())
        rgb_bytes = bytearray(w * h * 3)
        idx = 0
        for y in range(h):
            row = y * stride
            for x in range(w):
                p = row + x * 4
                # Cairo ARGB32 on little-endian is B, G, R, A
                rgb_bytes[idx] = data[p + 2]
                rgb_bytes[idx + 1] = data[p + 1]
                rgb_bytes[idx + 2] = data[p]
                idx += 3
        with tempfile.NamedTemporaryFile(suffix=".ppm", delete=True) as tmp:
            tmp.write(f"P6\n{w} {h}\n255\n".encode("ascii"))
            tmp.write(rgb_bytes)
            tmp.flush()
            proc = subprocess.run(
                [cjpeg, "-quality", str(quality), "-outfile", str(out), tmp.name],
                capture_output=True,
                text=True,
            )
            if proc.returncode != 0:
                raise RuntimeError(f"cjpeg failed: {proc.stderr.strip()}")
            return out

    raise RuntimeError("Neither ffmpeg nor cjpeg is available for JPEG encoding")
