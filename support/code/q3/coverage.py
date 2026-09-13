"""完整责任区接收证书与有限光学覆盖路线。"""
from __future__ import annotations

import math
import time
from .geometry import clip_polygon, convex_hull, finite_point, clip_convex_hull
from .state import TARGET_RADIUS, circle_polygon, polygon_halfplanes


CLEAR_RADIUS = 19.99999


DOMAIN_RADIUS = 1800.0


AUDIT_TOL = 2e-7


class _Deadline(Exception):
    pass


def _check(deadline):
    if deadline is not None and time.monotonic() >= deadline:
        raise _Deadline


def _circle_intersections(a, ra, b, rb):
    dx, dy = b[0] - a[0], b[1] - a[1]
    distance = math.hypot(dx, dy)
    if distance <= 1e-12 or distance > ra + rb + 1e-9 or distance < abs(ra - rb) - 1e-9:
        return ()
    along = (ra * ra - rb * rb + distance * distance) / (2 * distance)
    height_squared = ra * ra - along * along
    if height_squared < -1e-6:
        return ()
    height = math.sqrt(max(0., height_squared))
    x, y = a[0] + along * dx / distance, a[1] + along * dy / distance
    vx, vy = -dy * height / distance, dx * height / distance
    return ((x + vx, y + vy), (x - vx, y - vy))


def _nearest_center(vertices, target, radius, deadline, allow_outside=False):
    """Euclidean projection onto all vertex disks and the legal domain disk.

    The minimizer is the target, a radial projection onto one active circle,
    or an intersection of two active circles.  All candidates are audited.
    """
    disks = [(point, radius) for point in vertices]
    if not allow_outside:
        disks.append(((0., 0.), DOMAIN_RADIUS))

    def feasible(point):
        return (allow_outside or math.hypot(*point) <= DOMAIN_RADIUS + 1e-10) and all(math.dist(point, center) <= bound + AUDIT_TOL
                   for center, bound in disks)

    if feasible(target):
        return target
    best, best_distance = None, math.inf

    def consider(point):
        nonlocal best, best_distance
        norm = math.hypot(*point)
        if not allow_outside and norm > DOMAIN_RADIUS:
            point = tuple(value * DOMAIN_RADIUS / norm for value in point)
        distance = math.dist(point, target)
        if distance < best_distance and feasible(point):
            best, best_distance = point, distance

    for center, bound in disks:
        _check(deadline)
        distance = math.dist(target, center)
        if distance:
            consider(tuple(center[k] + (target[k] - center[k]) * bound / distance
                           for k in (0, 1)))
    # If one disk's radial projection is feasible and its own required move
    # attains the best distance, it already attains a universal lower bound.
    lower = max(max(0., math.dist(target, center) - bound) for center, bound in disks)
    if best is not None and best_distance <= lower + 1e-10:
        return best
    for i, (first, first_radius) in enumerate(disks):
        _check(deadline)
        for second, second_radius in disks[i + 1:]:
            _check(deadline)
            for point in _circle_intersections(first, first_radius, second, second_radius):
                consider(point)
    return best


def _axis_candidates(hull):
    if len(hull) == 1:
        return [(1., 0.)]
    pair = max(((a, b) for i, a in enumerate(hull) for b in hull[i + 1:]),
               key=lambda pair: math.dist(*pair))
    dx, dy = pair[1][0] - pair[0][0], pair[1][1] - pair[0][1]
    raw = [(dx, dy), (1., 0.)]
    # The longest hull edge is especially useful for long thin rectangles;
    # their diameter is slightly tilted and needlessly enlarges a slice.
    edges = [(b[0] - a[0], b[1] - a[1])
             for a, b in zip(hull, hull[1:] + hull[:1])]
    raw.extend(sorted(edges, key=lambda edge: math.hypot(*edge), reverse=True)[:2])
    result = []
    for dx, dy in raw:
        length = math.hypot(dx, dy)
        if not length:
            continue
        axis = dx / length, dy / length
        if axis[0] < -1e-12 or (abs(axis[0]) <= 1e-12 and axis[1] < 0):
            axis = -axis[0], -axis[1]
        if all(abs(axis[0] * old[1] - axis[1] * old[0]) > 1e-8 for old in result):
            result.append(axis)
    return result


def _bounds(hull, axis):
    ux, uy = axis
    x = [ux * point[0] + uy * point[1] for point in hull]
    y = [-uy * point[0] + ux * point[1] for point in hull]
    return min(x), max(x), min(y), max(y)


def _partition(hull, axis, bounds, nx, ny, deadline=None):
    ux, uy = axis
    xlo, xhi, ylo, yhi = bounds
    cells = []
    for ix in range(nx):
        for iy in range(ny):
            _check(deadline)
            left, right = xlo + (xhi - xlo) * ix / nx, xlo + (xhi - xlo) * (ix + 1) / nx
            low, high = ylo + (yhi - ylo) * iy / ny, ylo + (yhi - ylo) * (iy + 1) / ny
            poly = hull
            for halfplane in ((ux, uy, left), (-ux, -uy, -right),
                              (-uy, ux, low), (uy, -ux, -high)):
                poly = clip_polygon(poly, halfplane)
                if not poly:
                    break
            if poly:
                cells.append(((ix, iy), poly))
    return cells


def _orders(cells, position):
    indices = [index for index, _ in cells]
    by_index = dict(cells)
    seen = set()
    for transpose in (False, True):
        for reverse_a in (False, True):
            for reverse_b in (False, True):
                a, b = (1, 0) if transpose else (0, 1)
                order = sorted(indices, key=lambda index: (
                    -index[a] if reverse_a else index[a],
                    (-index[b] if reverse_b ^ bool(index[a] % 2) else index[b])))
                key = tuple(order)
                if key not in seen:
                    seen.add(key)
                    yield [by_index[index] for index in order], order


def _route_cost(points, position):
    distance = math.dist(position, points[0]) + sum(
        math.dist(a, b) for a, b in zip(points, points[1:]))
    return distance / 5. + 3. * (len(points) - 1) + 5.


def _route_with_exit_cost(points, position, exit_hint):
    """Include continuation after EACH possible first-success endpoint."""
    travelled, previous, worst = 0., position, 0.
    for index, point in enumerate(points):
        travelled += math.dist(previous, point)
        worst = max(worst, travelled / 5. + 3. * index + 5.
                    + math.dist(point, exit_hint) / 5.)
        previous = point
    return worst


def _smooth(points, cells, position, radius, deadline, exit_hint=None,
            allow_outside=False):
    """Feasible coordinate improvements consider both adjacent waypoints."""
    points = list(points)
    for direction in (range(len(points) - 1, -1, -1), range(len(points))):
        for index in direction:
            _check(deadline)
            previous = points[index - 1] if index else position
            following = points[index + 1] if index + 1 < len(points) else None
            targets = [previous] if following is None else [
                previous, following,
                ((previous[0] + following[0]) / 2, (previous[1] + following[1]) / 2)]
            if exit_hint is not None:
                targets.extend([exit_hint, ((previous[0] + exit_hint[0]) / 2,
                                           (previous[1] + exit_hint[1]) / 2)])

            def local_cost(point):
                if exit_hint is not None:
                    candidate_route = points[:index] + [point] + points[index + 1:]
                    return _route_with_exit_cost(candidate_route, position, exit_hint)
                return math.dist(previous, point) + (math.dist(point, following) if following else 0.)

            best = points[index]
            for target in targets:
                candidate = _nearest_center(cells[index], target, radius, deadline, allow_outside)
                if candidate is not None and local_cost(candidate) < local_cost(best) - 1e-10:
                    best = candidate
            points[index] = best
    return points


def plan_clear_cover(vertices, position, max_points=3, deadline=None,
                     clearance_radius=CLEAR_RADIUS, exit_hint=None,
                     allow_outside=False):
    """Return a complete certified route, or None if no route was completed.

    ``vertices`` may be all vertices of conservative cells; their convex hull
    is covered in full.  A deadline never returns a partially covered plan.
    The search is deliberately bounded to 1..6 clear calls and a few axes.
    ``exit_hint`` changes ranking to the worst clear-prefix plus travel from
    every possible successful clear endpoint to that fixed next stop.  The
    standalone clearing bound remains separately reported.  ``allow_outside``
    permits robot centers outside the source-domain disk; the complete supplied
    hull still must be covered.  Both options preserve the default search.
    """
    position = finite_point(position)
    exit_hint = finite_point(exit_hint) if exit_hint is not None else None
    if not isinstance(allow_outside, bool):
        raise ValueError("allow_outside must be boolean")
    if not isinstance(max_points, int) or isinstance(max_points, bool) or not 1 <= max_points <= 6:
        raise ValueError("max_points must be an integer from 1 to 6")
    if not math.isfinite(clearance_radius) or not 0 < clearance_radius <= 20. - 1e-6:
        raise ValueError("clearance_radius must leave at least 1e-6 m below the physical 20 m radius")
    if deadline is not None and not math.isfinite(deadline):
        raise ValueError("deadline must be a finite monotonic timestamp")
    hull = convex_hull(vertices)
    best = None
    try:
        _check(deadline)
        axes = _axis_candidates(hull)
        for count in range(1, max_points + 1):
            if exit_hint is None and best is not None and best["worst_remaining_time_upper_s"] <= 5. + 3. * (count - 1):
                break
            for axis in axes if count > 1 else axes[:1]:
                bounds = _bounds(hull, axis)
                for nx in range(1, count + 1):
                    if count % nx:
                        continue
                    ny = count // nx
                    cells = _partition(hull, axis, bounds, nx, ny, deadline)
                    if not cells:
                        continue
                    # A pair farther than two clear radii proves the slice
                    # impossible before any circle-intersection enumeration.
                    if any(any(math.dist(a, b) > 2. * clearance_radius + AUDIT_TOL
                               for i, a in enumerate(poly) for b in poly[i + 1:])
                           for _, poly in cells):
                        continue
                    for ordered_cells, indices in _orders(cells, position):
                        route, previous = [], position
                        for poly in ordered_cells:
                            _check(deadline)
                            point = _nearest_center(poly, previous, clearance_radius, deadline, allow_outside)
                            if point is None:
                                break
                            route.append(point)
                            previous = point
                        if len(route) != len(cells):
                            continue
                        # Save the completed greedy route BEFORE optional
                        # smoothing, so time expiration preserves a certificate.
                        certificate = {
                            "kind": "whole_convex_grid_partition",
                            "axis": list(axis), "bounds": list(bounds),
                            "grid_shape": [nx, ny],
                            "route_cell_indices": [list(index) for index in indices],
                            "clearance_radius_m": clearance_radius,
                            "domain_radius_m": DOMAIN_RADIUS,
                            "source_hull": [list(point) for point in hull],
                        }
                        if allow_outside:
                            certificate["allow_outside"] = True

                        def retain(points):
                            nonlocal best
                            cost = _route_cost(points, position)
                            score = cost if exit_hint is None else _route_with_exit_cost(points, position, exit_hint)
                            field = "worst_remaining_time_upper_s" if exit_hint is None else "route_with_exit_upper_s"
                            if best is None or score < best[field] - 1e-10:
                                best = {"status": "certified", "method": "small_convex_partition_free_centers",
                                        "clear_points": [tuple(point) for point in points],
                                        "clear_count_upper": len(points),
                                        "worst_remaining_time_upper_s": cost,
                                        "start_position": tuple(position),
                                        "coverage_certificate": certificate}
                                if exit_hint is not None:
                                    best.update(exit_hint=exit_hint, route_with_exit_upper_s=score)

                        retain(route)
                        if exit_hint is None and best["worst_remaining_time_upper_s"] <= 5. + 1e-10:
                            return best
                        if len(route) > 1 or exit_hint is not None:
                            retain(_smooth(route, ordered_cells, position, clearance_radius, deadline,
                                           exit_hint, allow_outside))
    except _Deadline:
        pass
    return best


def verify_cover(plan, vertices):
    """Reconstruct every partition cell and independently audit whole coverage.

    Raises ValueError on a malformed/incomplete certificate.  The supplied
    vertices, rather than cached certificate polygons, determine the region.
    """
    try:
        hull = convex_hull(vertices)
        certificate = plan["coverage_certificate"]
        if certificate["kind"] != "whole_convex_grid_partition":
            raise ValueError("Unsupported covering certificate")
        axis = finite_point(certificate["axis"])
        if abs(math.hypot(*axis) - 1.) > 1e-9:
            raise ValueError("Partition axis is not a unit vector")
        nx, ny = certificate["grid_shape"]
        if (not isinstance(nx, int) or isinstance(nx, bool) or not isinstance(ny, int)
                or isinstance(ny, bool) or nx < 1 or ny < 1 or nx * ny > 6):
            raise ValueError("Invalid grid shape")
        bounds = tuple(float(value) for value in certificate["bounds"])
        expected_bounds = _bounds(hull, axis)
        if len(bounds) != 4 or any(not math.isfinite(value) for value in bounds):
            raise ValueError("Invalid partition bounds")
        if any(abs(a - b) > AUDIT_TOL for a, b in zip(bounds, expected_bounds)):
            raise ValueError("Partition does not span the supplied hull")
        cells = dict(_partition(hull, axis, expected_bounds, nx, ny))
        indices = [tuple(index) for index in certificate["route_cell_indices"]]
        points = [finite_point(point) for point in plan["clear_points"]]
        if len(indices) != len(points) or len(set(indices)) != len(indices) or set(indices) != set(cells):
            raise ValueError("A whole partition cell is missing, duplicated or unassigned")
        radius = float(certificate["clearance_radius_m"])
        if not math.isfinite(radius) or not 0 < radius <= 20. - 1e-6:
            raise ValueError("Invalid certified clear radius")
        if certificate["domain_radius_m"] != DOMAIN_RADIUS:
            raise ValueError("Wrong legal domain")
        allow_outside = certificate.get("allow_outside", False)
        if not isinstance(allow_outside, bool):
            raise ValueError("Malformed center-domain option")
        for point, index in zip(points, indices):
            if not allow_outside and math.hypot(*point) > DOMAIN_RADIUS + AUDIT_TOL:
                raise ValueError("Clear center is outside the legal domain")
            if max(math.dist(point, vertex) for vertex in cells[index]) > radius + AUDIT_TOL:
                raise ValueError("One assigned convex cell is not wholly covered")
        if plan["clear_count_upper"] != len(points):
            raise ValueError("Incorrect clear count")
        actual = _route_cost(points, finite_point(plan["start_position"]))
        reported = float(plan["worst_remaining_time_upper_s"])
        if not math.isfinite(reported) or abs(actual - reported) > 1e-6:
            raise ValueError("Incorrect full-route cost")
        if "exit_hint" in plan or "route_with_exit_upper_s" in plan:
            exit_hint = finite_point(plan["exit_hint"])
            exit_cost = _route_with_exit_cost(points, finite_point(plan["start_position"]), exit_hint)
            reported_exit = float(plan["route_with_exit_upper_s"])
            if not math.isfinite(reported_exit) or abs(exit_cost - reported_exit) > 1e-6:
                raise ValueError("Incorrect bound over successful clear endpoints and exit travel")
        return True
    except (KeyError, TypeError, IndexError, OverflowError) as error:
        raise ValueError("Malformed covering certificate") from error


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
