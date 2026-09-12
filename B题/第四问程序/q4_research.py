"""Finite public-history Q4 hypotheses for ranking certified probe choices.

These samples do not exhaust the feasible state and must never certify
absence, remove source positions, or replace a geometric clearing proof.
"""
from __future__ import annotations

import math

from q4_geometry import ANGLE_ERROR, MAX_RECEPTION_RADIUS, TARGET_RADIUS, convex_hull, mec


def _angle_difference(a, b):
    return abs((a - b + 180.0) % 360.0 - 180.0)


def _direction_samples(position, positives, close_negatives, maximum=6):
    """Sample all feasible heading arcs, including 0/360 and closed endpoints.

    Arc endpoints come from dot-product sign changes. Midpoints represent
    open arcs; endpoints are checked separately because positive visibility
    includes boundaries, while negative visibility requires a strict back
    side. These are samples, not certified angular intervals for deletion.
    """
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
        if (all(nx * x + ny * y >= -1e-9 for x, y in pv)
                and all(nx * x + ny * y < -1e-9 for x, y in nv)):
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
            candidates.append((centroid[0] + weight * (p[0] - centroid[0]),
                               centroid[1] + weight * (p[1] - centroid[1])))
    candidates = list(dict.fromkeys(candidates))
    if len(candidates) <= maximum:
        return candidates
    if maximum == 1:
        return candidates[:1]
    ordered = sorted(candidates[1:])
    if maximum == 2:
        return [centroid, ordered[len(ordered) // 2]]
    return [centroid] + [ordered[round(k * (len(ordered) - 1) / (maximum - 2))]
                         for k in range(maximum - 1)]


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
    """Finite (position, fixed radius, fixed heading/type) scoring samples.

    Every returned hypothesis is checked against the complete history.
    Radius samples include the positive-distance lower bound AND larger
    radii; the lower bound is never treated as the hidden true radius.
    Finite samples omit feasible states and carry no worst-case guarantee.
    An empty return MUST NOT delete positions, clear a source or mark it
    absent; the conservative polygon and fixed fallback stay unchanged.
    """
    if (isinstance(max_positions, bool) or not isinstance(max_positions, int)
            or max_positions < 1):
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
