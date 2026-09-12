"""Optional free-location probes, retaining the original paired recovery."""
import math
from q4_geometry import ANGLE_ERROR, intersect_polygon, wedge_constraints, mec
from q4_probe_planner import visible, remaining_cost

EXTRA_LIMIT = 3
MARGIN = 5.


def terminal(point, q, poly):
    if not poly:
        return 1000.
    center,radius=mec(poly)
    if radius <= 20-1e-5:
        # Moving toward the observation point within the clear-center disk
        # keeps a covering radius <=20; this is a forecast only.
        return max(0.,math.dist(point,center)-(20-radius))/5.+5.
    return remaining_cost(point,q,poly)+5.


def positive_value(state,p,h):
    q=h['position']
    if math.dist(p,q)<=5:
        return 5.
    angle=math.degrees(math.atan2(q[1]-p[1],q[0]-p[0]))
    return sum(terminal(p,q,intersect_polygon(state.polygon,
               wedge_constraints(*p,angle+err,ANGLE_ERROR)))
               for err in (-.8,0.,.8))/3.


def pair_forecast(state,cert,start,h):
    cost=0.;previous=start
    for p in sorted(cert.probe_points(),key=lambda p:math.dist(start,p)):
        cost+=math.dist(previous,p)/5.+5.;previous=p
        if visible(p,h):
            return cost+positive_value(state,p,h)
    r=cert.distance*cert.negative_factor/2.
    steps=max(0,math.ceil(math.log(max(r,20.)/20.)/math.log(1/.51)))
    return cost+math.dist(previous,h['position'])/5.+6*steps+.2*max(0.,r-20.)+5.


def candidates(state,cert,current):
    theta=math.radians(cert.bearing);v=(math.cos(theta),math.sin(theta));w=(-v[1],v[0])
    center,_=state.circle()
    points=[current]
    # Short baseline sideways from the dog or from a modest forward step.
    for advance in (0.,.15,.3):
        origin=(current[0]+advance*cert.distance*v[0],current[1]+advance*cert.distance*v[1])
        for side in (-150.,-75.,75.,150.):
            points.append((origin[0]+side*w[0],origin[1]+side*w[1]))
    # Lateral views of the estimated feasible set center.
    for side in (-150.,-75.,75.,150.):
        points.append((center[0]+side*w[0],center[1]+side*w[1]))
    return [p for p in points if math.hypot(*p)<3000-1e-5 and math.dist(p,current)<=600.
            and all(math.dist(p,o['position'])>1e-5 for o in state.observations)]


def choose_single(state,cert,current,extra_count):
    if extra_count>=EXTRA_LIMIT:
        return None
    hypotheses=state.joint_hypotheses(max_positions=10)
    if len(hypotheses)>24:
        hypotheses=[hypotheses[round(k*(len(hypotheses)-1)/23)] for k in range(24)]
    if not hypotheses:
        return None
    baseline=sum(pair_forecast(state,cert,current,h) for h in hypotheses)/len(hypotheses)
    best=None
    for p in candidates(state,cert,current):
        values=[];positives=0
        for h in hypotheses:
            if visible(p,h):
                positives+=1
                future=positive_value(state,p,h)
            else:
                # No ordinary negative alters a geometric constraint.
                future=pair_forecast(state,cert,p,h)
            values.append(math.dist(current,p)/5.+5.+future)
        cost=sum(values)/len(values)
        if cost+MARGIN<baseline and (best is None or cost<best['score']):
            best={'point':p,'score':cost,'baseline':baseline,
                  'positive_fraction':positives/len(hypotheses),
                  'old_certificate':cert.snapshot(),'extra_before':extra_count}
    return best
