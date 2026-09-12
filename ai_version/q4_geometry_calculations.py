"""Recompute mixed-source geometric certificates and illustrative costs, offline.

Run: python -B ai_version/q4_geometry_calculations.py
Uses only the submitted Q4 modules and Python's standard library. No simulator
client is constructed and no HTTP request is sent. Scenarios below are declared
arithmetic examples, not competition cases or performance measurements.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
from pathlib import Path
import sys
from types import SimpleNamespace

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
PROGRAM = ROOT / "B题" / "第四问程序"
sys.path.insert(0, str(PROGRAM))

from q4_discovery_cover import certified_stations, prove_discovery_coverage
from q4_geometry import ANGLE_ERROR, TOL
from q4_shrink import ShrinkCertificate
from q4_probe_planner import PAIRS
from q4_controller import Q4Controller
from q4_single_voi import EXTRA_LIMIT, MARGIN
from run_q4 import DEFAULT_POLICY

STRATEGY = "21-station discovery with optional single probes and certified paired recovery"


def hull(points):
    points = sorted(set(tuple(p) for p in points))
    def cross(a, b, c):
        return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    lower, upper = [], []
    for point in points:
        while len(lower) > 1 and cross(lower[-2], lower[-1], point) <= 0:
            lower.pop()
        lower.append(point)
    for point in reversed(points):
        while len(upper) > 1 and cross(upper[-2], upper[-1], point) <= 0:
            upper.pop()
        upper.append(point)
    return lower[:-1]+upper[:-1]


def independent_coverage_audit(points, proof):
    """Recheck all corners, supporting edges and the entire four-child tree."""
    leaves = {}
    min_reach = min_inside = float("inf")
    for box, indices in proof["covered"]:
        box = tuple(box)
        assert box not in leaves and len(set(indices)) == len(indices) >= 3
        assert all(type(i) is int and 0 <= i < len(points) for i in indices)
        x0, y0, x1, y1 = box
        assert x0 < x1 and y0 < y1
        corners = ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
        witnesses = [points[i] for i in indices]
        for point in witnesses:
            for corner in corners:
                slack = 1000-math.dist(point, corner)
                assert slack > 1e-4
                min_reach = min(min_reach, slack)
        boundary = hull(witnesses)
        assert len(boundary) >= 3
        for a, b in zip(boundary, boundary[1:]+boundary[:1]):
            for v in corners:
                inward = ((b[0]-a[0])*(v[1]-a[1])
                          -(b[1]-a[1])*(v[0]-a[0]))/math.dist(a, b)
                assert inward > 1e-4
                min_inside = min(min_inside, inward)
        leaves[box] = "covered"
    for box in proof["outside"]:
        box = tuple(box)
        assert box not in leaves
        x0, y0, x1, y1 = box
        assert x0 < x1 and y0 < y1
        assert math.hypot(max(x0, 0., -x1), max(y0, 0., -y1)) > 1800+1e-4
        leaves[box] = "outside"
    unvisited = set(leaves)
    stack = [((-1800., -1800., 1800., 1800.), 0)]
    nodes = deepest = 0
    while stack:
        box, depth = stack.pop()
        nodes += 1
        deepest = max(deepest, depth)
        if box in leaves:
            assert box in unvisited
            unvisited.remove(box)
            continue
        assert depth < 20
        x0, y0, x1, y1 = box
        xm, ym = (x0+x1)/2, (y0+y1)/2
        stack.extend((sub, depth+1) for sub in
                     ((x0, y0, xm, ym), (xm, y0, x1, ym),
                      (x0, ym, xm, y1), (xm, ym, x1, y1)))
    assert not unvisited and nodes == proof["node_count"]
    assert len(leaves) == (3*nodes+1)//4
    return dict(stations=len(points), covered_leaves=len(proof["covered"]),
                outside_leaves=len(proof["outside"]), nodes=nodes,
                deepest_leaf=deepest, min_reception_slack_m=min_reach,
                min_hull_interior_slack_m=min_inside, full_partition=True,
                all_source_positions_and_headings=True)


def feedback(point, source, radius, heading):
    """Independent direct implementation of the stated physical geometry."""
    vector = (point[0]-source[0], point[1]-source[1])
    distance = math.hypot(*vector)
    rad = math.radians(heading)
    front = vector[0]*math.cos(rad)+vector[1]*math.sin(rad) >= -1e-10
    if distance > radius or not front:
        return "no_signal", None, distance, front
    if distance <= 5:
        return "near", None, distance, front
    bearing = round(math.degrees(math.atan2(-vector[1], -vector[0])) % 360, 2) % 360
    return "direction", bearing, distance, front


def contraction_roundoff_bounds():
    """Bound outward scalar rounding, separately from geometric correctness.

    Compare against exact scalar recurrences using the same stored factors.
    A product, addition of TOL, and nextafter add less than TOL+2*ulp(1500)
    while 0 <= d <= 1500. Use eta=2e-8 for that whole step. Tightening takes
    min(old_distance, new_bound), so cannot increase an existing distance.
    All adaptive pairs have factors below .6671, not merely below .510.
    The final covering radius adds another outward-rounding allowance.
    This does not claim interval certification of all polygon operations.
    """
    delta = math.radians(ANGLE_ERROR)
    factors = [max(a/math.cos(delta), math.hypot(a, b),
                   math.hypot(math.cos(delta)-a, math.sin(delta)+b))
               for a, b in PAIRS]
    factor_upper, eta, rounds = .6671, 2e-8, 6
    assert max(factors) < factor_upper < 1
    assert TOL+2*math.ulp(1500.) < eta
    distance_error = eta*math.fsum(factor_upper**j for j in range(rounds))
    radius_error = distance_error/(2*math.cos(delta))+eta
    coarse_radius_error, admission_margin = 1e-6, 1e-4
    assert radius_error < coarse_radius_error < admission_margin
    return dict(
        scope="outward scalar arithmetic only, using stored contraction factors; not an interval proof of all geometry",
        distance_upper_m=1500., outward_tol_m=TOL,
        largest_stored_branch_factor=max(factors), all_pairs_factor_upper=factor_upper,
        scalar_roundoff_per_step_upper_m=eta, contraction_rounds=rounds,
        distance_error_recurrence="E_0=0; E_(t+1) <= 0.6671*E_t + 2e-8 m",
        distance_error_sum="2e-8 * sum(0.6671**j for j in range(6)) m",
        distance_error_upper_m=distance_error,
        radius_error_formula="E_6/(2*cos(delta)) + 2e-8 m; includes final circle outward rounding",
        radius_error_upper_m=radius_error,
        stated_conservative_radius_error_m=coarse_radius_error,
        pair_admission_radius_margin_m=admission_margin,
        tightening_does_not_increase_distance=True)


def pair_examples():
    delta = math.radians(ANGLE_ERROR)
    beta = max(math.hypot(.5, .08),
               math.hypot(math.cos(delta)-.5, math.sin(delta)+.08))
    alpha = .5/math.cos(delta)
    rows = []
    for name, source, reception in (
            ("first_probe_positive", (1200., 0.), 1500.),
            ("two_negative_probes", (300., 0.), 1000.)):
        cert = ShrinkCertificate((0., 0.), 0.)
        assert cert.configure(.5, .08, 6)
        points = cert.probe_points()
        assert feedback((0., 0.), source, reception, 180.)[0] == "direction"
        position = (0., 0.)
        movement, microseconds, actions = 0., 0, []
        for point in points:
            result, bearing, distance, front = feedback(point, source, reception, 180.)
            length = math.dist(position, point)
            movement += length
            microseconds += round((length/5+5)*1_000_000)
            actions.append(dict(point=point, result=result, bearing_deg=bearing,
                                source_distance_m=distance, front_halfplane=front,
                                incremental_virtual_s=round((length/5+5)*1_000_000)/1_000_000))
            position = point
            if result == "direction":
                cert.positive(point, bearing)
                break
            assert result == "no_signal"
        else:
            cert.both_negative()
        center, radius = cert.circle()
        assert math.dist(center, source) <= radius
        expected = 1500*(beta if len(actions) == 1 else alpha)
        assert abs(cert.distance-expected) < 3e-7
        rows.append(dict(name=name, source=source, reception_radius_m=reception,
                         heading_deg=180., old_anchor=(0., 0.), old_bearing_deg=0.,
                         old_distance_m=1500., actual_measurements=actions,
                         movement_m=movement, virtual_s=microseconds/1_000_000,
                         cost_scope="after first positive observation; same receiver channel; no final clear",
                         new_anchor=cert.anchor, new_distance_m=cert.distance,
                         new_circle_center=center, new_circle_radius_m=radius,
                         true_source_inside_new_circle=True))
    admission = []
    for a, b in PAIRS:
        factor = max(math.hypot(a, b), math.hypot(math.cos(delta)-a, math.sin(delta)+b))
        future_radius = 1500*max(a/math.cos(delta), factor)*.510**5/(2*math.cos(delta))
        expected = (0 < a < 1 and b >= a*math.tan(delta)+1e-10
                    and factor*1500 <= 1000-1e-5 and future_radius < 20-1e-4)
        accepted = ShrinkCertificate((0., 0.), 0.).configure(a, b, 6)
        assert accepted == expected
        admission.append(dict(a=a, b=b, max_probe_source_distance_m=1500*factor,
                              recovery_terminal_radius_m=future_radius, admitted=accepted))
    return dict(delta_deg=ANGLE_ERROR, alpha=alpha, beta=beta,
                maximum_first_probe_source_distance_m=1500*beta,
                standard_six_round_radius_m=1500*beta**6/(2*math.cos(delta)),
                loose_0510_six_round_radius_m=1500*.510**6/(2*math.cos(delta)),
                scalar_roundoff=contraction_roundoff_bounds(),
                adaptive_pairs=list(PAIRS), initial_admission=admission, examples=rows)


def route_example():
    # Declared public history, ending at the last B observation.
    controller = Q4Controller(SimpleNamespace(position=(500., 300.), current_channel=3))
    first, second = controller.states[2], controller.states[3]
    first.observe((0., 0.), "direction", 0.)
    second.observe((300., 500.), "direction", 0.)
    second.observe((500., 300.), "direction", 90.)
    keys = (("source", 2), ("source", 3), ("station", 6))
    models = {keys[0]: controller._entry_model(first),
              keys[1]: controller._entry_model(second)}
    station = certified_stations()[6]
    models[keys[2]] = dict(entries=(station,), exit=station, rf=False, fixed_s=0.)
    def edge(previous, following):
        departure = controller.client.position if previous is None else models[previous]["exit"]
        item = models[following]
        entry = min(item["entries"], key=lambda p: math.dist(departure, p))
        return ((math.dist(departure, entry)+math.dist(entry, item["exit"]))/5
                +item["fixed_s"])
    rows = []
    for order in itertools.permutations(keys):
        rows.append(dict(order=order, score_s=math.fsum(
            edge(a, b) for a, b in zip((None,)+order, order))))
    order, actual_score = controller._joint_order([first, second], (6,))
    independently_recomputed = math.fsum(edge(a, b) for a, b in zip((None,)+tuple(order), order))
    assert abs(actual_score-independently_recomputed) < 1e-9
    ab, ba = edge(keys[0], keys[1]), edge(keys[1], keys[0])
    assert abs(ab-ba) > 1
    return dict(public_observations=[
        dict(channel=2, point=(0., 0.), bearing_deg=0.),
        dict(channel=3, point=(300., 500.), bearing_deg=0.),
        dict(channel=3, point=(500., 300.), bearing_deg=90.)],
        current_position=controller.client.position,
        models=[dict(key=key, **models[key]) for key in keys],
        source2_to_source3_proxy_s=ab, source3_to_source2_proxy_s=ba,
        all_six_orders=sorted(rows, key=lambda r:r["score_s"]),
        production_order=order, production_score_s=actual_score,
        exhaustive_minimum_s=min(r["score_s"] for r in rows),
        scope="actual mixed-source task descriptors and directed ranking; excludes station RF and switching fees, not a realized mission time")


def bounds():
    tasks, rf, failed, success = 21+16*7, 21*20+16*12+16*3, 16*2, 16
    regular_segments, single_segments = 21+16*12+48, 16*3
    movement = regular_segments*6000+single_segments*600
    total = movement/5+rf*6+failed*3+success*5
    assert (tasks, rf, regular_segments, single_segments, total) == (133, 660, 261, 48, 323096)
    return dict(max_tasks=tasks, max_discovery_rf=420, max_core_rf=192,
                max_optional_rf=48, max_all_rf=rf, max_successful_clear=success,
                max_failed_clear=failed, max_regular_segments=regular_segments,
                max_optional_segments=single_segments, max_movement_m=movement,
                virtual_upper_s=total, virtual_limit_s=360000,
                scope="default mixed-source finite geometric/action upper bound, not a real-time or average-time result")


def main():
    assert DEFAULT_POLICY == dict(max_refinements=12, per_plan_s=.05,
        joint_mode="pair", joint_passes=3, source_bias_s=0.,
        optical_max_points=3, optical_margin_s=1., optical_score="mean", optical_exit=True)
    assert len(PAIRS) == 11 and EXTRA_LIMIT == 3 and MARGIN == 5.
    points = certified_stations()
    proof = prove_discovery_coverage(points)
    audited = independent_coverage_audit(points, proof)
    pair = pair_examples()
    result = dict(scope="offline reproducible geometry and arithmetic, not official simulator results",
                  strategy=STRATEGY, source_hashes={
                      p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in sorted(PROGRAM.glob("*.py"))},
                  station_coordinates_m=points, continuous_coverage=audited,
                  probe_pair=pair, directed_service_route=route_example(),
                  finite_bounds=bounds())
    target = Path(__file__).with_name("q4_geometry_results.json")
    target.write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(dict(coverage=audited, pair=pair,
                          route=result["directed_service_route"],
                          bounds=result["finite_bounds"]), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
