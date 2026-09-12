"""Isolated Q4 worker with post-run independent physical/billing checks.

No socket is opened. The algorithm receives only SerialClient and public
feedback; the fixture and hidden truth remain owned by the runner. Python
process isolation is for repeatability, not a sandbox for untrusted programs.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import importlib
import inspect
import json
import math
from pathlib import Path
import random
import sys
import time
import traceback

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
FIXTURES = ROOT / "fixture_snapshot"
MODULES = ("q4_client", "q4_controller", "q4_state")
PHYSICS_VERSION = "q4-independent-environment-1"


def dump(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def evaluation_client(client_type, robot_id, transport, journal_path=None):
    """Keep live replay evidence in the evaluator, independent of client APIs."""
    if journal_path is not None:
        journal_path = Path(journal_path)
        journal_path.parent.mkdir(parents=True, exist_ok=True)
        wrapped = transport

        def record(event, **fields):
            row = {"event": event, "origin": "evaluation_runner", **fields}
            with journal_path.open("a", encoding="utf-8", newline="\n") as handle:
                handle.write(json.dumps(row, ensure_ascii=False, allow_nan=False,
                                        separators=(",", ":")) + "\n")

        def transport(path, encoded_body, timeout):
            payload = json.loads(encoded_body)
            record("request", path=path, payload=payload)
            status, response = wrapped(path, encoded_body, timeout)
            record("response", path=path, request_id=payload.get("request_id"),
                   http_status=status, response=response)
            return status, response

    # Old clients default to disabled file logging; current clients lack that API.
    return client_type(robot_id, base_url="http://127.0.0.1:1", transport=transport)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def imported_sources(program_dir):
    rows = {}
    for name, module in sorted(sys.modules.items()):
        if not name.startswith("q4_") or getattr(module, "__file__", None) is None:
            continue
        path = Path(module.__file__).resolve()
        if path.parent != program_dir:
            raise RuntimeError("Unexpected algorithm module import: " + str(path))
        rows[name] = {"filename": path.name, "sha256": sha(path)}
    return rows


def _seed(*parts):
    raw = json.dumps(parts, ensure_ascii=True, separators=(",", ":")).encode()
    return int.from_bytes(hashlib.sha256(raw).digest(), "big")


def reference_error(case, point, channel):
    """Separate implementation of the disclosed deterministic error field."""
    model = case.get("error_model", "zero")
    if model in {"zero", "constant_plus", "constant_minus"}:
        return {"zero": 0., "constant_plus": 1., "constant_minus": -1.}[model]
    if model == "hashed":
        point_key = tuple((0. if x == 0 else float(x)).hex() for x in point)
        return random.Random(_seed(case.get("seed", 0), channel, point_key)).uniform(-1, 1)
    if model != "smooth":
        raise ValueError("Unsupported reference error field")
    rng = random.Random(_seed(PHYSICS_VERSION, "field", case.get("seed", 0), channel))
    terms, weights = [], []
    for _ in range(5):
        w, kx, ky, phase = rng.uniform(.1, 1), rng.uniform(-.02, .02), rng.uniform(-.02, .02), rng.uniform(0, 2 * math.pi)
        weights.append(w)
        terms.append(w * math.sin(kx * point[0] + ky * point[1] + phase))
    return sum(terms) / sum(weights)


def reference_feedback(case, source, point, channel, alive, path):
    """Source-to-robot closed half-plane; optical clear ignores RF direction."""
    if path == "/clear":
        success = channel in alive and math.dist(point, source["position"]) <= 20.
        return {"clear_result": "success" if success else "no_target_in_range"}
    if channel not in alive:
        return {"measure_result": "no_signal"}
    dx, dy = point[0] - source["position"][0], point[1] - source["position"][1]
    distance = math.hypot(dx, dy)
    heading = source.get("direction_deg")
    front = True
    if heading is not None:
        angle = math.radians(float(heading) % 360)
        front = dx * math.cos(angle) + dy * math.sin(angle) >= -1e-10
    if distance > source["reception_radius_m"] or not front:
        return {"measure_result": "no_signal"}
    if distance <= 5.:
        return {"measure_result": "near"}
    bearing = math.degrees(math.atan2(-dy, -dx))
    return {"measure_result": "direction", "svd_deg": round((bearing + reference_error(case, point, channel)) % 360, 2) % 360}


def point_in_convex_polygon(point, polygon, tolerance=1e-5):
    """Independent geometric check, without importing algorithm geometry."""
    if not polygon:
        return False
    if len(polygon) == 1:
        return math.dist(point, polygon[0]) <= tolerance
    signs = []
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        length = math.dist(a, b)
        cross = (b[0] - a[0]) * (point[1] - a[1]) - (b[1] - a[1]) * (point[0] - a[0])
        if abs(cross) > tolerance * max(1., length):
            signs.append(cross > 0)
    if signs and any(sign != signs[0] for sign in signs):
        return False
    if len(polygon) == 2:
        return math.dist(point, polygon[0]) + math.dist(point, polygon[1]) <= math.dist(*polygon) + tolerance
    return True


class PublicStateTrace:
    """Capture public state changes at action boundaries, without truth access.

    Store only changed states; immutable coordinate tuples prevent later
    in-place mutation from rewriting earlier evidence. The expensive geometry
    checks are performed after the controller stops.
    """
    def __init__(self):
        self.previous, self.rows = {}, []
        self.sampling_wall_s, self.sample_count = 0., 0

    def sample(self, controller, completed_action_count):
        started = time.monotonic()
        for channel, state in getattr(controller, "states", {}).items():
            polygon = getattr(state, "polygon", None)
            polygon = None if polygon is None else tuple(tuple(point) for point in polygon)
            value = (getattr(state, "status", None), polygon)
            if self.previous.get(channel) != value:
                self.rows.append({"after_action_index": completed_action_count,
                                  "channel": int(channel), "status": value[0], "polygon": polygon})
                self.previous[channel] = value
        self.sample_count += 1
        self.sampling_wall_s += time.monotonic() - started


def audit_state_trace(trace, case, actions):
    truths = {int(source["channel"]): source["position"] for source in case["sources"]}
    clear_indices = {}
    for index, action in enumerate(actions, 1):
        if action["path"] == "/clear" and action["response"].get("clear_result") == "success":
            clear_indices[action["payload"]["channel"]] = index
    checks, errors = [], []
    for index, row in enumerate(trace):
        channel, point = row["channel"], truths.get(row["channel"])
        if point is None:
            continue
        polygon = row.get("polygon")
        retained = polygon is not None and point_in_convex_polygon(point, list(polygon))
        cleared_valid = (row["status"] != "CLEARED" or
                         clear_indices.get(channel, math.inf) <= row["after_action_index"])
        valid = retained and row["status"] != "ABSENT" and cleared_valid
        check = {"state_trace_index": index, "after_action_index": row["after_action_index"],
                 "channel": channel, "true_point_retained": retained,
                 "status_consistent_with_truth": row["status"] != "ABSENT" and cleared_valid}
        checks.append(check)
        if not valid:
            errors.append(check)
    return {"passed": bool(checks) and not errors, "checks": checks, "errors": errors,
            "scope": "Every captured state change at public action boundaries and after run; internal transient states between actions are not observed"}


def independent_audit(arena, case, mock_type, final_states, state_trace=None):
    """Replay protocol, independently rederive feedback and quantized billing."""
    replay = mock_type(case, robot_id=arena.robot_id)
    sources = {int(s["channel"]): s for s in case["sources"]}
    alive = set(sources)
    position, tuner, total_us = (0., 0.), 1, 0
    costs = {"movement": 0., "measurement": 0., "channel_switch": 0., "clear_success": 0., "clear_failed": 0.}
    counts, errors, checks, distances = Counter(), [], [], []
    entered = exited = False
    physical_passed = billing_passed = replay_passed = truth_passed = True
    for index, action in enumerate(arena.actions, 1):
        path, payload, response = action["path"], action["payload"], action["response"]
        status, observed = replay.process(path, json.dumps(payload).encode("utf-8"))
        without_timestamp = lambda value: {k: v for k, v in value.items() if k != "real_timestamp_ms"}
        if status != 200 or without_timestamp(response) != without_timestamp(observed):
            replay_passed = False
            errors.append({"action_index": index, "error": "protocol_replay_mismatch"})
        if path == "/enter":
            if entered or exited:
                errors.append({"action_index": index, "error": "duplicate_enter"})
            entered = True
        elif path == "/exit":
            if not entered or exited:
                errors.append({"action_index": index, "error": "invalid_exit"})
            exited = True
        elif path in {"/measure", "/clear"}:
            if not entered or exited:
                errors.append({"action_index": index, "error": "action_outside_active_session"})
            point = (payload["position"]["x"], payload["position"]["y"])
            channel = int(payload["channel"])
            distance = math.dist(position, point)
            distances.append(distance)
            position = point
            increment = distance / 5.
            costs["movement"] += increment
            expected = reference_feedback(case, sources.get(channel), point, channel, alive, path)
            actual = {key: response[key] for key in ("measure_result", "clear_result", "svd_deg") if key in response}
            if actual != expected:
                physical_passed = False
                errors.append({"action_index": index, "error": "independent_Q4_feedback_mismatch", "expected": expected, "actual": actual})
            if path == "/measure":
                switch = int(channel != tuner)
                tuner = channel
                increment += 5 + switch
                costs["measurement"] += 5
                costs["channel_switch"] += switch
                counts.update({"measure": 1, "channel_switch": switch, response["measure_result"]: 1})
                retained = None
                if channel in alive and response["measure_result"] in {"near", "direction"}:
                    source_position = sources[channel]["position"]
                    length = math.dist(source_position, point)
                    retained = length <= (5. + 1e-7 if response["measure_result"] == "near" else 1500. + 1e-7)
                    if response["measure_result"] == "direction":
                        angle = math.degrees(math.atan2(source_position[1] - point[1], source_position[0] - point[0]))
                        retained = retained and abs((angle - response["svd_deg"] + 180) % 360 - 180) <= 1.005 + 1e-8
                    if not retained:
                        truth_passed = False
                        errors.append({"action_index": index, "error": "positive_evidence_excludes_true_point"})
                checks.append({"action_index": index, "channel": channel, "path": path, "live_true_point_retained": retained})
            else:
                success = response["clear_result"] == "success"
                kind = "clear_success" if success else "clear_failed"
                increment += 5 if success else 3
                costs[kind] += 5 if success else 3
                counts.update({"clear": 1, kind: 1})
                if expected["clear_result"] == "success":
                    alive.discard(channel)
            total_us += round(increment * 1_000_000)
        else:
            errors.append({"action_index": index, "error": "unknown_action"})
        if not math.isclose(response["virtual_time_s"], total_us / 1e6, rel_tol=0, abs_tol=1e-9):
            billing_passed = False
            errors.append({"action_index": index, "error": "independent_integer_billing_mismatch"})
    trace_audit = audit_state_trace(state_trace or [], case, arena.actions)
    if state_trace is not None and not trace_audit["passed"]:
        truth_passed = False
        errors.append({"error": "intermediate_state_excludes_truth", "details": trace_audit["errors"]})
    final_checks = []
    for channel, state in final_states.items():
        channel = int(channel)
        status = getattr(state, "status", None)
        polygon = getattr(state, "polygon", None)
        truth = sources.get(channel)
        retained = None if truth is None or polygon is None else point_in_convex_polygon(truth["position"], list(polygon))
        if retained is False or (channel in alive and status in {"ABSENT", "CLEARED"}) or (status == "CLEARED" and truth is None):
            truth_passed = False
            errors.append({"channel": channel, "error": "final_state_contradicts_hidden_truth"})
        final_checks.append({"channel": channel, "state_status": status, "true_point_retained": retained})
    if not entered or not exited:
        errors.append({"error": "session_not_completed"})
    if not math.isclose(arena.virtual_time_s, total_us / 1e6, rel_tol=0, abs_tol=1e-9):
        billing_passed = False
        errors.append({"error": "final_billing_mismatch"})
    if arena.protocol_errors or arena.concurrent_conflicts:
        replay_passed = False
        errors.append({"error": "protocol_rejection_or_concurrent_request"})
    return {"passed": not errors, "errors": errors, "truth_checks": checks, "final_state_checks": final_checks,
            "replay_passed": replay_passed, "physical_feedback_passed": physical_passed,
            "billing_passed": billing_passed, "all_true_points_retained": truth_passed,
            "counts": dict(counts), "costs_s": costs, "total_distance_m": math.fsum(distances),
            "quantized_total_us": total_us, "rounding_residual_s": total_us / 1e6 - sum(costs.values()),
            "positive_evidence_checks": sum(c["live_true_point_retained"] is not None for c in checks),
            "state_truth_checks": len(trace_audit["checks"]), "state_trace_audit": trace_audit,
            "replay_final_cleared": replay.environment.summary()["cleared_count"],
            "independent_remaining_sources": sorted(alive),
            "scope": "Finite-case replay and truth witness; not a universal correctness proof"}


def sector_retains(snapshot, point):
    if not isinstance(snapshot, dict):
        return None
    required = {"anchor", "bearing_deg", "distance_bound_m", "half_angle_deg"}
    if not required <= snapshot.keys():
        return None
    anchor, bound = snapshot["anchor"], snapshot["distance_bound_m"]
    distance = math.dist(anchor, point)
    bearing = math.degrees(math.atan2(point[1] - anchor[1], point[0] - anchor[0]))
    return distance <= bound + 1e-6 and (distance < 1e-6 or abs((bearing - snapshot["bearing_deg"] + 180) % 360 - 180) <= snapshot["half_angle_deg"] + 1e-7)


def _cover_number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError("nonfinite_cover_number")
    return float(value)


def _cover_point(value):
    if not isinstance(value, (list, tuple)) or len(value) != 2:
        raise ValueError("malformed_cover_point")
    return tuple(_cover_number(x) for x in value)


def _cover_hull(vertices):
    """Evaluator-owned monotone chain; no policy geometry is imported."""
    points = sorted(set(_cover_point(p) for p in vertices))
    if not points:
        raise ValueError("empty_cover_region")
    if len(points) <= 2:
        return points
    def cross(a, b, c):
        return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    def chain(sequence):
        result = []
        for point in sequence:
            while len(result) >= 2 and cross(result[-2], result[-1], point) <= 0:
                result.pop()
            result.append(point)
        return result
    return chain(points)[:-1] + chain(reversed(points))[:-1]


def _cover_clip(polygon, normal, boundary):
    """Independent Sutherland-Hodgman clipping against n.p >= boundary."""
    if not polygon:
        return []
    result = []
    previous = polygon[-1]
    old = math.fsum(a*b for a, b in zip(normal, previous)) - boundary
    for point in polygon:
        new = math.fsum(a*b for a, b in zip(normal, point)) - boundary
        if (old >= -1e-10) != (new >= -1e-10):
            fraction = min(1., max(0., old / (old-new)))
            result.append(tuple(previous[k] + fraction*(point[k]-previous[k]) for k in (0, 1)))
        if new >= -1e-10:
            result.append(point)
        previous, old = point, new
    return result


def _cover_geometry(plan, public_polygon):
    """Reconstruct the ENTIRE public hull's grid and each assigned clear disk."""
    hull = _cover_hull(public_polygon)
    certificate = plan["coverage_certificate"]
    if plan.get("status") != "certified" or certificate.get("kind") != "whole_convex_grid_partition":
        raise ValueError("unsupported_optical_cover_certificate")
    claimed = _cover_hull(certificate["source_hull"])
    if (not all(point_in_convex_polygon(p, claimed, 2e-7) for p in hull)
            or not all(point_in_convex_polygon(p, hull, 2e-7) for p in claimed)):
        raise ValueError("cover_hull_differs_from_public_state")
    axis = _cover_point(certificate["axis"])
    if abs(math.hypot(*axis)-1.) > 1e-9:
        raise ValueError("cover_axis_not_unit")
    nx, ny = certificate["grid_shape"]
    if any(type(n) is not int or n < 1 for n in (nx, ny)) or nx*ny > 6:
        raise ValueError("invalid_cover_grid")
    u, v = axis
    x = [math.fsum((u*p[0], v*p[1])) for p in hull]
    y = [math.fsum((-v*p[0], u*p[1])) for p in hull]
    expected = (min(x), max(x), min(y), max(y))
    bounds = tuple(_cover_number(b) for b in certificate["bounds"])
    if len(bounds) != 4 or any(abs(a-b) > 2e-7 for a, b in zip(bounds, expected)):
        raise ValueError("cover_bounds_do_not_span_public_hull")
    cells = {}
    xlo, xhi, ylo, yhi = expected
    for ix in range(nx):
        for iy in range(ny):
            left, right = xlo+(xhi-xlo)*ix/nx, xlo+(xhi-xlo)*(ix+1)/nx
            low, high = ylo+(yhi-ylo)*iy/ny, ylo+(yhi-ylo)*(iy+1)/ny
            cell = hull
            for normal, boundary in (((u, v), left), ((-u, -v), -right),
                                     ((-v, u), low), ((v, -u), -high)):
                cell = _cover_clip(cell, normal, boundary)
            if cell:
                cells[ix, iy] = cell
    points = [_cover_point(p) for p in plan["clear_points"]]
    indices = []
    for index in certificate["route_cell_indices"]:
        if not isinstance(index, (list, tuple)) or len(index) != 2 or any(type(i) is not int for i in index):
            raise ValueError("invalid_cover_cell_index")
        indices.append(tuple(index))
    if (not 1 <= len(points) <= 6 or len(points) != len(indices)
            or len(set(indices)) != len(indices) or set(indices) != set(cells)):
        raise ValueError("cover_cells_missing_duplicated_or_unassigned")
    if type(plan["clear_count_upper"]) is not int or plan["clear_count_upper"] != len(points):
        raise ValueError("incorrect_cover_count")
    radius = _cover_number(certificate["clearance_radius_m"])
    if not 0 < radius <= 20.-1e-6:
        raise ValueError("invalid_cover_radius")
    if _cover_number(certificate["domain_radius_m"]) != 3000.:
        raise ValueError("incorrect_Q4_cover_planning_domain")
    if type(certificate.get("allow_outside", False)) is not bool:
        raise ValueError("invalid_cover_domain_flag")
    for point, index in zip(points, indices):
        if math.hypot(*point) > 3000.+2e-7:
            raise ValueError("cover_point_outside_Q4_planning_domain")
        if any(math.dist(point, vertex) > radius+2e-7 for vertex in cells[index]):
            raise ValueError("cover_disk_does_not_cover_complete_cell")
    start = _cover_point(plan["start_position"])
    length = math.dist(start, points[0]) + math.fsum(math.dist(a, b) for a, b in zip(points, points[1:]))
    cost = length/5. + 3.*(len(points)-1) + 5.
    if abs(_cover_number(plan["worst_remaining_time_upper_s"])-cost) > 1e-6:
        raise ValueError("incorrect_cover_route_cost")
    if "exit_hint" in plan or "route_with_exit_upper_s" in plan:
        exit_hint = _cover_point(plan["exit_hint"])
        travelled, previous, worst = 0., start, 0.
        for index, point in enumerate(points):
            travelled += math.dist(previous, point)
            worst = max(worst, travelled/5. + 3.*index + 5. + math.dist(point, exit_hint)/5.)
            previous = point
        if abs(_cover_number(plan["route_with_exit_upper_s"])-worst) > 1e-6:
            raise ValueError("incorrect_cover_exit_cost")
    return points, start, cost, len(cells)


def audit_optical_covers(controller, case, actions, state_trace=None):
    """Bind independent whole-region geometry to consecutive accepted actions.

    A disk covers only its own partition. Failures are expected until the
    first success; the complete fixed route, rather than each call, guarantees
    clearing. Legacy programs without this certificate type are unaffected.
    """
    choices = [d for d in getattr(controller, "decisions", []) if d.get("kind") == "optical_cover_choice"]
    logged = getattr(controller, "clear_log", None)
    tagged = [r for r in (logged or []) if isinstance(r.get("certificate"), dict)
              and r["certificate"].get("type") == "optical_cover"]
    checks, errors = [], []
    if not choices and not tagged:
        return {"passed": True, "checks": [], "errors": [], "route_count": 0}
    def key(channel, plan):
        if type(channel) is not int or not 1 <= channel <= 20:
            raise ValueError("invalid_cover_channel")
        return channel, json.dumps(plan, sort_keys=True, separators=(",", ":"), allow_nan=False)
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
        return {"passed": False, "checks": checks, "errors": [{"error": str(exc)}], "route_count": 0}
    truths = {int(source["channel"]): _cover_point(source["position"]) for source in case["sources"]}
    for (channel, identity), rows in groups.items():
        plan = selected[channel, identity]
        first = rows[0][0]
        check = {"channel": channel, "first_action_index": first+1, "executed_clear_count": len(rows)}
        try:
            before = [row for row in (state_trace or []) if row["channel"] == channel
                      and row["after_action_index"] <= first]
            if not before or before[-1].get("status") != "ACTIVE":
                raise ValueError("optical_cover_missing_active_pre_action_state")
            points, start, upper, cell_count = _cover_geometry(plan, before[-1]["polygon"])
            source = truths.get(channel)
            if source is None or not point_in_convex_polygon(source, _cover_hull(before[-1]["polygon"]), 2e-7):
                raise ValueError("optical_cover_source_not_in_public_region")
            previous, prior_time = (0., 0.), 0.
            for earlier in actions[:first]:
                if earlier["path"] in {"/measure", "/clear"}:
                    previous = _cover_point(tuple(earlier["payload"]["position"][k] for k in ("x", "y")))
                    if (earlier["path"] == "/clear" and earlier["payload"]["channel"] == channel
                            and earlier["response"].get("clear_result") == "success"):
                        raise ValueError("optical_cover_started_after_source_cleared")
                prior_time = _cover_number(earlier["response"]["virtual_time_s"])
            if math.dist(start, previous) > 2e-7:
                raise ValueError("optical_cover_start_differs_from_actual_position")
            initial_time, quantized_us, succeeded = prior_time, 0, False
            for offset, (action_index, row, action) in enumerate(rows):
                if succeeded:
                    raise ValueError("optical_cover_continued_after_first_success")
                if action_index != first+offset:
                    raise ValueError("optical_cover_route_was_interrupted")
                index = row["certificate"]["clear_index"]
                if type(index) is not int or index != offset or index >= len(points):
                    raise ValueError("optical_cover_clear_index_out_of_order")
                payload, response = action["payload"], action["response"]
                point = _cover_point(tuple(payload["position"][k] for k in ("x", "y")))
                if payload["channel"] != channel or math.dist(point, points[index]) > 2e-7:
                    raise ValueError("optical_cover_action_does_not_match_plan_point")
                if response.get("accepted") is not True:
                    raise ValueError("optical_cover_action_not_accepted")
                succeeded = math.dist(point, source) <= 20.
                expected = "success" if succeeded else "no_target_in_range"
                if response.get("clear_result") != expected:
                    raise ValueError("optical_cover_failure_or_success_contradicts_physics")
                increment = round((math.dist(previous, point)/5. + (5. if succeeded else 3.))*1e6)
                actual_time = _cover_number(response["virtual_time_s"])
                if abs((actual_time-prior_time)-increment/1e6) > 1e-8:
                    raise ValueError("incorrect_optical_cover_action_cost")
                quantized_us += increment
                previous, prior_time = point, actual_time
            if not succeeded:
                raise ValueError("optical_cover_stopped_without_success")
            if any(a["path"] == "/clear" and a["payload"]["channel"] == channel for a in actions[rows[-1][0]+1:]):
                raise ValueError("optical_cover_source_cleared_again_after_success")
            if prior_time-initial_time > upper+len(rows)*1e-6:
                raise ValueError("optical_cover_exceeded_complete_route_cost")
            check.update(valid=True, partition_cell_count=cell_count, complete_route_clear_count=len(points),
                         actual_cost_us=quantized_us, certified_cost_upper_s=upper)
        except (ValueError, TypeError, KeyError, IndexError, OverflowError) as exc:
            check.update(valid=False, error=str(exc))
            errors.append(dict(check))
        checks.append(check)
    return {"passed": not errors, "checks": checks, "errors": errors, "route_count": len(groups),
            "scope": "Independent public-hull partition reconstruction, accepted fixed-route execution and integer billing"}


def audit_certificates(controller, case, actions, state_trace=None):
    """Independently check witnesses in optional Q4 contraction/clear logs.

    Other controllers may omit these optional logs; physical action audits
    remain mandatory. This is deliberately not a theorem checker for a new
    algorithm's global coverage claim.
    """
    truths = {s["channel"]: s["position"] for s in case["sources"]}
    checks, errors = [], []
    for index, decision in enumerate(getattr(controller, "decisions", [])):
        if decision.get("kind") != "paired_shrink":
            continue
        point = truths.get(decision.get("channel"))
        if point is None:
            errors.append({"decision_index": index, "error": "shrink_on_empty_channel"})
            continue
        before, after = sector_retains(decision.get("before"), point), sector_retains(decision.get("after"), point)
        row = {"decision_index": index, "channel": decision["channel"], "before_retains_truth": before, "after_retains_truth": after}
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
            if row.get("channel") != payload["channel"] or list(row.get("point", [])) != point or row.get("success") != (action["response"]["clear_result"] == "success"):
                errors.append({"clear_index": index, "error": "clear_log_reference_mismatch"})
            cert = row.get("certificate", {})
            if cert.get("type") in {"near", "sector_circle", "enclosing_polygon"}:
                source = truths.get(payload["channel"])
                bound = cert.get("radius_bound_m")
                valid = (source is not None and isinstance(bound, (int, float)) and math.isfinite(bound)
                         and 0 <= bound <= 20 and math.dist(point, source) <= bound + 1e-5)
                if cert.get("type") == "enclosing_polygon":
                    vertices = cert.get("vertices", [])
                    valid = valid and bool(vertices) and all(math.dist(point, vertex) <= 20 + 1e-5 for vertex in vertices)
                checks.append({"clear_index": index, "channel": payload["channel"], "clear_certificate_valid": valid})
                if not valid:
                    errors.append(checks[-1])
    covers = audit_optical_covers(controller, case, actions, state_trace)
    checks.extend(covers["checks"])
    errors.extend(covers["errors"])
    return {"passed": not errors, "checks": checks, "errors": errors, "certificate_count": len(checks),
            "optical_cover_audit": covers,
            "scope": "Post-run true-point witnesses, convex-vertex clears and independent whole-region optical covers"}


def worker(args):
    program, output = Path(args.program_dir).resolve(), Path(args.output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(FIXTURES))
    mock = importlib.import_module("local_http_mock")
    sys.path.insert(0, str(program))
    modules = {name: importlib.import_module(name) for name in MODULES}
    imported_sources(program)
    case, policy = read(args.case_file), read(args.policy_json)
    dump(output / "case_truth_runner_only.json", case)
    arena = mock.MockArena(case, robot_id="Q4-EVALUATION")
    trace, holder = PublicStateTrace(), {}
    def sample_public_state(path, encoded_body, status, response):
        # The fixture has processed this action, but its feedback has not yet
        # reached the policy: controller state reflects previous actions only.
        if "controller" in holder:
            trace.sample(holder["controller"], len(arena.actions) - int(response.get("accepted") is True))
        return status, response
    client = evaluation_client(modules["q4_client"].SerialClient, "Q4-EVALUATION",
             mock.InjectedTransport(arena, hook=sample_public_state), output / "protocol_actions.jsonl")
    parameters = {key: value for key, value in policy.items() if key != "_audit"}
    constructor = modules["q4_controller"].Q4Controller
    # Unknown parameters are errors, never silently dropped across versions.
    inspect.signature(constructor).bind(client, **parameters)
    controller = constructor(client, **parameters)
    holder["controller"] = controller
    from v7_execution_audit import install as install_execution_audit, audit as audit_execution
    execution_capture = install_execution_audit(controller, program, policy, lambda: len(arena.actions))
    error, result = None, None
    started = time.monotonic()
    try:
        result = controller.run()
    except Exception:
        error = traceback.format_exc()
    wall_s = time.monotonic() - started
    trace.sample(controller, len(arena.actions))
    dump(output / "imported_sources.json", imported_sources(program))
    dump(output / "controller_result.json", result)
    dump(output / "controller_error.json", error)
    dump(output / "accepted_actions.json", arena.actions)
    dump(output / "environment_actions.json", arena.environment.log)
    dump(output / "decisions.json", getattr(controller, "decisions", []))
    dump(output / "public_state_trace.json", trace.rows)
    states = getattr(controller, "states", {})
    dump(output / "final_states_public.json", {c: s.snapshot() if hasattr(s, "snapshot") else {"status": getattr(s, "status", None)} for c, s in states.items()})
    audit = independent_audit(arena, case, mock.MockArena, states, trace.rows)
    certificates = audit_certificates(controller, case, arena.actions, trace.rows)
    execution = audit_execution(controller, arena.actions, trace.rows, result, execution_capture)
    dump(output / "independent_audit.json", audit)
    dump(output / "certificate_witness_audit.json", certificates)
    environmental = arena.environment.summary()
    dump(output / "environment_summary_runner_only.json", environmental)
    resolved = bool(states) and len(states) == 20 and all(getattr(s, "status", None) in {"ABSENT", "CLEARED"} for s in states.values())
    execution_completed = bool(not error and arena.exited and resolved and environmental["all_cleared"])
    within_time = wall_s < 1200 and arena.virtual_time_s < 360000
    summary = {"case_id": case["evaluation_case_id"], "seed": case["seed"],
               "scope": "LOCAL_SYNTHETIC_NOT_OFFICIAL", "evaluation_mode": "full", "audit_status": "AUDITED",
               "execution_completed": execution_completed,
               "completed": execution_completed and audit["passed"] and certificates["passed"] and execution["passed"] and within_time,
               "all_cleared": environmental["all_cleared"], "source_count": len(case["sources"]),
               "cleared_count": environmental["cleared_count"], "virtual_time_s": arena.virtual_time_s,
               "virtual_time_us": audit["quantized_total_us"], "controller_wall_time_s": wall_s,
               "counts": audit["counts"], "costs_s": audit["costs_s"], "total_distance_m": audit["total_distance_m"],
               "all_true_points_retained": audit["all_true_points_retained"],
               "positive_evidence_checks": audit["positive_evidence_checks"], "state_truth_checks": audit["state_truth_checks"],
               "public_state_sampling_wall_s": trace.sampling_wall_s,
               "public_state_sample_count": trace.sample_count,
               "replay_passed": audit["passed"], "physical_feedback_passed": audit["physical_feedback_passed"],
               "billing_passed": audit["billing_passed"], "certificate_witnesses_passed": certificates["passed"],
               "execution_audit_required": execution["required"],
               "execution_audit_scope": execution["scope"],
               "v7_execution_audit_passed": execution["passed"] if execution["required"] else None,
               "execution_proof_audit": execution,
               "within_time_limits": within_time, "stop_reason": result.get("stop_reason") if isinstance(result, dict) else None,
               "protocol_errors": arena.protocol_errors, "error": error,
               "average_per_source_s": arena.virtual_time_s / len(case["sources"]),
               "decision_counts": dict(Counter(d.get("kind", "unknown") for d in getattr(controller, "decisions", []))),
               "reality_measurement_excludes_post_run_audits": True}
    if not summary["completed"] and not error:
        summary["error"] = json.dumps({"execution_completed": execution_completed, "audit_errors": audit["errors"], "certificate_errors": certificates["errors"], "execution_errors": execution["errors"], "within_time_limits": within_time}, ensure_ascii=False)
    dump(output / "summary.json", summary)
    print(json.dumps({k: summary[k] for k in ("case_id", "completed", "cleared_count", "source_count", "virtual_time_s", "controller_wall_time_s", "replay_passed")}), flush=True)
    return 0 if summary["completed"] else 1


def main():
    global FIXTURES
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", action="store_true")
    parser.add_argument("--program-dir", required=True)
    parser.add_argument("--policy-json", required=True)
    parser.add_argument("--case-file", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--evaluation-root")
    parser.add_argument("--mode", choices=("full",), default="full")
    args = parser.parse_args()
    if args.evaluation_root:
        FIXTURES = Path(args.evaluation_root).resolve() / "fixture_snapshot"
    return worker(args)


if __name__ == "__main__":
    raise SystemExit(main())
