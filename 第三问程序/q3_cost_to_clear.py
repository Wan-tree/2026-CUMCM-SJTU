"""Certified Q3 clearing and finite one-measure planning, using observations only.

No older demonstration or truth-containing trace is imported. All coordinates
are metres, costs seconds, and optional deadlines are time.monotonic() values.
Projection certificates cover the feasible set intersected with the target disk.
"""
from __future__ import annotations

import copy
import json
import math
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
FOLDER = Path(__file__).resolve().parent
if str(FOLDER) not in sys.path:
    sys.path.insert(0, str(FOLDER))
import q3_geometry as GEO

MEC = GEO.mec
convex_hull = GEO.convex_hull
_finite_point = GEO.finite_point
_has_nonzero_recession_direction = GEO.has_nonzero_recession_direction
TOL = 1e-8


def _expired(deadline):
    return deadline is not None and time.monotonic() >= deadline


def _path_lengths(position, route):
    if not route:
        raise ValueError("An empty route cannot certify clearance.")
    return math.dist(position, route[0]), sum(math.dist(a,b) for a,b in zip(route,route[1:]))


def _serpentine_routes(grid, nx, ny):
    """Eight sweeps, skipping only cells already proved empty."""
    seen = set()
    for transpose in (False,True):
        na,nb = (ny,nx) if transpose else (nx,ny)
        for reverse_a in (False,True):
            for reverse_b in (False,True):
                route = []
                for order,a in enumerate(list(range(na))[::-1 if reverse_a else 1]):
                    for b in list(range(nb))[::-1 if reverse_b ^ bool(order % 2) else 1]:
                        key = (b,a) if transpose else (a,b)
                        if key in grid:
                            route.append(grid[key])
                key = tuple(route)
                if key and key not in seen:
                    seen.add(key)
                    yield route


def _costed_plan(route, position, certificate, method):
    position = _finite_point(position)
    route = [_finite_point(p) for p in route]
    entry,between = _path_lengths(position,route)
    operation = 3*(len(route)-1)+5
    return {
        "status":"certified", "method":method, "clear_points":route,
        "clear_count_upper":len(route), "entry_distance_m":entry,
        "between_distance_m":between, "movement_time_s":(entry+between)/5,
        "operation_time_upper_s":operation,
        "worst_remaining_time_upper_s":(entry+between)/5+operation,
        "coverage_certificate":certificate,
        "cost_assumptions":"Static confirmed source; moves at 5 m/s; failed clear 3 s; successful clear 5 s; stop at first success; no clear channel-switch cost."
    }


def reprice_plan(plan, position):
    """Keep the certified route and recompute entry/movement cost from position."""
    if plan.get("status") != "certified":
        raise ValueError("Only a certified plan can be repriced.")
    result = copy.deepcopy(plan)
    result.update(_costed_plan(result["clear_points"], position,
                              result["coverage_certificate"], result["method"]))
    return result


def _projected_cell_hulls(cells, co, si):
    return [convex_hull([(co*q[0]+si*q[1],-si*q[0]+co*q[1]) for q in cell])
            for cell in cells]


def _rectangle_intersects_poly(poly, x0, x1, y0, y1):
    if (max(q[0] for q in poly) < x0-TOL or min(q[0] for q in poly) > x1+TOL
            or max(q[1] for q in poly) < y0-TOL or min(q[1] for q in poly) > y1+TOL):
        return False
    clipped = poly
    for hp in ((1.,0.,x0),(-1.,0.,-x1),(0.,1.,y0),(0.,-1.,-y1)):
        clipped = GEO.clip_polygon(clipped,hp)
        if not clipped:
            return False
    return True


def _make_grid_plan(hull, position, theta, lo, hi, nx, ny, clearance_radius,
                    margin, target_radius, source_cells=None, projected_cells=None,
                    deadline=None):
    co,si = math.cos(theta),math.sin(theta)
    width,height = hi[0]-lo[0],hi[1]-lo[1]
    diagonal = math.hypot(width/nx,height/ny)
    if diagonal > 2*(clearance_radius-margin)+TOL:
        return None
    grid,retained,removed = {},[],[]
    for ix in range(nx):
        for iy in range(ny):
            if _expired(deadline):
                return None  # Never return a partial grid as a certificate.
            x0,x1 = lo[0]+ix*width/nx,lo[0]+(ix+1)*width/nx
            y0,y1 = lo[1]+iy*height/ny,lo[1]+(iy+1)*height/ny
            if projected_cells is not None:
                intersects = False
                for cell in projected_cells:
                    if _expired(deadline):
                        return None
                    if _rectangle_intersects_poly(cell,x0,x1,y0,y1):
                        intersects = True
                        break
                if not intersects:
                    removed.append((ix,iy))
                    continue
            a,b = (x0+x1)/2,(y0+y1)/2
            grid[ix,iy] = GEO.project_to_disk((co*a-si*b,si*a+co*b),target_radius)
            retained.append((ix,iy))
    if not grid:
        return None
    route = min(_serpentine_routes(grid,nx,ny),key=lambda seq:sum(_path_lengths(position,seq)))
    cert = {
        "kind":"whole_rectangle_cells", "hull_vertices":hull,
        "rotation_rad":theta, "projected_lower_m":lo, "projected_upper_m":hi,
        "rectangle_width_height_m":[width,height], "grid_shape":[nx,ny],
        "cell_width_height_m":[width/nx,height/ny], "cell_diagonal_m":diagonal,
        "diameter_limit_m":2*(clearance_radius-margin),
        "clearance_radius_m":clearance_radius, "margin_m":margin,
        "target_disk_radius_m":target_radius, "centers_projected_to_target_disk":True,
        "retained_grid_indices":retained, "removed_grid_indices":removed,
        "source_outer_cells":source_cells,
        "proof":"The hull lies in the bounding rectangle. A removed cell is disjoint from every supplied outer feasible convex cell. Every retained whole grid cell lies within half its diagonal of its unprojected center. Projection onto the closed target disk cannot increase distance to any possible source in that disk. Thus the route covers the feasible set intersected with that disk, including cell boundaries."
    }
    return _costed_plan(route,position,cert,"finite_pruned_projected_rectangle_grid")


def plan_direct_clear(points, position, max_clear_points=108, clearance_radius=20.,
                      margin=.5, cells=None, deadline=None, target_radius=1800.):
    """Return a certified route within the finite search family and action cap.

    points must outer-enclose all source possibilities. If cells are supplied,
    their convex-cell union must also outer-enclose them; cells may be
    nonconnected. Empty/nonfinite geometry is rejected. A deadline may stop
    search and returns the best completed certificate, never a partial cover.
    """
    position = _finite_point(position)
    hull = convex_hull(points)
    if not isinstance(max_clear_points,int) or isinstance(max_clear_points,bool) or max_clear_points < 1:
        raise ValueError("max_clear_points must be a positive integer.")
    if not (math.isfinite(clearance_radius) and math.isfinite(margin) and 0 <= margin < clearance_radius):
        raise ValueError("Require 0 <= margin < finite clearance_radius.")
    GEO.project_to_disk(position,target_radius)
    if deadline is not None and not math.isfinite(deadline):
        raise ValueError("deadline must be a finite monotonic-clock value.")
    if _expired(deadline):
        return {"status":"unavailable","reason":"Deadline expired before planning.",
                "max_clear_points":max_clear_points,"deadline_reached":True}
    source_cells = None
    if cells is not None:
        if not cells:
            raise ValueError("Empty cells cannot certify a confirmed source.")
        source_cells = [convex_hull(c) for c in cells]
        # Enlarge the bounding hull to avoid dropping a supplied outer cell.
        hull = convex_hull(hull+[q for cell in source_cells for q in cell])
    center,radius = MEC(hull)
    best = None
    if radius <= clearance_radius-margin+TOL:
        best = _costed_plan([GEO.project_to_disk(center,target_radius)],position,{
            "kind":"single_convex_disk", "hull_vertices":hull,
            "center_before_projection":center, "max_vertex_distance_m":radius,
            "safe_radius_m":clearance_radius-margin, "clearance_radius_m":clearance_radius,
            "target_disk_radius_m":target_radius, "centers_projected_to_target_disk":True,
            "proof":"The unprojected disk contains the whole convex hull. Projection of its center onto the target disk cannot increase its distance to any feasible source inside that disk."
        },"single_enclosing_circle_projected")
    directions = {0.}
    if len(hull) > 1:
        for a,b in zip(hull,hull[1:]+hull[:1]):
            if math.dist(a,b) > 0:
                directions.add(round(math.atan2(b[1]-a[1],b[0]-a[0]) % (math.pi/2),12))
    checked = 0
    timed_out = False
    for theta in sorted(directions):
        if _expired(deadline):
            timed_out = True
            break
        co,si = math.cos(theta),math.sin(theta)
        projected = [(co*q[0]+si*q[1],-si*q[0]+co*q[1]) for q in hull]
        lo = [min(q[k] for q in projected) for k in (0,1)]
        hi = [max(q[k] for q in projected) for k in (0,1)]
        width,height = hi[0]-lo[0],hi[1]-lo[1]
        projected_cells = _projected_cell_hulls(source_cells,co,si) if source_cells else None
        for nx in range(1,max_clear_points+1):
            if width <= TOL and nx > 1:
                break
            if _expired(deadline):
                timed_out = True
                break
            for ny in range(1,max_clear_points//nx+1):
                if height <= TOL and ny > 1:
                    break
                if math.hypot(width/nx,height/ny) > 2*(clearance_radius-margin)+TOL:
                    continue
                if source_cells is None and best and 3*(nx*ny-1)+5 >= best["worst_remaining_time_upper_s"]:
                    continue
                if _expired(deadline):
                    timed_out = True
                    break
                candidate = _make_grid_plan(hull,position,theta,lo,hi,nx,ny,clearance_radius,
                                            margin,target_radius,source_cells,projected_cells,deadline)
                checked += 1
                if candidate and (best is None or (candidate["worst_remaining_time_upper_s"],candidate["clear_count_upper"]) < (best["worst_remaining_time_upper_s"],best["clear_count_upper"])):
                    best = candidate
            if timed_out:
                break
    if best is None:
        return {"status":"unavailable", "reason":"No completed cover within the finite family/action cap before the deadline.",
                "max_clear_points":max_clear_points, "hull_vertices":hull, "deadline_reached":timed_out}
    best["search_scope"] = {"rectangle_direction_count":len(directions),"admissible_layouts_checked":checked,
                            "max_clear_points":max_clear_points,"deadline_reached":timed_out,"optimality_claim":False}
    return best


def fixed_initial_plan(firstpoint, bearing, position, half_error_deg=1.005, target_radius=1800.):
    """Immutable 54 x 2 fallback for the first received direction (108 clears).

    Reception is at most 1500 m. In bearing coordinates the source lies in
    [0,1500] x [-1500*sin(delta),1500*sin(delta)]. Projection remains safe for D.
    """
    sx,sy = _finite_point(firstpoint)
    position = _finite_point(position)
    if not math.isfinite(bearing) or not math.isfinite(half_error_deg) or not 0 < half_error_deg < 90:
        raise ValueError("Invalid first direction.")
    theta = math.radians(bearing % 360)
    co,si = math.cos(theta),math.sin(theta)
    a,b = co*sx+si*sy,-si*sx+co*sy
    half_width = 1500*math.sin(math.radians(half_error_deg))
    lo,hi = [a,b-half_width],[a+1500,b+half_width]
    hull = [(co*x-si*y,si*x+co*y) for x,y in ((lo[0],lo[1]),(hi[0],lo[1]),(hi[0],hi[1]),(lo[0],hi[1]))]
    plan = _make_grid_plan(hull,position,theta,lo,hi,54,2,20.,.5,target_radius)
    if plan is None:
        raise ValueError("This angular error is too large for the certified 108-cell fallback.")
    plan["method"] = "fixed_first_direction_108_cell_projected_fallback"
    plan["first_direction"] = {"position":(sx,sy),"bearing_deg":bearing,"half_error_deg":half_error_deg}
    return plan


def _distance_to_hull(position,hull):
    if len(hull) == 1:
        return math.dist(position,hull[0])
    edges = list(zip(hull,hull[1:]+hull[:1]))
    if len(hull) >= 3 and all((b[0]-a[0])*(position[1]-a[1])-(b[1]-a[1])*(position[0]-a[0]) >= -TOL for a,b in edges):
        return 0.
    distances = []
    for a,b in edges:
        vx,vy = b[0]-a[0],b[1]-a[1]
        denom = vx*vx+vy*vy
        if denom == 0:
            distances.append(math.dist(position,a))
            continue
        t = max(0,min(1,((position[0]-a[0])*vx+(position[1]-a[1])*vy)/denom))
        distances.append(math.dist(position,(a[0]+t*vx,a[1]+t*vy)))
    return min(distances)


def _bearing_range(candidate,hull,half_error):
    if _distance_to_hull(candidate,hull) <= TOL:
        return 0.,360.
    values = sorted(math.degrees(math.atan2(q[1]-candidate[1],q[0]-candidate[0])) % 360 for q in hull)
    gaps = [(values[(i+1)%len(values)]+(360 if i+1 == len(values) else 0)-values[i],i) for i in range(len(values))]
    gap,index = max(gaps)
    if gap < 180-TOL:
        return 0.,360.
    low = values[(index+1)%len(values)]
    high = low+360-gap
    return low-half_error,high+half_error


def one_measure_then_clear(constraints,position,candidate,half_error_deg=1.005,
                           angle_bin_width_deg=1.,max_clear_points=108,switch_channel=False,
                           cells=None,deadline=None,refinement_levels=0,parent_plan=None):
    """Certified near + direction branches when reception is guaranteed.

    Every branch starts with the complete parent route. Nested bisection
    inherits that route before trying an improvement, so refinement cannot
    increase the bound. An interrupted refinement retains all other branches.
    parent_plan, if supplied, must already cover the current feasible set.
    """
    position,candidate = _finite_point(position),_finite_point(candidate)
    if not (math.isfinite(angle_bin_width_deg) and math.isfinite(half_error_deg)
            and 0 < angle_bin_width_deg < 180 and 0 < half_error_deg < 90
            and half_error_deg+angle_bin_width_deg/2 < 90):
        raise ValueError("Require finite angular widths with error + bin half-width < 90 degrees.")
    if not isinstance(refinement_levels,int) or refinement_levels < 0:
        raise ValueError("refinement_levels must be a nonnegative integer.")
    if cells is not None and not cells:
        raise ValueError("Empty cells cannot certify a confirmed source.")
    source_cells = [convex_hull(c) for c in cells] if cells is not None else None
    if source_cells:
        # The bounded cell union is already an outer feasible set and includes
        # nonlinear reception exclusions that the half planes may not capture.
        hull = convex_hull([p for c in source_cells for p in c])
    else:
        if _has_nonzero_recession_direction(constraints):
            return {"status":"unavailable","reason":"The half-plane intersection is not certified bounded."}
        vertices = GEO.bounded_vertices(constraints)
        if not vertices:
            return {"status":"unavailable","reason":"No bounded outer polygon vertices."}
        hull = convex_hull(vertices)
    minimum = _distance_to_hull(candidate,hull)
    maximum = max(math.dist(candidate,q) for q in hull)
    if maximum > 1000+TOL:
        return {"status":"unavailable","reason":"Reception cannot be guaranteed for the whole outer feasible hull.",
                "minimum_distance_m":minimum,"maximum_distance_m":maximum}
    base = reprice_plan(parent_plan,candidate) if parent_plan else None
    if base and base["clear_count_upper"] > max_clear_points:
        return {"status":"unavailable","reason":"Parent fallback exceeds this clear-point cap."}
    if base is None:
        # Reserve most of the optional planning interval for feedback branches.
        # A supplied saved route needs no repeated base-route optimization.
        now = time.monotonic()
        base_deadline = now+.2*max(0,deadline-now) if deadline is not None else None
        direct = plan_direct_clear(hull,candidate,max_clear_points=max_clear_points,cells=source_cells,deadline=base_deadline)
        if direct["status"] == "certified":
            base = direct
    if base is None:
        return {"status":"unavailable","reason":"No completed parent fallback covers every possible feedback branch."}
    branches = []
    if minimum <= 5+TOL:
        near = _costed_plan([candidate],candidate,{
            "kind":"near_observation","measurement_position":candidate,"near_radius_m":5.,
            "clearance_radius_m":20.,"proof":"The near feedback itself certifies distance at most 5 m; an immediate clear at the same position succeeds."
        },"near_then_clear_in_place")
        branches.append({"measure_result":"near","bearing_bin_deg":None,"clear_plan":near})
    low,high = _bearing_range(candidate,hull,half_error_deg)
    count = max(1,math.ceil((high-low)/angle_bin_width_deg))
    if count > 20000:
        return {"status":"unavailable","reason":"Requested angular partition exceeds the finite planner limit."}
    width = (high-low)/count
    # Initialize complete coverage before spending any optional search time.
    directional = [{"measure_result":"direction","bearing_bin_deg":[low+i*width,low+(i+1)*width],
                    "posterior_outer_vertices":hull,"clear_plan":base,"refinement_depth":0,
                    "inherited_parent_route":True} for i in range(count)] if maximum > 5-TOL else []

    def fair_branch_deadline(unprocessed_count):
        if deadline is None:
            return None
        now = time.monotonic()
        return min(deadline,now+max(0.,deadline-now)/max(1,unprocessed_count))

    def improve(branch, branch_deadline=None):
        if _expired(branch_deadline):
            return branch
        left,right = branch["bearing_bin_deg"]
        posterior = hull
        wedge = GEO.wedge_constraints(*candidate,(left+right)/2,half_error_deg+(right-left)/2)
        for hp in wedge:
            posterior = GEO.clip_polygon(posterior,hp)
            if not posterior:
                return None
        clipped_cells = None
        if source_cells:
            clipped_cells = []
            for cell in source_cells:
                if _expired(branch_deadline):
                    return branch
                clipped = cell
                for hp in wedge:
                    clipped = GEO.clip_polygon(clipped,hp)
                    if not clipped:
                        break
                if clipped:
                    clipped_cells.append(clipped)
            if not clipped_cells:
                return None
        result = dict(branch)
        result["posterior_outer_vertices"] = posterior
        alternative = plan_direct_clear(posterior,candidate,max_clear_points=max_clear_points,cells=clipped_cells,deadline=branch_deadline)
        if alternative["status"] == "certified" and alternative["worst_remaining_time_upper_s"] < branch["clear_plan"]["worst_remaining_time_upper_s"]:
            result["clear_plan"] = alternative
            result["inherited_parent_route"] = False
        return result

    for i in range(len(directional)):
        if _expired(deadline):
            break
        directional[i] = improve(directional[i],fair_branch_deadline(len(directional)-i))
    directional = [b for b in directional if b is not None]
    refinement_history = [max([b["clear_plan"]["worst_remaining_time_upper_s"] for b in directional]+[5.])]
    completed_levels = 0
    for level in range(1,refinement_levels+1):
        if _expired(deadline):
            break
        refined = []
        # Spend time first on branches that currently determine the worst cost.
        ordered = sorted(directional,key=lambda b:b["clear_plan"]["worst_remaining_time_upper_s"],reverse=True)
        for parent_index,branch in enumerate(ordered):
            if _expired(deadline):
                refined.append(branch)
                continue
            left,right = branch["bearing_bin_deg"]
            mid = (left+right)/2
            for child_index,bounds in enumerate(((left,mid),(mid,right))):
                child = dict(branch,bearing_bin_deg=list(bounds),refinement_depth=level,inherited_parent_route=True)
                unprocessed = 2*(len(ordered)-parent_index)-child_index
                child = improve(child,fair_branch_deadline(unprocessed))
                if child is not None:
                    refined.append(child)
        directional = refined
        refinement_history.append(max([b["clear_plan"]["worst_remaining_time_upper_s"] for b in directional]+[5.]))
        completed_levels = level
    branches.extend(sorted(directional,key=lambda b:b["bearing_bin_deg"][0]))
    if not branches:
        return {"status":"unavailable","reason":"No certified feedback branches after conservative clipping."}
    worst_index = max(range(len(branches)),key=lambda k:branches[k]["clear_plan"]["worst_remaining_time_upper_s"])
    worst = branches[worst_index]["clear_plan"]["worst_remaining_time_upper_s"]
    measurement_cost = math.dist(position,candidate)/5+5+int(switch_channel)
    return {
        "status":"certified","candidate":candidate,"measurement_cost_s":measurement_cost,
        "worst_post_measure_clear_time_upper_s":worst,"one_measure_then_clear_time_upper_s":measurement_cost+worst,
        "feedback_bounds":{"minimum_distance_m":minimum,"maximum_distance_m":maximum,
                           "bearing_interval_deg":[low,high],"bin_count":len(directional),"initial_bin_width_deg":width,
                           "measurement_half_error_deg":half_error_deg,"near_included":minimum <= 5+TOL,
                           "no_signal_excluded_by_1000m_outer_bound":True},
        "worst_branch_index":worst_index,"branches":branches,
        "refinement":{"requested_levels":refinement_levels,"completed_levels":completed_levels,
                      "post_measure_upper_history_s":refinement_history,"deadline_reached":_expired(deadline),
                      "parent_route_inherited":True},
        "scope":"Guaranteed reception; complete near/direction outcomes including 360-degree wrap; nested interval outer bounds and complete inherited fallback routes. No global optimality claim."
    }


def verify_plan(plan, position):
    """Recheck stored grid coverage, empty-cell removals, projection and costs."""
    assert plan["status"] == "certified"
    cert,route = plan["coverage_certificate"],plan["clear_points"]
    assert len(route) == plan["clear_count_upper"] >= 1
    if cert["kind"] == "near_observation":
        assert len(route) == 1 and math.dist(route[0],cert["measurement_position"]) <= TOL
        assert cert["near_radius_m"] <= cert["clearance_radius_m"]
    elif cert["kind"] == "single_convex_disk":
        assert len(route) == 1
        center = cert["center_before_projection"]
        assert max(math.dist(center,q) for q in cert["hull_vertices"]) <= cert["safe_radius_m"]+TOL
        assert math.dist(GEO.project_to_disk(center,cert["target_disk_radius_m"]),route[0]) <= TOL
    else:
        theta = cert["rotation_rad"]
        co,si = math.cos(theta),math.sin(theta)
        lo,hi = cert["projected_lower_m"],cert["projected_upper_m"]
        nx,ny = cert["grid_shape"]
        assert math.hypot((hi[0]-lo[0])/nx,(hi[1]-lo[1])/ny) <= cert["diameter_limit_m"]+TOL
        for q in cert["hull_vertices"]:
            p = co*q[0]+si*q[1],-si*q[0]+co*q[1]
            assert all(lo[k]-TOL <= p[k] <= hi[k]+TOL for k in (0,1))
        retained = {tuple(x) for x in cert["retained_grid_indices"]}
        removed = {tuple(x) for x in cert["removed_grid_indices"]}
        assert not retained & removed
        assert retained | removed == {(i,j) for i in range(nx) for j in range(ny)}
        assert len(route) == len(retained)
        expected = []
        cells = cert["source_outer_cells"]
        projected_cells = _projected_cell_hulls(cells,co,si) if cells else None
        for ix,iy in retained | removed:
            x0,x1 = lo[0]+ix*(hi[0]-lo[0])/nx,lo[0]+(ix+1)*(hi[0]-lo[0])/nx
            y0,y1 = lo[1]+iy*(hi[1]-lo[1])/ny,lo[1]+(iy+1)*(hi[1]-lo[1])/ny
            if (ix,iy) in removed:
                assert projected_cells is not None
                assert not any(_rectangle_intersects_poly(c,x0,x1,y0,y1) for c in projected_cells)
            else:
                a,b = (x0+x1)/2,(y0+y1)/2
                expected.append(GEO.project_to_disk((co*a-si*b,si*a+co*b),cert["target_disk_radius_m"]))
        unmatched = list(route)
        for p in expected:
            index = next(i for i,q in enumerate(unmatched) if math.dist(p,q) <= TOL)
            unmatched.pop(index)
        assert not unmatched
    entry,between = _path_lengths(position,route)
    assert abs(entry-plan["entry_distance_m"]) <= TOL
    assert abs(between-plan["between_distance_m"]) <= TOL
    assert abs((entry+between)/5+3*(len(route)-1)+5-plan["worst_remaining_time_upper_s"]) <= TOL


def run_checks():
    checks = []
    for name,points,position,budget in [
        ("single_point",[(100,20)],(0,0),1),
        ("single_circle",[(0,0),(10,0),(0,10)],(-10,0),1),
        ("degenerate_line",[(0,0),(50,0),(100,0)],(-20,0),3),
        ("thin_rectangle",[(0,0),(100,0),(100,1),(0,1)],(-20,0),3),
        ("rotated_thin_rectangle",[(0,0),(60,80),(59.2,80.6),(-.8,.6)],(-20,0),3),
        ("whole_square",[(-19,-19),(19,-19),(19,19),(-19,19)],(-40,0),4),
        ("outer_geometry_beyond_D",[(1790,-5),(1810,-5),(1810,5),(1790,5)],(1700,0),1)
    ]:
        plan = plan_direct_clear(points,position,max_clear_points=budget)
        verify_plan(plan,position)
        checks.append({"name":name,"passed":True,"clear_count":plan["clear_count_upper"]})
    fallback = fixed_initial_plan((1700,0),0,(1700,0))
    verify_plan(fallback,(1700,0))
    assert fallback["clear_count_upper"] == 108
    assert all(math.hypot(*p) <= 1800+TOL for p in fallback["clear_points"])
    checks.append({"name":"projected_108_point_initial_fallback","passed":True})
    outer = [(0,0),(100,0),(100,10),(0,10)]
    cells = [[(0,0),(5,0),(5,10),(0,10)],[(95,0),(100,0),(100,10),(95,10)]]
    sparse = plan_direct_clear(outer,(-10,0),max_clear_points=6,cells=cells)
    dense = plan_direct_clear(outer,(-10,0),max_clear_points=6)
    verify_plan(sparse,(-10,0))
    assert sparse["clear_count_upper"] < dense["clear_count_upper"]
    checks.append({"name":"certain_empty_cells_removed","passed":True,"dense_count":dense["clear_count_upper"],"sparse_count":sparse["clear_count_upper"]})
    for points in ([],[(math.nan,0)]):
        try:
            plan_direct_clear(points,(0,0))
        except ValueError:
            pass
        else:
            raise AssertionError("invalid geometry accepted")
    checks.append({"name":"empty_nonfinite_rejected","passed":True})
    assert plan_direct_clear([(0,0),(100,0)],(0,0),max_clear_points=1)["status"] == "unavailable"
    assert one_measure_then_clear(GEO.wedge_constraints(0,0,0),(0,0),(500,500))["status"] == "unavailable"
    square = [(1,0,-10),(-1,0,-10),(0,1,-10),(0,-1,-10)]
    assert one_measure_then_clear(square,(-20,0),(2000,0))["status"] == "unavailable"
    near = one_measure_then_clear(square,(-20,0),(0,0),angle_bin_width_deg=30,refinement_levels=1)
    assert near["status"] == "certified" and any(b["measure_result"] == "near" for b in near["branches"])
    assert near["feedback_bounds"]["bearing_interval_deg"] == [0.,360.]
    for b in near["branches"]:
        verify_plan(b["clear_plan"],near["candidate"])
    checks.append({"name":"near_and_full_circle_direction_branches","passed":True,"branches":len(near["branches"])})
    wrapped = one_measure_then_clear(square,(-20,0),(-100,0),angle_bin_width_deg=10,refinement_levels=2)
    history = wrapped["refinement"]["post_measure_upper_history_s"]
    wrap_low,wrap_high = wrapped["feedback_bounds"]["bearing_interval_deg"]
    assert math.floor(wrap_low/360) != math.floor(wrap_high/360)
    assert all(b <= a+TOL for a,b in zip(history,history[1:]))
    checks.append({"name":"angular_wrap_and_nested_nonincreasing_bound","passed":True,"upper_history_s":history})
    parent = plan_direct_clear([(-10,-10),(10,-10),(10,10),(-10,10)],(0,0))
    timed = one_measure_then_clear(square,(-20,0),(0,0),angle_bin_width_deg=30,deadline=time.monotonic()-1,parent_plan=parent)
    assert timed["status"] == "certified" and timed["refinement"]["deadline_reached"]
    assert len(timed["branches"]) == 13
    checks.append({"name":"expired_deadline_keeps_complete_parent_coverage","passed":True,"branches":len(timed["branches"])})
    return checks


def main():
    started = time.monotonic()
    checks = run_checks()
    report = {"kind":"LOCAL_GEOMETRIC_CERTIFICATE_CHECKS_NOT_OFFICIAL_SIMULATOR",
              "status":"all_checks_passed","checks":checks,"elapsed_wall_s":time.monotonic()-started,
              "limitations":["Floating-point outer margins are not interval-arithmetic formal verification.",
                             "Finite route/candidate search makes no global optimality claim.",
                             "Measured performance on official scenarios is not supplied by these checks."]}
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__ == "__main__":
    main()
