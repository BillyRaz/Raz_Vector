"""Canonical Vector Scene Graph for RAZ Vector Studio.

One canonical representation that compiles cleanly to SVG 1.1, EPSF-3.0
(LanguageLevel 2 pure vector), JSON scene configuration, and raster previews.
Coordinate space: top-left origin (0, 0) to (width, height), +Y downward.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal, Sequence, Tuple, Union

from core.gradients import GradientDef, gradient_from_dict
from core.provenance import ProvenanceRecord
from core.style import Style
from core.transform import Transform

# Canonical path command representation:
# ("M", x, y)
# ("L", x, y)
# ("Q", cx, cy, x, y)
# ("C", c1x, c1y, c2x, c2y, x, y)
# ("Z",)
PathCmd = Tuple[Any, ...]


def _kappa_circle_commands(cx: float, cy: float, rx: float, ry: float) -> list[PathCmd]:
    """Exact 4-segment cubic Bézier approximation of an ellipse/circle."""
    k = 0.5522847498307936
    kx = rx * k
    ky = ry * k
    return [
        ("M", cx + rx, cy),
        ("C", cx + rx, cy + ky, cx + kx, cy + ry, cx, cy + ry),
        ("C", cx - kx, cy + ry, cx - rx, cy + ky, cx - rx, cy),
        ("C", cx - rx, cy - ky, cx - kx, cy - ry, cx, cy - ry),
        ("C", cx + kx, cy - ry, cx + rx, cy - ky, cx + rx, cy),
        ("Z",),
    ]


def _rounded_rect_commands(x: float, y: float, w: float, h: float, rx: float, ry: float) -> list[PathCmd]:
    rx = min(max(rx, 0.0), w / 2.0)
    ry = min(max(ry, 0.0), h / 2.0)
    if rx <= 1e-6 or ry <= 1e-6:
        return [
            ("M", x, y),
            ("L", x + w, y),
            ("L", x + w, y + h),
            ("L", x, y + h),
            ("Z",),
        ]
    k = 0.5522847498307936
    kx = rx * k
    ky = ry * k
    return [
        ("M", x + rx, y),
        ("L", x + w - rx, y),
        ("C", x + w - rx + kx, y, x + w, y + ry - ky, x + w, y + ry),
        ("L", x + w, y + h - ry),
        ("C", x + w, y + h - ry + ky, x + w - rx + kx, y + h, x + w - rx, y + h),
        ("L", x + rx, y + h),
        ("C", x + rx - kx, y + h, x, y + h - ry + ky, x, y + h - ry),
        ("L", x, y + ry),
        ("C", x, y + ry - ky, x + rx - kx, y, x + rx, y),
        ("Z",),
    ]


@dataclass
class PathNode:
    """Universal vector path (supports lines, polylines, polygons, Q/C Béziers, and compound paths)."""

    commands: list[PathCmd]
    style: Style = field(default_factory=Style)
    transform: Transform = field(default_factory=Transform.identity)
    clip_id: str | None = None
    id: str | None = None
    kind: str = "path"  # semantic hint: path, line, polyline, rect, rounded_rect, circle, ellipse, polygon, compound

    def to_cubic_commands(self) -> list[PathCmd]:
        """Convert any quadratic Bézier (Q) segments to exact cubic Bézier (C) segments."""
        out: list[PathCmd] = []
        cur_x, cur_y = 0.0, 0.0
        start_x, start_y = 0.0, 0.0
        for cmd in self.commands:
            op = cmd[0]
            if op == "M":
                cur_x, cur_y = float(cmd[1]), float(cmd[2])
                start_x, start_y = cur_x, cur_y
                out.append(("M", cur_x, cur_y))
            elif op == "L":
                cur_x, cur_y = float(cmd[1]), float(cmd[2])
                out.append(("L", cur_x, cur_y))
            elif op == "Q":
                qx, qy, x, y = float(cmd[1]), float(cmd[2]), float(cmd[3]), float(cmd[4])
                c1x = cur_x + (2.0 / 3.0) * (qx - cur_x)
                c1y = cur_y + (2.0 / 3.0) * (qy - cur_y)
                c2x = x + (2.0 / 3.0) * (qx - x)
                c2y = y + (2.0 / 3.0) * (qy - y)
                out.append(("C", c1x, c1y, c2x, c2y, x, y))
                cur_x, cur_y = x, y
            elif op == "C":
                c1x, c1y, c2x, c2y, x, y = (float(v) for v in cmd[1:7])
                out.append(("C", c1x, c1y, c2x, c2y, x, y))
                cur_x, cur_y = x, y
            elif op == "Z":
                out.append(("Z",))
                cur_x, cur_y = start_x, start_y
            else:
                raise ValueError(f"Unsupported path command: {cmd!r}")
        return out

    def bounds(self, parent_transform: Transform | None = None) -> Tuple[float, float, float, float] | None:
        tf = parent_transform.compose(self.transform) if parent_transform else self.transform
        xs: list[float] = []
        ys: list[float] = []
        for cmd in self.commands:
            op = cmd[0]
            if op in ("M", "L"):
                tx, ty = tf.apply(float(cmd[1]), float(cmd[2]))
                xs.append(tx)
                ys.append(ty)
            elif op == "Q":
                for i in (1, 3):
                    tx, ty = tf.apply(float(cmd[i]), float(cmd[i + 1]))
                    xs.append(tx)
                    ys.append(ty)
            elif op == "C":
                for i in (1, 3, 5):
                    tx, ty = tf.apply(float(cmd[i]), float(cmd[i + 1]))
                    xs.append(tx)
                    ys.append(ty)
        if not xs:
            return None
        return (min(xs), min(ys), max(xs), max(ys))

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {
            "type": "path",
            "kind": self.kind,
            "commands": [list(c) for c in self.commands],
            "style": self.style.to_dict(),
        }
        if not self.transform.is_identity():
            d["transform"] = self.transform.to_dict()
        if self.clip_id:
            d["clip_id"] = self.clip_id
        if self.id:
            d["id"] = self.id
        return d

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "PathNode":
        cmds: list[PathCmd] = []
        for c in data.get("commands", []):
            if len(c) == 1:
                cmds.append((str(c[0]),))
            else:
                cmds.append((str(c[0]), *[float(v) for v in c[1:]]))
        return cls(
            commands=cmds,
            style=Style.from_dict(data.get("style")),
            transform=Transform.from_dict(data.get("transform")),
            clip_id=data.get("clip_id"),
            id=data.get("id"),
            kind=data.get("kind", "path"),
        )


@dataclass
class ClipPathDef:
    """Reusable clipping path definition stored in scene.clips."""

    id: str
    commands: list[PathCmd]
    transform: Transform = field(default_factory=Transform.identity)

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {
            "id": self.id,
            "commands": [list(c) for c in self.commands],
        }
        if not self.transform.is_identity():
            d["transform"] = self.transform.to_dict()
        return d

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ClipPathDef":
        cmds: list[PathCmd] = []
        for c in data.get("commands", []):
            if len(c) == 1:
                cmds.append((str(c[0]),))
            else:
                cmds.append((str(c[0]), *[float(v) for v in c[1:]]))
        return cls(
            id=str(data["id"]),
            commands=cmds,
            transform=Transform.from_dict(data.get("transform")),
        )


SceneNode = Union["Group", PathNode]


@dataclass
class Group:
    """Hierarchical group or layer supporting transforms and clipping."""

    id: str | None = None
    name: str | None = None
    is_layer: bool = False
    children: list[SceneNode] = field(default_factory=list)
    transform: Transform = field(default_factory=Transform.identity)
    clip_id: str | None = None
    opacity: float = 1.0

    def add(self, node: SceneNode) -> SceneNode:
        self.children.append(node)
        return node

    def add_group(
        self,
        name: str | None = None,
        transform: Transform | None = None,
        clip_id: str | None = None,
        id: str | None = None,
    ) -> "Group":
        g = Group(
            id=id or name,
            name=name,
            transform=transform or Transform.identity(),
            clip_id=clip_id,
        )
        self.children.append(g)
        return g

    # --- High-level primitive builders ---

    def add_path(
        self,
        commands: list[PathCmd],
        style: Style,
        transform: Transform | None = None,
        clip_id: str | None = None,
        id: str | None = None,
        kind: str = "path",
    ) -> PathNode:
        node = PathNode(
            commands=commands,
            style=style,
            transform=transform or Transform.identity(),
            clip_id=clip_id,
            id=id,
            kind=kind,
        )
        self.children.append(node)
        return node

    def add_line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        style: Style,
        transform: Transform | None = None,
        id: str | None = None,
    ) -> PathNode:
        return self.add_path(
            [("M", x1, y1), ("L", x2, y2)],
            style=style,
            transform=transform,
            id=id,
            kind="line",
        )

    def add_polyline(
        self,
        points: Sequence[Tuple[float, float]],
        style: Style,
        closed: bool = False,
        transform: Transform | None = None,
        id: str | None = None,
    ) -> PathNode:
        if not points:
            return self.add_path([], style=style, transform=transform, id=id, kind="polyline")
        cmds: list[PathCmd] = [("M", float(points[0][0]), float(points[0][1]))]
        for px, py in points[1:]:
            cmds.append(("L", float(px), float(py)))
        if closed:
            cmds.append(("Z",))
        return self.add_path(
            cmds,
            style=style,
            transform=transform,
            id=id,
            kind="polygon" if closed else "polyline",
        )

    def add_polygon(
        self,
        points: Sequence[Tuple[float, float]],
        style: Style,
        transform: Transform | None = None,
        id: str | None = None,
    ) -> PathNode:
        return self.add_polyline(points, style=style, closed=True, transform=transform, id=id)

    def add_rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        style: Style,
        rx: float = 0.0,
        ry: float | None = None,
        transform: Transform | None = None,
        id: str | None = None,
    ) -> PathNode:
        ry_val = rx if ry is None else ry
        cmds = _rounded_rect_commands(x, y, w, h, rx, ry_val)
        return self.add_path(
            cmds,
            style=style,
            transform=transform,
            id=id,
            kind="rounded_rect" if (rx > 0 or ry_val > 0) else "rect",
        )

    def add_circle(
        self,
        cx: float,
        cy: float,
        r: float,
        style: Style,
        transform: Transform | None = None,
        id: str | None = None,
    ) -> PathNode:
        return self.add_path(
            _kappa_circle_commands(cx, cy, r, r),
            style=style,
            transform=transform,
            id=id,
            kind="circle",
        )

    def add_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        style: Style,
        transform: Transform | None = None,
        id: str | None = None,
    ) -> PathNode:
        return self.add_path(
            _kappa_circle_commands(cx, cy, rx, ry),
            style=style,
            transform=transform,
            id=id,
            kind="ellipse",
        )

    def add_compound_path(
        self,
        subpaths: Sequence[list[PathCmd]],
        style: Style,
        transform: Transform | None = None,
        id: str | None = None,
    ) -> PathNode:
        merged: list[PathCmd] = []
        for sp in subpaths:
            merged.extend(sp)
        return self.add_path(
            merged,
            style=style,
            transform=transform,
            id=id,
            kind="compound",
        )

    def iter_paths(self, parent_tf: Transform | None = None):
        tf = parent_tf.compose(self.transform) if parent_tf else self.transform
        for child in self.children:
            if isinstance(child, PathNode):
                yield child, tf
            else:
                yield from child.iter_paths(tf)

    def to_dict(self) -> dict[str, Any]:
        d: dict[str, Any] = {
            "type": "group",
            "is_layer": self.is_layer,
            "children": [c.to_dict() for c in self.children],
        }
        if self.id:
            d["id"] = self.id
        if self.name:
            d["name"] = self.name
        if not self.transform.is_identity():
            d["transform"] = self.transform.to_dict()
        if self.clip_id:
            d["clip_id"] = self.clip_id
        if self.opacity != 1.0:
            d["opacity"] = self.opacity
        return d

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Group":
        children: list[SceneNode] = []
        for c in data.get("children", []):
            if c.get("type") == "group":
                children.append(Group.from_dict(c))
            else:
                children.append(PathNode.from_dict(c))
        return cls(
            id=data.get("id"),
            name=data.get("name"),
            is_layer=bool(data.get("is_layer", False)),
            children=children,
            transform=Transform.from_dict(data.get("transform")),
            clip_id=data.get("clip_id"),
            opacity=float(data.get("opacity", 1.0)),
        )


@dataclass
class Scene:
    """Canonical vector artwork scene."""

    width: int = 4000
    height: int = 3000
    background: str | None = "#0B1622"
    title: str = "Untitled Vector Artwork"
    collection: str = "general"
    preset: str = "custom"
    seamless: bool = False
    layers: list[Group] = field(default_factory=list)
    clips: dict[str, ClipPathDef] = field(default_factory=dict)
    gradients: dict[str, GradientDef] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)
    provenance: ProvenanceRecord | None = None

    def add_gradient(self, grad: GradientDef) -> str:
        self.gradients[grad.id] = grad
        return f"url(#{grad.id})"

    def add_layer(
        self,
        name: str,
        clip_id: str | None = None,
        transform: Transform | None = None,
    ) -> Group:
        layer = Group(
            id=f"layer_{name.lower().replace(' ', '_')}",
            name=name,
            is_layer=True,
            clip_id=clip_id,
            transform=transform or Transform.identity(),
        )
        self.layers.append(layer)
        return layer

    def add_clip_rect(self, clip_id: str, x: float, y: float, w: float, h: float, rx: float = 0.0) -> str:
        self.clips[clip_id] = ClipPathDef(id=clip_id, commands=_rounded_rect_commands(x, y, w, h, rx, rx))
        return clip_id

    def add_clip_circle(self, clip_id: str, cx: float, cy: float, r: float) -> str:
        self.clips[clip_id] = ClipPathDef(id=clip_id, commands=_kappa_circle_commands(cx, cy, r, r))
        return clip_id

    def add_clip_path(self, clip_id: str, commands: list[PathCmd]) -> str:
        self.clips[clip_id] = ClipPathDef(id=clip_id, commands=commands)
        return clip_id

    def iter_paths(self):
        for layer in self.layers:
            yield from layer.iter_paths(Transform.identity())

    def path_count(self) -> int:
        return sum(1 for _ in self.iter_paths())

    def artwork_area_mp(self) -> float:
        return (self.width * self.height) / 1_000_000.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": "1.0",
            "width": self.width,
            "height": self.height,
            "background": self.background,
            "title": self.title,
            "collection": self.collection,
            "preset": self.preset,
            "seamless": self.seamless,
            "clips": {k: v.to_dict() for k, v in self.clips.items()},
            "gradients": {k: v.to_dict() for k, v in self.gradients.items()},
            "layers": [l.to_dict() for l in self.layers],
            "metadata": self.metadata,
            "provenance": self.provenance.to_dict() if self.provenance else None,
        }

    def save_json(self, path: str | Path) -> Path:
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(self.to_dict(), indent=2), encoding="utf-8")
        return p

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Scene":
        prov_data = data.get("provenance")
        return cls(
            width=int(data["width"]),
            height=int(data["height"]),
            background=data.get("background"),
            title=str(data.get("title", "Untitled")),
            collection=str(data.get("collection", "general")),
            preset=str(data.get("preset", "custom")),
            seamless=bool(data.get("seamless", False)),
            clips={k: ClipPathDef.from_dict(v) for k, v in data.get("clips", {}).items()},
            gradients={k: gradient_from_dict(v) for k, v in data.get("gradients", {}).items()},
            layers=[Group.from_dict(l) for l in data.get("layers", [])],
            metadata=dict(data.get("metadata", {})),
            provenance=ProvenanceRecord.from_dict(prov_data) if prov_data else None,
        )

    @classmethod
    def load_json(cls, path: str | Path) -> "Scene":
        p = Path(path)
        return cls.from_dict(json.loads(p.read_text(encoding="utf-8")))
