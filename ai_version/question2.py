"""Q2 second-point selection inside a guaranteed-reception candidate region.

Run: python -B ai_version/question2.py. Standard library, no simulator access.
The adopted candidate region is the four-disk sufficient region; it equals the
exact robust region when the target disk does not cut the first annular sector.
Finite spatial search minimizes a conservative worst-diameter proxy for the
near and bearing responses. Every candidate is checked before it is scored.
"""
import heapq
import json
import math
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parent
R_MIN, R_MAX, NEAR, TARGET = 1000., 1500., 5., 1800.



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


def reception_outer(poly, q, radius=R_MAX, radial_tolerance=1e-6):
    """Outer polygon for poly intersect B(q, radius), using only disk tangents.

    Every retained half-plane contains the entire disk. The small final radial
    excess controls polygon resolution; it does not turn floating-point work
    into a directed-rounding certificate. Already-inside polygons are unchanged.
    """
    for _ in range(64):
        outside = [p for p in poly if math.hypot(p[0]-q[0], p[1]-q[1])
                   > radius+radial_tolerance]
        if not outside:
            return poly
        for p in outside:
            length = math.hypot(p[0]-q[0], p[1]-q[1])
            nx, ny = (p[0]-q[0])/length, (p[1]-q[1])/length
            poly = clip(poly, nx, ny, nx*q[0]+ny*q[1]+radius+1e-9)
    raise ArithmeticError('Second reception disk outer refinement did not converge')


def shifted_disk(q, delta, offset):
    """Distance to the worst 1000 m disk centred at offset on the wedge boundary."""
    a, b = q
    return math.hypot(a-offset*math.cos(delta), abs(b)+offset*math.sin(delta))


def exact_safe_distance(q, delta):
    """Binding radius of the exact robust domain: the 5 m and 1000 m disks."""
    return max(shifted_disk(q, delta, NEAR), shifted_disk(q, delta, R_MIN))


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


def score(q, delta, tolerance=.05, first_point=(0., 0.), bearing_deg=0.):
    if exact_safe_distance(q, delta) > R_MIN+1e-7:
        raise ValueError('Candidate must belong to the guaranteed-reception region')
    # Target clipping is performed in the first-bearing local frame. Every
    # tangent cut is an outer approximation; both 5 m exclusions are relaxed.
    theta = math.radians(bearing_deg)
    ct, st = math.cos(theta), math.sin(theta)
    target_local = (-ct*first_point[0]-st*first_point[1],
                    st*first_point[0]-ct*first_point[1])
    poly = reception_outer(sector(delta), target_local, TARGET)
    poly = reception_outer(poly, q)
    if not poly:
        raise ValueError('First observation has no compatible target position')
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
    split_limit = 20000
    while -heap[0][0]-sampled > tolerance and splits < split_limit:
        _, a, b = heapq.heappop(heap)
        add(a, (a+b)/2)
        add((a+b)/2, b)
        splits += 1
    direction = max(sampled, -heap[0][0])
    angle_gap = direction-sampled
    reached_tolerance = angle_gap <= tolerance
    return dict(a_m=q[0], b_m=q[1], direction_sampled_m=sampled,
                direction_upper_m=direction, near_upper_m=2*NEAR,
                angle_gap_m=angle_gap, angle_tolerance_m=tolerance,
                reached_tolerance=reached_tolerance,
                termination_reason='tolerance' if reached_tolerance else 'split_limit',
                split_limit=split_limit,
                objective_upper_m=max(2*NEAR, direction),
                worst_sample_angle_deg=math.degrees(worst_angle) % 360,
                exact_margin_m=R_MIN-exact_safe_distance(q, delta),
                second_disk_radial_excess_m=max(0., max(
                    math.hypot(p[0]-q[0], p[1]-q[1])-R_MAX for p in poly)),
                splits=splits)


def grid(delta, tolerance, a_stop=1000, b_stop=1000, step=50):
    return [score((a, b), delta, tolerance)
            for a in range(0, a_stop+1, step) for b in range(0, b_stop+1, step)
            if (a, b) != (0, 0)
            and exact_safe_distance((a, b), delta) <= R_MIN-1e-6]


def refine(delta, tolerance, best, step=5):
    return [score((a, b), delta, tolerance)
            for a in range(max(0, int(best['a_m'])-50), int(best['a_m'])+51, step)
            for b in range(max(0, int(best['b_m'])-50), int(best['b_m'])+51, step)
            if (a, b) != (0, 0)
            and exact_safe_distance((a, b), delta) <= R_MIN-1e-6]


def pick(rows):
    return min(rows, key=lambda row: (row['objective_upper_m'], row['a_m'], row['b_m']))


def global_point(q, first_point, bearing_deg):
    angle = math.radians(bearing_deg)
    c, s = math.cos(angle), math.sin(angle)
    return (first_point[0]+q[0]*c-q[1]*s,
            first_point[1]+q[0]*s+q[1]*c)


def verify():
    square = [(-1., -1.), (1., -1.), (1., 1.), (-1., 1.)]
    assert abs(diameter(square)-math.sqrt(8)) < 1e-12
    assert abs(diameter(clip(square, 1, 0, 0))-math.sqrt(5)) < 1e-12
    delta = math.radians(1)
    # Verify the bound against physical position/radius pairs, not only the
    # same four circle constraints that are implemented by the candidate filter.
    checked, largest_excess = 0, -math.inf
    for q in [(0., 0.), (750., 650.), (500., 800.), (840., 550.), (1004., 30.)]:
        assert exact_safe_distance(q, delta) <= R_MIN+1e-9
        for k in range(41):
            angle = -delta+2*delta*k/40
            for rho in (NEAR, 6., 500., 999., 1000., 1001., 1250., R_MAX):
                distance = math.hypot(q[0]-rho*math.cos(angle),
                                      q[1]-rho*math.sin(angle))
                excess = distance-max(R_MIN, rho)
                assert excess <= 1e-8, (q, rho, angle, excess)
                largest_excess = max(largest_excess, excess)
                checked += 1
    outer = sector(delta)
    for k in range(201):
        angle = -delta+2*delta*k/200
        point = (R_MAX*math.cos(angle), R_MAX*math.sin(angle))
        for a, b in zip(outer, outer[1:]+outer[:1]):
            assert (b[0]-a[0])*(point[1]-a[1])-(b[1]-a[1])*(point[0]-a[0]) >= -1e-6
    q = (750., 250.)
    positive, negative = score(q, delta), score((q[0], -q[1]), delta)
    assert abs(positive['direction_upper_m']-negative['direction_upper_m']) < 1e-6
    assert positive['angle_gap_m'] <= .05
    small = wedge(outer, q, -1.0, delta)
    big = wedge(outer, q, -1.01, delta+.01)
    assert diameter(small) <= diameter(big)+1e-6
    for theta in (0., 45., 180., 359.):
        for rho, phi in ((6., -delta), (1000., delta), (1500., 0.)):
            p = global_point(q, (125., -230.), theta)
            g = global_point((rho*math.cos(phi), rho*math.sin(phi)), (125., -230.), theta)
            assert math.dist(p, g) <= max(R_MIN, rho)+1e-8
    # The target circle cuts this first sector, so the four disks remain
    # sufficient while the score must use the clipped target domain.
    clipped = reception_outer(outer, (2000., 0.), TARGET)
    def contains(point):
        return all((b[0]-a[0])*(point[1]-a[1])
                   -(b[1]-a[1])*(point[0]-a[0]) >= -1e-6
                   for a, b in zip(clipped, clipped[1:]+clipped[:1]))
    assert contains((1000., 0.)) and not contains((6., 0.))
    target_cut = score((840., 550.), delta, .02, (2000., 0.), 180.)
    assert target_cut['objective_upper_m'] <= score((840., 550.), delta, .02)['objective_upper_m']+.05
    for q in ((1500., 0.), (0., 1100.)):
        try:
            score(q, delta)
        except ValueError:
            pass
        else:
            raise AssertionError('An unsafe candidate reached the scorer')
    return dict(physical_position_radius_pairs=checked,
                maximum_reception_excess_m=largest_excess,
                target_clipped_example=target_cut,
                mirror_and_coordinate_checks_passed=True,
                circle_and_angle_outer_checks_passed=True,
                candidate_rejection_checks_passed=True,
                all_checks_passed=True)


def worked_update(q, delta):
    # An independent synthetic scene checks one actual positive observation.
    source = (1200., 0.)
    actual = math.atan2(source[1]-q[1], source[0]-q[0])
    reading = actual+delta
    poly = wedge(reception_outer(sector(delta), q), q, reading, delta)
    assert all((b[0]-a[0])*(source[1]-a[1])
               -(b[1]-a[1])*(source[0]-a[0]) >= -1e-6
               for a, b in zip(poly, poly[1:]+poly[:1]))
    return dict(source_m=list(source), reception_radius_m=1500.,
                first_reading_deg=0., second_reading_deg=math.degrees(reading) % 360,
                second_distance_m=math.dist(source, q),
                polygon_vertices_m=poly, diameter_upper_m=diameter(poly),
                source_containment_verified=True)


def main():
    started = perf_counter()
    checks = verify()
    delta = math.radians(1)
    coarse = grid(delta, .1)
    local = refine(delta, .05, pick(coarse))
    selected = pick(coarse+local)
    candidates = [(750, 0), (750, 250), (750, 650), (835, 550),
                  (selected['a_m'], selected['b_m'])]
    rows = [score(q, delta, .01) for q in dict.fromkeys(candidates)]
    best = next(row for row in rows if
                (row['a_m'], row['b_m']) == (selected['a_m'], selected['b_m']))
    q = (best['a_m'], best['b_m'])
    sensitivity = []
    for error in (.5, 1., 1.005, 1.5):
        d = math.radians(error)
        admissible = exact_safe_distance(q, d) <= R_MIN-1e-6
        sensitivity.append(dict(error_deg=error, admissible=admissible,
                                **(score(q, d, .02) if admissible else
                                   dict(a_m=q[0], b_m=q[1],
                                        exact_margin_m=R_MIN-exact_safe_distance(q, d)))))
    interior_sensitivity = [dict(error_deg=error, **score((750., 650.), math.radians(error), .02))
                            for error in (.5, 1., 1.005, 1.5)]
    domain = dict(zip(('axis_reach_m', 'max_offset_m', 'offset_at_a_m'),
                      max_offset(lambda p, d: exact_safe_distance(p, d) <= R_MIN, delta)))
    alpha = 1/(2*math.cos(math.radians(1.005)))
    radii = [R_MAX*alpha]
    for _ in range(6):
        radii.append(alpha*(radii[-1]+1e-7)+1e-7)
    result = dict(first_point=[0, 0], first_bearing_deg=0, error_deg=1,
                  domain='guaranteed-reception four-disk region; exact when the first sector is uncut',
                  physical_objective='worst exact posterior diameter over bearing and near feedback',
                  objective='upper-bound proxy: max(10 m, worst bearing outer-polygon diameter)',
                  arc_step_max_deg=.1, coarse_step_m=50, local_step_m=5,
                  guaranteed_count=len(coarse), guaranteed_local_count=len(local),
                  domain_geometry=domain, best=best, guaranteed=best,
                  candidates=rows, sensitivity=sensitivity,
                  interior_sensitivity=interior_sensitivity,
                  worked_update=worked_update(q, delta),
                  boundary_checks=checks,
                  q3_fallback_radii_m=radii, q3_station_worst_distance_m=
                  math.sqrt(1800**2+1130**2-2*1800*1130*math.cos(math.pi/6)),
                  limitations=['finite spatial candidate set, not a continuous global optimum',
                               'floating-point outer geometry, not directed interval arithmetic',
                               '5 m bearing exclusions are relaxed only in the upper score',
                               'numerical main case starts at the target origin',
                               'no simulator tests'], elapsed_s=perf_counter()-started)
    (ROOT/'question2_results.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    (ROOT/'question2_grid.json').write_text(json.dumps(dict(
        guaranteed_coarse=coarse, guaranteed_local=local), indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()

