"""问题三当前全向源策略的便携本地复算。

默认复算 seed=8293100；--batch normal20 复算完整 20 例。
--geometry-only 只计算路线算例与七责任区覆盖，不运行任何案例。
--output 可选，只保存紧凑汇总；默认不写文件、不连接官方接口。
真实位置只由模拟器和运行结束后的独立审计使用，不传入控制器。
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
import platform
import subprocess
import sys
import time

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
PROGRAM = ROOT / "第三问程序"
ORIGINAL_SUPPORT = ROOT / "B题/第三问自动测试/support"
BUNDLED_SUPPORT = Path(__file__).resolve().parent / "validation/q3_support"
SUPPORT_FILES = ("evaluate_q3.py", "audit_policy_certificates.py",
                 "fixture_snapshot/local_environment.py", "fixture_snapshot/local_http_mock.py")
SUPPORT = (BUNDLED_SUPPORT if all((BUNDLED_SUPPORT / name).is_file() for name in SUPPORT_FILES)
           else ORIGINAL_SUPPORT)
FIRST_SEED, CASE_COUNT = 8293100, 20



def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                    separators=(",", ":")).encode()).hexdigest()


def source_hashes():
    rows = {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(PROGRAM.glob("*.py"))}
    # Preserve the source-path convention attached to the saved executions.
    rows.update({(ORIGINAL_SUPPORT / name).relative_to(ROOT).as_posix():
                 hashlib.sha256((SUPPORT / name).read_bytes()).hexdigest()
                 for name in SUPPORT_FILES})
    return rows


def support_provenance():
    return {"selected_directory": SUPPORT.relative_to(ROOT).as_posix(),
            "files": [{"original_path": (ORIGINAL_SUPPORT / name).relative_to(ROOT).as_posix(),
                       "selected_path": (SUPPORT / name).relative_to(ROOT).as_posix(),
                       "sha256": hashlib.sha256((SUPPORT / name).read_bytes()).hexdigest()}
                      for name in SUPPORT_FILES]}


def worker(seed):
    sys.path[:0] = [str(PROGRAM), str(SUPPORT), str(SUPPORT / "fixture_snapshot")]
    import run_q3
    import q3_state
    import evaluate_q3 as evaluator
    import local_environment as environment
    import local_http_mock as mock
    from audit_policy_certificates import audit_optical_covers, audit_active_measurements

    error_model = "smooth" if seed - FIRST_SEED < 16 else "hashed"
    case = environment.generate_case(seed, "uniform", error_model)
    policy = dict(run_q3.DEFAULT_POLICY)
    assert policy["source_proxy"] == "expected"
    original_type = run_q3.Q3Controller
    holder, fallback_counts = {}, Counter()

    def factory(*args, **kwargs):
        controller = original_type(*args, **kwargs)
        holder["controller"] = controller
        original_measure = controller._measure

        def measured(channel, point, *rest, **options):
            active = controller.states[channel].status == "ACTIVE"
            circle = controller.circles.get(channel)
            at_center = bool(circle and math.dist(point, circle["center"]) <= 1e-6)
            answer = original_measure(channel, point, *rest, **options)
            if active and answer is not None:
                fallback_counts["active_rf_at_retained_center" if at_center
                                else "active_rf_away_from_retained_center"] += 1
            return answer

        controller._measure = measured
        return controller

    run_q3.Q3Controller = factory
    arena = mock.MockArena(case, robot_id="Q3-METRIC-LOCAL")
    client = evaluator.evaluation_client(run_q3.SerialClient, arena.robot_id,
                                         mock.InjectedTransport(arena))
    began = time.perf_counter()
    report = run_q3.run_session(client, progress=False)
    wall_s = time.perf_counter() - began
    controller = holder["controller"]
    # Audits deliberately run after the measured controller execution.
    audit_policy = {**policy, "_audit": {"clear_cap_per_source": 6}}
    audits = {
        "physical": evaluator.independent_audit(arena, case, q3_state.ChannelState,
                                                  mock.MockArena, controller.states),
        "circle": evaluator.audit_circle_certificates(controller.decisions, case,
                                                        arena.actions, audit_policy),
        "short_clear": evaluator.audit_short_clear_certificates(controller.decisions, case),
        "optical": audit_optical_covers(controller.decisions, case),
        "active": audit_active_measurements(controller.decisions, case, arena.actions,
                                              audit_policy),
    }
    physical = audits["physical"]
    clear_counts = Counter(a["payload"]["channel"] for a in arena.actions
                           if a["path"] == "/clear")
    paths = Counter(a["path"] for a in arena.actions)
    completed = (report["status"] == "completed"
                 and physical["replay_final_cleared"] == len(case["sources"])
                 and all(s.status in {"ABSENT", "CLEARED"} for s in controller.states.values()))
    bounds = (max(controller.refinements.values(), default=0) <= 12
              and max(clear_counts.values(), default=0) <= 6
              and paths["/measure"] + paths["/clear"] <= 428
              and paths["/enter"] == paths["/exit"] == 1)
    actions = [{"path": a["path"],
                "position": a["payload"].get("position"),
                "channel": a["payload"].get("channel"),
                "result": a["response"].get("measure_result", a["response"].get("clear_result")),
                "bearing": a["response"].get("svd_deg"),
                "virtual_time_s": a["response"]["virtual_time_s"]} for a in arena.actions]
    return {
        "seed": seed, "distribution": "uniform", "error_model": error_model,
        "case_sha256": digest(case), "source_count": len(case["sources"]),
        "completed": completed, "status": report["status"],
        "stop_reason": report["stop_reason"],
        "cleared_count": physical["replay_final_cleared"],
        "virtual_time_s": report["server_virtual_time_s"],
        "costs_s": physical["costs_s"], "counts": physical["counts"],
        "rounding_residual_s": physical["rounding_residual_s"],
        "controller_wall_s": wall_s, "program_runtime_s_local": report["program_runtime_s_local"],
        "audits": {k: v["passed"] for k, v in audits.items()},
        "audit_errors": {k: v["errors"] for k, v in audits.items() if not v["passed"]},
        "default_action_bounds_passed": bounds,
        "max_extra_rf": max(controller.refinements.values(), default=0),
        "max_clear_attempts": max(clear_counts.values(), default=0),
        "fallback_counts": dict(fallback_counts), "actions_sha256": digest(actions),
    }



def geometric_example():
    """Enumerate six open paths under the implemented weighted task distance."""
    nodes = {"S": [((0., 0.), 1.)],
             "A": [((100., -600.), .5), ((100., 600.), .5)],
             "B": [((200., 0.), 1.)], "C": [((500., 0.), 1.)]}
    points = {key: tuple(math.fsum(w*p[i] for p, w in group) for i in (0, 1))
              for key, group in nodes.items() if key != "S"}
    weighted = {a: {b: 0. if a == b else math.fsum(
        w*v*math.dist(p, q) for p, w in nodes[a] for q, v in nodes[b])
        for b in nodes} for a in nodes}
    paths = []
    for order in itertools.permutations("ABC"):
        edges = list(zip(("S",)+order, order))
        length = math.fsum(weighted[a][b] for a, b in edges)
        paths.append({"route": "S"+"".join(order), "weighted_length_m": length,
                      "movement_proxy_s": length/5})
    best = min(paths, key=lambda row: row["weighted_length_m"])
    sys.path.insert(0, str(PROGRAM))
    from q3_performance import open_route
    actual = open_route(points, (0., 0.), scenarios={key: nodes[key] for key in "ABC"})
    assert "S"+"".join(actual[0]) == best["route"]
    assert math.isclose(actual[1], best["weighted_length_m"], abs_tol=1e-9)
    return {"scope": "Exact discrete task-distance calculation; no RF/clear costs or online replan.",
            "nodes": nodes, "weighted_distance_m": weighted, "all_open_paths": paths,
            "self_distance_zero": True,
            "production_open_route_matches_exhaustive": True,
            "best_weighted_route": best["route"],
            "best_weighted_length_m": best["weighted_length_m"],
            "best_movement_proxy_s": best["movement_proxy_s"]}


def discovery_geometry():
    """Rebuild the actual outer-polygon regions and audit every vertex.

    The annulus calculation uses the exact radius-1800 circle. Region bounds
    instead use the controller's 64-sided enclosing polygon, including its
    outward clipping tolerances. The recorded station_distance_upper adds
    DISTANCE_MARGIN after taking the maximum computed vertex distance; it is
    not an interval-arithmetic bound on every floating-point operation.
    """
    sys.path.insert(0, str(PROGRAM))
    from run_q3 import DEFAULT_POLICY
    from q3_discovery_regions import (build_regions, DISTANCE_MARGIN,
                                      RECEPTION_LOWER)
    from q3_state import TARGET_RADIUS

    ring_radius = float(DEFAULT_POLICY["station_radius"])
    stations = [(0., 0.)] + [
        (ring_radius * math.cos(k * math.pi / 3),
         ring_radius * math.sin(k * math.pi / 3)) for k in range(6)]
    regions = build_regions(stations)
    rows = []
    for region in regions:
        raw = max(math.dist(vertex, region["station"])
                  for vertex in region["vertices"])
        upper = region["station_distance_upper"]
        assert math.isclose(upper, raw + DISTANCE_MARGIN, abs_tol=1e-12,
                            rel_tol=0.)
        assert upper < RECEPTION_LOWER
        rows.append({"region_index": region["index"],
                     "reference_station_m": list(region["station"]),
                     "vertex_count": len(region["vertices"]),
                     "max_computed_vertex_distance_m": raw,
                     "station_distance_upper_m": upper,
                     "reception_margin_m": RECEPTION_LOWER - upper})

    angle = math.pi / 6
    endpoints, intervals = [], []
    for rho in (RECEPTION_LOWER, TARGET_RADIUS):
        distance = math.sqrt(rho*rho + ring_radius*ring_radius
                             - 2*rho*ring_radius*math.cos(angle))
        endpoints.append({"source_radius_m": rho,
                          "distance_upper_m": distance})
        half_width = math.sqrt(RECEPTION_LOWER**2
                               - (rho*math.sin(angle))**2)
        intervals.append((rho*math.cos(angle) - half_width,
                          rho*math.cos(angle) + half_width))
    feasible_interval = [max(0., *(p[0] for p in intervals)),
                         min(p[1] for p in intervals)]
    assert feasible_interval[0] < ring_radius < feasible_interval[1]
    return {
        "scope": "Exact-circle formulas and full-vertex checks of the current outer-polygon responsibility regions; no case execution.",
        "target_radius_m": TARGET_RADIUS,
        "reception_radius_lower_m": RECEPTION_LOWER,
        "ring_radius_m": ring_radius,
        "reference_stations_m": stations,
        "source_domain_sides": regions[0]["source_domain_sides"],
        "station_distance_added_margin_m": DISTANCE_MARGIN,
        "station_distance_upper_definition": "max_computed_vertex_distance_m + station_distance_added_margin_m",
        "continuous_annulus_radius_interval_m": [RECEPTION_LOWER, TARGET_RADIUS],
        "continuous_nearest_outer_station_angle_bound_deg": 30.,
        "continuous_annulus_endpoint_bounds": endpoints,
        "continuous_annulus_distance_upper_m": max(p["distance_upper_m"] for p in endpoints),
        "continuous_feasible_ring_radius_interval_m": feasible_interval,
        "continuous_interval_note": "Closed interval for the exact circle and non-strict reception inequality; numerical outer regions require a separate strict check.",
        "regions": rows,
        "max_computed_vertex_distance_m": max(p["max_computed_vertex_distance_m"] for p in rows),
        "max_station_distance_upper_m": max(p["station_distance_upper_m"] for p in rows),
        "minimum_reception_margin_m": min(p["reception_margin_m"] for p in rows),
        "all_regions_strictly_covered": True,
        "numerical_scope": "Double-precision construction with outward geometry margins and complete vertex checks; no interval-arithmetic rounding proof.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--seed", type=int)
    selection.add_argument("--batch", choices=("normal20",))
    selection.add_argument("--geometry-only", action="store_true")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--worker-seed", type=int, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker_seed is not None:
        print(json.dumps(worker(args.worker_seed), ensure_ascii=False, allow_nan=False))
        return 0
    if args.geometry_only:
        report = {"scope": "Pure geometric calculations; no case execution.",
                  "geometry_example": geometric_example(),
                  "discovery_geometry": discovery_geometry()}
        encoded = json.dumps(report, ensure_ascii=False, separators=(",", ":"),
                             allow_nan=False)+"\n"
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(encoded, encoding="utf-8")
        print(encoded, end="")
        return 0
    saved_path = Path(__file__).with_name("q3_results.json")
    saved = json.loads(saved_path.read_text(encoding="utf-8-sig"))
    selected_seed = args.seed if args.seed is not None else (None if args.batch else FIRST_SEED)
    selected = [r for r in saved["cases"] if selected_seed is None or r["seed"] == selected_seed]
    if not selected:
        parser.error("种子不在保存的 20 例中")
    before, rows = source_hashes(), []
    for index, reference in enumerate(selected, 1):
        process = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()),
                                  "--worker-seed", str(reference["seed"])],
                                 capture_output=True, text=True, encoding="utf-8", check=True)
        row = json.loads(process.stdout)
        fields = ("source_count", "cleared_count", "virtual_time_s", "counts", "actions_sha256")
        matches = {k: row[k] == reference[k] for k in fields}
        row["saved_result_check"] = {"fields_equal": matches,
                                      "all_fields_equal": all(matches.values())}
        row["reproduced"] = (row["completed"] and all(row["audits"].values())
                             and row["default_action_bounds_passed"] and all(matches.values()))
        rows.append(row)
        print(f"{index}/{len(selected)} seed={row['seed']} T={row['virtual_time_s']:.6f} "
              f"cleared={row['cleared_count']}/{row['source_count']} reproduced={row['reproduced']}",
              file=sys.stderr, flush=True)
    assert source_hashes() == before, "Production or fixture files changed during evaluation"
    from recalculate_paper import summarize
    report = {"scope": "Local synthetic, not official test results",
              "source_sha256": before, "support_provenance": support_provenance(),
              "reference_results_sha256": hashlib.sha256(saved_path.read_bytes()).hexdigest(),
              "geometry_example": geometric_example(),
              "discovery_geometry": discovery_geometry(), "summary": summarize(rows),
              "all_reproduced": all(r["reproduced"] for r in rows), "cases": rows}
    encoded = json.dumps(report, ensure_ascii=False, separators=(",", ":"), allow_nan=False)+"\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(encoded, encoding="utf-8")
    print(encoded, end="")
    return 0 if report["all_reproduced"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
