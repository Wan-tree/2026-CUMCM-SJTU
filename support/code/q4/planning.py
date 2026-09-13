"""开放站序、认证探针对与可选补测的有限情景费用比较。"""

from __future__ import annotations
from functools import lru_cache
import math
from .geometry import ANGLE_ERROR, intersect_polygon, wedge_constraints, mec, stations


def station_route_length(order):
    """Length in metres of an open route of canonical station identities."""
    points = stations()
    return math.fsum(math.dist(points[a], points[b]) for a, b in zip(order, order[1:]))


def _nearest_neighbor(distances):
    order = [0]
    remaining = set(range(1, len(distances)))
    while remaining:
        following = min(remaining, key=lambda j: (distances[order[-1]][j], j))
        order.append(following)
        remaining.remove(following)
    return order


def _two_opt(order, distances, max_passes):
    """固定起点的开放路径 2-opt，允许反转后缀；只采纳完整路径严格缩短。"""
    order = list(order)
    count = len(order)
    length = lambda route: math.fsum(distances[a][b] for a, b in zip(route, route[1:]))
    for _ in range(max_passes):
        best_delta, best_pair = -1e-9, None
        for start in range(1, count - 1):
            previous, first = order[start - 1], order[start]
            for finish in range(start + 1, count):
                last = order[finish]
                delta = distances[previous][last] - distances[previous][first]
                if finish + 1 < count:
                    following = order[finish + 1]
                    delta += distances[first][following] - distances[last][following]
                if delta < best_delta:
                    best_delta, best_pair = delta, (start, finish)
        if best_pair is None:
            break
        start, finish = best_pair
        candidate = order[:start] + list(reversed(order[start : finish + 1])) + order[finish + 1 :]
        if length(candidate) >= length(order):
            break
        order = candidate
    return tuple(order)


@lru_cache(maxsize=16, typed=True)
def optimize_station_order(max_passes=32):
    """比较原序、最近邻及各自 2-opt 结果，保留起点为 0 的完整站序。"""
    if type(max_passes) is not int or not 0 <= max_passes <= 128:
        raise ValueError("max_passes must be an integer in [0,128]")
    points = stations()
    distances = [[math.dist(a, b) for b in points] for a in points]
    original = tuple(range(len(points)))
    nearest = tuple(_nearest_neighbor(distances))
    candidates = [
        original,
        nearest,
        _two_opt(original, distances, max_passes),
        _two_opt(nearest, distances, max_passes),
    ]
    return min(candidates, key=lambda order: (station_route_length(order), order))


def optimize_remaining_station_order(current, remaining, max_passes=32):
    """从实际位置重排全部剩余站点；保留原序作为比较候选。"""
    remaining = tuple(remaining)
    if len(remaining) <= 1:
        return remaining
    canonical = stations()
    points = [tuple(current)] + [canonical[index] for index in remaining]
    distances = [[math.dist(a, b) for b in points] for a in points]
    original = tuple(range(len(points)))
    nearest = tuple(_nearest_neighbor(distances))
    candidates = [
        original,
        nearest,
        _two_opt(original, distances, max_passes),
        _two_opt(nearest, distances, max_passes),
    ]

    def cost(order):
        return math.fsum(distances[a][b] for a, b in zip(order, order[1:]))

    best = min(candidates, key=lambda order: (cost(order), order))
    return tuple(remaining[index - 1] for index in best[1:])


PAIRS = (
    (0.5, 0.08),
    (0.35, 0.04),
    (0.40, 0.06),
    (0.45, 0.04),
    (0.55, 0.04),
    (0.6, 0.06),
    (0.65, 0.06),
    (0.5, 0.04),
    (0.5, 0.12),
    (0.5, 0.18),
    (0.65, 0.15),
)


def visible(point, hypothesis):
    q = hypothesis["position"]
    if math.dist(point, q) > hypothesis["radius"]:
        return False
    phi = hypothesis["heading_deg"]
    if phi is None:
        return True
    theta = math.radians(phi)
    return ((point[0] - q[0]) * math.cos(theta) + (point[1] - q[1]) * math.sin(theta)) >= 0


def remaining_cost(point, source, polygon):
    if not polygon:
        return 1000.0
    center, radius = mec(polygon)
    # Conservative polygon remains unmodified in the real controller. Here
    # the finite scenario supplies only a travel-cost prediction.
    steps = max(0, math.ceil(math.log(max(radius, 20.0) / 20.0) / math.log(1 / 0.51)))
    return max(0.0, math.dist(point, source) - 19.0) / 5.0 + 6 * steps + 0.20 * max(0.0, radius - 20.0)


def choose_pair(state, certificate, current, remaining_rounds):
    hypotheses = state.scoring_hypotheses()
    options = []
    initial = certificate.snapshot()
    for a, b in PAIRS:
        if not certificate.configure(a, b, remaining_rounds):
            continue
        points = sorted(certificate.probe_points(), key=lambda p: math.dist(current, p))
        if any(math.hypot(*p) > 3000 - 1e-5 for p in points):
            continue
        values = []
        for hypothesis in hypotheses:
            source = hypothesis["position"]
            travel, previous, found = 0.0, current, False
            # Switching to this source is identical for all pair choices.
            # It is omitted from ranking; the client still bills the real switch.
            for p in points:
                travel += math.dist(previous, p) / 5.0 + 5.0
                previous = p
                if visible(p, hypothesis):
                    if math.dist(p, source) <= 5:
                        values.append(travel + 5.0)
                    else:
                        bearing = math.degrees(math.atan2(source[1] - p[1], source[0] - p[0])) % 360
                        forecasts = []
                        for error in (-0.8, 0.0, 0.8):
                            poly = intersect_polygon(
                                state.polygon, wedge_constraints(*p, bearing + error, ANGLE_ERROR)
                            )
                            forecasts.append(remaining_cost(p, source, poly))
                        values.append(travel + sum(forecasts) / len(forecasts) + 5.0)
                    found = True
                    break
            if not found:
                r = certificate.distance * certificate.negative_factor / 2.0
                steps = max(0, math.ceil(math.log(max(r, 20.0) / 20.0) / math.log(1 / 0.51)))
                values.append(
                    travel
                    + math.dist(previous, source) / 5.0
                    + 6 * steps
                    + 0.2 * max(0.0, r - 20.0)
                    + 5.0
                )
        if values:
            score = sum(values) / len(values)
        else:
            # No samples is an ordinary scoring fallback, never infeasibility.
            score = 0.0 if (a, b) == (0.5, 0.08) else math.inf
        options.append((score, a, b))
    best = min(options, default=(0.0, 0.5, 0.08))
    if not certificate.configure(best[1], best[2], remaining_rounds):
        raise RuntimeError("No budget-certified probe pair available")
    return {
        "before": initial,
        "a": best[1],
        "b": best[2],
        "score": best[0],
        "hypothesis_count": len(hypotheses),
        "candidate_count": len(options),
        "certificate": certificate.snapshot(),
    }


EXTRA_LIMIT = 3
MARGIN = 5.0


def terminal(point, q, poly):
    if not poly:
        return 1000.0
    center, radius = mec(poly)
    if radius <= 20 - 1e-5:
        # Moving toward the observation point within the clear-center disk
        # keeps a covering radius <=20; this is a forecast only.
        return max(0.0, math.dist(point, center) - (20 - radius)) / 5.0 + 5.0
    return remaining_cost(point, q, poly) + 5.0


def positive_value(state, p, h):
    q = h["position"]
    if math.dist(p, q) <= 5:
        return 5.0
    angle = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))
    return (
        sum(
            terminal(
                p, q, intersect_polygon(state.polygon, wedge_constraints(*p, angle + err, ANGLE_ERROR))
            )
            for err in (-0.8, 0.0, 0.8)
        )
        / 3.0
    )


def pair_forecast(state, cert, start, h):
    cost = 0.0
    previous = start
    for p in sorted(cert.probe_points(), key=lambda p: math.dist(start, p)):
        cost += math.dist(previous, p) / 5.0 + 5.0
        previous = p
        if visible(p, h):
            return cost + positive_value(state, p, h)
    r = cert.distance * cert.negative_factor / 2.0
    steps = max(0, math.ceil(math.log(max(r, 20.0) / 20.0) / math.log(1 / 0.51)))
    return cost + math.dist(previous, h["position"]) / 5.0 + 6 * steps + 0.2 * max(0.0, r - 20.0) + 5.0


def candidates(state, cert, current):
    theta = math.radians(cert.bearing)
    v = (math.cos(theta), math.sin(theta))
    w = (-v[1], v[0])
    center, _ = state.circle()
    points = [current]
    # Short baseline sideways from the dog or from a modest forward step.
    for advance in (0.0, 0.15, 0.3):
        origin = (
            current[0] + advance * cert.distance * v[0],
            current[1] + advance * cert.distance * v[1],
        )
        for side in (-150.0, -75.0, 75.0, 150.0):
            points.append((origin[0] + side * w[0], origin[1] + side * w[1]))
    # Lateral views of the estimated feasible set center.
    for side in (-150.0, -75.0, 75.0, 150.0):
        points.append((center[0] + side * w[0], center[1] + side * w[1]))
    return [
        p
        for p in points
        if math.hypot(*p) < 3000 - 1e-5
        and math.dist(p, current) <= 600.0
        and all(math.dist(p, o["position"]) > 1e-5 for o in state.observations)
    ]


def choose_single(state, cert, current, extra_count):
    if extra_count >= EXTRA_LIMIT:
        return None
    hypotheses = state.scoring_hypotheses()
    if not hypotheses:
        return None
    baseline = sum(pair_forecast(state, cert, current, h) for h in hypotheses) / len(hypotheses)
    best = None
    for p in candidates(state, cert, current):
        values = []
        positives = 0
        for h in hypotheses:
            if visible(p, h):
                positives += 1
                future = positive_value(state, p, h)
            else:
                # No ordinary negative alters a geometric constraint.
                future = pair_forecast(state, cert, p, h)
            values.append(math.dist(current, p) / 5.0 + 5.0 + future)
        cost = sum(values) / len(values)
        if cost + MARGIN < baseline and (best is None or cost < best["score"]):
            best = {
                "point": p,
                "score": cost,
                "baseline": baseline,
                "positive_fraction": positives / len(hypotheses),
                "old_certificate": cert.snapshot(),
                "extra_before": extra_count,
            }
    return best
