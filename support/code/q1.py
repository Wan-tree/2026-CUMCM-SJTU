"""Q1: bearing intersection, diameter and diameter-circle coverage (stdlib)."""
import argparse
import json
import math
from fractions import Fraction
from itertools import combinations, combinations_with_replacement
from pathlib import Path

DIST_TOL, ANGLE_TOL = 1e-7, 1e-12


def dot(a, b):
    return a[0]*b[0] + a[1]*b[1]


def cross(a, b):
    return a[0]*b[1] - a[1]*b[0]


def sub(a, b):
    return a[0]-b[0], a[1]-b[1]


def halfplanes(observations, error_deg=1.):
    """Convert (x, y, bearing_deg) observations to unit-normal inequalities."""
    if not 0 < error_deg < 90:
        raise ValueError("Require 0 < error_deg < 90")
    hs = []
    for x, y, theta in observations:
        if not all(math.isfinite(v) for v in (x, y, theta)):
            raise ValueError("Require finite observations")
        low, high = (math.radians((theta+d) % 360) for d in (-error_deg, error_deg))
        for n in ((math.sin(low), -math.cos(low)), (-math.sin(high), math.cos(high))):
            hs.append((*n, dot(n, (x, y))))
    return hs


def hull(points):
    """Counterclockwise convex hull, also accepting a point or segment."""
    points = sorted(set(points))
    if len(points) <= 1:
        return points
    chains = []
    for order in (points, reversed(points)):
        chain = []
        for p in order:
            while len(chain) >= 2:
                edge = sub(chain[-1], chain[-2])
                if cross(edge, sub(p, chain[-2])) > DIST_TOL*max(math.hypot(*edge), DIST_TOL):
                    break
                chain.pop()
            chain.append(p)
        chains.append(chain)
    return chains[0][:-1] + chains[1][:-1]


def region(hs):
    """Closed intersection; uncertain near-parallel cases are not called unbounded."""
    def feasible(p):
        return all(nx*p[0]+ny*p[1] <= b+DIST_TOL for nx, ny, b in hs)

    vertices = []
    for h, g in combinations(hs, 2):
        det = cross(h, g)
        if abs(det) > ANGLE_TOL:
            p = ((h[2]*g[1]-h[1]*g[2])/det, (h[0]*g[2]-h[2]*g[0])/det)
            if feasible(p):
                vertices.append(p)
    if not vertices and not any(feasible(p) for p in
            [(0., 0.)] + [(nx*b, ny*b) for nx, ny, b in hs]):
        return "empty", []
    directions = [(1., 0.), (-1., 0.), (0., 1.), (0., -1.)]
    directions += [d for nx, ny, _ in hs for d in ((ny, -nx), (-ny, nx))]
    rays = [d for d in directions if all(nx*d[0]+ny*d[1] <= ANGLE_TOL for nx, ny, _ in hs)]
    if rays:
        normals = [(Fraction(nx), Fraction(ny)) for nx, ny, _ in hs]
        if any(all(dot(n, tuple(map(Fraction, d))) <= 0 for n in normals) for d in rays):
            return "unbounded", []
        return "numerical_uncertain", []
    if not vertices:
        raise ArithmeticError("No bounded vertices; rescale input")
    return "bounded", hull(vertices)


def diameter_disk(vertices):
    """Exact predicates on stored vertices; preceding geometry still uses floats."""
    if not vertices:
        raise ValueError("Empty vertex set")
    exact = [tuple(map(Fraction, v)) for v in vertices]
    ia, ib = max(combinations_with_replacement(range(len(vertices)), 2),
                 key=lambda pair: sum((exact[pair[0]][k]-exact[pair[1]][k])**2 for k in (0, 1)))
    a, b = vertices[ia], vertices[ib]
    diameter = math.dist(a, b)
    center = ((a[0]+b[0])/2, (a[1]+b[1])/2)
    covered = all(dot(sub(v, exact[ia]), sub(v, exact[ib])) <= 0 for v in exact)
    return dict(diameter=diameter, endpoints=[a, b], center=center, radius=diameter/2,
                radius_needed=max(math.dist(center, v) for v in vertices), covered=covered)


def solve(observations, error_deg=1.):
    status, vertices = region(halfplanes(observations, error_deg))
    return dict(status=status, vertices=vertices,
                **(diameter_disk(vertices) if status == "bounded" else {}))


def synthetic_cases():
    side, back = 36., 1000.
    triangle = [(-side/2, 0.), (side/2, 0.), (0., side*math.sqrt(3)/2)]
    observations = []
    for a, b in zip(triangle, triangle[1:]+triangle[:1]):
        u = tuple(v/side for v in sub(b, a))
        s = (a[0]-back*u[0], a[1]-back*u[1])
        observations.append((*s, (math.degrees(math.atan2(u[1], u[0]))+1) % 360))
    return dict(orthogonal=[(-500., 0., 0.), (0., -500., 90.)],
                equilateral=observations, extra_observation=observations+[(0., -500., 90.)])


def verify():
    """Analytic counterexample plus degeneracy, coordinate and boundary checks."""
    cases = synthetic_cases()
    results = {name: solve(obs) for name, obs in cases.items()}
    tri = results["equilateral"]
    assert len(tri["vertices"]) == 3 and not tri["covered"]
    assert math.isclose(tri["diameter"], 36, abs_tol=1e-6)
    assert math.isclose(tri["radius_needed"], 18*math.sqrt(3), abs_tol=1e-6)
    assert results["extra_observation"]["diameter"] <= tri["diameter"]+DIST_TOL
    for obs, truth, radius in [(cases["equilateral"], (0., 6*math.sqrt(3)), 1500),
                               ([(0., 1., 359.), (0., 0., 1.+1e-11)], (100., .5), 1000)]:
        for x, y, bearing in obs:
            actual = math.degrees(math.atan2(truth[1]-y, truth[0]-x))
            assert abs((bearing-actual+180) % 360-180) <= 1
            assert 5 < math.dist((x, y), truth) <= radius
    for obs, expected in [([(0., 0., 0.)], "unbounded"),
                          ([(0., 0., 180.), (10., 0., 0.)], "empty"),
                          ([(0., 1., 359.), (0., 0., 1.+1e-11)], "numerical_uncertain")]:
        assert solve(obs)["status"] == expected
    for x, y, count in [(0, 0, 1), (1, 0, 2), (1, 1, 4)]:
        status, v = region([(1, 0, x), (-1, 0, 0), (0, 1, y), (0, -1, 0)])
        got = diameter_disk(v)
        assert status == "bounded" and len(v) == count and got["covered"]
        assert math.isclose(got["diameter"], math.hypot(x, y), abs_tol=1e-6)
    assert region([(1, 0, 1), (-1, 0, 1)])[0] == "unbounded"
    base = cases["orthogonal"]
    assert solve(base+base) == solve(base)
    for angle in (15, 80, 179, 270, 360):
        c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        got = solve([(c*x-s*y+123, s*x+c*y-456, t+angle) for x, y, t in base])
        assert math.isclose(got["diameter"], results["orthogonal"]["diameter"], abs_tol=1e-6)
        if got["covered"] != results["orthogonal"]["covered"]:
            assert abs(got["radius_needed"]-got["radius"]) <= 1e-10
    outside = diameter_disk([(-1., 0.), (1., 0.), (0., 1.00000005)])
    assert outside["diameter"] == 2 and not outside["covered"]
    return dict(source="synthetic, not simulator trials", error_deg=1., observations=cases,
                results=results, all_checks_passed=True,
                numerical_scope="Exact predicates on stored vertices; floating-point intersections")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="JSON list of [x, y, bearing_deg]; omit for paper examples")
    parser.add_argument("--error", type=float, default=1., help="bearing error in degrees")
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parents[1]/"results"/"q1.json")
    args = parser.parse_args(argv)
    data = solve(json.loads(args.input.read_text(encoding="utf-8-sig")), args.error) if args.input else verify()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(f"Q1: {args.output}")


if __name__ == "__main__":
    main()
