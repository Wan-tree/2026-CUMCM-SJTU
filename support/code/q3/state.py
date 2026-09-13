"""全向源相容域与认证收缩圆；保守包含相容位置，保留旧圆后备。"""
from __future__ import annotations

import math
import sys
import random
import time
from .geometry import clip_convex_hull, convex_hull, wedge_constraints, _circumcircle, _contains, _diameter, finite_point, project_to_disk


sys.dont_write_bytecode = True


TARGET_RADIUS = 1800.0


ANGLE_ERROR = 1.005


EPS = 1e-7


def polygon_area(poly):
    return abs(sum(a[0] * b[1] - a[1] * b[0]
                   for a, b in zip(poly, poly[1:] + poly[:1]))) / 2


def circle_polygon(center, radius, sides=32, outer=True):
    """Regular enclosing/enclosed polygon, with a small outward/inward margin."""
    radius = (radius + EPS) / math.cos(math.pi / sides) if outer else radius - 100 * EPS
    return [(center[0] + radius * math.cos(2 * math.pi * i / sides),
             center[1] + radius * math.sin(2 * math.pi * i / sides))
            for i in range(sides)]


def polygon_halfplanes(poly):
    """CCW polygon to a*x+b*y >= c; degeneracies retain a tiny bounding box."""
    hull = convex_hull(poly)
    if len(hull) <= 2:
        lo = [min(p[k] for p in hull) - EPS for k in (0, 1)]
        hi = [max(p[k] for p in hull) + EPS for k in (0, 1)]
        return [(1., 0., lo[0]), (-1., 0., -hi[0]),
                (0., 1., lo[1]), (0., -1., -hi[1])]
    result = []
    for p, q in zip(hull, hull[1:] + hull[:1]):
        a, b = p[1] - q[1], q[0] - p[0]
        length = math.hypot(a, b)
        if length:
            a, b = a / length, b / length
            result.append((a, b, a * p[0] + b * p[1] - EPS))
    return result


def intersect_polygon(poly, constraints):
    for index, plane in enumerate(constraints):
        if index == 0 and poly:
            poly = convex_hull(poly)
        poly = clip_convex_hull(poly, plane)
        if not poly:
            break
    return poly


def subtract_inner_disk(poly, center, radius):
    """Return disjoint-interior outer cells for poly minus a closed disk.

    An inscribed polygon is removed, so circular crescent uncertainty is kept.
    Degenerate feasible cells are never dropped on area alone.
    """
    if not poly:
        return []
    # Most failed-clear disks are nowhere near most retained cells. A box
    # distance proves disjointness without performing 32 polygon clips.
    lo = [min(p[k] for p in poly) for k in (0, 1)]
    hi = [max(p[k] for p in poly) for k in (0, 1)]
    dx = max(lo[0] - center[0], 0., center[0] - hi[0])
    dy = max(lo[1] - center[1], 0., center[1] - hi[1])
    if math.hypot(dx, dy) > radius + EPS:
        return [poly]
    if max(math.dist(p, center) for p in poly) < radius - EPS:
        return []
    obstacle = circle_polygon(center, radius, outer=False)
    inside, result = convex_hull(poly), []
    for a, b, c in polygon_halfplanes(obstacle):
        outside = clip_convex_hull(inside, (-a, -b, -c))
        if outside and max(math.dist(p, center) for p in outside) >= radius - EPS:
            result.append(outside)
        inside = clip_convex_hull(inside, (a, b, c))
        if not inside:
            break
    return result


class EvidenceError(RuntimeError):
    pass


class ChannelState:
    def __init__(self, channel):
        if isinstance(channel, bool) or not isinstance(channel, int) or not 1 <= channel <= 20:
            raise ValueError("channel must be an integer from 1 to 20")
        self.channel = channel
        self.status = "UNKNOWN"
        self.cells = [circle_polygon((0., 0.), TARGET_RADIUS, sides=64)]
        self.positive = []
        self.negative = []
        self.failed_clear = []
        self.observations = []
        self.first_observation = None
        self.near_position = None
        self.halfplanes = polygon_halfplanes(self.cells[0])

    @property
    def vertices(self):
        return convex_hull([p for cell in self.cells for p in cell]) if self.cells else []

    @property
    def area(self):
        return sum(polygon_area(cell) for cell in self.cells)

    def bounding_constraints(self):
        if not self.cells:
            raise EvidenceError("empty state has no bounding polygon")
        return polygon_halfplanes(self.vertices)

    def _clip(self, constraints):
        self.halfplanes.extend(constraints)
        self.cells = [p for cell in self.cells
                      if (p := intersect_polygon(cell, constraints))]

    def _exclude(self, center, radius):
        self.cells = [p for cell in self.cells for p in subtract_inner_disk(cell, center, radius)]

    def _couple(self, positive, negative):
        # |q-p| < |q-n| <=> 2(p-n).q > |p|^2-|n|^2.
        p, n = positive, negative
        a, b = 2 * (p[0] - n[0]), 2 * (p[1] - n[1])
        c = p[0] ** 2 + p[1] ** 2 - n[0] ** 2 - n[1] ** 2
        length = math.hypot(a, b)
        if length:
            self._clip([(a / length, b / length, c / length - EPS)])
        elif self.status == "ACTIVE":
            raise EvidenceError("positive and negative reception at the same location")

    def _check_empty(self):
        if not self.cells:
            if self.status == "ACTIVE":
                raise EvidenceError("confirmed source has inconsistent/empty evidence")
            if self.status == "UNKNOWN":
                self.status = "ABSENT"

    def update_measure(self, position, result, bearing=None):
        p = tuple(float(v) for v in position)
        if len(p) != 2 or not all(math.isfinite(v) for v in p):
            raise ValueError("finite two-dimensional position required")
        if self.status in ("CLEARED", "ABSENT"):
            raise EvidenceError("measurement requested for a resolved channel")
        if result not in ("direction", "near", "no_signal"):
            raise ValueError("unknown measure_result")
        if result == "direction" and (bearing is None or not math.isfinite(bearing)):
            raise ValueError("direction requires a finite bearing")
        self.observations.append({"position": p, "result": result, "bearing": bearing})
        if result in ("direction", "near"):
            self.status = "ACTIVE"
            for n in self.negative:
                self._couple(p, n)
            self.positive.append(p)
            self._clip(polygon_halfplanes(circle_polygon(p, 1500.0)))
            if result == "near":
                self.near_position = p
                self._clip(polygon_halfplanes(circle_polygon(p, 5.0)))
            else:
                self._clip(wedge_constraints(*p, bearing, ANGLE_ERROR))
                self._exclude(p, 5.0)
                if self.first_observation is None:
                    self.first_observation = (p, float(bearing))
                    ang = math.radians(bearing)
                    u, v = (math.cos(ang), math.sin(ang)), (-math.sin(ang), math.cos(ang))
                    h = 1500 * math.sin(math.radians(ANGLE_ERROR)) + EPS
                    rect = [(p[0] + t * u[0] + w * v[0], p[1] + t * u[1] + w * v[1])
                            for t, w in [(0., -h), (1500., -h), (1500., h), (0., h)]]
                    self._clip(polygon_halfplanes(rect))
        else:
            for positive in self.positive:
                self._couple(positive, p)
            self.negative.append(p)
            self._exclude(p, 1000.0)
        self._check_empty()

    def update_clear(self, position, result):
        if result == "success":
            if self.status == "CLEARED":
                raise EvidenceError("a channel cannot be cleared twice")
            self.status = "CLEARED"
            self.cells = []
        elif result == "no_target_in_range":
            if self.status != "ACTIVE":
                raise EvidenceError("failed clear updates require a confirmed live source")
            p = tuple(position)
            self.failed_clear.append(p)
            self._exclude(p, 20.0)
            self._check_empty()
        else:
            raise ValueError("unknown clear_result")

    def overlap_fraction(self, position, radius=1000.0):
        total = self.area
        if total <= 0:
            return 0.0
        planes = polygon_halfplanes(circle_polygon(position, radius, outer=False))
        overlap = sum(polygon_area(intersect_polygon(cell, planes)) for cell in self.cells)
        return min(1.0, max(0.0, overlap / total))

    def contains(self, position):
        """For independent verification only; not called by the controller."""
        return any(all(a * position[0] + b * position[1] >= c - 5 * EPS
                       for a, b, c in polygon_halfplanes(cell)) for cell in self.cells)

    def snapshot(self):
        return {"channel": self.channel, "status": self.status, "cells": self.cells,
                "first_observation": self.first_observation, "near_position": self.near_position,
                "observations": self.observations, "failed_clear": self.failed_clear}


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
