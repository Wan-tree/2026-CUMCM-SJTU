"""主动测点与任务路线。情景加权只用于排序，完成性由独立证书保证。"""
from __future__ import annotations

import math
import time
from .geometry import convex_hull, finite_point, wedge_constraints
from .state import CLEAR_RADIUS, DELTA_DEG, circle_from_direction, circle_from_vertices, continuation_cost, shrink_steps

QUADRATURE = ((2.0 / 3.0, 1.0 / 6.0, 1.0 / 6.0), (1.0 / 6.0, 2.0 / 3.0, 1.0 / 6.0), (1.0 / 6.0, 1.0 / 6.0, 2.0 / 3.0))


def route_nodes(state, fallback, deadline, max_nodes=7):
    points = []
    for cell in state.cells:
        if time.monotonic() >= deadline:
            return [(tuple(fallback), 1.)]
        hull = convex_hull(cell)
        if len(hull) < 3:
            continue
        first = hull[0]
        for second, third in zip(hull[1:], hull[2:]):
            area = abs((second[0]-first[0])*(third[1]-first[1])
                       -(second[1]-first[1])*(third[0]-first[0])) / 2
            if area <= 1e-12:
                continue
            for a,b,c in QUADRATURE:
                point = a*first[0]+b*second[0]+c*third[0], a*first[1]+b*second[1]+c*third[1]
                if math.hypot(*point) > 1800.:
                    continue
                lower = max(1000., max((math.dist(point, p) for p in state.positive), default=0.))
                upper = min(1500., min((math.dist(point, p) for p in state.negative), default=math.inf))
                weight = area * max(0., upper-lower)
                if weight > 0.:
                    points.append((point,weight))
    mass = math.fsum(w for _,w in points)
    if not points or mass <= 0. or time.monotonic() >= deadline:
        return [(tuple(fallback), 1.)]
    center = tuple(math.fsum(p[k]*w for p,w in points)/mass for k in (0,1))
    xx = math.fsum(w*(p[0]-center[0])**2 for p,w in points)
    yy = math.fsum(w*(p[1]-center[1])**2 for p,w in points)
    xy = math.fsum(w*(p[0]-center[0])*(p[1]-center[1]) for p,w in points)
    angle = .5*math.atan2(2*xy,xx-yy)
    u = math.cos(angle),math.sin(angle)
    points.sort(key=lambda pair:pair[0][0]*u[0]+pair[0][1]*u[1])
    target_mass = mass/max_nodes
    bins=[]
    bx=by=bm=0.
    for point,weight in points:
        while weight > 1e-13*mass:
            take = min(weight, max(0.,target_mass-bm)) if len(bins)<max_nodes-1 else weight
            if take <= 1e-13*mass:
                bins.append(((bx/bm,by/bm),bm/mass))
                bx=by=bm=0.
                continue
            bx+=take*point[0];by+=take*point[1];bm+=take;weight-=take
    if bm:
        bins.append(((bx/bm,by/bm),bm/mass))
    return bins


def mean(nodes):
    mass=math.fsum(w for _,w in nodes)
    return tuple(math.fsum(p[k]*w for p,w in nodes)/mass for k in (0,1))


def open_route(points, start, deadline=math.inf, scenarios=None):
    """Deterministic multistart nearest-neighbour and open-path 2-opt."""
    keys = sorted(points)
    if not keys:
        return [], 0.
    if scenarios is None:
        distance = {(i, j): math.dist(points[i], points[j]) for i in keys for j in keys}
        entry = {i: math.dist(start, points[i]) for i in keys}
    else:
        distance = {(i,j): (0. if i==j else sum(a*b*math.dist(p,q)
            for p,a in scenarios[i] for q,b in scenarios[j])) for i in keys for j in keys}
        entry = {i:sum(w*math.dist(start,p) for p,w in scenarios[i]) for i in keys}

    def length(route):
        return entry[route[0]] + sum(distance[a, b] for a, b in zip(route, route[1:]))

    best = None
    seeds = sorted(keys, key=lambda k: (entry[k], k))[:6]
    for first in seeds:
        pending = set(keys) - {first}
        route = [first]
        while pending:
            nxt = min(pending, key=lambda k: (distance[route[-1], k], k))
            route.append(nxt)
            pending.remove(nxt)
        for _ in range(12):
            improved = False
            for a in range(len(route) - 1):
                for b in range(a + 1, len(route)):
                    before = entry[route[a]] if a == 0 else distance[route[a - 1], route[a]]
                    after = entry[route[b]] if a == 0 else distance[route[a - 1], route[b]]
                    if b + 1 < len(route):
                        before += distance[route[b], route[b + 1]]
                        after += distance[route[a], route[b + 1]]
                    if after < before - 1e-8:
                        route[a:b + 1] = reversed(route[a:b + 1])
                        improved = True
                if time.monotonic() >= deadline:
                    break
            if not improved or time.monotonic() >= deadline:
                break
        candidate = (length(route), route)
        if best is None or candidate < best:
            best = candidate
        if time.monotonic() >= deadline:
            break
    return best[1], best[0]


def _expired(deadline):
    return deadline is not None and time.monotonic() >= deadline


def _clip(poly, plane):
    """Linear convex clipping; scenario geometry is never installed as evidence."""
    if not poly:
        return []
    a, b, c = plane
    c -= 1e-8
    result = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        fp, fq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if fp >= 0:
            result.append(p)
        if (fp >= 0) != (fq >= 0):
            ratio = fp / (fp - fq)
            result.append((p[0] + ratio * (q[0] - p[0]),
                           p[1] + ratio * (q[1] - p[1])))
    return result


def _read(circle, position, current_channel, target_channel, remaining_measures):
    center = finite_point(circle["center"])
    radius = float(circle["radius"])
    if not math.isfinite(radius) or radius < 0:
        raise ValueError("Circle radius must be finite and nonnegative")
    for channel in (current_channel, target_channel):
        if isinstance(channel, bool) or not isinstance(channel, int) or not 1 <= channel <= 20:
            raise ValueError("Channels must be integers in 1..20")
    if (isinstance(remaining_measures, bool) or not isinstance(remaining_measures, int)
            or remaining_measures < 0):
        raise ValueError("Remaining measurements must be a nonnegative integer")
    return center, radius, finite_point(position)


def _distance_bound(hull, circle, point):
    # A norm is convex: enclosing every vertex encloses the whole convex hull.
    polygon_bound = max(math.dist(v, point) for v in hull) + 1e-7
    circle_bound = math.dist(circle["center"], point) + circle["radius"] + 1e-7
    return min(polygon_bound, circle_bound)


def verify_reception(vertices, point, positive_positions=()):
    """Independently certify reception using the fixed, unknown source radius.

    A previous positive at p proves R >= |q-p|, as well as R >= 1000.
    Only candidates farther from point than EVERY old positive can threaten
    reception. Their closed outer region is the halfplane intersection
      G = hull intersect {2*(p-point).q >= |p|^2-|point|^2 for each positive p}.
    If G is empty, or its farthest vertex is within 1000 m of point, all actual
    source locations are received. Equality is retained conservatively.

    positive_positions must contain actual positive observations for this same
    still-live channel; never supply measurements of other channels. The result
    is geometry evidence, with no sampled target or probabilistic assumption.
    """
    hull, point = convex_hull(vertices), finite_point(point)
    positive = [finite_point(p) for p in positive_positions]
    raw_bound = max(math.dist(v, point) for v in hull) + 1e-7
    if raw_bound <= 1000.:
        return {"guaranteed": True, "method": "minimum_reception_radius",
                "point": list(point), "distance_upper": raw_bound,
                "residual_distance_upper": raw_bound, "positive_count": len(positive)}
    residual = hull
    for old in positive:
        if old == point:
            return {"guaranteed": True, "method": "previous_positive_location",
                    "point": list(point), "distance_upper": min(1500., raw_bound),
                    "positive_count": len(positive)}
        a, b = 2 * (old[0] - point[0]), 2 * (old[1] - point[1])
        c = old[0] ** 2 + old[1] ** 2 - point[0] ** 2 - point[1] ** 2
        length = math.hypot(a, b)
        residual = _clip(residual, (a / length, b / length, c / length))
        if not residual:
            break
    residual_bound = max((math.dist(v, point) for v in residual), default=0.) + 1e-7
    guaranteed = bool(positive) and residual_bound <= 1000.
    return {"guaranteed": guaranteed, "method": "positive_radius_dominance",
            "point": list(point), "distance_upper": min(1500., raw_bound) if guaranteed else raw_bound,
            "residual_distance_upper": residual_bound, "positive_count": len(positive)}


def _targets(hull, circle):
    """Up to 17 deterministic representatives; no hidden truth or prior density."""
    origin = tuple(sum(p[k] for p in hull) / len(hull) for k in (0, 1))
    boundary = [hull[i * len(hull) // min(8, len(hull))]
                for i in range(min(8, len(hull)))]
    candidates = [origin] + boundary + [((origin[0] + p[0]) / 2,
                                        (origin[1] + p[1]) / 2) for p in boundary]
    return list(dict.fromkeys(p for p in candidates
                if math.dist(p, circle["center"]) <= circle["radius"] + 1e-5))


def _stable_targets(hull, circle):
    """Fixed long-axis slices avoid making vertex tessellation a source prior."""
    if len(hull) == 1:
        return hull
    a, b = max(((a, b) for i, a in enumerate(hull) for b in hull[i + 1:]),
               key=lambda pair: math.dist(*pair))
    size = math.dist(a, b)
    u = (b[0] - a[0]) / size, (b[1] - a[1]) / size
    v = -u[1], u[0]
    coordinates = [u[0] * p[0] + u[1] * p[1] for p in hull]
    low, high = min(coordinates), max(coordinates)
    cu = sum(u[k] * circle["center"][k] for k in (0, 1))
    cv = sum(v[k] * circle["center"][k] for k in (0, 1))
    result = []
    for fraction in (.02, .20, .50, .80, .98):
        x = low + fraction * (high - low)
        width_squared = circle["radius"] ** 2 - (x - cu) ** 2
        if width_squared < 0:
            continue
        section = _clip(_clip(hull, (u[0], u[1], x)), (-u[0], -u[1], -x))
        if not section:
            continue
        ys = [sum(v[k] * p[k] for k in (0, 1)) for p in section]
        span = math.sqrt(max(0., width_squared))
        bottom, top = max(min(ys), cv - span), min(max(ys), cv + span)
        if bottom > top:
            continue
        for cross_fraction in (.1, .5, .9):
            y = bottom + cross_fraction * (top - bottom)
            point = x * u[0] + y * v[0], x * u[1] + y * v[1]
            if not result or math.dist(point, result[-1]) > 1e-8:
                result.append(point)
    return result or _targets(hull, circle)


def _finish_cost(circle, point, quota):
    if shrink_steps(circle["radius"]) > quota:
        return math.inf
    if circle["radius"] <= CLEAR_RADIUS:
        travel = max(0., math.dist(circle["center"], point)
                     - (CLEAR_RADIUS - circle["radius"]))
        return travel / 5. + 5.
    return continuation_cost(circle, point, 1, 1)


def _strip_cover(poly, position, max_points):
    """Cheap complete optical cover of one oriented bounding rectangle.

    Cells partition the WHOLE rectangle, so this is not a vertices-only disk
    union check. Their fixed-height centers may slide along the long axis.
    This helper supplies a scenario terminal cost; it never changes evidence or
    the old-circle completion certificate. No large multi-axis search is used.
    """
    if not poly or max_points <= 0:
        return None
    if len(poly) == 1:
        return {"clear_points": [tuple(poly[0])], "clear_count_upper": 1,
                "worst_remaining_time_upper_s": math.dist(position, poly[0]) / 5. + 5.}
    p, q = max(zip(poly, poly[1:] + poly[:1]), key=lambda edge: math.dist(*edge))
    size = math.dist(p, q)
    if size <= 1e-10:
        return None
    axis = (q[0] - p[0]) / size, (q[1] - p[1]) / size
    normal = -axis[1], axis[0]
    xs = [sum(axis[k] * p[k] for k in (0, 1)) for p in poly]
    ys = [sum(normal[k] * p[k] for k in (0, 1)) for p in poly]
    left, right = min(xs) - 1e-7, max(xs) + 1e-7
    bottom, top = min(ys) - 1e-7, max(ys) + 1e-7
    half_height = (top - bottom) / 2
    if half_height >= CLEAR_RADIUS:
        return None
    half_span = math.sqrt(CLEAR_RADIUS ** 2 - half_height ** 2) - 1e-7
    length = right - left
    if length > 2 * half_span * max_points:
        return None
    y = (bottom + top) / 2
    best = None
    for count in range(1, max_points + 1):
        width = length / count
        if width > 2 * half_span:
            continue
        intervals = [(left + (i + 1) * width - half_span,
                      left + i * width + half_span) for i in range(count)]
        for reverse in (False, True):
            current = tuple(position)
            points, travel = [], 0.
            for low, high in reversed(intervals) if reverse else intervals:
                current_x = sum(axis[k] * current[k] for k in (0, 1))
                x = min(high, max(low, current_x))
                point = x * axis[0] + y * normal[0], x * axis[1] + y * normal[1]
                travel += math.dist(current, point)
                points.append(point)
                current = point
            cost = travel / 5. + 3. * (count - 1) + 5.
            if best is None or cost < best["worst_remaining_time_upper_s"]:
                best = {"clear_points": points, "clear_count_upper": count,
                        "worst_remaining_time_upper_s": cost,
                        "axis": axis, "bounds": [left, right, bottom, top]}
    return best


def _check_terminal_limit(value):
    if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 6:
        raise ValueError("terminal_cover_points must be an integer in 0..6")


def _score(hull, circle, position, point, current_channel, target_channel,
           remaining_measures, deadline, targets, production_acceptance=False,
           terminal_cover_points=0):
    """None means a complete, comparable set of scenarios was not evaluated."""
    move_cost = math.dist(position, point) / 5.
    immediate = move_cost + 5. + int(current_channel != target_channel)
    upper = _distance_bound(hull, circle, point)
    if production_acceptance:
        # Match controller._measure: its analytic distance bound uses the old
        # circle after a direction response, rather than the hull-only bound.
        upper = min(1500., math.dist(circle["center"], point) + circle["radius"] + 1e-7)
    costs = []
    for target in targets:
        if _expired(deadline):
            return None
        if math.dist(point, target) <= 5.:
            costs.extend([immediate + 5.] * 3)
            continue
        bearing = math.degrees(math.atan2(target[1] - point[1], target[0] - point[0]))
        for error in (-DELTA_DEG, 0., DELTA_DEG):
            if _expired(deadline):
                return None
            observed = bearing + error
            poly = hull
            for plane in wedge_constraints(*point, observed, DELTA_DEG):
                poly = _clip(poly, plane)
            if not poly:
                return None
            posterior = circle_from_vertices(poly, deadline=deadline)
            if posterior is None:
                return None
            analytic = circle_from_direction(point, observed, upper)
            if production_acceptance:
                selected = circle
                quota = remaining_measures - 1
                if (analytic["radius"] <= selected["radius"]
                        and shrink_steps(analytic["radius"]) <= quota
                        and continuation_cost(analytic, point, 1, 1)
                        <= continuation_cost(selected, point, 1, 1)):
                    selected = analytic
                if (posterior["radius"] <= selected["radius"]
                        and shrink_steps(posterior["radius"]) <= quota
                        and continuation_cost(posterior, point, 1, 1)
                        < continuation_cost(selected, point, 1, 1) - 1e-7):
                    selected = posterior
                future = _finish_cost(selected, point, quota)
            else:
                future = min(_finish_cost(c, point, remaining_measures - 1)
                             for c in (posterior, analytic, circle))
            if terminal_cover_points:
                optical = _strip_cover(poly, point, terminal_cover_points)
                if optical is not None:
                    future = min(future, optical["worst_remaining_time_upper_s"])
            if not math.isfinite(future):
                return None
            costs.append(immediate + future)
    if not costs:
        return None
    mean = sum(costs) / len(costs)
    # A mild tail penalty balances the chosen deterministic scenarios; this is
    # neither an expectation under a source distribution nor a robust bound.
    return {"estimated_cost": .85 * mean + .15 * max(costs),
            "scenario_mean_cost": mean, "scenario_max_cost": max(costs),
            "scenario_count": len(costs)}


def _certificate(hull, circle, position, point, current_channel,
                 target_channel, remaining_measures, positive_positions=()):
    old_steps = shrink_steps(circle["radius"])
    centered = math.dist(point, circle["center"]) <= 1e-7
    quota = old_steps if centered else old_steps + 1
    bound = _distance_bound(hull, circle, point)
    if quota > remaining_measures or old_steps == 0:
        return None
    reception = {"guaranteed": True, "method": "circle_or_hull_radius",
                 "distance_upper": bound, "point": list(point)}
    if bound > 1000.:
        reception = verify_reception(hull, point, positive_positions)
        if not reception["guaranteed"]:
            return None
        bound = min(bound, reception["distance_upper"])
    if centered:
        cost = continuation_cost(circle, position, current_channel, target_channel)
    else:
        cost = (math.dist(position, point) / 5. + 5.
                + int(current_channel != target_channel)
                + continuation_cost(circle, point, target_channel, target_channel))
    return {"point": list(point), "kind": "center" if centered else "active",
            "certified_reception": True, "distance_upper": bound,
            "reception_certificate": reception,
            "certified_upper_cost": cost, "required_measure_budget": int(quota),
            "certificate_kind": "circle_contraction" if centered else "old_circle_fallback",
            "estimated_cost": cost, "score_kind": "certified_fallback_only"}


def evaluate_measure_point(vertices, circle, position, point, current_channel,
                           target_channel, remaining_measures, deadline=None,
                           observed_positions=(), positive_positions=(),
                           extended_candidates=False, terminal_cover_points=0):
    """Evaluate a requested point, e.g. the robot's current shared stop.

    Return None for insufficient quota, unproved reception, repeated per-channel
    measurement, expired scoring, or already-clearable geometry. A returned
    certified_upper_cost is backed by the OLD circle continuation. estimated_cost
    uses finite scenarios solely for ranking; it is not a worst-case claim.
    """
    _, _, position = _read(circle, position, current_channel, target_channel, remaining_measures)
    _check_terminal_limit(terminal_cover_points)
    point = finite_point(point)
    if _expired(deadline) or any(math.dist(point, finite_point(p)) <= 1e-6
                                 for p in observed_positions):
        return None
    hull = convex_hull(vertices)
    result = _certificate(hull, circle, position, point, current_channel,
                          target_channel, remaining_measures, positive_positions)
    if result is None:
        return None
    scored = _score(hull, circle, position, point, current_channel, target_channel,
                    remaining_measures, deadline,
                    (_stable_targets if extended_candidates else _targets)(hull, circle),
                    production_acceptance=extended_candidates,
                    terminal_cover_points=terminal_cover_points)
    if scored is None:
        return None
    result.update(scored, score_kind="deterministic_scenarios")
    result["planner_mode"] = ("positive_radius_axis_slices_v1" if extended_candidates
                              else "pilot_vertex_scenarios")
    result["terminal_cover_points"] = terminal_cover_points
    return result


def _candidates(hull, circle, position, extended_candidates=False):
    center, radius = tuple(circle["center"]), circle["radius"]
    mean = tuple(sum(p[k] for p in hull) / len(hull) for k in (0, 1))
    xx = sum((p[0] - mean[0]) ** 2 for p in hull)
    yy = sum((p[1] - mean[1]) ** 2 for p in hull)
    xy = sum((p[0] - mean[0]) * (p[1] - mean[1]) for p in hull)
    angle = .5 * math.atan2(2 * xy, xx - yy)
    normal = -math.sin(angle), math.cos(angle)
    yield center
    offsets = sorted({min(100., .30 * radius), min(150., .50 * radius),
                      min(200., .75 * radius)})
    for offset in offsets:
        for sign in (-1, 1):
            yield (center[0] + sign * offset * normal[0],
                   center[1] + sign * offset * normal[1])
    yield position
    yield tuple((center[k] + position[k]) / 2 for k in (0, 1))
    # Find the first guaranteed-reception point on the segment to the center.
    if _distance_bound(hull, circle, position) > 999.9:
        lo, hi = 0., 1.
        for _ in range(18):
            fraction = (lo + hi) / 2
            point = tuple(position[k] + fraction * (center[k] - position[k]) for k in (0, 1))
            if _distance_bound(hull, circle, point) <= 999.9:
                hi = fraction
            else:
                lo = fraction
        yield tuple(position[k] + hi * (center[k] - position[k]) for k in (0, 1))
    if extended_candidates:
        distance = math.dist(position, center)
        if distance > 1e-6:
            forward = tuple((center[k] - position[k]) / distance for k in (0, 1))
            lateral = -forward[1], forward[0]
            # Five bases times three lateral choices; with the original <=10
            # points this is a deterministic cap of 25 generated candidates.
            fractions = [min(step / distance, 1.) for step in (100., 200., 300.)]
            fractions.extend((.25, .75))
            offset = min(50., .15 * radius)
            for fraction in fractions:
                base = tuple(position[k] + fraction * (center[k] - position[k]) for k in (0, 1))
                for sign in (0, -1, 1):
                    yield tuple(base[k] + sign * offset * lateral[k] for k in (0, 1))


def choose_measure(vertices, circle, position, current_channel, target_channel,
                   remaining_measures, deadline=None, observed_positions=(),
                   positive_positions=(), extended_candidates=False, terminal_cover_points=0):
    """Choose among <=10 candidates (<=25 when extended), preserving fallback.

    extended_candidates adds short forward/lateral moves and stable axis-slice
    scenarios (the default keeps the original pilot's choices and scoring).
    terminal_cover_points independently enables complete small optical covers
    in scenario scoring only; zero retains the original terminal model.
    A complete baseline scenario score is required before comparing alternatives.
    Expired/incomplete searches return the center certificate. No point is
    projected into the source disk: the interface permits exterior robot stops.
    """
    center, _, position = _read(circle, position, current_channel, target_channel, remaining_measures)
    _check_terminal_limit(terminal_cover_points)
    hull = convex_hull(vertices)
    best = _certificate(hull, circle, position, center, current_channel,
                        target_channel, remaining_measures, positive_positions)
    if best is None:
        return None
    best["baseline_estimated_cost"] = best["estimated_cost"]
    best["estimated_improvement"] = 0.
    mode = "positive_radius_axis_slices_v1" if extended_candidates else "pilot_vertex_scenarios"
    best["planner_mode"] = mode
    best["terminal_cover_points"] = terminal_cover_points
    if _expired(deadline):
        return best
    targets = (_stable_targets if extended_candidates else _targets)(hull, circle)
    baseline_score = _score(hull, circle, position, center, current_channel,
                            target_channel, remaining_measures, deadline, targets,
                            production_acceptance=extended_candidates,
                            terminal_cover_points=terminal_cover_points)
    if baseline_score is None:
        return best
    best.update(baseline_score, score_kind="deterministic_scenarios")
    baseline = best["estimated_cost"]
    best["baseline_estimated_cost"] = baseline
    seen = {center}
    observed = [finite_point(p) for p in observed_positions]
    evaluated = 1
    for candidate in _candidates(hull, circle, position, extended_candidates):
        if _expired(deadline):
            break
        if candidate in seen or any(math.dist(candidate, p) <= 1e-6 for p in observed):
            continue
        seen.add(candidate)
        result = _certificate(hull, circle, position, candidate, current_channel,
                              target_channel, remaining_measures, positive_positions)
        if result is None:
            continue
        score = _score(hull, circle, position, candidate, current_channel,
                       target_channel, remaining_measures, deadline, targets,
                       production_acceptance=extended_candidates,
                       terminal_cover_points=terminal_cover_points)
        if score is None:
            break
        evaluated += 1
        result.update(score, score_kind="deterministic_scenarios")
        if result["estimated_cost"] < best["estimated_cost"] - .25:
            best = result
    best["baseline_estimated_cost"] = baseline
    best["estimated_improvement"] = baseline - best["estimated_cost"]
    best["evaluated_candidates"] = evaluated
    best["planner_mode"] = mode
    best["terminal_cover_points"] = terminal_cover_points
    return best
