"""Offline Q2 minimax-diameter study; no simulator or controller actions.

The first sector is circumscribed by tangent segments. Observation intervals
are enclosed by widening the second wedge. The first positive reception fixes
the conditional radius interval, so the exact robust domain is an intersection
of four equal-radius disks; relaxing the guarantee admits a bounded no_signal
branch whose diameter enters the same worst-case objective. Bounds use ordinary
floating point, not directed interval arithmetic; the spatial optimum is only a
grid result.
"""
import heapq
import json
import math
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parent
R_MIN, R_MAX, NEAR = 1000., 1500., 5.


def clip(poly, nx, ny, rhs):
    if not poly:
        return []
    out = []
    a = poly[-1]
    fa = nx*a[0] + ny*a[1] - rhs
    for b in poly:
        fb = nx*b[0] + ny*b[1] - rhs
        if (fa <= 0) != (fb <= 0):
            t = fa/(fa-fb)
            out.append((a[0]+t*(b[0]-a[0]), a[1]+t*(b[1]-a[1])))
        if fb <= 0:
            out.append(b)
        a, fa = b, fb
    return out


def sector(delta, arc_step=math.radians(.1)):
    count = math.ceil(2*delta/arc_step)
    step = 2*delta/count
    poly = [(0., 0.), (R_MAX*math.cos(delta), -R_MAX*math.sin(delta))]
    for i in range(count):
        angle = -delta+(i+.5)*step
        radius = R_MAX/math.cos(step/2)
        poly.append((radius*math.cos(angle), radius*math.sin(angle)))
    poly.append((R_MAX*math.cos(delta), R_MAX*math.sin(delta)))
    return poly


def wedge(poly, q, angle, halfwidth):
    for nx, ny in [(math.sin(angle-halfwidth), -math.cos(angle-halfwidth)),
                   (-math.sin(angle+halfwidth), math.cos(angle+halfwidth))]:
        poly = clip(poly, nx, ny, nx*q[0]+ny*q[1]+1e-9)
    return poly


def diameter(poly):
    return math.sqrt(max(((a[0]-b[0])**2+(a[1]-b[1])**2
                         for i, a in enumerate(poly) for b in poly[i:]), default=0.))


def shifted_disk(q, delta, offset):
    """Distance to the worst 1000 m disk centred at offset on the wedge boundary."""
    a, b = q
    return math.hypot(a-offset*math.cos(delta), abs(b)+offset*math.sin(delta))


def exact_safe_distance(q, delta):
    """Binding radius of the exact robust domain: the 5 m and 1000 m disks."""
    return max(shifted_disk(q, delta, NEAR), shifted_disk(q, delta, R_MIN))


def safe_distance(q, delta):
    """Three-disk domain; its extra disk comes from the discarded position rho=0."""
    return max(math.hypot(*q), shifted_disk(q, delta, R_MIN))


def extended_safe_distance(q, delta):
    """Two-disk domain: every source at 1000 m or beyond is still received."""
    return shifted_disk(q, delta, R_MIN)


def old_safe_distance(q, delta):
    """Historical uniform-1000 m sufficient constraint, for comparison only."""
    return max(math.hypot(*q), shifted_disk(q, delta, R_MAX))


def no_signal_reach(q, delta):
    """Largest first-point distance keeping a no_signal answer compatible."""
    a, b = q
    along = a*math.cos(delta)-abs(b)*math.sin(delta)
    disc = along*along-(a*a+b*b)+R_MIN*R_MIN
    if disc < 0.:
        return math.inf
    reach = along-math.sqrt(disc)
    return reach if reach > 0. else 0.


def no_signal_diameter(reach, delta):
    """Upper bound for the no_signal branch, enclosed by an annular sector."""
    if reach <= NEAR:
        return 0.
    cos2 = math.cos(2*delta)
    return math.sqrt(max(r1*r1+r2*r2-2*r1*r2*cos2
                         for r1 in (NEAR, reach) for r2 in (NEAR, reach)))


def widest(test, delta, a, hi=1600.):
    """Largest admissible lateral offset at a fixed along-axis position."""
    lo = 0.
    if not test((a, lo), delta):
        return -1.
    for _ in range(60):
        mid = (lo+hi)/2
        lo, hi = (mid, hi) if test((a, mid), delta) else (lo, mid)
    return lo


def max_offset(test, delta, span=2100.):
    """Along-axis reach and widest lateral offset of a domain, refined by bisection."""
    lo, hi = 0., span
    for _ in range(60):
        mid = (lo+hi)/2
        lo, hi = (mid, hi) if test((mid, 0.), delta) else (lo, mid)
    reach = lo
    best = float(max(range(int(span)+1), key=lambda a: widest(test, delta, float(a))))
    step = 1.
    while step > 1e-7:
        best = max((best+k*step for k in range(-10, 11) if best+k*step >= 0.),
                   key=lambda a: widest(test, delta, a))
        step /= 10
    return reach, widest(test, delta, best), best


def score(q, delta, tolerance=.05):
    poly = sector(delta)
    if abs(q[1]) <= R_MAX*math.sin(delta):
        lo, hi = -math.pi, math.pi
    else:
        center_angle = math.atan2(-q[1], 750-q[0])
        angles = [center_angle+(math.atan2(p[1]-q[1], p[0]-q[0])-center_angle
                                + math.pi) % (2*math.pi)-math.pi for p in poly]
        lo, hi = min(angles)-delta, max(angles)+delta
    heap = []
    sampled = 0.
    worst_angle = None

    def add(a, b):
        nonlocal sampled, worst_angle
        mid = (a+b)/2
        for angle in (a, mid, b):
            value = diameter(wedge(poly, q, angle, delta))
            if value > sampled:
                sampled, worst_angle = value, angle
        upper = diameter(wedge(poly, q, mid, delta+(b-a)/2))
        heapq.heappush(heap, (-upper, a, b))

    bins = math.ceil((hi-lo)/math.radians(2))
    for i in range(bins):
        add(lo+(hi-lo)*i/bins, lo+(hi-lo)*(i+1)/bins)
    splits = 0
    while -heap[0][0]-sampled > tolerance and splits < 20000:
        _, a, b = heapq.heappop(heap)
        add(a, (a+b)/2)
        add((a+b)/2, b)
        splits += 1
    direction = max(10., sampled, -heap[0][0])  # Near feedback has diameter <= 10 m.
    reach = no_signal_reach(q, delta)
    absent = no_signal_diameter(reach, delta)
    return dict(a_m=q[0], b_m=q[1], direction_sampled_m=sampled,
                direction_upper_m=direction, angle_gap_m=direction-sampled,
                no_signal_reach_m=reach, no_signal_upper_m=absent,
                objective_upper_m=max(direction, absent),
                worst_sample_angle_deg=math.degrees(worst_angle) % 360,
                exact_margin_m=R_MIN-exact_safe_distance(q, delta),
                three_disk_margin_m=R_MIN-safe_distance(q, delta),
                two_disk_margin_m=R_MIN-extended_safe_distance(q, delta),
                in_old_domain=old_safe_distance(q, delta) <= R_MIN,
                splits=splits)


def verify():
    square = [(-1., -1.), (1., -1.), (1., 1.), (-1., 1.)]
    assert abs(diameter(square)-math.sqrt(8)) < 1e-12
    assert abs(diameter(clip(square, 1, 0, 0))-math.sqrt(5)) < 1e-12
    delta = math.radians(1)
    assert abs(old_safe_distance((0., 0.), delta)-R_MAX) < 1e-9
    assert old_safe_distance((750., 650.), delta) > R_MIN
    # Domain hierarchy: uniform 1000 m, three disks, exact four disks, two disks.
    for q in [(750., 250.), (835., 550.), (500., 800.), (900., 600.), (1050., 480.)]:
        chain = [old_safe_distance(q, delta), safe_distance(q, delta),
                 exact_safe_distance(q, delta), extended_safe_distance(q, delta)]
        assert all(x >= y-1e-9 for x, y in zip(chain, chain[1:])), (q, chain)
    # The exact domain guarantees reception for every compatible position and radius.
    for q in [(0., 0.), (750., 650.), (500., 800.), (835., 550.), (1004., 30.)]:
        assert exact_safe_distance(q, delta) <= R_MIN+1e-9
        assert no_signal_reach(q, delta) <= NEAR+1e-9
        for k in range(41):
            angle = -delta+2*delta*k/40
            for rho in (NEAR, 6., 500., 999., 1000., 1001., 1250., R_MAX):
                distance = math.hypot(q[0]-rho*math.cos(angle),
                                      q[1]-rho*math.sin(angle))
                assert distance <= max(R_MIN, rho)+1e-8, (q, rho)
    # Outside the exact domain the no_signal branch is exactly the analytic sliver.
    for q in [(1050., 480.), (900., 600.), (1100., 300.), (960., 560.)]:
        assert extended_safe_distance(q, delta) <= R_MIN+1e-9
        reach = no_signal_reach(q, delta)
        assert reach > NEAR
        observed = 0.
        for k in range(201):
            angle = -delta+2*delta*k/200
            for i in range(1, 3001):
                rho = R_MAX*i/3000
                distance = math.hypot(q[0]-rho*math.cos(angle),
                                      q[1]-rho*math.sin(angle))
                if distance > max(R_MIN, rho)+1e-9:
                    observed = max(observed, rho)
                    assert rho <= reach+.5, (q, rho, reach)
        assert reach-.5 <= observed <= reach+1e-9, (q, observed, reach)
    outer = sector(delta)
    for k in range(201):
        angle = -delta+2*delta*k/200
        point = (R_MAX*math.cos(angle), R_MAX*math.sin(angle))
        for a, b in zip(outer, outer[1:]+outer[:1]):
            assert (b[0]-a[0])*(point[1]-a[1])-(b[1]-a[1])*(point[0]-a[0]) >= -1e-6
    p = (750., 250.)
    pos, neg = score(p, delta), score((p[0], -p[1]), delta)
    assert abs(pos['direction_upper_m']-neg['direction_upper_m']) < 1e-6
    assert pos['angle_gap_m'] <= .05
    # Interval enlargement contains both endpoint observation regions.
    small = wedge(outer, p, -1.0, delta)
    big = wedge(outer, p, -1.01, delta+.01)
    assert diameter(small) <= diameter(big)+1e-6


def grid(delta, tolerance, admissible, a_stop, b_stop, step, cap=math.inf):
    return [score((a, b), delta, tolerance)
            for a in range(0, a_stop+1, step) for b in range(0, b_stop+1, step)
            if (a, b) != (0, 0) and admissible((a, b), delta) <= R_MIN-1e-6
            and no_signal_diameter(no_signal_reach((a, b), delta), delta) < cap]


def refine(delta, tolerance, admissible, best, step, cap=math.inf):
    return [score((a, b), delta, tolerance)
            for a in range(max(0, int(best['a_m'])-50), int(best['a_m'])+51, step)
            for b in range(max(0, int(best['b_m'])-50), int(best['b_m'])+51, step)
            if (a, b) != (0, 0) and admissible((a, b), delta) <= R_MIN-1e-6
            and no_signal_diameter(no_signal_reach((a, b), delta), delta) < cap]


def pick(rows):
    return min(rows, key=lambda row: (row['objective_upper_m'], row['a_m'], row['b_m']))


def main():
    started = perf_counter()
    verify()
    delta = math.radians(1)
    # Stage 1: the exact guaranteed-reception domain, kept as reference solution.
    coarse = grid(delta, .1, exact_safe_distance, 1000, 1000, 50)
    guaranteed = pick(coarse)
    local = refine(delta, .05, exact_safe_distance, guaranteed, 5)
    guaranteed = pick(local+coarse)  # Exact domain, so the no_signal branch is empty.
    # Stage 2: relax to the two-disk domain, pruning candidates whose no_signal
    # branch alone already reaches the guaranteed-domain objective.
    cap = guaranteed['objective_upper_m']
    extended_coarse = grid(delta, .1, extended_safe_distance, 2000, 1100, 50, cap)
    extended = pick(extended_coarse)
    extended_local = refine(delta, .05, extended_safe_distance, extended, 5, cap)
    extended = pick(extended_local+extended_coarse)
    selected = [(750, 0), (750, 250), (835, 550), (750, 650),
                (guaranteed['a_m'], guaranteed['b_m']),
                (extended['a_m'], extended['b_m'])]
    comparisons = [score(q, delta, .01) for q in dict.fromkeys(selected)]
    guaranteed, extended = (next(row for row in comparisons
                                 if (row['a_m'], row['b_m']) == (best['a_m'], best['b_m']))
                            for best in (guaranteed, extended))
    sensitivity = []
    for error in (.5, 1., 1.005, 1.5):
        d = math.radians(error)
        q = (extended['a_m'], extended['b_m'])
        admissible = extended_safe_distance(q, d) <= R_MIN
        sensitivity.append(dict(error_deg=error, admissible=admissible,
                                **(score(q, d, .02) if admissible
                                   else dict(a_m=q[0], b_m=q[1]))))
    alpha = 1/(2*math.cos(math.radians(1.005)))
    radii = [R_MAX*alpha]
    for _ in range(6):
        radii.append(alpha*(radii[-1]+1e-7)+1e-7)
    domains = {name: dict(zip(('axis_reach_m', 'max_offset_m', 'offset_at_a_m'),
                              max_offset(lambda q, d, t=test: t(q, d) <= R_MIN, delta)))
               for name, test in (('uniform_1000', old_safe_distance),
                                  ('three_disk', safe_distance),
                                  ('exact_four_disk', exact_safe_distance),
                                  ('two_disk', extended_safe_distance))}
    result = dict(first_point=[0, 0], first_bearing_deg=0, error_deg=1,
                  domain='exact four-disk robust domain, extended by the '
                         'analytic no_signal branch on the two-disk domain',
                  objective='worst posterior diameter over direction, near and '
                            'no_signal feedback; no time objective',
                  arc_step_max_deg=.1, coarse_step_m=50, local_step_m=5,
                  guaranteed_count=len(coarse), guaranteed_local_count=len(local),
                  extended_count=len(extended_coarse),
                  extended_local_count=len(extended_local),
                  prune_cap_m=cap, domains=domains,
                  guaranteed=guaranteed, best=extended,
                  comparisons=comparisons, sensitivity=sensitivity,
                  q3_fallback_radii_m=radii, q3_station_worst_distance_m=
                  math.sqrt(1800**2+1130**2-2*1800*1130*math.cos(math.pi/6)),
                  limitations=['grid optimum only', 'circumscribed first sector',
                               'no_signal branch enclosed by an annular sector',
                               'floating-point geometric upper, not directed interval arithmetic',
                               'no simulator tests'], elapsed_s=perf_counter()-started)
    (ROOT/'question2_results.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n')
    (ROOT/'question2_grid.json').write_text(json.dumps(dict(
        guaranteed_coarse=coarse, guaranteed_local=local,
        extended_coarse=extended_coarse, extended_local=extended_local), indent=2)+'\n')
    print(json.dumps({k: v for k, v in result.items() if k != 'comparisons'},
                     ensure_ascii=False, indent=2))
    for row in comparisons:
        print(f"({row['a_m']:>4},{row['b_m']:>4})  direction {row['direction_upper_m']:8.4f}"
              f"  no_signal {row['no_signal_upper_m']:8.4f}"
              f"  objective {row['objective_upper_m']:8.4f}")


if __name__ == '__main__':
    main()
