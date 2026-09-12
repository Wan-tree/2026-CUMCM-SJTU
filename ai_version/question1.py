"""Q1 geometry and synthetic validation. Python >= 3.10, standard library.
Run: python -B ai_version/question1.py. No simulator is contacted.
"""
import json
import math
from itertools import combinations
from fractions import Fraction
from pathlib import Path

DIST_TOL = 1e-7  # metres; all half-plane normals have length one
ANGLE_TOL = 1e-12


def dot(a, b):
    return a[0]*b[0] + a[1]*b[1]


def cross(a, b):
    return a[0]*b[1] - a[1]*b[0]


def sub(a, b):
    return (a[0]-b[0], a[1]-b[1])


def halfplanes(observations, error_deg=1.):
    """Observations: (x, y, bearing_deg); constraints: (nx, ny, b)."""
    if not 0 < error_deg < 90:
        raise ValueError("Require 0 < error_deg < 90")
    hs = []
    for x, y, theta in observations:
        if not all(math.isfinite(v) for v in (x, y, theta)):
            raise ValueError("Require finite observations")
        low, high = (math.radians((theta+d) % 360)
                     for d in (-error_deg, error_deg))
        for normal in ((math.sin(low), -math.cos(low)),
                       (-math.sin(high), math.cos(high))):
            hs.append((*normal, dot(normal, (x, y))))
    return hs


def hull(points):
    """Counterclockwise monotone chain, including point/segment cases."""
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
    """Closed half-plane intersection with unit normals.
    The nearest feasible point to the origin is the origin, a boundary
    projection or a vertex. Recession-cone boundary rays detect unboundedness.
    """
    def feasible(p):
        return all(nx*p[0]+ny*p[1] <= b+DIST_TOL for nx, ny, b in hs)

    candidates = [(0., 0.)] + [(nx*b, ny*b) for nx, ny, b in hs]
    vertices = []
    for h, g in combinations(hs, 2):
        det = cross(h, g)
        if abs(det) <= ANGLE_TOL:
            continue
        p = ((h[2]*g[1]-h[1]*g[2])/det,
             (h[0]*g[2]-h[2]*g[0])/det)
        if feasible(p):
            vertices.append(p)
    if not vertices and not any(feasible(p) for p in candidates):
        return "empty", []
    directions = [(1., 0.), (-1., 0.), (0., 1.), (0., -1.)]
    for nx, ny, _ in hs:
        directions.extend([(ny, -nx), (-ny, nx)])
    possible_rays = [d for d in directions
                     if all(nx*d[0]+ny*d[1] <= ANGLE_TOL for nx, ny, _ in hs)]
    if possible_rays:
        # A tolerance can admit a ray through a very narrow but closed corner.
        # Check the stored coefficients exactly before declaring it unbounded.
        normals = [(Fraction(nx), Fraction(ny)) for nx, ny, _ in hs]
        for dx, dy in possible_rays:
            dx, dy = Fraction(dx), Fraction(dy)
            if all(nx*dx+ny*dy <= 0 for nx, ny in normals):
                return "unbounded", []
        return "numerical_uncertain", []
    if not vertices:
        raise ArithmeticError("No bounded vertices; rescale input")
    return "bounded", hull(vertices)


def diameter_disk(vertices):
    """Exact predicates for the supplied vertex values; lengths remain floats.

    Fractions preserve each stored coordinate without additional rounding.
    They do not remove errors from the preceding trigonometry or intersections.
    """
    if not vertices:
        raise ValueError("Empty vertex set")
    exact = [tuple(Fraction(value) for value in v) for v in vertices]
    ia, ib = max(((a, b) for a in range(len(vertices)) for b in range(len(vertices))),
                 key=lambda pair: sum((exact[pair[0]][k]-exact[pair[1]][k])**2
                                      for k in (0, 1)))
    a, b = vertices[ia], vertices[ib]
    diameter = math.dist(a, b)
    center = ((a[0]+b[0])/2, (a[1]+b[1])/2)
    needed = max(math.dist(center, v) for v in vertices)
    covered = all(sum((v[k]-exact[ia][k])*(v[k]-exact[ib][k])
                      for k in (0, 1)) <= 0 for v in exact)
    return dict(diameter=diameter, endpoints=[a, b], center=center,
                radius=diameter/2, radius_needed=needed,
                covered=covered)


def solve(observations, error_deg=1.):
    status, vertices = region(halfplanes(observations, error_deg))
    result = dict(status=status, vertices=vertices)
    if status == "bounded":
        result.update(diameter_disk(vertices))
    return result


def synthetic_cases():
    side, back = 36., 1000.
    triangle = [(-side/2, 0.), (side/2, 0.), (0., side*math.sqrt(3)/2)]
    observations = []
    for a, b in zip(triangle, triangle[1:]+triangle[:1]):
        unit = tuple(v/side for v in sub(b, a))
        s = (a[0]-back*unit[0], a[1]-back*unit[1])
        theta = (math.degrees(math.atan2(unit[1], unit[0]))+1) % 360
        observations.append((*s, theta))
    return {
        "orthogonal": [(-500., 0., 0.), (0., -500., 90.)],
        "equilateral": observations,
        "extra_observation": observations+[(0., -500., 90.)],
    }


def verify(numerical_checks=None):
    cases = synthetic_cases()
    out = {name: solve(obs) for name, obs in cases.items()}
    tri = out["equilateral"]
    assert len(tri["vertices"]) == 3 and not tri["covered"]
    assert math.isclose(tri["diameter"], 36, abs_tol=1e-6)
    assert math.isclose(tri["radius_needed"], 18*math.sqrt(3), abs_tol=1e-6)
    truth = (0., 6*math.sqrt(3))
    for x, y, bearing in cases["equilateral"]:
        actual = math.degrees(math.atan2(truth[1]-y, truth[0]-x))
        error = (bearing-actual+180) % 360-180
        assert abs(error) <= 1 and 5 < math.dist((x, y), truth) <= 1500
    assert out["extra_observation"]["diameter"] <= tri["diameter"]+DIST_TOL
    assert solve([(0., 0., 0.)])["status"] == "unbounded"
    assert solve([(0., 0., 180.), (10., 0., 0.)])["status"] == "empty"
    for hs, count, diameter in [
        ([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)], 1, 0),
        ([(1, 0, 1), (-1, 0, 0), (0, 1, 0), (0, -1, 0)], 2, 1),
        ([(1, 0, 1), (-1, 0, 0), (0, 1, 1), (0, -1, 0)], 4, math.sqrt(2)),
    ]:
        status, v = region(hs)
        result = diameter_disk(v)
        assert status == "bounded" and len(v) == count
        assert math.isclose(result["diameter"], diameter, abs_tol=1e-6)
        assert result["covered"]
    assert region([(1, 0, 1), (-1, 0, 1)])[0] == "unbounded"
    base = cases["orthogonal"]
    assert solve(base+base) == solve(base)
    assert math.isclose(solve([(x, y, t+360) for x, y, t in base])["diameter"],
                        solve(base)["diameter"], abs_tol=1e-6)
    transformed = []
    for angle in (15, 80, 179, 270):
        c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        obs = [(c*x-s*y+123, s*x+c*y-456, t+angle) for x, y, t in base]
        got = solve(obs)
        assert math.isclose(got["diameter"], out["orthogonal"]["diameter"], abs_tol=1e-6)
        coverage_changed = got["covered"] != out["orthogonal"]["covered"]
        boundary_difference = got["radius_needed"]-got["radius"]
        if coverage_changed:
            assert abs(boundary_difference) <= 1e-10
        transformed.append(dict(rotation_deg=angle,
                                diameter_error_m=got["diameter"]-out["orthogonal"]["diameter"],
                                coverage_changed=coverage_changed,
                                coverage_boundary_difference_m=boundary_difference))
    # Valid observations can enclose a huge finite region whose closing angle
    # is smaller than ANGLE_TOL. Do not label such a region as unbounded.
    narrow = [(0., 1., 359.), (0., 0., 1.+1e-11)]
    narrow_result = solve(narrow)
    assert narrow_result["status"] == "numerical_uncertain"
    source = (100., .5)
    for x, y, bearing in narrow:
        actual = math.degrees(math.atan2(source[1]-y, source[0]-x))
        error = (bearing-actual+180) % 360-180
        assert abs(error) <= 1 and 5 < math.dist((x, y), source) <= 1000
    # A vertex just outside the diameter circle must not be admitted by the
    # half-plane distance tolerance used earlier in the calculation.
    outside = diameter_disk([(-1., 0.), (1., 0.), (0., 1.00000005)])
    assert outside["diameter"] == 2 and not outside["covered"]
    if numerical_checks is not None:
        numerical_checks.update(
            nearly_parallel=dict(observations=narrow, compatible_source=source,
                                 compatible_reception_radius_m=1000., result=narrow_result,
                                 explanation="The exact-angle region is bounded; the stored-coefficient test cannot certify a recession ray accepted only by ANGLE_TOL"),
            circle_boundary=dict(vertices=[(-1., 0.), (1., 0.), (0., 1.00000005)],
                                 result=outside,
                                 explanation="A vertex 5e-8 m outside the diameter circle is rejected by the exact stored-vertex dot-product predicate"),
            transformed_cases=transformed,
            transformed_check="Diameter agrees within 1e-6 m; any changed coverage decision occurs within 1e-10 m of the circle boundary, not exact Boolean invariance",
            all_checks_passed=True)
    return cases, out


if __name__ == "__main__":
    numerical_checks = {}
    cases, results = verify(numerical_checks)
    data = dict(source="synthetic, not simulator trials", error_deg=1.,
                observations=cases, results=results,
                verification="analytic, edge-case and numerical-boundary assertions passed",
                numerical_boundary_checks=numerical_checks,
                numerical_scope="Exact rational coverage predicates apply to stored vertex values; trigonometry and half-plane intersections remain floating point",
                uncertain_status="numerical_uncertain: a recession direction passes the tolerance check but fails the exact stored-coefficient check")
    path = Path(__file__).with_name("question1.json")
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    for name, result in results.items():
        print(name, json.dumps(result))
    print("All verification assertions passed.")
