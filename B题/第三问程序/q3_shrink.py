"""Certified bearing-sector contraction for Q3, using observation data only.

Circles are JSON-serializable dictionaries with ``center`` and ``radius``.
After one direction response, six further measurements suffice for one
guaranteed clear. No distribution or independence of bearing errors is used.
This is a continuation *policy* certificate, not a fixed list of clear points.
"""
from __future__ import annotations

import math
import random
import time

from q3_geometry import (
    _circumcircle, _contains, _diameter, finite_point, project_to_disk,
)

DELTA_DEG = 1.005
ALPHA = 1.0 / (2.0 * math.cos(math.radians(DELTA_DEG)))
FLOAT_MARGIN = 1e-7
CLEAR_RADIUS = 19.5
RECEPTION_GUARANTEE = 1000.0
MAX_RECEPTION_RADIUS = 1500.0
DOMAIN_RADIUS = 1800.0


def _radius(value):
    value = float(value)
    if not math.isfinite(value) or value < 0:
        raise ValueError("A circle radius must be finite and nonnegative.")
    return value


def _read(circle):
    return finite_point(circle["center"]), _radius(circle["radius"])


def _make(center, radius):
    return {"center": list(finite_point(center)), "radius": _radius(radius)}


def circle_from_direction(position, bearing, distance_upper=1500.0):
    """Enclose an observed sector; source is assumed to lie in the domain.

    ``distance_upper`` must already be certified by reception/history. The
    sector circle has center offset a=d/(2*cos(delta)) and radius a. A small
    added radius absorbs floating-point arithmetic; projection onto the
    target disk cannot increase distance to any legal source position.
    """
    position = finite_point(position)
    bearing = float(bearing)
    if not math.isfinite(bearing):
        raise ValueError("A bearing must be finite.")
    distance = min(MAX_RECEPTION_RADIUS, _radius(distance_upper))
    offset = ALPHA * distance
    angle = math.radians(bearing % 360.0)
    center = project_to_disk((position[0] + offset * math.cos(angle),
                              position[1] + offset * math.sin(angle)))
    return _make(center, offset + FLOAT_MARGIN)


def distance_upper(circle, position):
    """Distance bound for a direction response at an arbitrary position.

    The 1500 m cap is valid only after a direction response. It does not
    certify in advance that reception will occur at an arbitrary point.
    """
    center, radius = _read(circle)
    return min(MAX_RECEPTION_RADIUS,
               math.dist(finite_point(position), center) + radius + FLOAT_MARGIN)


def update_circle(circle, position, bearing):
    """Update a previously certified circle after an actual direction."""
    return circle_from_direction(position, bearing, distance_upper(circle, position))


def next_radius(radius):
    """Conservative radius after measuring at the current certified center."""
    radius = _radius(radius)
    return ALPHA * min(MAX_RECEPTION_RADIUS, radius + FLOAT_MARGIN) + FLOAT_MARGIN


def shrink_steps(radius):
    """Future center measurements needed; excludes measurements already done.

    Return infinity above 1000 m because the recursive policy cannot then
    guarantee reception. A radius at most 19.5 m needs no further measure.
    """
    radius = _radius(radius)
    if radius <= CLEAR_RADIUS:
        return 0
    if radius > RECEPTION_GUARANTEE:
        return math.inf
    steps = 0
    while radius > CLEAR_RADIUS:
        radius = next_radius(radius)
        steps += 1
    return steps


def can_finish(circle, remaining_measures):
    """Whether the remaining measure quota can execute this whole policy."""
    remaining = int(remaining_measures)
    if remaining != remaining_measures or remaining < 0:
        return False
    return shrink_steps(_read(circle)[1]) <= remaining


def continuation_cost(circle, position, current_channel, target_channel):
    """Seconds for entry, future measures, moves, and one successful clear.

    Costs include travel from the *actual* position to the certified center.
    Clear does not change the receiver channel, so an already small circle
    incurs no switch fee. Infinity means reception is not guaranteed.
    """
    center, radius = _read(circle)
    steps = shrink_steps(radius)
    if not math.isfinite(steps):
        return math.inf
    moving = math.dist(finite_point(position), center)
    for _ in range(steps):
        radius = next_radius(radius)
        moving += radius
    switching = int(steps > 0 and current_channel != target_channel)
    return moving / 5.0 + 5.0 * steps + 5.0 + switching


class _DeadlineReached(Exception):
    pass


def _check_deadline(deadline):
    if deadline is not None and time.monotonic() >= deadline:
        raise _DeadlineReached


def _two_boundary(points, p, q, deadline):
    diameter = _diameter(p, q)
    left = right = None
    pq = q[0] - p[0], q[1] - p[1]

    def cross(v):
        return pq[0] * (v[1] - p[1]) - pq[1] * (v[0] - p[0])

    for r in points:
        _check_deadline(deadline)
        if _contains(diameter, r):
            continue
        side = cross(r)
        circle = _circumcircle(p, q, r)
        if circle is None:
            continue
        if side > 0 and (left is None or cross(circle[0]) > cross(left[0])):
            left = circle
        elif side < 0 and (right is None or cross(circle[0]) < cross(right[0])):
            right = circle
    candidates = [item for item in (left, right) if item is not None]
    return min(candidates, key=lambda item: item[1]) if candidates else diameter


def circle_from_vertices(vertices, deadline=None):
    """MEC candidate audited against every vertex, or None on deadline.

    ``deadline`` is an absolute time.monotonic() deadline. Any expired or
    interrupted calculation returns None; the caller keeps its existing
    certificate. All vertices are audited *after* center projection, so
    the result encloses every supplied convex cell, including outer scraps.
    A finite point set alone is not evidence that it contains the source;
    the caller must supply vertices of its conservative state cells.
    """
    if deadline is not None:
        deadline = float(deadline)
        if not math.isfinite(deadline):
            raise ValueError("A deadline must be a finite monotonic timestamp.")
    try:
        _check_deadline(deadline)
        points = []
        seen = set()
        for vertex in vertices:
            _check_deadline(deadline)
            point = finite_point(vertex)
            if point not in seen:
                seen.add(point)
                points.append(point)
        if not points:
            raise ValueError("Empty geometry cannot certify a source position.")
        random.Random(20260911).shuffle(points)
        circle = None
        for i, p in enumerate(points):
            _check_deadline(deadline)
            if _contains(circle, p):
                continue
            circle = p, 0.0
            for j in range(i):
                _check_deadline(deadline)
                q = points[j]
                if _contains(circle, q):
                    continue
                circle = (_diameter(p, q) if circle[1] == 0 else
                          _two_boundary(points[:j + 1], p, q, deadline))
        center = project_to_disk(circle[0])
        radius = 0.0
        for point in points:
            _check_deadline(deadline)
            radius = max(radius, math.dist(center, point))
        _check_deadline(deadline)
        return _make(center, radius + FLOAT_MARGIN)
    except _DeadlineReached:
        return None
