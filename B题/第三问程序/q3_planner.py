"""Fast observation-only Q3 clear-route and one-step candidate constructors.

This module has no simulator or hidden-scene imports. Routes certify the whole
input outer polygon, clipped to the physical first-direction rectangle R0.
Finite constructions are feasible upper bounds, never optimal value claims.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
from q3_geometry import clip_polygon, convex_hull, finite_point, mec, project_to_disk, wedge_constraints

ANGLE_ERROR = 1.005
SAFE_RADIUS = 19.5
TOL = 1e-7
FOLDER = Path(__file__).resolve().parent


def _first(first_observation):
    if first_observation is None:
        return None
    if isinstance(first_observation, dict):
        position = first_observation["position"]
        bearing = first_observation.get("bearing_deg", first_observation.get("bearing"))
    else:
        position, bearing = first_observation
    position = finite_point(position)
    bearing = float(bearing)
    if not math.isfinite(bearing):
        raise ValueError("First bearing must be finite.")
    angle = math.radians(bearing)
    return position, bearing, (math.cos(angle), math.sin(angle)), (-math.sin(angle), math.cos(angle))


def _domain(first_observation):
    first = _first(first_observation)
    if first is None:
        return None
    s, bearing, u, v = first
    h = 1500 * math.sin(math.radians(ANGLE_ERROR))
    return {"origin": s, "bearing_deg": bearing, "u": u, "v": v, "t_bounds": (0., 1500.), "h_bounds": (-h, h)}


def _local(point, domain):
    d = point[0] - domain["origin"][0], point[1] - domain["origin"][1]
    return sum(a*b for a,b in zip(d, domain["u"])), sum(a*b for a,b in zip(d, domain["v"]))


def _world(t, h, domain):
    s, u, v = domain["origin"], domain["u"], domain["v"]
    return s[0] + t*u[0] + h*v[0], s[1] + t*u[1] + h*v[1]


def _project(point, domain):
    if domain is None:
        return tuple(point)
    t, h = _local(point, domain)
    return _world(max(0., min(1500., t)), max(domain["h_bounds"][0], min(domain["h_bounds"][1], h)), domain)


def clip_first_rectangle(vertices, first_observation):
    hull = convex_hull(vertices)
    domain = _domain(first_observation)
    if domain is None:
        return hull
    s, u, v = domain["origin"], domain["u"], domain["v"]
    dot_u, dot_v = sum(a*b for a,b in zip(s,u)), sum(a*b for a,b in zip(s,v))
    planes = [(u[0],u[1],dot_u), (-u[0],-u[1],-dot_u-1500.),
              (v[0],v[1],dot_v+domain["h_bounds"][0]), (-v[0],-v[1],-dot_v-domain["h_bounds"][1])]
    for plane in planes:
        hull = clip_polygon(hull, plane)
        if not hull:
            break
    return hull


def _route_cost(route, position):
    entry = math.dist(position, route[0])
    between = sum(math.dist(a,b) for a,b in zip(route,route[1:]))
    return entry, between, (entry+between)/5+3*(len(route)-1)+5


def _serpent(cells, nx, ny):
    for transpose in (False, True):
        na,nb = (ny,nx) if transpose else (nx,ny)
        for reverse_a in (False, True):
            for reverse_b in (False, True):
                aa = list(range(na))[::-1] if reverse_a else range(na)
                route = []
                for index,a in enumerate(aa):
                    bb = list(range(nb))[::-1] if reverse_b ^ bool(index % 2) else range(nb)
                    route.extend(cells[(b,a) if transpose else (a,b)] for b in bb)
                # Projection can collapse centers; each projected center only
                # needs one visit. The certificate maps every grid cell to it.
                yield list(dict.fromkeys(route))


def _package(route, position, certificate, method):
    entry,between,cost = _route_cost(route,position)
    return {"status":"certified", "method":method, "clear_points":route,
            "clear_count_upper":len(route), "entry_distance_m":entry,
            "between_distance_m":between, "movement_time_s":(entry+between)/5,
            "operation_time_upper_s":3*(len(route)-1)+5,
            "worst_remaining_time_upper_s":cost,
            "certificate":certificate, "coverage_certificate":certificate,
            "optimality_claim":False}


def _rectangle_plan(hull, position, domain, theta, nx, ny):
    co,si=math.cos(theta),math.sin(theta)
    projected=[(co*p[0]+si*p[1],-si*p[0]+co*p[1]) for p in hull]
    lo=[min(p[k] for p in projected) for k in (0,1)]
    hi=[max(p[k] for p in projected) for k in (0,1)]
    width,height=hi[0]-lo[0],hi[1]-lo[1]
    diagonal=math.hypot(width/nx,height/ny)
    if diagonal > 2*SAFE_RADIUS+1e-9:
        return None
    cells,raw_cells={},{}
    for ix in range(nx):
        for iy in range(ny):
            a,b=lo[0]+(ix+.5)*width/nx,lo[1]+(iy+.5)*height/ny
            raw=(co*a-si*b,si*a+co*b)
            raw_cells[ix,iy]=raw
            cells[ix,iy]=_project(raw,domain)
    route=min(_serpent(cells,nx,ny),key=lambda route:_route_cost(route,position)[2])
    cert={"kind":"projected_rectangle_cells", "outer_vertices":hull,
          "rectangle_rotation_rad":theta, "projected_lower_m":lo, "projected_upper_m":hi,
          "grid_shape":[nx,ny], "cell_diagonal_m":diagonal,
          "raw_cell_centers":list(raw_cells.values()), "projected_cell_centers":list(cells.values()),
          "domain":domain, "clearance_radius_m":20., "spatial_margin_m":.5,
          "proof":"The grid covers the whole outer polygon. Each cell is within 19.5 m of its raw center. Orthogonal projection of centers onto convex R0 cannot increase distance to any physically possible source in R0. Every projected cell center is visited."}
    return _package(route,position,cert,"finite_projected_rectangle_grid")


def fallback_plan(first_observation, position):
    """Fixed 54 x 2 first-direction cover, visited in a costed serpent route."""
    position=finite_point(position)
    domain=_domain(first_observation)
    if domain is None:
        raise ValueError("Fallback requires a first direction observation.")
    corners=[_world(t,h,domain) for t,h in [(0,domain["h_bounds"][0]),(1500,domain["h_bounds"][0]),
                                           (1500,domain["h_bounds"][1]),(0,domain["h_bounds"][1])]]
    plan=_rectangle_plan(corners,position,domain,math.radians(domain["bearing_deg"]),54,2)
    if plan is None:
        raise ArithmeticError("Fixed fallback failed its cell-diameter certificate.")
    plan["method"]="fixed_first_direction_54x2"
    return plan


def plan_direct_clear(vertices, position, first_observation=None, max_clear_points=108,
                      *, stop_requested=None):
    """Fast certified finite family; an unavailable result is not impossibility.

    First clip to R0, then project all clear centers into R0 and recalculate
    every route cost. Directions: world axis, first-bearing axis, then longest
    hull edges, with at most five distinct directions modulo 90 degrees.
    For each nx, only the minimum feasible ny is considered; nx is bounded by
    ceil(width/19.5)+1 and the point budget. This is deliberately a small family.
    """
    position=finite_point(position)
    if not isinstance(max_clear_points,int) or isinstance(max_clear_points,bool) or not 1<=max_clear_points<=108:
        raise ValueError("Require integer max_clear_points in [1,108].")
    hull=clip_first_rectangle(vertices,first_observation)
    if not hull:
        return {"status":"unavailable", "reason":"Outer polygon and physical first-direction rectangle are inconsistent."}
    domain=_domain(first_observation)
    center,radius=mec(hull)
    center=_project(center,domain)
    radius=max(math.dist(center,p) for p in hull)
    best=None
    if radius<=SAFE_RADIUS+1e-9:
        best=_package([center],position,{"kind":"single_disk", "outer_vertices":hull,
                      "center":center, "max_vertex_distance_m":radius, "domain":domain,
                      "clearance_radius_m":20., "spatial_margin_m":.5,
                      "proof":"A convex disk containing every outer-hull vertex contains the whole hull."},"single_enclosing_disk")
    angles=[0.]
    if domain:
        angles.append(math.radians(domain["bearing_deg"])%(math.pi/2))
    if len(hull)>1:
        edges=sorted(zip(hull,hull[1:]+hull[:1]),key=lambda edge:math.dist(*edge),reverse=True)
        angles.extend(math.atan2(b[1]-a[1],b[0]-a[0])%(math.pi/2) for a,b in edges if math.dist(a,b)>1e-12)
    angles=list(dict.fromkeys(round(a,12) for a in angles))[:5]
    checked=0
    for theta in angles:
        if stop_requested and stop_requested():
            break
        co,si=math.cos(theta),math.sin(theta)
        projected=[(co*p[0]+si*p[1],-si*p[0]+co*p[1]) for p in hull]
        width=max(p[0] for p in projected)-min(p[0] for p in projected)
        height=max(p[1] for p in projected)-min(p[1] for p in projected)
        max_nx=min(max_clear_points,max(1,math.ceil(width/SAFE_RADIUS)+1)) if width>1e-9 else 1
        for nx in range(1,max_nx+1):
            if stop_requested and stop_requested():
                break
            dx=width/nx
            if dx>2*SAFE_RADIUS+1e-9:
                continue
            remaining=math.sqrt(max(0.,(2*SAFE_RADIUS)**2-dx**2))
            if height>1e-9 and remaining<=1e-12:
                continue
            ny=max(1,math.ceil(height/remaining-1e-12)) if remaining>1e-12 else 1
            if nx*ny>max_clear_points:
                continue
            if best and 3*(nx*ny-1)+5>=best["worst_remaining_time_upper_s"]:
                continue
            plan=_rectangle_plan(hull,position,domain,theta,nx,ny)
            if plan is None:
                continue
            checked+=1
            if best is None or plan["worst_remaining_time_upper_s"]<best["worst_remaining_time_upper_s"]:
                best=plan
    if domain and max_clear_points==108:
        fallback=fallback_plan(first_observation,position)
        if best is None or fallback["worst_remaining_time_upper_s"]<best["worst_remaining_time_upper_s"]:
            best=fallback
    if best is None:
        return {"status":"unavailable", "reason":"No certified cover in the finite family under the point budget."}
    best["search_scope"]={"direction_count":len(angles), "layouts_checked":checked,
                          "max_clear_points":max_clear_points, "grid_family":"Each nx uses its minimum feasible ny."}
    return best


def distance_to_hull(position,hull):
    if len(hull)==1:
        return math.dist(position,hull[0])
    edges=list(zip(hull,hull[1:]+hull[:1]))
    if len(hull)>=3 and all((b[0]-a[0])*(position[1]-a[1])-(b[1]-a[1])*(position[0]-a[0])>=-1e-10 for a,b in edges):
        return 0.
    result=math.inf
    for a,b in edges:
        vx,vy=b[0]-a[0],b[1]-a[1]
        fraction=max(0.,min(1.,((position[0]-a[0])*vx+(position[1]-a[1])*vy)/(vx*vx+vy*vy)))
        result=min(result,math.dist(position,(a[0]+fraction*vx,a[1]+fraction*vy)))
    return result


def _safe_reception(candidate,hull,first_observation):
    minimum=distance_to_hull(candidate,hull)
    maximum=max(math.dist(candidate,q) for q in hull)
    three_disk=False
    first=_first(first_observation)
    if first:
        s,bearing,_,_=first
        centers=[s]+[(s[0]+1000*math.cos(math.radians(bearing+sign*ANGLE_ERROR)),
                      s[1]+1000*math.sin(math.radians(bearing+sign*ANGLE_ERROR))) for sign in (-1,1)]
        three_disk=all(math.dist(candidate,c)<=1000-1e-7 for c in centers)
    return minimum>5+1e-7 and (maximum<=1000-1e-7 or three_disk),minimum,maximum,three_disk


def measurement_candidates(vertices, position, first_observation, used=(), limit=8):
    """At most eight deterministic, legal and guaranteed-direction candidates."""
    hull=clip_first_rectangle(vertices,first_observation)
    if not hull:
        return []
    s,_,u,v=_first(first_observation)
    center,radius=mec(hull)
    raw=[(s[0]+a*u[0]+b*v[0],s[1]+a*u[1]+b*v[1]) for a,b in [(500,300),(500,-300),(800,600),(800,-600)]]
    dx,dy=center[0]-position[0],center[1]-position[1]
    distance=math.hypot(dx,dy)
    along=(dx/distance,dy/distance) if distance>1e-9 else u
    perp=(-along[1],along[0])
    scale=min(600.,max(60.,1.5*radius))
    for step in (scale,scale/2):
        for sign in (-1,1):
            raw.append((center[0]-step*along[0]+sign*step*perp[0],
                        center[1]-step*along[1]+sign*step*perp[1]))
    selected=[]
    for point in raw:
        point=project_to_disk(point,1800.)
        # A one-part-per-million inset keeps intended boundary candidates
        # (such as a 1000 m offset) inside the conservative reception margin.
        point=(s[0]+(point[0]-s[0])*(1-1e-6),s[1]+(point[1]-s[1])*(1-1e-6))
        if any(math.dist(point,q)<1e-6 for q in list(used)+selected):
            continue
        safe,*_=_safe_reception(point,hull,first_observation)
        if safe:
            selected.append(point)
        if len(selected)>=limit:
            break
    return selected


def one_measure_then_clear(vertices, position, candidate, first_observation,
                           current_channel, target_channel, max_bins=32,
                           bin_width_deg=2., current_budget=None, max_clear_points=108,
                           *, stop_requested=None):
    """All-feedback interval upper bound, restricted to guaranteed direction.

    If max_bins binds, bins widen; they never omit readings. The enlarged wedge
    half-angle must remain below 90 degrees. Returning unavailable due to a
    candidate policy's budget overrun does not prove that all policies overrun.
    Each stored branch route can be followed on observing its interval.
    """
    position,candidate=finite_point(position),finite_point(candidate)
    if not isinstance(max_bins,int) or isinstance(max_bins,bool) or max_bins<1:
        raise ValueError("max_bins must be a positive integer.")
    if not math.isfinite(bin_width_deg) or not 0<bin_width_deg<2*(90-ANGLE_ERROR):
        raise ValueError("Use a finite positive bin width with expanded half-angle below 90 degrees.")
    if current_budget is not None and (not math.isfinite(current_budget) or current_budget<0):
        raise ValueError("current_budget must be nonnegative and finite.")
    if any(isinstance(c,bool) or not isinstance(c,int) or not 1<=c<=20 for c in (current_channel,target_channel)):
        raise ValueError("Channels must be integers from 1 to 20.")
    hull=clip_first_rectangle(vertices,first_observation)
    if not hull:
        return {"status":"unavailable","reason":"Empty clipped outer domain."}
    safe,minimum,maximum,three_disk=_safe_reception(candidate,hull,first_observation)
    if not safe:
        return {"status":"unavailable","reason":"Near or no_signal feedback cannot be excluded for this candidate.",
                "minimum_distance_m":minimum,"maximum_distance_m":maximum}
    measurement_cost=math.dist(position,candidate)/5+5+int(current_channel!=target_channel)
    if current_budget is not None and measurement_cost+5>current_budget:
        return {"status":"unavailable","reason":"Measurement plus minimum successful-clear operation already exceeds budget.","rejected_by_budget":True}
    center=mec(hull)[0]
    reference=math.degrees(math.atan2(center[1]-candidate[1],center[0]-candidate[0]))
    angles=[]
    for q in hull:
        angle=math.degrees(math.atan2(q[1]-candidate[1],q[0]-candidate[0]))
        angles.append(reference+(angle-reference+180)%360-180)
    if max(angles)-min(angles)>=180:
        return {"status":"unavailable","reason":"Unsupported angular span."}
    low,high=min(angles)-ANGLE_ERROR,max(angles)+ANGLE_ERROR
    count=min(max_bins,max(1,math.ceil((high-low)/bin_width_deg)))
    width=(high-low)/count
    if ANGLE_ERROR+width/2>=90:
        return {"status":"unavailable","reason":"The max_bins cap yields an unsupported expanded wedge."}
    branches=[]
    for index in range(count):
        if stop_requested and stop_requested():
            return {"status":"unavailable", "reason":"Planning time reserved for execution; incomplete feedback tree discarded."}
        gamma=low+(index+.5)*width
        posterior=hull
        for plane in wedge_constraints(*candidate,gamma,ANGLE_ERROR+width/2):
            posterior=clip_polygon(posterior,plane)
            if not posterior:
                break
        if not posterior:
            continue
        plan=plan_direct_clear(posterior,candidate,first_observation,max_clear_points=max_clear_points,
                               stop_requested=stop_requested)
        if plan["status"]!="certified":
            return {"status":"unavailable","reason":"At least one feedback envelope lacks a complete clear route."}
        if current_budget is not None and measurement_cost+plan["worst_remaining_time_upper_s"]>current_budget+1e-8:
            return {"status":"unavailable","reason":"A constructed feedback-branch policy exceeds the commitment budget.",
                    "rejected_by_budget":True,"measurement_cost_s":measurement_cost,
                    "rejected_branch_time_upper_s":plan["worst_remaining_time_upper_s"],"branch_index":index}
        branches.append({"bearing_bin_deg":[low+index*width,low+(index+1)*width],
                         "posterior_outer_vertices":posterior,"clear_plan":plan})
    if not branches:
        return {"status":"unavailable","reason":"No feedback envelopes remain."}
    worst=max(branch["clear_plan"]["worst_remaining_time_upper_s"] for branch in branches)
    return {"status":"certified","candidate":candidate,"measurement_cost_s":measurement_cost,
            "worst_post_measure_clear_time_upper_s":worst,
            "one_measure_then_clear_time_upper_s":measurement_cost+worst,
            "branches":branches,"feedback_bounds":{"reference_bearing_deg":reference,"bearing_interval_deg":[low,high],
                      "bin_count":count,"bin_width_deg":width,"minimum_distance_m":minimum,
                      "maximum_distance_m":maximum,"three_disk_reception_certificate":three_disk},
            "optimality_claim":False}


def branch_for_bearing(evaluation,bearing_deg):
    """Retrieve the saved complete continuation corresponding to a real read."""
    if evaluation.get("status")!="certified" or not math.isfinite(bearing_deg):
        raise ValueError("A certified evaluation and finite bearing are required.")
    reference=evaluation["feedback_bounds"]["reference_bearing_deg"]
    angle=reference+(bearing_deg-reference+180)%360-180
    matches=[b for b in evaluation["branches"] if b["bearing_bin_deg"][0]-1e-7<=angle<=b["bearing_bin_deg"][1]+1e-7]
    if not matches:
        raise ValueError("Observed bearing is outside the certified feedback envelopes.")
    return min(matches,key=lambda branch:branch["clear_plan"]["worst_remaining_time_upper_s"])


def verify_plan(plan,position):
    assert plan["status"]=="certified" and 1<=len(plan["clear_points"])<=108
    cert=plan["certificate"]
    route=plan["clear_points"]
    domain=cert["domain"]
    if domain:
        for point in route:
            t,h=_local(point,domain)
            assert -TOL<=t<=1500+TOL and domain["h_bounds"][0]-TOL<=h<=domain["h_bounds"][1]+TOL
    if cert["kind"]=="single_disk":
        assert max(math.dist(route[0],p) for p in cert["outer_vertices"])<=SAFE_RADIUS+TOL
    else:
        theta=cert["rectangle_rotation_rad"]
        co,si=math.cos(theta),math.sin(theta)
        lo,hi=cert["projected_lower_m"],cert["projected_upper_m"]
        nx,ny=cert["grid_shape"]
        assert math.hypot((hi[0]-lo[0])/nx,(hi[1]-lo[1])/ny)<=39+TOL
        for p in cert["outer_vertices"]:
            q=co*p[0]+si*p[1],-si*p[0]+co*p[1]
            assert all(lo[k]-TOL<=q[k]<=hi[k]+TOL for k in (0,1))
        assert len(cert["raw_cell_centers"])==nx*ny
        expected=[]
        for ix in range(nx):
            for iy in range(ny):
                a,b=lo[0]+(ix+.5)*(hi[0]-lo[0])/nx,lo[1]+(iy+.5)*(hi[1]-lo[1])/ny
                expected.append((co*a-si*b,si*a+co*b))
        assert all(math.dist(raw,grid)<TOL for raw,grid in zip(cert["raw_cell_centers"],expected))
        for raw,projected in zip(cert["raw_cell_centers"],cert["projected_cell_centers"]):
            assert math.dist(_project(raw,domain),projected)<TOL
            assert any(math.dist(projected,p)<TOL for p in route)
    entry,between,cost=_route_cost(route,position)
    assert abs(entry-plan["entry_distance_m"])<TOL
    assert abs(between-plan["between_distance_m"])<TOL
    assert abs(cost-plan["worst_remaining_time_upper_s"])<TOL


def main():
    started=time.perf_counter()
    tests=[]
    for name,points,position,first in [
        ("point",[(100,0)],(0,0),((0,0),0)),
        ("line",[(0,0),(100,0)],(-10,0),((0,0),0)),
        ("thin",[(0,-1),(100,-1),(100,1),(0,1)],(-10,0),((0,0),0)),
        ("square_interior",[(-19,-19),(19,-19),(19,19),(-19,19)],(-40,0),None),
        ("projected_boundary",[(1480,-26),(1500,-20),(1500,26)],(1000,-500),((0,0),0)),
    ]:
        plan=plan_direct_clear(points,position,first)
        verify_plan(plan,position)
        tests.append({"name":name,"passed":True,"plan":plan})
    fallback=fallback_plan(((300,-200),37),(0,0))
    verify_plan(fallback,(0,0))
    assert fallback["clear_count_upper"]==108
    tests.append({"name":"rotated_fixed_fallback","passed":True,"plan":fallback})
    unavailable=plan_direct_clear([(0,0),(100,0)],(0,0),max_clear_points=1)
    assert unavailable["status"]=="unavailable"
    tests.append({"name":"insufficient_circle_budget","passed":True})
    small=[(100,-10),(110,-10),(110,10),(100,10)]
    for name,candidate in [("near_branch_rejected",(105,0)),("no_signal_branch_rejected",(2000,0))]:
        result=one_measure_then_clear(small,(0,0),candidate,((0,0),0),1,1)
        assert result["status"]=="unavailable"
        tests.append({"name":name,"passed":True})
    for bad in (math.nan,math.inf,178.,0.):
        try:
            one_measure_then_clear(small,(0,0),(500,300),((0,0),0),1,1,bin_width_deg=bad)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid angular bin width accepted.")
    tests.append({"name":"invalid_angular_widths_rejected","passed":True,"case_count":4})
    # A full first-direction outer polygon is used, not a sample of targets.
    initial_domain=_domain(((0,0),0))
    initial=[_world(t,h,initial_domain) for t,h in [(0,initial_domain["h_bounds"][0]),(1500,initial_domain["h_bounds"][0]),
                                                  (1500,initial_domain["h_bounds"][1]),(0,initial_domain["h_bounds"][1])]]
    for plane in wedge_constraints(0,0,0,ANGLE_ERROR):
        initial=clip_polygon(initial,plane)
    initial_fallback=fallback_plan(((0,0),0),(0,0))
    initial_start=time.perf_counter()
    initial_comparisons=[]
    for candidate in measurement_candidates(initial,(0,0),((0,0),0),used=[(0,0)]):
        result=one_measure_then_clear(initial,(0,0),candidate,((0,0),0),1,1,
                                      current_budget=initial_fallback["worst_remaining_time_upper_s"])
        assert result["status"]=="certified"
        for branch in result["branches"]:
            verify_plan(branch["clear_plan"],candidate)
        initial_comparisons.append({"candidate":candidate,"branch_count":len(result["branches"]),
                                    "upper_s":result["one_measure_then_clear_time_upper_s"]})
    tests.append({"name":"large_initial_domain_all_candidate_branches","passed":True,
                  "candidate_count":len(initial_comparisons),"elapsed_s":time.perf_counter()-initial_start,
                  "fixed_fallback_upper_s":initial_fallback["worst_remaining_time_upper_s"],
                  "comparisons":initial_comparisons})
    from q3_geometry import bounded_vertices
    # Historical teaching observations retained here because the old trace
    # artifact was removed during workspace cleanup. No source truth or
    # reception radius is present. Reference cost is only a report comparator.
    observations=[((0,0),0.),((300,-150),7.77),((500,-300),18.43),
                  ((800,-500),39.81),((1000,-600),56.31),((1200,-600),71.57),
                  ((1400,-500),90.),((1200,-150),36.87)]
    reference_total=494.3489645486872
    cumulative=0.
    previous=(0,0)
    constraints=[(-1.,0.,-1500.)]
    comparisons=[]
    one_step=[]
    for index,(position,bearing) in enumerate(observations):
        cumulative+=math.dist(previous,position)/5+5
        previous=position
        constraints+=wedge_constraints(*position,bearing,ANGLE_ERROR)
        if index not in (4,5,6):
            continue
        vertices=bounded_vertices(constraints)
        plan=plan_direct_clear(vertices,position,((0,0),0))
        verify_plan(plan,position)
        comparisons.append({"trace_index":index,"radius_m":mec(vertices)[1],"plan":plan,
                            "old_remaining_s":reference_total-cumulative})
        if index==4:
            for p in [(1200,-600),(1000,-500),(1400,-500),(1200,-150)]:
                result=one_measure_then_clear(vertices,position,p,((0,0),0),20,20)
                assert result["status"]=="certified"
                for branch in result["branches"]:
                    verify_plan(branch["clear_plan"],p)
                    midpoint=sum(branch["bearing_bin_deg"])/2
                    assert branch_for_bearing(result,midpoint%360)
                one_step.append(result)
            rejected=one_measure_then_clear(vertices,position,(1000,-500),((0,0),0),20,20,current_budget=1.)
            assert rejected["status"]=="unavailable" and rejected["rejected_by_budget"]
            tests.append({"name":"budget_rejection","passed":True})
    report={"kind":"SYNTHETIC_PLANNER_LOCAL_GEOMETRIC_CHECKS_NOT_ENVIRONMENT_RESULTS",
            "status":"all_checks_passed","elapsed_s":time.perf_counter()-started,
            "family":{"maximum_directions":5,"max_bins_default":32,"requested_bin_width_deg_default":2.,
                      "spatial_margin_m":.5,"grid":"Minimum feasible ny per enumerated nx; projection into R0; complete serpents.",
                      "differences_from_full_prototype":"Fewer directions/layouts, fast shared MEC/clipping, bin width 2 degrees and 32-bin cap, explicit fixed-domain projection and fallback."},
            "checks":tests,"three_state_comparisons":comparisons,"one_measure_comparisons":one_step}
    output=FOLDER/"q3_synthetic_planner_checks.json"
    output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"status":report["status"],"elapsed_s":report["elapsed_s"],"check_count":len(tests),
                      "three_states":[{"radius":row["radius_m"],"count":row["plan"]["clear_count_upper"],"cost":row["plan"]["worst_remaining_time_upper_s"]} for row in comparisons],
                      "one_step":[{"candidate":row["candidate"],"cost":row["one_measure_then_clear_time_upper_s"]} for row in one_step]},ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
