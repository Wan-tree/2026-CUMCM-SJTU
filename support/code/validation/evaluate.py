"""本地合成案例复算；控制器只接收注入传输的 SerialClient，不接触真值。"""

import argparse
from collections import Counter
import hashlib
import importlib
import json
import math
from pathlib import Path
import time

from client import SerialClient
from .environment import MockArena, generate_q3, generate_q4
from .summary import reference_rows


def point_in_convex_polygon(point, polygon, tolerance=1e-05):
    if not polygon:
        return False
    if len(polygon) == 1:
        return math.dist(point, polygon[0]) <= tolerance
    signs = []
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        length = math.dist(a, b)
        cross = (b[0] - a[0]) * (point[1] - a[1]) - (b[1] - a[1]) * (point[0] - a[0])
        if abs(cross) > tolerance * max(1.0, length):
            signs.append(cross > 0)
    if signs and any((sign != signs[0] for sign in signs)):
        return False
    if len(polygon) == 2:
        return (
            math.dist(point, polygon[0]) + math.dist(point, polygon[1])
            <= math.dist(*polygon) + tolerance
        )
    return True


def sector_retains(snapshot, point):
    if not isinstance(snapshot, dict):
        return None
    required = {"anchor", "bearing_deg", "distance_bound_m", "half_angle_deg"}
    if not required <= snapshot.keys():
        return None
    anchor, bound = (snapshot["anchor"], snapshot["distance_bound_m"])
    distance = math.dist(anchor, point)
    bearing = math.degrees(math.atan2(point[1] - anchor[1], point[0] - anchor[0]))
    return distance <= bound + 1e-06 and (
        distance < 1e-06
        or abs((bearing - snapshot["bearing_deg"] + 180) % 360 - 180)
        <= snapshot["half_angle_deg"] + 1e-07
    )


def _cover_number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or (not math.isfinite(value)):
        raise ValueError("nonfinite_cover_number")
    return float(value)


def _cover_point(value):
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise ValueError("malformed_cover_point")
    return tuple((_cover_number(x) for x in value))


def _cover_hull(vertices):
    points = sorted(set((_cover_point(p) for p in vertices)))
    if not points:
        raise ValueError("empty_cover_region")
    if len(points) <= 2:
        return points

    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def chain(sequence):
        result = []
        for point in sequence:
            while len(result) >= 2 and cross(result[-2], result[-1], point) <= 0:
                result.pop()
            result.append(point)
        return result

    return chain(points)[:-1] + chain(reversed(points))[:-1]


def _cover_clip(polygon, normal, boundary):
    if not polygon:
        return []
    result = []
    previous = polygon[-1]
    old = math.fsum((a * b for a, b in zip(normal, previous))) - boundary
    for point in polygon:
        new = math.fsum((a * b for a, b in zip(normal, point))) - boundary
        if (old >= -1e-10) != (new >= -1e-10):
            fraction = min(1.0, max(0.0, old / (old - new)))
            result.append(
                tuple((previous[k] + fraction * (point[k] - previous[k]) for k in (0, 1)))
            )
        if new >= -1e-10:
            result.append(point)
        previous, old = (point, new)
    return result


def _cover_geometry(plan, public_polygon):
    hull = _cover_hull(public_polygon)
    certificate = plan["coverage_certificate"]
    if (
        plan.get("status") != "certified"
        or certificate.get("kind") != "whole_convex_grid_partition"
    ):
        raise ValueError("unsupported_optical_cover_certificate")
    claimed = _cover_hull(certificate["source_hull"])
    if not all((point_in_convex_polygon(p, claimed, 2e-07) for p in hull)) or not all(
        (point_in_convex_polygon(p, hull, 2e-07) for p in claimed)
    ):
        raise ValueError("cover_hull_differs_from_public_state")
    axis = _cover_point(certificate["axis"])
    if abs(math.hypot(*axis) - 1.0) > 1e-09:
        raise ValueError("cover_axis_not_unit")
    nx, ny = certificate["grid_shape"]
    if any((type(n) is not int or n < 1 for n in (nx, ny))) or nx * ny > 6:
        raise ValueError("invalid_cover_grid")
    u, v = axis
    x = [math.fsum((u * p[0], v * p[1])) for p in hull]
    y = [math.fsum((-v * p[0], u * p[1])) for p in hull]
    expected = (min(x), max(x), min(y), max(y))
    bounds = tuple((_cover_number(b) for b in certificate["bounds"]))
    if len(bounds) != 4 or any((abs(a - b) > 2e-07 for a, b in zip(bounds, expected))):
        raise ValueError("cover_bounds_do_not_span_public_hull")
    cells = {}
    xlo, xhi, ylo, yhi = expected
    for ix in range(nx):
        for iy in range(ny):
            left, right = (xlo + (xhi - xlo) * ix / nx, xlo + (xhi - xlo) * (ix + 1) / nx)
            low, high = (ylo + (yhi - ylo) * iy / ny, ylo + (yhi - ylo) * (iy + 1) / ny)
            cell = hull
            for normal, boundary in (
                ((u, v), left),
                ((-u, -v), -right),
                ((-v, u), low),
                ((v, -u), -high),
            ):
                cell = _cover_clip(cell, normal, boundary)
            if cell:
                cells[ix, iy] = cell
    points = [_cover_point(p) for p in plan["clear_points"]]
    indices = []
    for index in certificate["route_cell_indices"]:
        if (
            not isinstance(index, (list, tuple))
            or len(index) != 2
            or any((type(i) is not int for i in index))
        ):
            raise ValueError("invalid_cover_cell_index")
        indices.append(tuple(index))
    if (
        not 1 <= len(points) <= 6
        or len(points) != len(indices)
        or len(set(indices)) != len(indices)
        or (set(indices) != set(cells))
    ):
        raise ValueError("cover_cells_missing_duplicated_or_unassigned")
    if type(plan["clear_count_upper"]) is not int or plan["clear_count_upper"] != len(points):
        raise ValueError("incorrect_cover_count")
    radius = _cover_number(certificate["clearance_radius_m"])
    if not 0 < radius <= 20.0 - 1e-06:
        raise ValueError("invalid_cover_radius")
    if _cover_number(certificate["domain_radius_m"]) != 3000.0:
        raise ValueError("incorrect_Q4_cover_planning_domain")
    if type(certificate.get("allow_outside", False)) is not bool:
        raise ValueError("invalid_cover_domain_flag")
    for point, index in zip(points, indices):
        if math.hypot(*point) > 3000.0 + 2e-07:
            raise ValueError("cover_point_outside_Q4_planning_domain")
        if any((math.dist(point, vertex) > radius + 2e-07 for vertex in cells[index])):
            raise ValueError("cover_disk_does_not_cover_complete_cell")
    start = _cover_point(plan["start_position"])
    length = math.dist(start, points[0]) + math.fsum(
        (math.dist(a, b) for a, b in zip(points, points[1:]))
    )
    cost = length / 5.0 + 3.0 * (len(points) - 1) + 5.0
    if abs(_cover_number(plan["worst_remaining_time_upper_s"]) - cost) > 1e-06:
        raise ValueError("incorrect_cover_route_cost")
    if "exit_hint" in plan or "route_with_exit_upper_s" in plan:
        exit_hint = _cover_point(plan["exit_hint"])
        travelled, previous, worst = (0.0, start, 0.0)
        for index, point in enumerate(points):
            travelled += math.dist(previous, point)
            worst = max(
                worst, travelled / 5.0 + 3.0 * index + 5.0 + math.dist(point, exit_hint) / 5.0
            )
            previous = point
        if abs(_cover_number(plan["route_with_exit_upper_s"]) - worst) > 1e-06:
            raise ValueError("incorrect_cover_exit_cost")
    return (points, start, cost, len(cells))


def audit_optical_covers(controller, case, actions, state_trace=None):
    choices = [
        d for d in getattr(controller, "decisions", []) if d.get("kind") == "optical_cover_choice"
    ]
    logged = getattr(controller, "clear_log", None)
    tagged = [
        r
        for r in logged or []
        if isinstance(r.get("certificate"), dict)
        and r["certificate"].get("type") == "optical_cover"
    ]
    checks, errors = ([], [])
    if not choices and (not tagged):
        return {"passed": True, "checks": [], "errors": [], "route_count": 0}

    def key(channel, plan):
        if type(channel) is not int or not 1 <= channel <= 20:
            raise ValueError("invalid_cover_channel")
        return (channel, json.dumps(plan, sort_keys=True, separators=(",", ":"), allow_nan=False))

    try:
        clear_actions = [(i, a) for i, a in enumerate(actions) if a["path"] == "/clear"]
        if logged is None or len(logged) != len(clear_actions):
            raise ValueError("optical_cover_clear_log_missing_or_mismatched")
        selected = {}
        for decision in choices:
            identity = key(decision["channel"], decision["plan"])
            if identity in selected:
                raise ValueError("duplicate_optical_cover_choice")
            selected[identity] = decision["plan"]
        groups = {}
        for row, (action_index, action) in zip(logged, clear_actions):
            cert = row.get("certificate", {})
            if cert.get("type") == "optical_cover":
                identity = key(row["channel"], cert["plan"])
                if identity not in selected:
                    raise ValueError("executed_optical_cover_has_no_matching_choice")
                groups.setdefault(identity, []).append((action_index, row, action))
        if set(groups) != set(selected):
            raise ValueError("optical_cover_choice_has_no_execution")
    except (ValueError, TypeError, KeyError, IndexError, OverflowError) as exc:
        return {
            "passed": False,
            "checks": checks,
            "errors": [{"error": str(exc)}],
            "route_count": 0,
        }
    truths = {
        int(source["channel"]): _cover_point(source["position"]) for source in case["sources"]
    }
    for (channel, identity), rows in groups.items():
        plan = selected[channel, identity]
        first = rows[0][0]
        check = {
            "channel": channel,
            "first_action_index": first + 1,
            "executed_clear_count": len(rows),
        }
        try:
            before = [
                row
                for row in state_trace or []
                if row["channel"] == channel and row["after_action_index"] <= first
            ]
            if not before or before[-1].get("status") != "ACTIVE":
                raise ValueError("optical_cover_missing_active_pre_action_state")
            points, start, upper, cell_count = _cover_geometry(plan, before[-1]["polygon"])
            source = truths.get(channel)
            if source is None or not point_in_convex_polygon(
                source, _cover_hull(before[-1]["polygon"]), 2e-07
            ):
                raise ValueError("optical_cover_source_not_in_public_region")
            previous, prior_time = ((0.0, 0.0), 0.0)
            for earlier in actions[:first]:
                if earlier["path"] in {"/measure", "/clear"}:
                    previous = _cover_point(
                        tuple((earlier["payload"]["position"][k] for k in ("x", "y")))
                    )
                    if (
                        earlier["path"] == "/clear"
                        and earlier["payload"]["channel"] == channel
                        and (earlier["response"].get("clear_result") == "success")
                    ):
                        raise ValueError("optical_cover_started_after_source_cleared")
                prior_time = _cover_number(earlier["response"]["virtual_time_s"])
            if math.dist(start, previous) > 2e-07:
                raise ValueError("optical_cover_start_differs_from_actual_position")
            initial_time, quantized_us, succeeded = (prior_time, 0, False)
            for offset, (action_index, row, action) in enumerate(rows):
                if succeeded:
                    raise ValueError("optical_cover_continued_after_first_success")
                if action_index != first + offset:
                    raise ValueError("optical_cover_route_was_interrupted")
                index = row["certificate"]["clear_index"]
                if type(index) is not int or index != offset or index >= len(points):
                    raise ValueError("optical_cover_clear_index_out_of_order")
                payload, response = (action["payload"], action["response"])
                point = _cover_point(tuple((payload["position"][k] for k in ("x", "y"))))
                if payload["channel"] != channel or math.dist(point, points[index]) > 2e-07:
                    raise ValueError("optical_cover_action_does_not_match_plan_point")
                if response.get("accepted") is not True:
                    raise ValueError("optical_cover_action_not_accepted")
                succeeded = math.dist(point, source) <= 20.0
                expected = "success" if succeeded else "no_target_in_range"
                if response.get("clear_result") != expected:
                    raise ValueError("optical_cover_failure_or_success_contradicts_physics")
                increment = round(
                    (math.dist(previous, point) / 5.0 + (5.0 if succeeded else 3.0)) * 1000000.0
                )
                actual_time = _cover_number(response["virtual_time_s"])
                if abs(actual_time - prior_time - increment / 1000000.0) > 1e-08:
                    raise ValueError("incorrect_optical_cover_action_cost")
                quantized_us += increment
                previous, prior_time = (point, actual_time)
            if not succeeded:
                raise ValueError("optical_cover_stopped_without_success")
            if any(
                (
                    a["path"] == "/clear" and a["payload"]["channel"] == channel
                    for a in actions[rows[-1][0] + 1 :]
                )
            ):
                raise ValueError("optical_cover_source_cleared_again_after_success")
            if prior_time - initial_time > upper + len(rows) * 1e-06:
                raise ValueError("optical_cover_exceeded_complete_route_cost")
            check.update(
                valid=True,
                partition_cell_count=cell_count,
                complete_route_clear_count=len(points),
                actual_cost_us=quantized_us,
                certified_cost_upper_s=upper,
            )
        except (ValueError, TypeError, KeyError, IndexError, OverflowError) as exc:
            check.update(valid=False, error=str(exc))
            errors.append(dict(check))
        checks.append(check)
    return {
        "passed": not errors,
        "checks": checks,
        "errors": errors,
        "route_count": len(groups),
        "scope": "Independent public-hull partition reconstruction, accepted fixed-route execution and integer billing",
    }


def audit_certificates(controller, case, actions, state_trace=None):
    truths = {s["channel"]: s["position"] for s in case["sources"]}
    checks, errors = ([], [])
    for index, decision in enumerate(getattr(controller, "decisions", [])):
        if decision.get("kind") != "paired_shrink":
            continue
        point = truths.get(decision.get("channel"))
        if point is None:
            errors.append({"decision_index": index, "error": "shrink_on_empty_channel"})
            continue
        before, after = (
            sector_retains(decision.get("before"), point),
            sector_retains(decision.get("after"), point),
        )
        row = {
            "decision_index": index,
            "channel": decision["channel"],
            "before_retains_truth": before,
            "after_retains_truth": after,
        }
        checks.append(row)
        if before is False or after is False:
            errors.append(row)
    logged_clears = getattr(controller, "clear_log", None)
    actual_clears = [a for a in actions if a["path"] == "/clear"]
    if logged_clears is not None:
        if len(logged_clears) != len(actual_clears):
            errors.append({"error": "clear_log_count_mismatch"})
        for index, (row, action) in enumerate(zip(logged_clears, actual_clears)):
            payload = action["payload"]
            point = [payload["position"]["x"], payload["position"]["y"]]
            if (
                row.get("channel") != payload["channel"]
                or list(row.get("point", [])) != point
                or row.get("success") != (action["response"]["clear_result"] == "success")
            ):
                errors.append({"clear_index": index, "error": "clear_log_reference_mismatch"})
            cert = row.get("certificate", {})
            if cert.get("type") in {"near", "sector_circle", "enclosing_polygon"}:
                source = truths.get(payload["channel"])
                bound = cert.get("radius_bound_m")
                valid = (
                    source is not None
                    and isinstance(bound, (int, float))
                    and math.isfinite(bound)
                    and (0 <= bound <= 20)
                    and (math.dist(point, source) <= bound + 1e-05)
                )
                if cert.get("type") == "enclosing_polygon":
                    vertices = cert.get("vertices", [])
                    valid = (
                        valid
                        and bool(vertices)
                        and all((math.dist(point, vertex) <= 20 + 1e-05 for vertex in vertices))
                    )
                checks.append(
                    {
                        "clear_index": index,
                        "channel": payload["channel"],
                        "clear_certificate_valid": valid,
                    }
                )
                if not valid:
                    errors.append(checks[-1])
    covers = audit_optical_covers(controller, case, actions, state_trace)
    checks.extend(covers["checks"])
    errors.extend(covers["errors"])
    return {
        "passed": not errors,
        "checks": checks,
        "errors": errors,
        "certificate_count": len(checks),
        "optical_cover_audit": covers,
        "scope": "Post-run true-point witnesses, convex-vertex clears and independent whole-region optical covers",
    }


def audit_circle_certificates(decisions, case, actions, policy):
    truths = {s["channel"]: tuple(s["position"]) for s in case["sources"]}
    observations = {}
    for action in actions:
        if action["path"] == "/measure":
            observations.setdefault(action["payload"]["channel"], []).append(action)
    first_positive = {
        channel: next(
            (
                i
                for i, action in enumerate(rows, 1)
                if action["response"]["measure_result"] in {"direction", "near"}
            ),
            None,
        )
        for channel, rows in observations.items()
    }
    checks, errors, previous = ([], [], {})
    audit_policy = policy.get("_audit", {})
    cap = audit_policy.get("measurement_cap", policy.get("max_refinements", 8))
    remaining_mode = audit_policy.get("circle_remaining_mode", "contraction")
    if cap is not None and (isinstance(cap, bool) or not isinstance(cap, int) or cap < 0):
        raise ValueError("measurement_cap must be a nonnegative integer or null")
    if remaining_mode not in {"contraction", "declared_upper"}:
        raise ValueError("Unsupported circle_remaining_mode")
    alpha = 1 / (2 * math.cos(math.radians(1.005)))
    for index, row in enumerate(decisions):
        if row.get("kind") != "circle_certificate":
            continue
        channel, circle = (row["channel"], row["circle"])
        center, radius = (circle["center"], circle["radius"])
        used = row["measurements_used"]
        remaining = row["remaining_measure_upper"]
        ordinal = row["observation_count"]
        valid_geometry = (
            channel in truths
            and len(center) == 2
            and all((math.isfinite(v) for v in [*center, radius]))
            and (radius >= 0)
            and (math.dist(center, truths[channel]) <= radius + 1e-06)
        )
        valid_quota = (
            isinstance(used, int)
            and isinstance(remaining, int)
            and (0 <= used)
            and (0 <= remaining)
            and (cap is None or used + remaining <= cap)
        )
        predicted_steps, next_radius = (0, radius)
        if not math.isfinite(radius) or radius > 1000 or radius < 0:
            predicted_steps = None
        else:
            while next_radius > 19.5 and predicted_steps < 16:
                next_radius = alpha * min(1500.0, next_radius + 1e-07) + 1e-07
                predicted_steps += 1
        valid_steps = (
            predicted_steps == remaining
            if remaining_mode == "contraction"
            else predicted_steps is not None and remaining >= predicted_steps
        )
        valid_observation = (
            isinstance(ordinal, int)
            and 1 <= ordinal <= len(observations.get(channel, []))
            and (ordinal > previous.get(channel, 0))
        )
        expected_used = (
            ordinal - first_positive[channel] if first_positive.get(channel) is not None else None
        )
        valid_usage = used == expected_used
        previous[channel] = ordinal
        check = {
            "decision_index": index,
            "channel": channel,
            "observation_count": ordinal,
            "true_point_in_circle": valid_geometry,
            "distance_to_true_m": math.dist(center, truths[channel]) if channel in truths else None,
            "radius_m": radius,
            "measurements_used": used,
            "remaining_measure_upper": remaining,
            "independent_remaining_steps": predicted_steps,
            "quota_valid": valid_quota,
            "steps_match": valid_steps,
            "observation_reference_valid": valid_observation,
            "independent_measurements_used": expected_used,
            "measurement_usage_matches": valid_usage,
        }
        checks.append(check)
        if not all((valid_geometry, valid_quota, valid_steps, valid_observation, valid_usage)):
            errors.append(check)
    usage_checks = []
    clear_counts = Counter((a["payload"]["channel"] for a in actions if a["path"] == "/clear"))
    clear_cap = audit_policy.get("clear_cap_per_source", policy.get("max_clear_points", 108))
    for channel, rows in observations.items():
        first = first_positive[channel]
        used = len(rows) - first if first is not None else 0
        valid = (cap is None or used <= cap) and (
            clear_cap is None or clear_counts[channel] <= clear_cap
        )
        record = {
            "channel": channel,
            "extra_measurements": used,
            "clear_attempts": clear_counts[channel],
            "declared_caps_passed": valid,
        }
        usage_checks.append(record)
        if not valid:
            errors.append(record)
    return {
        "passed": not errors,
        "certificate_count": len(checks),
        "checks": checks,
        "errors": errors,
        "measurement_cap": cap,
        "clear_cap_per_source": clear_cap,
        "circle_remaining_mode": remaining_mode,
        "per_channel_usage": usage_checks,
        "audit_is_post_run_and_uses_no_planning_truth": True,
    }


def audit_short_clear_certificates(decisions, case):
    truths = {s["channel"]: tuple(s["position"]) for s in case["sources"]}
    checks, errors = ([], [])
    for index, row in enumerate(decisions):
        if row.get("kind") not in {"short_clear_certificate", "direct_clear_certificate"}:
            continue
        points = row.get("clear_points", [])
        channel = row.get("channel")
        valid_points = bool(points) and all(
            (
                len(p) == 2 and all((math.isfinite(v) and abs(v) <= 2000000 for v in p))
                for p in points
            )
        )
        covered = (
            valid_points
            and channel in truths
            and (min((math.dist(p, truths[channel]) for p in points)) <= 20 + 1e-06)
        )
        vertices = row.get("covered_vertices")
        vertices_covered = (
            None
            if vertices is None
            else valid_points
            and all((min((math.dist(p, v) for p in points)) <= 20 + 1e-06 for v in vertices))
        )
        item = {
            "decision_index": index,
            "channel": channel,
            "clear_point_count": len(points),
            "coordinates_valid": valid_points,
            "sampled_true_point_covered": covered,
            "provided_vertices_covered": vertices_covered,
        }
        checks.append(item)
        if not covered or vertices_covered is False:
            errors.append(item)
    return {
        "passed": not errors,
        "certificate_count": len(checks),
        "checks": checks,
        "errors": errors,
        "scope": "Post-run true-point witness; not universal finite-route coverage proof",
    }


class StateTrace:
    def __init__(self):
        self.previous, self.rows = {}, []

    def sample(self, controller, count):
        for channel, state in controller.states.items():
            cells = getattr(state, "cells", None)
            if cells is None:
                polygon = tuple(tuple(p) for p in state.polygon)
                cells = (polygon,)
            else:
                cells = tuple(tuple(tuple(p) for p in cell) for cell in cells)
                polygon = None
            value = state.status, cells
            if self.previous.get(channel) != value:
                self.rows.append(
                    dict(
                        channel=channel,
                        status=state.status,
                        cells=cells,
                        polygon=polygon,
                        after_action_index=count,
                    )
                )
                self.previous[channel] = value


def audit(arena, case, trace):
    """独立重算计费、半平面接收和全部动作边界的真点保留。"""
    replay = MockArena(case, robot_id=arena.robot_id)
    truths = {s["channel"]: s for s in case["sources"]}
    alive, clear_at, errors = set(truths), {}, []
    position, tuner, total_us = (0.0, 0.0), 1, 0
    counts = Counter()
    costs = dict.fromkeys(
        ("movement", "measurement", "channel_switch", "clear_success", "clear_failed"), 0.0
    )
    for index, action in enumerate(arena.actions, 1):
        path, payload, response = action["path"], action["payload"], action["response"]
        status, observed = replay.process(path, json.dumps(payload).encode())
        public = lambda r: {k: v for k, v in r.items() if k != "real_timestamp_ms"}
        if status != 200 or public(observed) != public(response):
            errors.append(f"action {index}: protocol replay mismatch")
        if path not in ("/measure", "/clear"):
            continue
        point, channel = tuple(payload["position"][k] for k in ("x", "y")), payload["channel"]
        increment = math.dist(position, point) / 5
        costs["movement"] += increment
        source = truths.get(channel)
        distance = math.dist(point, source["position"]) if source else math.inf
        if path == "/measure":
            switch = int(channel != tuner)
            increment += 5 + switch
            costs["measurement"] += 5
            costs["channel_switch"] += switch
            result = response["measure_result"]
            counts.update({"measure": 1, "channel_switch": switch, result: 1})
            front = True
            if source and source.get("direction_deg") is not None:
                heading = math.radians(source["direction_deg"] % 360)
                dx, dy = point[0] - source["position"][0], point[1] - source["position"][1]
                front = dx * math.cos(heading) + dy * math.sin(heading) >= -1e-10
            expected = (
                "no_signal"
                if channel not in alive or distance > source["reception_radius_m"] or not front
                else "near" if distance <= 5 else "direction"
            )
            valid = result == expected
            if result == "direction" and source:
                angle = math.degrees(
                    math.atan2(source["position"][1] - point[1], source["position"][0] - point[0])
                )
                valid = (
                    valid and abs((angle - response["svd_deg"] + 180) % 360 - 180) <= 1.005 + 1e-8
                )
            tuner = channel
        else:
            success = channel in alive and distance <= 20
            expected = "success" if success else "no_target_in_range"
            valid = response["clear_result"] == expected
            kind, operation = ("clear_success", 5) if success else ("clear_failed", 3)
            increment += operation
            costs[kind] += operation
            counts.update({"clear": 1, kind: 1})
            if success:
                alive.remove(channel)
                clear_at[channel] = index
        if not valid:
            errors.append(f"action {index}: physical feedback mismatch")
        total_us += round(increment * 1_000_000)
        if abs(response["virtual_time_s"] - total_us / 1e6) > 1e-9:
            errors.append(f"action {index}: integer billing mismatch")
        position = point
    state_checks = 0
    for row in trace.rows:
        channel = row["channel"]
        source = truths.get(channel)
        if row["status"] == "CLEARED":
            valid = (
                source is not None and clear_at.get(channel, math.inf) <= row["after_action_index"]
            )
        elif source is None:
            valid = True
        else:
            valid = row["status"] != "ABSENT" and any(
                point_in_convex_polygon(source["position"], list(cell)) for cell in row["cells"]
            )
            state_checks += 1
        if not valid:
            errors.append(
                f"channel {channel}: state excludes truth after action {row['after_action_index']}"
            )
    if (
        alive
        or not arena.entered
        or not arena.exited
        or arena.protocol_errors
        or arena.concurrent_conflicts
    ):
        errors.append("session incomplete or invalid protocol action")
    return dict(
        passed=not errors,
        errors=errors,
        virtual_time_us=total_us,
        counts=dict(counts),
        costs_s=costs,
        state_truth_checks=state_checks,
        scope="finite_case_replay_billing_and_truth; not_a_universal_proof",
    )


def run_case(problem, reference):
    case = (generate_q3 if problem == 3 else generate_q4)(
        reference["seed"], reference["distribution"], reference["error_model"]
    )
    if reference.get("boundary_override"):
        for source in case["sources"]:
            distance = math.hypot(*source["position"])
            source["position"] = [1800 * x / distance for x in source["position"]]
            source["reception_radius_m"] = 1000.0
    arena, trace, holder = MockArena(case, robot_id="LOCAL-VALIDATION"), StateTrace(), {}

    def transport(path, body, timeout):
        if "controller" in holder:
            trace.sample(holder["controller"], len(arena.actions))
        return arena.process(path, body)

    client = SerialClient(arena.robot_id, base_url="http://127.0.0.1:1", transport=transport)
    controller_type = getattr(
        importlib.import_module(f"q{problem}.controller"), f"Q{problem}Controller"
    )
    controller = controller_type(client)
    holder["controller"] = controller
    error, result = None, None
    start = time.perf_counter()
    try:
        result = controller.run()
    except Exception as exc:
        error = f"{type(exc).__name__}: {exc}"
    wall = time.perf_counter() - start
    trace.sample(controller, len(arena.actions))
    checked = audit(arena, case, trace)
    if problem == 3:
        circles = audit_circle_certificates(
            controller.decisions, case, arena.actions, {"max_refinements": 12}
        )
        covers = audit_short_clear_certificates(controller.decisions, case)
        certificates = dict(
            passed=circles["passed"] and covers["passed"],
            errors=circles["errors"] + covers["errors"],
        )
    else:
        certificates = audit_certificates(controller, case, arena.actions, trace.rows)
    physical = [
        dict(
            path=a["path"],
            position=a["payload"]["position"],
            channel=a["payload"]["channel"],
            result=a["response"].get("measure_result", a["response"].get("clear_result")),
            bearing=a["response"].get("svd_deg"),
            virtual_time_s=a["response"]["virtual_time_s"],
        )
        for a in arena.actions
        if a["path"] in ("/measure", "/clear")
    ]
    digest = hashlib.sha256(
        json.dumps(physical, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    resolved = len(controller.states) == 20 and all(
        s.status in ("CLEARED", "ABSENT") for s in controller.states.values()
    )
    row = dict(
        problem=problem,
        seed=reference["seed"],
        distribution=reference["distribution"],
        error_model=reference["error_model"],
        source_count=len(case["sources"]),
        cleared_count=len(arena.environment.cleared),
        virtual_time_s=arena.virtual_time_s,
        virtual_time_us=checked["virtual_time_us"],
        controller_wall_s=wall,
        counts=checked["counts"],
        costs_s=checked["costs_s"],
        error=error,
        physical_action_sha256=digest,
        completed=bool(
            result and not error and resolved and checked["passed"] and certificates["passed"]
        ),
        audits=dict(physical_billing_state=checked["passed"], certificates=certificates["passed"]),
        audit_errors=checked["errors"] + certificates["errors"],
    )
    fields = (
        "source_count",
        "cleared_count",
        "virtual_time_s",
        "virtual_time_us",
        "counts",
        "physical_action_sha256",
    )
    row["historical_comparison"] = {
        key: row[key] == reference[key] for key in fields if key in reference
    }
    row["virtual_difference_s"] = (row["virtual_time_s"] - reference["virtual_time_s"]
                                   if "virtual_time_s" in reference else None)
    return row


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--problem", type=int, choices=(3, 4), required=True)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--seed", type=int)
    selection.add_argument("--batch", choices=("normal20", "extended100"))
    parser.add_argument("--output", type=Path, help="可选汇总结果文件；不写逐动作日志")
    args = parser.parse_args(argv)
    seed = (
        args.seed
        if args.seed is not None
        else (None if args.batch else {3: 8293100, 4: 8292100}[args.problem])
    )
    try:
        references = reference_rows(args.problem, args.batch, seed)
    except ValueError as exc:
        if seed is None or args.batch is not None:
            parser.error(str(exc))
        references = [dict(seed=seed, distribution="uniform" if args.problem == 3 else "mixed_random",
                           error_model="smooth")]
    rows = []
    for reference in references:
        row = run_case(args.problem, reference)
        rows.append(row)
        print(
            f"问题{args.problem} seed={row['seed']} T={row['virtual_time_s']:.6f}s 完成={row['completed']}",
            flush=True,
        )
    result = dict(
        scope="local_synthetic_not_official",
        cases=rows,
        all_completed=all(row["completed"] for row in rows),
        total_virtual_time_s=math.fsum(row["virtual_time_s"] for row in rows),
    )
    encoded = json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(encoded, encoding="utf-8")
    print(encoded, end="")
    return 0 if result["all_completed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
