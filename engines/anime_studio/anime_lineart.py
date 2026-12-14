"""Native anime variable-width vector lineart."""

import math
from core.style import Style


def cubic_point(p0, p1, p2, p3, t):
    u = 1.0 - t
    return tuple(
        u**3 * a
        + 3*u*u*t*b
        + 3*u*t*t*c
        + t**3*d
        for a, b, c, d in zip(p0,p1,p2,p3)
    )


def pressure_curve(t, start, peak, end):
    if t < 0.5:
        u = t * 2
        u = u*u*(3-2*u)
        return start + (peak-start)*u

    u = (t-0.5)*2
    u = u*u*(3-2*u)
    return peak + (end-peak)*u


def ink_curve(
    layer, p0, p1, p2, p3,
    color="#292238",
    start=0.5,
    peak=8.0,
    end=0.1,
    samples=96,
    name=None
):
    """Create a tapered cubic vector ink stroke."""

    if samples < 4:
        raise ValueError("At least 4 samples required")

    if min(start, peak, end) < 0:
        raise ValueError("Widths must be non-negative")

    points = [
        cubic_point(p0,p1,p2,p3,i/samples)
        for i in range(samples+1)
    ]

    left, right = [], []

    for i, (x,y) in enumerate(points):
        a = points[max(0,i-1)]
        b = points[min(samples,i+1)]

        dx = b[0]-a[0]
        dy = b[1]-a[1]

        length = math.hypot(dx,dy)

        if length < 1e-9:
            continue

        nx = -dy/length
        ny = dx/length

        width = pressure_curve(
            i/samples,start,peak,end
        ) / 2

        left.append((x+nx*width,y+ny*width))
        right.append((x-nx*width,y-ny*width))

    polygon = left + right[::-1]

    if len(polygon) < 4:
        raise ValueError("Degenerate curve")

    return layer.add_polygon(
        polygon,
        Style(fill=color),
        id=name
    )
