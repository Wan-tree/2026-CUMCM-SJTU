"""频道信念状态、成对收缩证书与仅供费用评分的有限情景。"""

from __future__ import annotations
import math
from .geometry import (
    ANGLE_ERROR,
    MAX_RECEPTION_RADIUS,
    TARGET_RADIUS,
    TOL,
    circle_polygon,
    convex_hull,
    fallback_grid,
    finite_point,
    intersect_polygon,
    mec,
    point_in_polygon,
    polygon_area,
    polygon_halfplanes,
    stations,
    wedge_constraints,
)

DELTA = math.radians(ANGLE_ERROR)
PROBE_X = 0.5
PROBE_Y = 0.08
POSITIVE_FACTOR = max(
    math.hypot(PROBE_X, PROBE_Y), math.hypot(math.cos(DELTA) - PROBE_X, math.sin(DELTA) + PROBE_Y)
)
NEGATIVE_FACTOR = PROBE_X / math.cos(DELTA)


def _outward(value):
    return math.nextafter(value + TOL, math.inf)


class ShrinkCertificate:
    """A positive-bearing sector; no hidden position or antenna heading."""

    def __init__(self, anchor, bearing):
        self.anchor = finite_point(anchor)
        self.bearing = self._bearing(bearing)
        self.distance = MAX_RECEPTION_RADIUS
        self.rounds = 0
        self.probe_x, self.probe_y = PROBE_X, PROBE_Y
        self.positive_factor, self.negative_factor = POSITIVE_FACTOR, NEGATIVE_FACTOR

    def configure(self, a, b, remaining_rounds):
        """Admit a pair only if every result can fall back within the budget."""
        beta = max(math.hypot(a, b), math.hypot(math.cos(DELTA) - a, math.sin(DELTA) + b))
        alpha = a / math.cos(DELTA)
        if not (
            0 < a < 1
            and b >= a * math.tan(DELTA) + 1e-10
            and remaining_rounds >= 1
            and beta * self.distance <= 1000 - 1e-5
            and self.distance
            * max(alpha, beta)
            * 0.510 ** (remaining_rounds - 1)
            / (2 * math.cos(DELTA))
            < 20 - 1e-4
        ):
            return False
        self.probe_x, self.probe_y = a, b
        self.positive_factor, self.negative_factor = beta, alpha
        return True

    @staticmethod
    def _bearing(value):
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            raise ValueError("A certificate needs a finite bearing in degrees")
        return float(value) % 360.0

    def _world(self, x, y):
        theta = math.radians(self.bearing)
        cosine, sine = math.cos(theta), math.sin(theta)
        return (self.anchor[0] + x * cosine - y * sine, self.anchor[1] + x * sine + y * cosine)

    def circle(self):
        offset = self.distance / (2.0 * math.cos(DELTA))
        return self._world(offset, 0.0), _outward(offset)

    def tighten_distance(self, upper_bound):
        """接受调用方由完整外包域证明的距离上界，不消耗检测轮数。"""
        if (
            isinstance(upper_bound, bool)
            or not isinstance(upper_bound, (int, float))
            or not math.isfinite(upper_bound)
            or upper_bound < 0
        ):
            raise ValueError("A tightened distance needs a finite nonnegative upper bound")
        self.distance = min(self.distance, _outward(upper_bound))

    def probe_points(self):
        return [
            self._world(self.probe_x * self.distance, sign * self.probe_y * self.distance)
            for sign in (-1, 1)
        ]

    def positive(self, point, bearing):
        point = finite_point(point)
        bearing = self._bearing(bearing)
        if not any(math.dist(point, probe) <= 10 * TOL for probe in self.probe_points()):
            raise ValueError("Positive contraction requires one of the current certified probes")
        self.distance = _outward(self.distance * self.positive_factor)
        self.anchor, self.bearing = point, bearing
        self.rounds += 1

    def both_negative(self):
        """Call only after BOTH current probes returned accepted no_signal."""
        self.distance = _outward(self.distance * self.negative_factor)
        self.rounds += 1

    def snapshot(self):
        return {
            "anchor": self.anchor,
            "bearing_deg": self.bearing,
            "distance_bound_m": self.distance,
            "half_angle_deg": ANGLE_ERROR,
            "rounds": self.rounds,
            "positive_factor": self.positive_factor,
            "negative_factor": self.negative_factor,
            "probe_x": self.probe_x,
            "probe_y": self.probe_y,
        }


def _angle_difference(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def _direction_samples(position, positives, close_negatives, maximum=6):
    """采样所有相容朝向弧及闭端点；阴性要求严格背向，样本不能用于排除。"""
    pv = [(p[0] - position[0], p[1] - position[1]) for p in positives]
    nv = [(p[0] - position[0], p[1] - position[1]) for p in close_negatives]
    if any(math.hypot(x, y) <= 1e-12 for x, y in nv):
        return []
    endpoints = {0.0}
    for x, y in pv + nv:
        if math.hypot(x, y) > 1e-12:
            angle = math.degrees(math.atan2(y, x))
            endpoints.update(((angle - 90.0) % 360.0, (angle + 90.0) % 360.0))
    boundaries = sorted(endpoints)
    candidates = list(boundaries)
    for a, b in zip(boundaries, boundaries[1:] + [boundaries[0] + 360.0]):
        candidates.append(((a + b) / 2.0) % 360.0)
    valid = []
    for phi in sorted(set(candidates)):
        nx, ny = math.cos(math.radians(phi)), math.sin(math.radians(phi))
        if all(nx * x + ny * y >= -1e-9 for x, y in pv) and all(nx * x + ny * y < -1e-9 for x, y in nv):
            valid.append(phi)
    if len(valid) <= maximum:
        return valid
    return [valid[round(k * (len(valid) - 1) / (maximum - 1))] for k in range(maximum)]


def _sample_positions(state, maximum):
    if not state.polygon:
        return []
    hull = convex_hull(state.polygon)
    centroid = (sum(p[0] for p in hull) / len(hull), sum(p[1] for p in hull) / len(hull))
    candidates = [centroid, mec(hull)[0]]
    for p in hull:
        for weight in (0.25, 0.5, 0.75, 0.98, 1.0):
            candidates.append(
                (
                    centroid[0] + weight * (p[0] - centroid[0]),
                    centroid[1] + weight * (p[1] - centroid[1]),
                )
            )
    candidates = list(dict.fromkeys(candidates))
    if len(candidates) <= maximum:
        return candidates
    if maximum == 1:
        return candidates[:1]
    ordered = sorted(candidates[1:])
    if maximum == 2:
        return [centroid, ordered[len(ordered) // 2]]
    return [centroid] + [
        ordered[round(k * (len(ordered) - 1) / (maximum - 2))] for k in range(maximum - 1)
    ]


def _position_matches_positive_history(state, position):
    if math.hypot(*position) > TARGET_RADIUS + 1e-7 or not state.contains(position):
        return False
    for observation in state.observations:
        result = observation["result"]
        if result == "no_signal":
            continue
        p = observation["position"]
        distance = math.dist(p, position)
        if distance > MAX_RECEPTION_RADIUS + 1e-7:
            return False
        if result == "near" and distance > 5.0 + 1e-7:
            return False
        if result == "direction":
            if distance <= 5.0:
                return False
            bearing = math.degrees(math.atan2(position[1] - p[1], position[0] - p[0]))
            if _angle_difference(bearing, observation["bearing"]) > ANGLE_ERROR + 1e-9:
                return False
    return all(math.dist(position, p) > 20.0 for p in state.failed_clear)


def joint_hypotheses(state, max_positions=24):
    """按完整公开历史筛选位置、半径和朝向情景；空样本不改变任何几何证书。"""
    if isinstance(max_positions, bool) or not isinstance(max_positions, int) or max_positions < 1:
        raise ValueError("max_positions must be a positive integer")
    hypotheses = []
    if state.status in ("CLEARED", "ABSENT"):
        return hypotheses
    for position in _sample_positions(state, max_positions):
        if not _position_matches_positive_history(state, position):
            continue
        lower = max([1000.0] + [math.dist(position, p) for p in state.positive])
        if lower > MAX_RECEPTION_RADIUS:
            continue
        negative_distances = [(p, math.dist(position, p)) for p in state.negative]
        radii = {lower, (lower + MAX_RECEPTION_RADIUS) / 2.0, MAX_RECEPTION_RADIUS}
        for _, distance in negative_distances:
            if lower < distance < MAX_RECEPTION_RADIUS:
                radii.add(math.nextafter(distance, -math.inf))
        radii = sorted(radii)
        if len(radii) > 4:
            radii = [radii[round(k * (len(radii) - 1) / 3)] for k in range(4)]
        for radius in radii:
            close_negatives = [p for p, distance in negative_distances if distance <= radius]
            if not close_negatives:
                hypotheses.append({"position": position, "heading_deg": None, "radius": radius})
            for heading in _direction_samples(position, state.positive, close_negatives):
                hypotheses.append({"position": position, "heading_deg": heading, "radius": radius})
    return hypotheses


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
            if (
                isinstance(station_index, bool)
                or not isinstance(station_index, int)
                or not 0 <= station_index < len(stations())
            ):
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
        self.observations.append(
            {"position": point, "result": result, "bearing": bearing, "station_index": station_index}
        )

    def contains(self, point):
        """Position safety enclosure membership; never used with hidden truth by policy."""
        return point_in_polygon(point, self.polygon)

    def restrict_range(self, anchor, distance):
        """以已有阳性锚点和成对检测证明的距离裁剪，普通阴性不能调用。"""
        anchor = finite_point(anchor)
        if (
            self.status != "ACTIVE"
            or isinstance(distance, bool)
            or not isinstance(distance, (int, float))
            or not math.isfinite(distance)
            or not 0 < distance <= MAX_RECEPTION_RADIUS
        ):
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
        return math.nextafter(max(math.dist(anchor, vertex) for vertex in self.polygon) + TOL, math.inf)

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
        return [
            {"index": cell["index"], "center": cell["center"], "polygon": list(cell["polygon"])}
            for cell in self._fallback
        ]

    def certain_cell_impossible(self, cell):
        """仅当全格违反阳性半平面或全格落入已失败清除圆时跳过。"""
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
        """按完整公开历史筛选位置、半径和朝向情景；空样本不改变任何几何证书。"""
        return joint_hypotheses(self, max_positions)

    def scoring_hypotheses(self):
        """共享的有限费用情景；不能用于清除或排除证书。"""
        hypotheses = self.joint_hypotheses(max_positions=10)
        if len(hypotheses) > 24:
            hypotheses = [hypotheses[round(k * (len(hypotheses) - 1) / 23)] for k in range(24)]
        return hypotheses

    def snapshot(self):
        return {
            "channel": self.channel,
            "status": self.status,
            "polygon": list(self.polygon),
            "positive": list(self.positive),
            "negative": list(self.negative),
            "observations": list(self.observations),
            "failed_clear": list(self.failed_clear),
            "station_no_signal": sorted(self.station_no_signal),
            "first_direction": self.first_direction,
            "near_position": self.near_position,
            "extra_measurements": self.extra_measurements,
            "certified_ranges": list(self.certified_ranges),
            "joint_representation": "complete history plus finite scoring samples; positive bearings and certified ranges",
        }
