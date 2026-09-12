"""Replace fixed-station searches with certified visits to Voronoi regions.

The seven closed Voronoi cells cover the same 64-side outer source domain as
ChannelState.  A negative observation at an arbitrary point can discharge a
region only after the WHOLE current feasible intersection was within 1000 m.
Regions with empty residual geometry need no observation.  These certificates
do not pretend that the robot physically visited the original fixed station.
"""
from __future__ import annotations

import math
import time

from q3_geometry import clip_convex_hull, convex_hull, finite_point
from q3_state import TARGET_RADIUS, circle_polygon, polygon_halfplanes

RECEPTION_LOWER = 1000.0
DISTANCE_MARGIN = 1e-6
CENTER_RADIUS = 999.99999
AUDIT_TOL = 2e-7


def _clip_all(poly, planes):
    if not poly:
        return []
    poly = convex_hull(poly)
    for plane in planes:
        poly = clip_convex_hull(poly, plane)
        if not poly:
            break
    return poly


def build_regions(stations):
    """Return seven validated region dictionaries, or reject an unsafe layout.

    Each region includes its source-domain and Voronoi halfplanes in the
    common a*x+b*y >= c convention.  Closed, outward-tolerant clipping preserves
    ties and zero-area cells.  Each original station must cover its entire
    resulting outer polygon strictly within the minimum reception radius.
    """
    stations = [finite_point(point) for point in stations]
    if len(stations) != 7 or len(set(stations)) != 7:
        raise ValueError("Exactly seven distinct finite stations are required")
    domain = circle_polygon((0., 0.), TARGET_RADIUS, sides=64)
    domain_planes = polygon_halfplanes(domain)
    regions = []
    for index, station in enumerate(stations):
        planes = list(domain_planes)
        for other_index, other in enumerate(stations):
            if other_index == index:
                continue
            # |q-station| <= |q-other|, retaining equality on both regions.
            a, b = 2. * (station[0] - other[0]), 2. * (station[1] - other[1])
            c = station[0] ** 2 + station[1] ** 2 - other[0] ** 2 - other[1] ** 2
            length = math.hypot(a, b)
            planes.append((a / length, b / length, c / length))
        vertices = _clip_all(domain, planes)
        # Residual queries are frequent.  Keep the boundary of the completed
        # region, typically 6..18 planes, rather than clipping every feasible
        # fragment against all 64 original source-domain sides again.  The
        # polygon conversion expands outward, and its full initial-domain
        # intersection is re-audited below before it becomes the region.
        if vertices:
            planes = polygon_halfplanes(vertices)
            vertices = _clip_all(domain, planes)
        upper = max((math.dist(vertex, station) for vertex in vertices), default=0.)
        upper = upper + DISTANCE_MARGIN if vertices else 0.
        if upper >= RECEPTION_LOWER:
            raise ValueError("A station does not cover its entire outer responsibility region")
        regions.append({"index": index, "station": station,
                        "vertices": vertices, "halfplanes": planes,
                        "station_distance_upper": upper,
                        "source_domain_radius": TARGET_RADIUS,
                        "source_domain_sides": 64})
    return regions


def residual_vertices(cells, region):
    """All unique vertices of the complete feasible-cell/region intersection.

    The result can describe disconnected geometry.  It is not a target sample;
    each clipped point, segment and convex cell is retained regardless of area.
    Enclosing all returned vertices in one disk covers that complete union.
    """
    result, seen = [], set()
    for cell in cells:
        for vertex in _clip_all(cell, region["halfplanes"]):
            point = finite_point(vertex)
            if point not in seen:
                seen.add(point)
                result.append(point)
    return result


def _indices(regions, pending_indices):
    result = sorted(set(pending_indices))
    if any(isinstance(index, bool) or not isinstance(index, int)
           or not 0 <= index < len(regions) or regions[index]["index"] != index
           for index in result):
        raise ValueError("Pending region indices must refer to the supplied region list")
    return result


def covered_regions(cells, regions, point, pending_indices):
    """Map wholly coverable/empty pending regions to complete certificates.

    Empty intersections have requires_measurement=False and can be discharged
    immediately.  A nonempty certificate requires an actual observation: only
    no_signal excludes its source positions; positive feedback discovers the
    source and ends the channel's discovery phase.  A certificate alone never
    establishes absence.  Cells must be the state BEFORE that observation.
    """
    point = finite_point(point)
    # A caller may supply a generator; all regions need the same complete set.
    cells = [list(cell) for cell in cells]
    result = {}
    for index in _indices(regions, pending_indices):
        vertices = residual_vertices(cells, regions[index])
        upper = max((math.dist(vertex, point) for vertex in vertices), default=0.)
        upper = upper + DISTANCE_MARGIN if vertices else 0.
        if upper < RECEPTION_LOWER:
            result[index] = {
                "kind": "whole_discovery_region" if vertices else "empty_discovery_region",
                "region_index": index, "point": list(point),
                "requires_measurement": bool(vertices),
                "vertices": [list(vertex) for vertex in vertices],
                "distance_upper": upper,
                "reception_radius_lower_m": RECEPTION_LOWER,
            }
    return result


def closest_cover_point(vertices, current, deadline=None):
    """Nearest audited candidate in the intersection of safe reception disks.

    Returns None on empty geometry, infeasibility or deadline expiration.
    All circles have radius 999.99999 m.  The shared analytic projection checks
    radial projections and pairwise circle intersections, rather than fixing a
    MEC center.  Robot stops outside the source disk are explicitly allowed.
    """
    current = finite_point(current)
    if deadline is not None and not math.isfinite(deadline):
        raise ValueError("deadline must be a finite monotonic timestamp")
    if deadline is not None and time.monotonic() >= deadline:
        return None
    vertices = list(vertices)
    if not vertices:
        return None
    hull = convex_hull(vertices)
    from q3_clear_cover import _Deadline, _nearest_center
    try:
        point = _nearest_center(hull, current, CENTER_RADIUS, deadline, allow_outside=True)
    except _Deadline:
        return None
    if point is None or max(math.dist(vertex, point) for vertex in hull) + DISTANCE_MARGIN >= RECEPTION_LOWER:
        return None
    return tuple(point)


def verify_region_certificate(certificate, cells, regions, point=None):
    """Independently reconstruct and audit a PRE-observation region certificate.

    Recomputed residual geometry, not the certificate's vertex list, determines
    whole-region coverage.  This does not certify the observation result itself.
    """
    try:
        index = certificate["region_index"]
        _indices(regions, [index])
        center = finite_point(certificate["point"])
        if point is not None and math.dist(center, finite_point(point)) > AUDIT_TOL:
            raise ValueError("Certificate belongs to another observation point")
        vertices = residual_vertices(cells, regions[index])
        stored_vertices = [finite_point(vertex) for vertex in certificate["vertices"]]
        requires = certificate["requires_measurement"]
        if not isinstance(requires, bool) or requires != bool(vertices):
            raise ValueError("Empty-region and measurement obligations disagree")
        expected_kind = "whole_discovery_region" if vertices else "empty_discovery_region"
        if certificate["kind"] != expected_kind:
            raise ValueError("Wrong discovery certificate kind")
        if bool(stored_vertices) != bool(vertices):
            raise ValueError("Stored residual geometry is incomplete")
        if any(not any(math.dist(vertex, stored) <= AUDIT_TOL for stored in stored_vertices)
               for vertex in vertices):
            raise ValueError("A residual boundary vertex is missing from the certificate")
        measured = max((math.dist(vertex, center) for vertex in vertices), default=0.)
        required_upper = measured + DISTANCE_MARGIN if vertices else 0.
        upper = float(certificate["distance_upper"])
        if (not math.isfinite(upper) or upper < required_upper - 1e-10
                or upper >= RECEPTION_LOWER):
            raise ValueError("The complete residual region lacks a strict reception bound")
        if certificate["reception_radius_lower_m"] != RECEPTION_LOWER:
            raise ValueError("Wrong minimum reception radius")
        if any(math.dist(vertex, center) + DISTANCE_MARGIN >= RECEPTION_LOWER
               for vertex in stored_vertices):
            raise ValueError("Stored geometry extends beyond certified reception")
        return True
    except (KeyError, TypeError, IndexError, OverflowError) as error:
        raise ValueError("Malformed discovery-region certificate") from error
