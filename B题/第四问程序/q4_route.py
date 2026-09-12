"""Deterministic open-path improvement over the certified discovery stations.

Station identities always index q4_geometry.stations(). Reordering never
changes a coordinate or drops an unresolved station. The original snake is
an explicit candidate, so the selected origin-first path cannot be longer.
This is a bounded heuristic, not a claim of global travelling-salesman
optimality. Station-batched servicing remains the controller's responsibility.
"""
from __future__ import annotations

from functools import lru_cache
import math

from q4_geometry import stations


def station_route_length(order):
    """Length in metres of an open route of canonical station identities."""
    points = stations()
    return math.fsum(math.dist(points[a], points[b])
                     for a, b in zip(order, order[1:]))


def _nearest_neighbor(distances):
    order = [0]
    remaining = set(range(1, len(distances)))
    while remaining:
        following = min(remaining, key=lambda j: (distances[order[-1]][j], j))
        order.append(following)
        remaining.remove(following)
    return order


def _two_opt(order, distances, max_passes):
    """Best-improvement 2-opt for an OPEN path, with origin fixed at index 0.

    A suffix reversal is allowed and changes only one boundary edge. There
    is deliberately no artificial closing edge from the final point to 0.
    Every accepted change lowers the measured full path, including after
    round-off. At most max_passes reversals are made for each input route.
    """
    order = list(order)
    count = len(order)
    length = lambda route: math.fsum(distances[a][b]
                                    for a, b in zip(route, route[1:]))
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
        candidate = order[:start] + list(reversed(order[start:finish + 1])) + order[finish + 1:]
        if length(candidate) >= length(order):
            break
        order = candidate
    return tuple(order)


@lru_cache(maxsize=16, typed=True)
def optimize_station_order(max_passes=32):
    """Return all canonical station IDs, with ID 0 first, as a tuple.

    Compare the original snake, nearest-neighbor route, and a bounded 2-opt
    improvement of each. The full-length check retains the original route
    as a safety candidate. A cached immutable tuple makes repeated planning
    independent of callers' mutations and avoids repeating static work.
    """
    if type(max_passes) is not int or not 0 <= max_passes <= 128:
        raise ValueError("max_passes must be an integer in [0,128]")
    points = stations()
    distances = [[math.dist(a, b) for b in points] for a in points]
    original = tuple(range(len(points)))
    nearest = tuple(_nearest_neighbor(distances))
    candidates = [original, nearest,
                  _two_opt(original, distances, max_passes),
                  _two_opt(nearest, distances, max_passes)]
    return min(candidates, key=lambda order: (station_route_length(order), order))


def optimize_remaining_station_order(current, remaining, max_passes=32):
    """Replan the complete remaining open path from the actual robot position.

    The previous suffix is explicitly retained, so this estimate cannot worsen
    the remaining station-only path. No station or channel evidence is removed.
    The synthetic origin is only a planning point, never a discovery station.
    """
    remaining = tuple(remaining)
    if len(remaining) <= 1:
        return remaining
    canonical = stations()
    points = [tuple(current)] + [canonical[index] for index in remaining]
    distances = [[math.dist(a, b) for b in points] for a in points]
    original = tuple(range(len(points)))
    nearest = tuple(_nearest_neighbor(distances))
    candidates = [original, nearest,
                  _two_opt(original, distances, max_passes),
                  _two_opt(nearest, distances, max_passes)]
    def cost(order):
        return math.fsum(distances[a][b] for a, b in zip(order, order[1:]))
    best = min(candidates, key=lambda order: (cost(order), order))
    return tuple(remaining[index - 1] for index in best[1:])
