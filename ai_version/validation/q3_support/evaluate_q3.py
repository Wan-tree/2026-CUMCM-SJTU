"""Isolated, serial Q3 policy evaluation. Never opens a socket.

The runner alone owns truth. Production controllers receive SerialClient with
the independent strict MockArena injected as its transport. Audits and replay
run AFTER the controller wall-clock measurement, so truth is never a planning
input and audit work does not compete with a planner's deadline.
"""
from __future__ import annotations

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import importlib
import json
import math
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import time
import traceback

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent
PRODUCTION = ROOT.parents[1] / "第三问程序"
FIXTURES = ROOT / "fixture_snapshot"
MODULES = ("q3_client", "q3_controller", "q3_state")
BASE_POLICY = {"per_plan_s": .35, "enable_refinements": True,
               "max_refinements": 8, "max_clear_points": 108}


def utc():
    return datetime.now(timezone.utc).isoformat()


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def cleaned(value):
    if isinstance(value, float) and not math.isfinite(value):
        return repr(value)
    if isinstance(value, dict):
        return {str(k): cleaned(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [cleaned(v) for v in value]
    return value


def dump(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(cleaned(value), ensure_ascii=False, indent=2,
                               allow_nan=False) + "\n", encoding="utf-8")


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


def load_json_argument(value):
    return json.loads(value) if value.lstrip().startswith("{") else read(value)


def ensure_predeclaration():
    """Verify already frozen fixtures, recipes and baseline; never regenerate."""
    declaration_path = ROOT / "predeclared_cases.json"
    if not declaration_path.exists():
        raise FileNotFoundError("Use the platform benchmark.py for paired evaluation; this standalone runner requires a frozen predeclared_cases.json")
    declaration = read(declaration_path)
    baseline = read(ROOT / "baseline_manifest.json")
    if sha(declaration_path) != baseline["predeclaration_sha256"]:
        raise RuntimeError("Frozen predeclaration changed")
    for name, expected in declaration["fixture_sha256"].items():
        if sha(FIXTURES / name) != expected:
            raise RuntimeError("Frozen fixture changed: " + name)
    baseline_location = baseline.get("program_dir")
    if not baseline_location:
        raise ValueError("Frozen baseline manifest must name an explicit program_dir; historical implicit baselines are unsupported")
    baseline_dir = Path(baseline_location)
    if not baseline_dir.is_absolute():
        baseline_dir = ROOT / baseline_dir
    if {p.name: sha(p) for p in baseline_dir.glob("*.py")} != baseline["source_sha256"]:
        raise RuntimeError("Frozen baseline changed")
    return declaration


def imported_sources(program_dir):
    """Record every actually imported q3 module, including lazy v5 helpers."""
    rows = {}
    for name, module in sorted(sys.modules.items()):
        if not name.startswith("q3_") or getattr(module, "__file__", None) is None:
            continue
        path = Path(module.__file__).resolve()
        if path.parent != program_dir:
            raise RuntimeError("Unexpected production module import: " + name + ": " + str(path))
        rows[name] = {"path": str(path), "sha256": sha(path)}
    return rows


def import_fixture():
    sys.path.insert(0, str(FIXTURES))
    return importlib.import_module("local_environment"), importlib.import_module("local_http_mock")


def make_case(recipe, environment):
    case = environment.generate_case(recipe["seed"], recipe["distribution"], recipe["error_model"])
    if recipe.get("boundary_override"):
        for source in case["sources"]:
            x, y = source["position"]
            radius = math.hypot(x, y)
            source["position"] = [1800. * x / radius, 1800. * y / radius]
            source["reception_radius_m"] = 1000.
        case["evaluation_boundary_override"] = recipe["boundary_override"]
    case["evaluation_case_id"] = recipe["case_id"]
    return case


def independent_audit(arena, case, state_type, mock_type, final_states):
    """Replay public protocol responses, integer billing, and feasible truth."""
    replay = mock_type(case, robot_id=arena.robot_id)
    states = {c: state_type(c) for c in range(1, 21)}
    truths = {s["channel"]: tuple(s["position"]) for s in case["sources"]}
    alive = set(truths)
    position, tuner, total_us = (0., 0.), 1, 0
    costs = {"movement": 0., "measurement": 0., "channel_switch": 0.,
             "clear_success": 0., "clear_failed": 0.}
    counts = Counter()
    checks, errors, distances = [], [], []
    for index, action in enumerate(arena.actions, 1):
        path, payload, response = action["path"], action["payload"], action["response"]
        status, observed = replay.process(path, json.dumps(payload).encode("utf-8"))
        expected_public = {k: v for k, v in response.items() if k != "real_timestamp_ms"}
        actual_public = {k: v for k, v in observed.items() if k != "real_timestamp_ms"}
        if status != 200 or expected_public != actual_public:
            errors.append({"action_index": index, "error": "protocol_replay_mismatch"})
        if path in {"/measure", "/clear"}:
            point = (payload["position"]["x"], payload["position"]["y"])
            channel = int(payload["channel"])
            distance = math.dist(position, point)
            distances.append(distance)
            increment = distance / 5
            costs["movement"] += increment
            position = point
            if any(not math.isfinite(v) or abs(v) > 2_000_000 for v in point):
                errors.append({"action_index": index, "error": "protocol_coordinate_limit_violated"})
            try:
                if path == "/measure":
                    switch = int(channel != tuner)
                    tuner = channel
                    costs["measurement"] += 5
                    costs["channel_switch"] += switch
                    increment += 5 + switch
                    counts.update({"measure": 1, "channel_switch": switch,
                                   response["measure_result"]: 1})
                    states[channel].update_measure(point, response["measure_result"], response.get("svd_deg"))
                else:
                    success = response["clear_result"] == "success"
                    kind = "clear_success" if success else "clear_failed"
                    fee = 5 if success else 3
                    counts.update({"clear": 1, kind: 1})
                    costs[kind] += fee
                    increment += fee
                    states[channel].update_clear(point, response["clear_result"])
                    if success:
                        if channel not in alive or math.dist(point, truths[channel]) > 20 + 1e-8:
                            errors.append({"action_index": index, "error": "invalid_success_geometry"})
                        alive.discard(channel)
                retained = states[channel].contains(truths[channel]) if channel in alive else None
                if retained is False:
                    errors.append({"action_index": index, "channel": channel,
                                   "error": "live_true_point_not_retained"})
                checks.append({"action_index": index, "channel": channel, "path": path,
                               "live_true_point_retained": retained,
                               "state_status": states[channel].status,
                               "cell_count": len(states[channel].cells),
                               "outer_area_m2": states[channel].area})
            except Exception:
                errors.append({"action_index": index, "error": "state_replay_error",
                               "traceback": traceback.format_exc()})
            total_us += round(increment * 1_000_000)
        if not math.isclose(response["virtual_time_s"], total_us / 1e6, rel_tol=0, abs_tol=1e-9):
            errors.append({"action_index": index, "error": "independent_microsecond_bill_mismatch"})
    for channel, state in final_states.items():
        if channel in alive and (state.status in {"ABSENT", "CLEARED"} or not state.contains(truths[channel])):
            errors.append({"channel": channel, "error": "final_live_true_point_excluded"})
        if state.status == "CLEARED" and channel not in truths:
            errors.append({"channel": channel, "error": "nonexistent_source_cleared"})
    if total_us != arena.virtual_time_us:
        errors.append({"error": "final_integer_bill_mismatch"})
    n_actions = sum(counts[k] for k in ("measure", "clear"))
    if abs(sum(costs.values()) - total_us / 1e6) > n_actions * 1e-6 + 1e-8:
        errors.append({"error": "unrounded_cost_sum_outside_rounding_tolerance"})
    return {"passed": not errors, "errors": errors, "truth_checks": checks,
            "counts": dict(counts), "costs_s": costs,
            "total_distance_m": math.fsum(distances), "quantized_total_us": total_us,
            "rounding_residual_s": total_us / 1e6 - sum(costs.values()),
            "live_truth_checks": sum(c["live_true_point_retained"] is not None for c in checks),
            "all_true_points_retained": not any(e.get("error") in {
                "live_true_point_not_retained", "final_live_true_point_excluded"} for e in errors),
            "replay_final_cleared": replay.environment.summary()["cleared_count"]}


def audit_circle_certificates(decisions, case, actions, policy):
    """Check logged certificate geometry/quota independently of q3_shrink."""
    truths = {s["channel"]: tuple(s["position"]) for s in case["sources"]}
    observations = {}
    for action in actions:
        if action["path"] == "/measure":
            observations.setdefault(action["payload"]["channel"], []).append(action)
    first_positive = {channel: next((i for i, action in enumerate(rows, 1)
                      if action["response"]["measure_result"] in {"direction", "near"}), None)
                      for channel, rows in observations.items()}
    checks, errors, previous = [], [], {}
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
        channel, circle = row["channel"], row["circle"]
        center, radius = circle["center"], circle["radius"]
        used = row["measurements_used"]
        remaining = row["remaining_measure_upper"]
        ordinal = row["observation_count"]
        valid_geometry = (channel in truths and len(center) == 2 and
                          all(math.isfinite(v) for v in [*center, radius]) and
                          radius >= 0 and math.dist(center, truths[channel]) <= radius + 1e-6)
        valid_quota = (isinstance(used, int) and isinstance(remaining, int) and
                       0 <= used and 0 <= remaining and (cap is None or used + remaining <= cap))
        predicted_steps, next_radius = 0, radius
        if not math.isfinite(radius) or radius > 1000 or radius < 0:
            predicted_steps = None
        else:
            while next_radius > 19.5 and predicted_steps < 16:
                next_radius = alpha * min(1500., next_radius + 1e-7) + 1e-7
                predicted_steps += 1
        valid_steps = (predicted_steps == remaining if remaining_mode == "contraction" else
                       predicted_steps is not None and remaining >= predicted_steps)
        valid_observation = (isinstance(ordinal, int) and 1 <= ordinal <= len(observations.get(channel, []))
                             and ordinal > previous.get(channel, 0))
        expected_used = ordinal - first_positive[channel] if first_positive.get(channel) is not None else None
        valid_usage = used == expected_used
        previous[channel] = ordinal
        check = {"decision_index": index, "channel": channel, "observation_count": ordinal,
                 "true_point_in_circle": valid_geometry,
                 "distance_to_true_m": math.dist(center, truths[channel]) if channel in truths else None,
                 "radius_m": radius, "measurements_used": used, "remaining_measure_upper": remaining,
                 "independent_remaining_steps": predicted_steps, "quota_valid": valid_quota,
                 "steps_match": valid_steps, "observation_reference_valid": valid_observation,
                 "independent_measurements_used": expected_used, "measurement_usage_matches": valid_usage}
        checks.append(check)
        if not all((valid_geometry, valid_quota, valid_steps, valid_observation, valid_usage)):
            errors.append(check)
    usage_checks = []
    clear_counts = Counter(a["payload"]["channel"] for a in actions if a["path"] == "/clear")
    clear_cap = audit_policy.get("clear_cap_per_source", policy.get("max_clear_points", 108))
    for channel, rows in observations.items():
        first = first_positive[channel]
        used = len(rows) - first if first is not None else 0
        valid = (cap is None or used <= cap) and (clear_cap is None or clear_counts[channel] <= clear_cap)
        record = {"channel": channel, "extra_measurements": used,
                  "clear_attempts": clear_counts[channel], "declared_caps_passed": valid}
        usage_checks.append(record)
        if not valid:
            errors.append(record)
    return {"passed": not errors, "certificate_count": len(checks), "checks": checks, "errors": errors,
            "measurement_cap": cap, "clear_cap_per_source": clear_cap,
            "circle_remaining_mode": remaining_mode, "per_channel_usage": usage_checks,
            "audit_is_post_run_and_uses_no_planning_truth": True}


def audit_short_clear_certificates(decisions, case):
    """Independently check sampled-source coverage of logged finite clear routes.

    This is a true-point witness check, not a proof that a route covers every
    feasible location. Controller geometry tests provide that separate proof.
    Optional vertices are checked independently if the certificate provides them.
    """
    truths = {s["channel"]: tuple(s["position"]) for s in case["sources"]}
    checks, errors = [], []
    for index, row in enumerate(decisions):
        if row.get("kind") not in {"short_clear_certificate", "direct_clear_certificate"}:
            continue
        points = row.get("clear_points", [])
        channel = row.get("channel")
        valid_points = bool(points) and all(len(p) == 2 and all(
            math.isfinite(v) and abs(v) <= 2_000_000 for v in p) for p in points)
        covered = valid_points and channel in truths and min(
            math.dist(p, truths[channel]) for p in points) <= 20 + 1e-6
        vertices = row.get("covered_vertices")
        vertices_covered = None if vertices is None else valid_points and all(
            min(math.dist(p, v) for p in points) <= 20 + 1e-6 for v in vertices)
        item = {"decision_index": index, "channel": channel,
                "clear_point_count": len(points), "coordinates_valid": valid_points,
                "sampled_true_point_covered": covered, "provided_vertices_covered": vertices_covered}
        checks.append(item)
        if not covered or vertices_covered is False:
            errors.append(item)
    return {"passed": not errors, "certificate_count": len(checks), "checks": checks, "errors": errors,
            "scope": "Post-run true-point witness; not universal finite-route coverage proof"}


def worker(args):
    """Fresh process imports only the requested, immutable source snapshot."""
    program_dir = Path(args.program_dir).resolve()
    output = Path(args.output).resolve()
    output.mkdir(parents=True, exist_ok=True)
    _, mock = import_fixture()
    sys.path.insert(0, str(program_dir))
    modules = {name: importlib.import_module(name) for name in MODULES}
    imported_sources(program_dir)
    case, policy = read(args.case_file), load_json_argument(args.policy_json)
    dump(output / "case_truth_runner_only.json", case)
    arena = mock.MockArena(case, robot_id="Q3-EVALUATION")
    client = evaluation_client(modules["q3_client"].SerialClient, "Q3-EVALUATION",
             mock.InjectedTransport(arena),
             output / "protocol_actions.jsonl" if args.mode == "full" else None)
    controller = modules["q3_controller"].Q3Controller(client, **{
        key: value for key, value in policy.items() if key != "_audit"})
    error, result = None, None
    started = time.monotonic()
    try:
        result = controller.run()
    except Exception:
        error = traceback.format_exc()
    wall_s = time.monotonic() - started
    dump(output / "imported_sources.json", imported_sources(program_dir))
    environment_summary = arena.environment.summary()
    execution_completed = bool(not error and result and result.get("all_resolved") and arena.exited
                               and environment_summary["all_cleared"])
    if args.mode == "full":
        dump(output / "controller_result.json", result)
        dump(output / "controller_error.json", error)
        dump(output / "accepted_actions.json", arena.actions)
        dump(output / "environment_actions.json", arena.environment.log)
        dump(output / "decisions.json", controller.decisions)
        dump(output / "final_states_public.json", {c: s.snapshot() for c, s in controller.states.items()})
        audit = independent_audit(arena, case, modules["q3_state"].ChannelState, mock.MockArena, controller.states)
        dump(output / "independent_audit.json", audit)
        circle_audit = audit_circle_certificates(controller.decisions, case, arena.actions, policy)
        dump(output / "circle_certificate_audit.json", circle_audit)
        short_audit = audit_short_clear_certificates(controller.decisions, case)
        from audit_policy_certificates import audit_optical_covers, audit_active_measurements
        optical_audit = audit_optical_covers(controller.decisions, case)
        dump(output / "optical_cover_audit.json", optical_audit)
        active_audit = audit_active_measurements(controller.decisions, case, arena.actions, policy)
        dump(output / "active_measure_audit.json", active_audit)
        dump(output / "short_clear_certificate_audit.json", short_audit)
        dump(output / "environment_summary_runner_only.json", environment_summary)
        completed = (execution_completed and audit["passed"] and circle_audit["passed"] and
                     short_audit["passed"] and optical_audit["passed"] and active_audit["passed"])
    else:
        audit = {"passed": None, "counts": environment_summary["counts"],
                 "costs_s": environment_summary["costs_s"],
                 "total_distance_m": environment_summary["total_distance_m"],
                 "all_true_points_retained": None, "live_truth_checks": 0}
        circle_audit = {"passed": None, "certificate_count": 0}
        short_audit = {"passed": None, "certificate_count": 0}
        optical_audit = active_audit = {"passed": None, "certificate_count": 0}
        completed = execution_completed
    counts = audit["counts"]
    summary = {"case_id": case["evaluation_case_id"], "seed": case["seed"],
               "scope": "LOCAL_SYNTHETIC_NOT_OFFICIAL", "completed": completed,
               "evaluation_mode": args.mode, "audit_status": "AUDITED" if args.mode == "full" else "NOT_AUDITED",
               "execution_completed": execution_completed,
               "all_cleared": environment_summary["all_cleared"],
               "source_count": len(case["sources"]), "cleared_count": environment_summary["cleared_count"],
               "virtual_time_s": arena.virtual_time_s, "virtual_time_us": arena.virtual_time_us,
               "controller_wall_time_s": wall_s, "counts": counts, "costs_s": audit["costs_s"],
               "total_distance_m": audit["total_distance_m"],
               "all_true_points_retained": audit["all_true_points_retained"],
               "live_truth_checks": audit["live_truth_checks"], "replay_passed": audit["passed"],
               "circle_certificates_passed": circle_audit["passed"],
               "circle_certificate_count": circle_audit["certificate_count"],
               "short_clear_certificates_passed": short_audit["passed"],
               "short_clear_certificate_count": short_audit["certificate_count"],
               "optical_cover_passed": optical_audit["passed"],
               "optical_cover_count": optical_audit["certificate_count"],
               "active_measure_passed": active_audit["passed"],
               "active_measure_count": active_audit["certificate_count"],
               "within_time_limits": wall_s < 1200 and arena.virtual_time_s < 360000,
               "stop_reason": result.get("stop_reason") if result else None,
               "protocol_errors": arena.protocol_errors, "error": error,
               "average_per_source_s": arena.virtual_time_s / len(case["sources"]),
               "decision_counts": dict(Counter(d.get("kind", "unknown") for d in controller.decisions)),
               "reality_measurement_excludes_post_run_audits": True}
    summary["completed"] = completed and summary["within_time_limits"] and not arena.protocol_errors
    dump(output / "summary.json", summary)
    print(json.dumps({k: summary[k] for k in ("case_id", "completed", "cleared_count", "source_count",
                                             "virtual_time_s", "controller_wall_time_s", "replay_passed")}), flush=True)
    return 0 if summary["completed"] else 1


def aggregate(records):
    numeric = [r for r in records if "virtual_time_s" in r]
    totals = {key: sum(r[key] for r in numeric) for key in
              ("source_count", "cleared_count", "virtual_time_s", "controller_wall_time_s", "total_distance_m")}
    counts, costs = Counter(), Counter()
    for row in numeric:
        counts.update(row["counts"])
        costs.update(row["costs_s"])
    return {"case_count": len(records), "completed_cases": sum(r.get("completed", False) for r in records),
            "all_completed": bool(records) and all(r.get("completed") for r in records),
            **totals, "counts": dict(counts), "costs_s": dict(costs),
            "pooled_seconds_per_source": totals["virtual_time_s"] / totals["source_count"] if totals["source_count"] else None,
            "performance_valid_only_if_all_completed": True,
            "evaluation_modes": sorted({r.get("evaluation_mode", "unknown") for r in records}),
            "final_performance_evidence": bool(records) and all(
                r.get("completed") and r.get("audit_status") == "AUDITED" for r in records),
            "all_truth_retained": all(r.get("all_true_points_retained", False) for r in records),
            "all_replays_passed": all(r.get("replay_passed", False) for r in records)}


def run(args):
    declaration = ensure_predeclaration()
    if args.initialize_only:
        print(str(ROOT / "predeclared_cases.json"))
        return 0
    if not args.program_dir or not args.variant:
        raise ValueError("--program-dir and --variant are required")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", args.variant):
        raise ValueError("variant permits only ASCII letters, digits, underscores and dashes")
    selection = None
    if args.suite == "holdout":
        if args.mode != "full":
            raise ValueError("Holdout requires full audits; tune mode is development-only")
        if not args.selection_json:
            raise ValueError("Freeze selection.json before holdout; pass --selection-json")
        selection = read(args.selection_json)
        if selection.get("selection_frozen") is not True or not selection.get("selection_reason"):
            raise ValueError("Selection needs selection_frozen=true and selection_reason")
    program = Path(args.program_dir).resolve()
    output = ROOT / "runs" / args.variant
    if output.exists():
        raise FileExistsError("Never overwrite a variant; choose a new --variant name: " + str(output))
    policy = {**BASE_POLICY, **(load_json_argument(args.policy_json) if args.policy_json else {})}
    source_hashes = {p.name: sha(p) for p in program.glob("*.py")}
    if selection is not None:
        if selection.get("predeclaration_sha256") != sha(ROOT / "predeclared_cases.json"):
            raise ValueError("Selection predeclaration differs from frozen recipes")
        if selection.get("baseline_manifest_sha256") != sha(ROOT / "baseline_manifest.json"):
            raise ValueError("Selection baseline manifest differs")
        baseline = read(ROOT / "baseline_manifest.json")
        allowed = ((selection.get("source_sha256"), selection.get("policy")),
                   (baseline["source_sha256"], baseline["policy"]))
        if not any(source_hashes == hashes and policy == params for hashes, params in allowed):
            raise ValueError("Holdout must use exact frozen selected sources/policy or the declared baseline")
    recipes = declaration[args.suite]
    if any(recipe.get("previous_case_id") is not None for recipe in recipes):
        raise ValueError("Historical previous_case_id recipes are unsupported; use benchmark.py --cases-file with the complete saved truth")
    if args.case_ids:
        wanted = set(args.case_ids.split(","))
        recipes = [c for c in recipes if c["case_id"] in wanted]
        if wanted != {c["case_id"] for c in recipes}:
            raise ValueError("Unknown --case-ids")
    lock = ROOT / "evaluation.lock"
    descriptor = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    os.write(descriptor, json.dumps({"pid": os.getpid(), "variant": args.variant, "started_utc": utc()}).encode())
    os.close(descriptor)
    try:
        snapshot = output / "program_snapshot"
        snapshot.mkdir(parents=True)
        for source in program.glob("*.py"):
            shutil.copy2(source, snapshot / source.name)
        if {p.name: sha(p) for p in snapshot.glob("*.py")} != source_hashes:
            raise RuntimeError("Program changed while its source snapshot was being frozen")
        for name in MODULES:
            if not (snapshot / (name + ".py")).exists():
                raise FileNotFoundError("Missing program module: " + name)
        environment, _ = import_fixture()
        cases = [make_case(recipe, environment) for recipe in recipes]
        dump(output / "cases_runner_only.json", cases)
        dump(output / "policy.json", policy)
        shutil.copy2(Path(__file__).resolve(), output / "evaluator_source_snapshot.py")
        shutil.copy2(ROOT / "audit_policy_certificates.py", output / "audit_policy_certificates.py")
        manifest = {"created_utc": utc(), "variant": args.variant, "suite": args.suite,
                    "evaluation_mode": args.mode,
                    "audit_status": "FULL_AUDITS_REQUIRED" if args.mode == "full" else "NOT_AUDITED_TUNING_ONLY",
                    "program_dir_requested": str(program), "program_snapshot": str(snapshot),
                    "source_sha256": {p.name: sha(p) for p in snapshot.glob("*.py")},
                    "fixture_sha256": declaration["fixture_sha256"], "policy": policy,
                    "predeclaration_sha256": sha(ROOT / "predeclared_cases.json"),
                    "cases_sha256": sha(output / "cases_runner_only.json"),
                    "runner_sha256": sha(__file__), "selection": selection,
                    "audit_helper_sha256": sha(output / "audit_policy_certificates.py"),
                    "case_ids": [c["evaluation_case_id"] for c in cases],
                    "python": sys.version, "python_executable": sys.executable, "platform": platform.platform(),
                    "protocol": "production SerialClient + independent MockArena/InjectedTransport",
                    "execution": "sequential subprocesses; no network; integer microsecond charging",
                    "official_simulator_called": False, "controller_has_truth_input": False,
                    "real_time_planning_can_vary_across_runs": True}
        dump(output / "manifest.json", manifest)
        records = []
        for case in cases:
            case_dir = output / case["evaluation_case_id"]
            case_dir.mkdir()
            case_path = case_dir / "case_truth_runner_only.json"
            dump(case_path, case)
            command = [sys.executable, "-B", str(output / "evaluator_source_snapshot.py"), "--worker",
                       "--program-dir", str(snapshot), "--case-file", str(case_path),
                       "--policy-json", str(output / "policy.json"), "--output", str(case_dir),
                       "--mode", args.mode, "--evaluation-root", str(ROOT)]
            started = time.monotonic()
            try:
                completed = subprocess.run(command, cwd=ROOT, capture_output=True, text=True,
                                           encoding="utf-8", errors="replace", timeout=1240)
                (case_dir / "worker_stdout.txt").write_text(completed.stdout, encoding="utf-8")
                (case_dir / "worker_stderr.txt").write_text(completed.stderr, encoding="utf-8")
                summary_file = case_dir / "summary.json"
                record = read(summary_file) if summary_file.exists() else {
                    "case_id": case["evaluation_case_id"], "completed": False,
                    "worker_exit_code": completed.returncode, "error": completed.stderr}
                record["worker_exit_code"] = completed.returncode
            except subprocess.TimeoutExpired as error:
                record = {"case_id": case["evaluation_case_id"], "completed": False,
                          "worker_timeout_s": 1240, "error": str(error)}
                dump(case_dir / "worker_timeout.json", record)
            record["worker_total_wall_s"] = time.monotonic() - started
            records.append(record)
            dump(output / "results.json", {"manifest": manifest, "cases": records, "aggregate": aggregate(records)})
            print(json.dumps({k: record.get(k) for k in ("case_id", "completed", "virtual_time_s",
                             "controller_wall_time_s", "cleared_count", "source_count", "error")}, ensure_ascii=False), flush=True)
        if {p.name: sha(p) for p in snapshot.glob("*.py")} != manifest["source_sha256"]:
            raise RuntimeError("Frozen program snapshot changed during evaluation")
        print(json.dumps({"variant": args.variant, "results": str(output / "results.json"),
                          "aggregate": aggregate(records)}, ensure_ascii=False), flush=True)
        return 0 if all(r.get("completed") for r in records) else 1
    finally:
        lock.unlink(missing_ok=True)


def main():
    global ROOT, FIXTURES
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--program-dir")
    parser.add_argument("--variant")
    parser.add_argument("--policy-json")
    parser.add_argument("--suite", choices=("development", "holdout"), default="development")
    parser.add_argument("--mode", choices=("full", "tune"), default="full",
                        help="full: logs and independent audits; tune: development summaries only")
    parser.add_argument("--selection-json")
    parser.add_argument("--case-ids", help="Comma-separated predeclared IDs; default entire suite")
    parser.add_argument("--initialize-only", action="store_true")
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--case-file", help=argparse.SUPPRESS)
    parser.add_argument("--output", help=argparse.SUPPRESS)
    parser.add_argument("--evaluation-root", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.evaluation_root:
        if not args.worker:
            raise ValueError("--evaluation-root is worker-only")
        ROOT = Path(args.evaluation_root).resolve()
        FIXTURES = ROOT / "fixture_snapshot"
    return worker(args) if args.worker else run(args)


if __name__ == "__main__":
    raise SystemExit(main())
