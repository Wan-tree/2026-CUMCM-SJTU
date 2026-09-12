"""Shared observation-only planar geometry for the Q3 controller.

Half planes use ``a*x + b*y >= c``. Numerical margins preserve boundary
candidates. The enclosing circle uses randomized incremental construction,
then checks every supplied point; it does not enumerate all point triples.
"""
from __future__ import annotations

import math
import random

TOL = 1e-8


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
    return clip_convex_hull(convex_hull(poly), halfplane)


def clip_convex_hull(vertices, halfplane):
    """Clip a canonical, finite hull already returned by ``convex_hull``.

    Internal geometry chains may reuse the validated input hull. Mixed clips
    still rebuild the output hull, preserving its exact canonical ordering,
    degenerate-cell handling, and finite-coordinate validation.
    """
    if not vertices:
        return []
    a, b, c = normalized_halfplane(halfplane)
    if a == b == 0:
        return vertices if c <= TOL else []
    c -= TOL
    offsets = [a*p[0]+b*p[1]-c for p in vertices]
    if all(value >= 0 for value in offsets):
        return vertices
    if all(value < 0 for value in offsets):
        return []
    result = []
    for p, q, fp, fq in zip(vertices, vertices[1:] + vertices[:1],
                            offsets, offsets[1:] + offsets[:1]):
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
