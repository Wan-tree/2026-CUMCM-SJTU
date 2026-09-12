"""Observation-only geometry for mixed omnidirectional/directional Q4 sources.

Half planes use ``a*x + b*y >= c``. Numerical margins preserve boundary
candidates. The enclosing circle uses randomized incremental construction,
then checks every supplied point; it does not enumerate all point triples.
"""
from __future__ import annotations

import math
import random

TOL = 1e-8
ANGLE_ERROR = 1.005
TARGET_RADIUS = 1800.0
MAX_RECEPTION_RADIUS = 1500.0


def finite_point(value):
    if len(value) != 2 or not all(math.isfinite(float(v)) for v in value):
        raise ValueError("Each point must contain two finite coordinates.")
    return tuple(float(v) for v in value)


def convex_hull(points):
    vertices = sorted(set(finite_point(p) for p in points))
    if not vertices:
        raise ValueError("Empty geometry cannot certify a source position.")
    if len(vertices) <= 2:
        return vertices
    def cross(o, a, b):
        return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    lower, upper = [], []
    for target, ordered in ((lower, vertices), (upper, reversed(vertices))):
        for p in ordered:
            while len(target) >= 2 and cross(target[-2], target[-1], p) <= 0:
                target.pop()
            target.append(p)
    return lower[:-1] + upper[:-1]


def normalized_halfplane(item):
    if len(item) != 3 or not all(math.isfinite(float(v)) for v in item):
        raise ValueError("Half-plane coefficients must be finite triples.")
    a, b, c = map(float, item)
    size = math.hypot(a, b)
    if not size:
        return a, b, c
    out = a/size, b/size, c/size
    if not all(math.isfinite(v) for v in out):
        raise ValueError("Half-plane normalization overflowed.")
    return out


def clip_polygon(poly, halfplane):
    """Clip a convex polygon/segment/point, keeping a 1e-8 m outer margin."""
    if not poly:
        return []
    vertices = convex_hull(poly)
    a, b, c = normalized_halfplane(halfplane)
    if a == b == 0:
        return vertices if c <= TOL else []
    c -= TOL
    result = []
    for p, q in zip(vertices, vertices[1:] + vertices[:1]):
        fp, fq = a*p[0]+b*p[1]-c, a*q[0]+b*q[1]-c
        if fp >= 0:
            result.append(p)
        if (fp >= 0) != (fq >= 0):
            ratio = fp/(fp-fq)
            result.append((p[0]+ratio*(q[0]-p[0]), p[1]+ratio*(q[1]-p[1])))
    return convex_hull(result) if result else []


def wedge_constraints(sx, sy, center_deg, half_deg=1.005):
    sx, sy = finite_point((sx, sy))
    if not (math.isfinite(center_deg) and math.isfinite(half_deg) and 0 < half_deg < 90):
        raise ValueError("A bearing wedge needs finite center and 0 < half-width < 90 degrees.")
    result = []
    for angle, sign in ((center_deg-half_deg, 1), (center_deg+half_deg, -1)):
        rad = math.radians(angle % 360)
        a, b = -sign*math.sin(rad), sign*math.cos(rad)
        result.append((a, b, a*sx+b*sy))
    return result


def has_nonzero_recession_direction(constraints):
    normals, directions = [], [(1.,0.),(-1.,0.),(0.,1.),(0.,-1.)]
    for item in constraints:
        a, b, c = normalized_halfplane(item)
        if a or b:
            normals.append((a,b))
            directions.extend(((b,-a),(-b,a)))
    return any(all(a*dx+b*dy >= -1e-12 for a,b in normals) for dx,dy in directions)


def bounded_vertices(constraints):
    """Vertices of a bounded half-plane intersection, compatible with old GEO.

    Empty/unbounded intersections return no certified polygon. Pairwise
    line intersection is retained here; MEC is the randomized component.
    """
    planes = [normalized_halfplane(item) for item in constraints]
    if any(a == b == 0 and c > TOL for a,b,c in planes):
        return []
    if has_nonzero_recession_direction(planes):
        return []
    vertices = []
    for i, (a,b,c) in enumerate(planes):
        for d,e,f in planes[i+1:]:
            det = a*e-b*d
            if abs(det) < 1e-12:
                continue
            x,y = (c*e-b*f)/det,(a*f-c*d)/det
            if math.isfinite(x) and math.isfinite(y) and all(nx*x+ny*y >= rhs-TOL for nx,ny,rhs in planes):
                vertices.append((x,y))
    return convex_hull(vertices) if vertices else []


def _diameter(a, b):
    center = ((a[0]+b[0])/2,(a[1]+b[1])/2)
    return center, max(math.dist(center,a),math.dist(center,b))


def _circumcircle(a,b,c):
    bx,by,cx,cy = b[0]-a[0],b[1]-a[1],c[0]-a[0],c[1]-a[1]
    det = 2*(bx*cy-by*cx)
    if abs(det) < 1e-14*max(1,math.hypot(bx,by)*math.hypot(cx,cy)):
        return None
    b2,c2 = bx*bx+by*by,cx*cx+cy*cy
    center = a[0]+(b2*cy-by*c2)/det,a[1]+(bx*c2-b2*cx)/det
    return center, max(math.dist(center,p) for p in (a,b,c))


def _contains(circle,p):
    return circle is not None and math.dist(circle[0],p) <= circle[1]+1e-10


def _two_boundary(points,p,q):
    diameter = _diameter(p,q)
    left = right = None
    pq = q[0]-p[0],q[1]-p[1]
    def cross(v):
        return pq[0]*(v[1]-p[1])-pq[1]*(v[0]-p[0])
    for r in points:
        if _contains(diameter,r):
            continue
        side = cross(r)
        circle = _circumcircle(p,q,r)
        if circle is None:
            continue
        if side > 0 and (left is None or cross(circle[0]) > cross(left[0])):
            left = circle
        elif side < 0 and (right is None or cross(circle[0]) < cross(right[0])):
            right = circle
    candidates = [c for c in (left,right) if c is not None]
    return min(candidates,key=lambda c:c[1]) if candidates else diameter


def mec(points, seed=20260911):
    """Randomized incremental enclosing circle with final enclosure audit."""
    shuffled = list(dict.fromkeys(finite_point(p) for p in points))
    if not shuffled:
        raise ValueError("Cannot enclose an empty point set.")
    random.Random(seed).shuffle(shuffled)
    circle = None
    for i,p in enumerate(shuffled):
        if _contains(circle,p):
            continue
        circle = p,0.
        for j,q in enumerate(shuffled[:i]):
            if _contains(circle,q):
                continue
            circle = _diameter(p,q) if circle[1] == 0 else _two_boundary(shuffled[:j+1],p,q)
    center = finite_point(circle[0])
    # This is the safety certificate even in a nearly collinear round-off case.
    radius = max(math.dist(center,p) for p in shuffled)
    if not math.isfinite(radius):
        raise ValueError("Enclosing-circle calculation overflowed.")
    return center,radius


def project_to_disk(point, radius=1800., center=(0.,0.)):
    point,center = finite_point(point),finite_point(center)
    if not math.isfinite(radius) or radius <= 0:
        raise ValueError("Disk radius must be finite and positive.")
    distance = math.dist(point,center)
    if distance <= radius:
        return point
    scale = radius/distance
    return center[0]+scale*(point[0]-center[0]),center[1]+scale*(point[1]-center[1])


def stations():
    """21 stations with a checked continuous full-heading certificate."""
    from q4_discovery_cover import certified_stations
    return list(certified_stations())


def circle_polygon(center, radius, sides=96, outer=True):
    """Regular polygon outside a closed disk (inside only if outer=False).

    The outer apothem is radius + TOL. Using a radius-R inscribed polygon
    for positive observations would wrongly discard real boundary sources.
    """
    center = finite_point(center)
    if (not math.isfinite(radius) or radius <= 0 or isinstance(sides, bool)
            or not isinstance(sides, int) or sides < 8):
        raise ValueError("A circle needs a positive radius and at least 8 sides.")
    radial = (radius + TOL) / math.cos(math.pi / sides) if outer else radius
    return [(center[0] + radial * math.cos((2 * k + 1) * math.pi / sides),
             center[1] + radial * math.sin((2 * k + 1) * math.pi / sides))
            for k in range(sides)]


def polygon_halfplanes(poly):
    vertices = convex_hull(poly)
    if len(vertices) < 3:
        raise ValueError("Half planes require a polygon with at least 3 vertices.")
    return [normalized_halfplane((p[1] - q[1], q[0] - p[0],
                                   (p[1] - q[1]) * p[0] + (q[0] - p[0]) * p[1]))
            for p, q in zip(vertices, vertices[1:] + vertices[:1])]


def intersect_polygon(poly, constraints):
    result = list(poly)
    for plane in constraints:
        if not result:
            break
        # A linear functional takes its minimum at a hull vertex. An
        # already satisfied plane cannot change the convex intersection.
        # Use exactly clip_polygon's normalization and outward threshold.
        a, b, c = normalized_halfplane(plane)
        threshold = c - TOL
        if all(a * p[0] + b * p[1] - threshold >= 0 for p in result):
            continue
        result = clip_polygon(result, plane)
    return convex_hull(result) if result else []


def polygon_area(poly):
    if len(poly) < 3:
        return 0.0
    return abs(sum(p[0] * q[1] - p[1] * q[0]
                   for p, q in zip(poly, poly[1:] + poly[:1]))) / 2.0


def point_in_polygon(point, poly, margin=5 * TOL):
    """Membership helper, retaining line/point degeneracies."""
    point = finite_point(point)
    if not poly:
        return False
    hull = convex_hull(poly)
    if len(hull) == 1:
        return math.dist(point, hull[0]) <= margin
    if len(hull) == 2:
        p, q = hull
        dx, dy = q[0] - p[0], q[1] - p[1]
        den = dx * dx + dy * dy
        t = max(0.0, min(1.0, ((point[0] - p[0]) * dx + (point[1] - p[1]) * dy) / den))
        return math.dist(point, (p[0] + t * dx, p[1] + t * dy)) <= margin
    return all(a * point[0] + b * point[1] >= c - margin
               for a, b, c in polygon_halfplanes(hull))


def fallback_grid(point, bearing, half_deg=ANGLE_ERROR):
    """Fixed 54 by 2 snake cells enclosing the first 1500 m bearing sector.

    Every cell is covered by a 19.130 m disk centered at its center. Cell
    centers may be on the RF back side; optical clearing is independent.
    """
    point = finite_point(point)
    if not math.isfinite(bearing) or not 0 < half_deg <= ANGLE_ERROR:
        raise ValueError("Finite bearing and 0 < half_deg <= 1.005 required.")
    angle = math.radians(bearing % 360)
    u, v = (math.cos(angle), math.sin(angle)), (-math.sin(angle), math.cos(angle))
    height = MAX_RECEPTION_RADIUS * math.sin(math.radians(half_deg)) + TOL
    length = MAX_RECEPTION_RADIUS + TOL
    def world(t, w):
        return point[0] + t * u[0] + w * v[0], point[1] + t * u[1] + w * v[1]
    cells = []
    for row in range(2):
        w0, w1 = -height + row * height, -height + (row + 1) * height
        for col in (range(54) if row == 0 else range(53, -1, -1)):
            t0, t1 = col * length / 54, (col + 1) * length / 54
            cells.append({"index": len(cells), "center": world((t0 + t1) / 2, (w0 + w1) / 2),
                          "polygon": [world(t0, w0), world(t1, w0), world(t1, w1), world(t0, w1)]})
    return cells
