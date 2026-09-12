"""Finite public-history scenarios rank analytically certified probe pairs.

Samples only score actions. They never alter a position enclosure or certify
clearing, absence, reception, or contraction. No fixture or case access.
"""
import math
from q4_geometry import ANGLE_ERROR, intersect_polygon, wedge_constraints, mec

PAIRS = ((.5,.08),(.35,.04),(.40,.06),(.45,.04),(.55,.04),(.6,.06),
         (.65,.06),(.5,.04),(.5,.12),(.5,.18),(.65,.15))


def visible(point, hypothesis):
    q = hypothesis['position']
    if math.dist(point, q) > hypothesis['radius']:
        return False
    phi = hypothesis['heading_deg']
    if phi is None:
        return True
    theta = math.radians(phi)
    return ((point[0]-q[0])*math.cos(theta)+(point[1]-q[1])*math.sin(theta)) >= 0


def remaining_cost(point, source, polygon):
    if not polygon:
        return 1000.
    center, radius = mec(polygon)
    # Conservative polygon remains unmodified in the real controller. Here
    # the finite scenario supplies only a travel-cost prediction.
    steps = max(0, math.ceil(math.log(max(radius,20.)/20.) / math.log(1/.51)))
    return max(0.,math.dist(point,source)-19.)/5. + 6*steps + .20*max(0.,radius-20.)


def choose_pair(state, certificate, current, remaining_rounds):
    hypotheses = state.joint_hypotheses(max_positions=10)
    if len(hypotheses) > 24:
        hypotheses = [hypotheses[round(k*(len(hypotheses)-1)/23)] for k in range(24)]
    options = []
    initial = certificate.snapshot()
    for a,b in PAIRS:
        if not certificate.configure(a,b,remaining_rounds):
            continue
        points = sorted(certificate.probe_points(),key=lambda p:math.dist(current,p))
        if any(math.hypot(*p)>3000-1e-5 for p in points):
            continue
        values = []
        for hypothesis in hypotheses:
            source = hypothesis['position']
            travel, previous, found = 0., current, False
            # Switching to this source is identical for all pair choices.
            # It is omitted from ranking; the client still bills the real switch.
            for p in points:
                travel += math.dist(previous,p)/5.+5.
                previous = p
                if visible(p,hypothesis):
                    if math.dist(p,source)<=5:
                        values.append(travel+5.)
                    else:
                        bearing = math.degrees(math.atan2(source[1]-p[1],source[0]-p[0]))%360
                        forecasts=[]
                        for error in (-.8,0.,.8):
                            poly=intersect_polygon(state.polygon,wedge_constraints(*p,bearing+error,ANGLE_ERROR))
                            forecasts.append(remaining_cost(p,source,poly))
                        values.append(travel+sum(forecasts)/len(forecasts)+5.)
                    found=True
                    break
            if not found:
                r=certificate.distance*certificate.negative_factor/2.
                steps=max(0,math.ceil(math.log(max(r,20.)/20.)/math.log(1/.51)))
                values.append(travel+math.dist(previous,source)/5.+6*steps+.2*max(0.,r-20.)+5.)
        if values:
            score=sum(values)/len(values)
        else:
            # No samples is an ordinary scoring fallback, never infeasibility.
            score=0. if (a,b)==(.5,.08) else math.inf
        options.append((score,a,b))
    best=min(options,default=(0.,.5,.08))
    if not certificate.configure(best[1],best[2],remaining_rounds):
        raise RuntimeError('No budget-certified probe pair available')
    return {'before':initial,'a':best[1],'b':best[2],'score':best[0],
            'hypothesis_count':len(hypotheses),'candidate_count':len(options),
            'certificate':certificate.snapshot()}
