"""Continuous full-heading discovery proof, using closed rectangle cells.

For each cell C choose witnesses P within Rmin of every corner. Convexity
gives |p-q| < Rmin for all p in P and q in C. If C is strictly contained in
conv(P), every closed heading half-plane through q contains a witness.
Thus negative replies at all canonical stations exclude every q in C,
for every heading and every reception radius at least Rmin. The quadtree
partitions the entire target square; omitted cells lie strictly outside
the closed target disk. No sampled position can certify an entire cell.
"""
from functools import lru_cache
import math
from q4_geometry import convex_hull

GEOMETRY_MARGIN = 1e-4


def prove_discovery_coverage(points, target_radius=1800.0,
                             reception_radius=1000.0, max_depth=20):
    """Return a complete finite proof, or raise on any unproved cell.

    Leaves store the rectangle bounds and actual witness station indices.
    This is controller-side static geometry, independent of hidden sources.
    All inequalities have an inward 0.1 mm margin, unlike observation
    enclosures which deliberately use outward margins.
    """
    points = tuple(tuple(float(x) for x in p) for p in points)
    if not points or not all(len(p) == 2 and all(math.isfinite(v) for v in p)
                             for p in points):
        raise ValueError("Finite discovery stations required")
    if target_radius <= 0 or reception_radius <= GEOMETRY_MARGIN:
        raise ValueError("Positive coverage radii required")
    stack = [(-target_radius, -target_radius,
              target_radius, target_radius, 0)]
    covered, outside = [], []
    node_count = deepest = 0
    while stack:
        x0, y0, x1, y1, depth = stack.pop()
        node_count += 1
        nx = 0.0 if x0 <= 0 <= x1 else min(abs(x0), abs(x1))
        ny = 0.0 if y0 <= 0 <= y1 else min(abs(y0), abs(y1))
        box = (x0, y0, x1, y1)
        if math.hypot(nx, ny) > target_radius + GEOMETRY_MARGIN:
            outside.append(box)
            continue
        corners = ((x0, y0), (x0, y1), (x1, y1), (x1, y0))
        near = tuple(i for i, p in enumerate(points)
                     if max(math.dist(p, q) for q in corners)
                     < reception_radius - GEOMETRY_MARGIN)
        if len(near) >= 3:
            hull = convex_hull([points[i] for i in near])
            contained = len(hull) >= 3 and all(
                (q[0]-p[0])*(v[1]-p[1])-(q[1]-p[1])*(v[0]-p[0])
                > GEOMETRY_MARGIN * math.dist(p, q)
                for p, q in zip(hull, hull[1:]+hull[:1]) for v in corners)
            if contained:
                covered.append((box, near))
                deepest = max(deepest, depth)
                continue
        if depth >= max_depth:
            raise ValueError("Unproved continuous discovery cell: " + repr(box))
        xm, ym = (x0+x1)/2, (y0+y1)/2
        stack.extend(((x0,y0,xm,ym,depth+1), (xm,y0,x1,ym,depth+1),
                      (x0,ym,xm,y1,depth+1), (xm,ym,x1,y1,depth+1)))
    return {"covered": tuple(covered), "outside": tuple(outside),
            "node_count": node_count, "max_depth": deepest,
            "station_count": len(points), "target_radius": target_radius,
            "reception_radius": reception_radius,
            "inward_margin": GEOMETRY_MARGIN}


@lru_cache(maxsize=1)
def certified_stations():
    # Offline public-geometry search; original order is the frozen open path.
    points = ((0.0, 0.0), (-706.2880093259167, -680.1229678034233), (-994.3824331108912, -0.7908280596875084), (-697.7338892241759, 701.0976199580377), (-3.158815944431784, 992.2477168864554), (703.3694949293409, 703.2475490012968), (992.5517753581097, 0.8515978971309615), (729.4208604180177, -607.9431169929516), (71.04211441156124, -1072.7682600438327), (-31.83050132275876, -1873.2873346520726), (-929.1593833020573, -1615.0435544551938), (-1614.299334925786, -933.0600506940887), (-1862.5064901384635, -1.6919301789097303), (-1616.1140266776201, 930.2560631245876), (-932.8761077568311, 1612.182904381346), (-1.5587169855517629, 1864.5478731085116), (930.7455045993426, 1613.6500155754823), (1615.5440303707348, 931.6137946050769), (1863.7526636995442, -6.727692640835442), (1614.49931370227, -924.5407882019396), (957.9173036317703, -1606.0394138608788))
    prove_discovery_coverage(points)
    return points
