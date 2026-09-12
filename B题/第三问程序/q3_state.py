"""Conservative two-dimensional Q3 evidence state; no hidden scene inputs.

All polygons are outer feasible cells, not target samples. Positive circles
use circumscribed polygons; negative circles remove inscribed polygons. The
strict positive/negative reception coupling is applied as closed halfplanes,
which deliberately retains equality. Only confirmed-empty sets imply ABSENT.
"""
from __future__ import annotations

import math
import sys

sys.dont_write_bytecode = True
from q3_geometry import clip_polygon, clip_convex_hull, convex_hull, wedge_constraints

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
