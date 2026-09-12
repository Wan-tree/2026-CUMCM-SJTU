"""Conservative Q4 observation ledger and geometric safety certificates.

The safety polygon uses positive bearings and certified range bounds. In Q4 a
negative reception can mean back-side radiation even a few metres from a
source. An ordinary negative NEVER removes a position disk. A complete
certified symmetric probe pair can supply a reduced range at its original
positive anchor; see q4_shrink. Optional joint_hypotheses are implemented in
q4_research and loaded on demand. The controller uses these finite samples
only to rank probes, never for geometric certification.

This implements a conservative practical variant of the full joint-state
strategy, not an exact position/heading interval branch-and-bound solver.
"""
from __future__ import annotations

import math

from q4_geometry import (ANGLE_ERROR, MAX_RECEPTION_RADIUS, TARGET_RADIUS, TOL,
                         circle_polygon, fallback_grid, finite_point,
                         intersect_polygon, mec, point_in_polygon, polygon_area,
                         polygon_halfplanes, stations, wedge_constraints)


class EvidenceError(RuntimeError):
    """A positive source must not disappear due to numerical/protocol failure."""


class ChannelState:
    def __init__(self, channel):
        if isinstance(channel, bool) or not isinstance(channel, int) or not 1 <= channel <= 20:
            raise ValueError("channel must be an integer from 1 to 20")
        self.channel = channel
        self.status = "UNKNOWN"
        self.polygon = circle_polygon((0.0, 0.0), TARGET_RADIUS)
        self.positive = []
        self.negative = []
        self.observations = []
        self.failed_clear = []
        self.station_no_signal = set()
        self.first_direction = None
        self.near_position = None
        self.extra_measurements = 0  # The controller owns the persistent budget.
        self.certified_ranges = []
        self._halfplanes = polygon_halfplanes(self.polygon)
        self._fallback = None
        self._circle_cache = None

    @property
    def area(self):
        return polygon_area(self.polygon)

    @property
    def vertices(self):
        return list(self.polygon)

    def observe(self, point, result, bearing=None, station_index=None):
        point = finite_point(point)
        if self.status in ("CLEARED", "ABSENT"):
            raise EvidenceError("measurement requested for a resolved channel")
        if result not in ("direction", "near", "no_signal"):
            raise ValueError("unknown measure result")
        if result == "direction":
            if bearing is None or not math.isfinite(bearing):
                raise ValueError("direction requires a finite bearing")
            bearing = float(bearing) % 360.0
        if station_index is not None:
            if (isinstance(station_index, bool) or not isinstance(station_index, int)
                    or not 0 <= station_index < len(stations())):
                raise ValueError("station_index must identify a certified discovery station")
            if math.dist(point, stations()[station_index]) > 1e-6:
                raise EvidenceError("station evidence does not match its actual coordinates")
        constraints = []
        if result in ("direction", "near"):
            constraints.extend(polygon_halfplanes(circle_polygon(point, MAX_RECEPTION_RADIUS)))
            if result == "direction":
                constraints.extend(wedge_constraints(*point, bearing, ANGLE_ERROR))
            else:
                constraints.extend(polygon_halfplanes(circle_polygon(point, 5.0)))
            updated = intersect_polygon(self.polygon, constraints)
            if not updated:
                raise EvidenceError("positive observation makes the position outer bound empty")
            self.polygon = updated
            self._circle_cache = None
            self._halfplanes.extend(constraints)
            self.status = "ACTIVE"
            self.positive.append(point)
            if result == "direction" and self.first_direction is None:
                self.first_direction = (point, bearing)
            if result == "near":
                self.near_position = point
        else:
            self.negative.append(point)
            if station_index is not None:
                self.station_no_signal.add(station_index)
            if self.status == "UNKNOWN" and self.station_no_signal == set(range(len(stations()))):
                self.status = "ABSENT"
        self.observations.append({"position": point, "result": result,
                                  "bearing": bearing, "station_index": station_index})

    def contains(self, point):
        """Position safety enclosure membership; never used with hidden truth by policy."""
        return point_in_polygon(point, self.polygon)

    def restrict_range(self, anchor, distance):
        """Intersect a proved distance bound from the paired-shrink certificate.

        This method must not be called for an arbitrary no_signal disk. Its
        anchor must be an already recorded positive measurement position.
        """
        anchor = finite_point(anchor)
        if (self.status != "ACTIVE" or isinstance(distance, bool)
                or not isinstance(distance, (int, float))
                or not math.isfinite(distance) or not 0 < distance <= MAX_RECEPTION_RADIUS):
            raise ValueError("A certified range needs an active source and 0 < distance <= 1500")
        if not any(math.dist(anchor, point) <= TOL for point in self.positive):
            raise EvidenceError("Range certificate has no recorded positive anchor")
        constraints = polygon_halfplanes(circle_polygon(anchor, distance))
        updated = intersect_polygon(self.polygon, constraints)
        if not updated:
            raise EvidenceError("Certified range makes the position outer bound empty")
        self.polygon = updated
        self._circle_cache = None
        self._halfplanes.extend(constraints)
        self.certified_ranges.append({"anchor": anchor, "distance_bound_m": distance})

    def circle(self):
        if not self.polygon:
            raise EvidenceError("empty position geometry cannot certify clearing")
        # The key also detects callers replacing/mutating the public polygon.
        key = tuple(self.polygon)
        if self._circle_cache is None or self._circle_cache[0] != key:
            center, radius = mec(self.polygon)
            self._circle_cache = (key, (center, math.nextafter(radius + TOL, math.inf)))
        return self._circle_cache[1]

    def range_bound(self, anchor):
        """Maximum distance over the full convex outer enclosure, never samples."""
        anchor = finite_point(anchor)
        if not self.polygon:
            raise EvidenceError("empty position geometry cannot certify a distance")
        return math.nextafter(max(math.dist(anchor, vertex) for vertex in self.polygon) + TOL,
                              math.inf)

    def mark_cleared(self):
        if self.status != "ACTIVE":
            raise EvidenceError("only a confirmed active source can be marked cleared")
        self.status = "CLEARED"

    def record_failed_clear(self, point):
        if self.status != "ACTIVE":
            raise EvidenceError("failed optical clear requires a confirmed active source")
        self.failed_clear.append(finite_point(point))

    def update_clear(self, point, result):
        if result == "success":
            self.mark_cleared()
        elif result == "no_target_in_range":
            self.record_failed_clear(point)
        else:
            raise ValueError("unknown clear result")

    def fallback_cells(self):
        if self._fallback is None:
            if self.first_direction is None:
                raise EvidenceError("the fixed fallback grid needs a first direction observation")
            self._fallback = fallback_grid(*self.first_direction)
        # Callers may keep their own visited sets; the established grid stays fixed.
        return [{"index": cell["index"], "center": cell["center"],
                 "polygon": list(cell["polygon"])} for cell in self._fallback]

    def certain_cell_impossible(self, cell):
        """Skip only with a full-cell certificate, never by its center or samples.

        Each positive half-plane must contain the source. If every vertex
        violates one plane by a strict margin, the entire convex cell is out.
        An optical failure also excludes a cell wholly inside its 20 m disk.
        No negative RF disk is subtracted and uncertain intersections remain.
        """
        corners = [finite_point(p) for p in cell["polygon"]]
        if not corners:
            raise ValueError("a fallback cell needs corners")
        for a, b, c in self._halfplanes:
            if max(a * p[0] + b * p[1] for p in corners) < c - 10 * TOL:
                return True
        for failed in self.failed_clear:
            if max(math.dist(p, failed) for p in corners) < 20.0 - 10 * TOL:
                return True
        return False

    def joint_hypotheses(self, max_positions=24):
        """Finite public-history samples for probe ranking; never a certificate."""
        from q4_research import joint_hypotheses
        return joint_hypotheses(self, max_positions)

    def snapshot(self):
        return {"channel": self.channel, "status": self.status, "polygon": list(self.polygon),
                "positive": list(self.positive), "negative": list(self.negative),
                "observations": list(self.observations), "failed_clear": list(self.failed_clear),
                "station_no_signal": sorted(self.station_no_signal),
                "first_direction": self.first_direction, "near_position": self.near_position,
                "extra_measurements": self.extra_measurements,
                "certified_ranges": list(self.certified_ranges),
                "joint_representation": "complete history plus finite scoring samples; positive bearings and certified ranges"}
