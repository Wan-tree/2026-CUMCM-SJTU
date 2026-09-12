"""Auxiliary, observation-only routing quadrature; never completion evidence.

Use area weight times the feasible interval of ONE fixed unknown radius, as
in archived q3_range_posterior.  Compress weighted nodes along their principal
axis into at most seven equal-mass slices. Mean-distance edges retain source
uncertainty instead of replacing each source by its weighted mean. These
are explicit auxiliary uniform area/radius priors, not official assumptions.
"""
import math
import time
from q3_geometry import convex_hull
from q3_range_posterior import QUADRATURE

def route_nodes(state, fallback, deadline, max_nodes=7):
    points = []
    for cell in state.cells:
        if time.monotonic() >= deadline:
            return [(tuple(fallback), 1.)]
        hull = convex_hull(cell)
        if len(hull) < 3:
            continue
        first = hull[0]
        for second, third in zip(hull[1:], hull[2:]):
            area = abs((second[0]-first[0])*(third[1]-first[1])
                       -(second[1]-first[1])*(third[0]-first[0])) / 2
            if area <= 1e-12:
                continue
            for a,b,c in QUADRATURE:
                point = a*first[0]+b*second[0]+c*third[0], a*first[1]+b*second[1]+c*third[1]
                if math.hypot(*point) > 1800.:
                    continue
                lower = max(1000., max((math.dist(point, p) for p in state.positive), default=0.))
                upper = min(1500., min((math.dist(point, p) for p in state.negative), default=math.inf))
                weight = area * max(0., upper-lower)
                if weight > 0.:
                    points.append((point,weight))
    mass = math.fsum(w for _,w in points)
    if not points or mass <= 0. or time.monotonic() >= deadline:
        return [(tuple(fallback), 1.)]
    center = tuple(math.fsum(p[k]*w for p,w in points)/mass for k in (0,1))
    xx = math.fsum(w*(p[0]-center[0])**2 for p,w in points)
    yy = math.fsum(w*(p[1]-center[1])**2 for p,w in points)
    xy = math.fsum(w*(p[0]-center[0])*(p[1]-center[1]) for p,w in points)
    angle = .5*math.atan2(2*xy,xx-yy)
    u = math.cos(angle),math.sin(angle)
    points.sort(key=lambda pair:pair[0][0]*u[0]+pair[0][1]*u[1])
    target_mass = mass/max_nodes
    bins=[]
    bx=by=bm=0.
    for point,weight in points:
        while weight > 1e-13*mass:
            take = min(weight, max(0.,target_mass-bm)) if len(bins)<max_nodes-1 else weight
            if take <= 1e-13*mass:
                bins.append(((bx/bm,by/bm),bm/mass))
                bx=by=bm=0.
                continue
            bx+=take*point[0];by+=take*point[1];bm+=take;weight-=take
    if bm:
        bins.append(((bx/bm,by/bm),bm/mass))
    return bins

def mean(nodes):
    mass=math.fsum(w for _,w in nodes)
    return tuple(math.fsum(p[k]*w for p,w in nodes)/mass for k in (0,1))
