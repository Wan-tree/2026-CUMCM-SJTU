"""Q3 observation-only policy, derived from the frozen five-case benchmark.

No simulator truth, case seed, target count, source coordinate or reception
radius is supplied here. The two callbacks expose only legal action feedback.
The HTTP runner supplies only accepted observations. Optional computation can
stop early; the last complete, certified clearing route remains executable.
"""
from __future__ import annotations
import copy
import math
import time
import sys

sys.dont_write_bytecode = True
from q3_state import ChannelState, EvidenceError
from q3_geometry import mec, project_to_disk
from q3_planner import plan_direct_clear, fallback_plan, one_measure_then_clear

STATIONS = [(0., 0.)] + [(1500*math.cos(k*math.pi/3), 1500*math.sin(k*math.pi/3)) for k in range(6)]
DEFAULT_CONFIG = {
    "max_refinements": 8, "max_clear_points": 108,
    "max_measure_candidates": 8, "max_angle_bins": 32,
    "angle_bin_width_deg": 2., "acceptance_margin_seconds": .1,
    "max_valid_actions": 1996, "max_virtual_seconds": 360000.,
    "active_weight": 1., "unknown_weight": 1.,
    "global_ranking": "inverse_certified_direct_clear_cost",
}


def route_cost(points, position):
    if not points:
        raise ValueError("A promised clear route cannot be empty")
    length = math.dist(position, points[0]) + sum(math.dist(a,b) for a,b in zip(points,points[1:]))
    return length/5 + 3*(len(points)-1)+5


def reprice(plan, position, allow_reverse=True):
    out=copy.deepcopy(plan)
    routes=[list(out["clear_points"])]
    if allow_reverse: routes.append(list(reversed(routes[0])))
    route=min(routes,key=lambda r:route_cost(r,position))
    out["clear_points"]=route
    out["clear_count_upper"]=len(route)
    out["worst_remaining_time_upper_s"]=route_cost(route,position)
    return out


def branch_for_reading(evaluation, bearing):
    compatible=[]
    for branch in evaluation["branches"]:
        lo,hi=branch["bearing_bin_deg"]
        adjusted=bearing+360*round(((lo+hi)/2-bearing)/360)
        if lo-1e-7 <= adjusted <= hi+1e-7:
            compatible.append(branch["clear_plan"])
    if not compatible:
        raise EvidenceError("Actual bearing has no certified continuation branch")
    return min(compatible,key=lambda p:p["worst_remaining_time_upper_s"])


class Q3Policy:
    def __init__(self, measure_callback, clear_callback, config=None, *,
                 guard_callback=None, can_optimize=None):
        self.measure_callback, self.clear_callback=measure_callback,clear_callback
        self.config=DEFAULT_CONFIG | (config or {})
        self.guard=guard_callback or (lambda: None)
        self.can_optimize=can_optimize or (lambda: True)
        self.position=(0.,0.)
        self.current_channel=1
        self.virtual_time=0.
        self.states={j:ChannelState(j) for j in range(1,21)}
        self.ledger=set()
        self.refinements={j:0 for j in range(1,21)}
        self.clear_counts={j:0 for j in range(1,21)}
        self.seed_plans={}
        self.overlap_cache={}
        self.decisions=[]
        self.actions=[]
        self.phase_seconds={"search":0.,"source_task":0.}
        self.tasks=[]
        self.planner_counters={"evaluated_candidates":0,"unavailable_candidates":0,
                               "accepted_refinements":0,"direct_clear_tasks":0}
        self._started=time.perf_counter()

    def _act(self, kind, point, channel, phase):
        self.guard()
        point=tuple(map(float,point))
        if len(self.actions)>=self.config["max_valid_actions"]:
            raise RuntimeError("The action budget was exhausted")
        if self.virtual_time>=self.config["max_virtual_seconds"]:
            raise RuntimeError("The virtual-time budget was exhausted")
        before=self.position
        before_channel=self.current_channel
        response=(self.measure_callback if kind=="measure" else self.clear_callback)(point,channel)
        result=response["result"]
        expected=math.dist(before,point)/5
        if kind=="measure":
            expected+=5+int(channel!=before_channel)
        else:
            expected+=5 if result=="success" else 3
        actual=float(response["cost_s"])
        if not math.isclose(actual,expected,rel_tol=1e-10,abs_tol=1e-6):
            raise RuntimeError("Environment/controller cost mismatch")
        self.position=point
        if kind=="measure": self.current_channel=channel
        self.virtual_time+=actual
        self.phase_seconds[phase]+=actual
        self.actions.append({"action_index":len(self.actions)+1,"action":kind,"phase":phase,
                             "position":point,"channel":channel,"result":result,
                             "bearing":response.get("bearing"),"cost_s":actual,
                             "virtual_time_s":self.virtual_time,
                             "current_measure_channel":self.current_channel})
        return response

    def _accept_plan(self, plan, state):
        if plan.get("status")!="certified":
            return False
        route=plan["clear_points"]
        if not 1<=len(route)<=self.config["max_clear_points"]:
            return False
        if not math.isfinite(plan["worst_remaining_time_upper_s"]):
            return False
        if state.first_observation:
            (sx,sy),bearing=state.first_observation
            a=math.radians(bearing); u=(math.cos(a),math.sin(a)); v=(-u[1],u[0])
            h=1500*math.sin(math.radians(1.005))
            for cx,cy in route:
                t=(cx-sx)*u[0]+(cy-sy)*u[1]; w=(cx-sx)*v[0]+(cy-sy)*v[1]
                if not (-1e-5<=t<=1500+1e-5 and abs(w)<=h+1e-5):
                    return False
        return True

    def _initial_plan(self, state):
        if not state.first_observation:
            raise EvidenceError("Queued direction task lacks its first observation")
        plan=fallback_plan(state.first_observation,self.position)
        if not self._accept_plan(plan,state):
            raise EvidenceError("Initial fixed coverage plan failed certification")
        return plan

    def _cheap_plan(self, state, current):
        if not self.can_optimize():
            return current
        candidate=plan_direct_clear(state.vertices,self.position,
                                   first_observation=state.first_observation,
                                   max_clear_points=self.config["max_clear_points"],
                                   stop_requested=lambda: not self.can_optimize())
        if (self._accept_plan(candidate,state)
                and candidate["worst_remaining_time_upper_s"]<=current["worst_remaining_time_upper_s"]+1e-7):
            return candidate
        return current

    def _candidate_points(self, state):
        (sx,sy),angle=state.first_observation
        a=math.radians(angle); u=(math.cos(a),math.sin(a)); v=(-u[1],u[0])
        points=[]
        for forward,side in ((400,250),(700,400),(800,550)):
            for sign in (-1,1):
                points.append((sx+forward*u[0]+sign*side*v[0],
                               sy+forward*u[1]+sign*side*v[1]))
        center,r=mec(state.vertices)
        dist=math.dist(self.position,center)
        if dist>1e-8:
            w=((center[0]-self.position[0])/dist,(center[1]-self.position[1])/dist)
            normal=(-w[1],w[0])
            lateral=max(80.,min(250.,2*r))
            approach=max(100.,min(300.,2*r))
            for sign in (-1,1):
                points.append((center[0]-approach*w[0]+sign*lateral*normal[0],
                               center[1]-approach*w[1]+sign*lateral*normal[1]))
        used={tuple(round(z,7) for z in obs["position"]) for obs in state.observations}
        result=[]
        for point in points:
            point=project_to_disk(point,1800.)
            key=tuple(round(z,7) for z in point)
            if key not in used:
                result.append(point); used.add(key)
        return result[:self.config["max_measure_candidates"]]

    def _immediate_near(self, channel):
        start=self.virtual_time
        response=self._act("clear",self.position,channel,"source_task")
        self.clear_counts[channel]+=1
        self.states[channel].update_clear(self.position,response["result"])
        if response["result"]!="success":
            raise EvidenceError("Certified near clear failed")
        self.tasks.append({"channel":channel,"type":"near","cost_s":self.virtual_time-start,
                           "initial_commitment_s":5.,"refinement_count":0,"clear_count":1})

    def _process_source(self, channel):
        state=self.states[channel]
        start=self.virtual_time
        promise=self._initial_plan(state)
        initial=promise["worst_remaining_time_upper_s"]
        if initial>2246.4+1e-5:
            raise EvidenceError("Source initial budget violates the analytic upper bound")
        self.decisions.append({"kind":"source_start","channel":channel,"position":self.position,
                               "initial_commitment_s":initial})
        while state.status=="ACTIVE":
            self.guard()
            promise=self._cheap_plan(state,promise)
            current=promise["worst_remaining_time_upper_s"]
            if self.virtual_time-start+current>initial+1e-5:
                raise EvidenceError("Spent cost plus commitment increased")
            best=None
            candidates=[]
            if self.refinements[channel]<self.config["max_refinements"]:
                for point in self._candidate_points(state):
                    if not self.can_optimize():
                        break
                    self.planner_counters["evaluated_candidates"]+=1
                    evaluation=one_measure_then_clear(
                        state.vertices,self.position,point,state.first_observation,
                        self.current_channel,channel,
                        max_bins=self.config["max_angle_bins"],
                        bin_width_deg=self.config["angle_bin_width_deg"],
                        current_budget=current-self.config["acceptance_margin_seconds"],
                        max_clear_points=self.config["max_clear_points"],
                        stop_requested=lambda: not self.can_optimize())
                    if evaluation.get("status")!="certified":
                        self.planner_counters["unavailable_candidates"]+=1
                        candidates.append({"position":point,"status":"unavailable",
                                           "reason":evaluation.get("reason")})
                        continue
                    if not all(self._accept_plan(b["clear_plan"],state) for b in evaluation["branches"]):
                        raise EvidenceError("A feedback continuation violates the route domain/budget")
                    q=evaluation["one_measure_then_clear_time_upper_s"]
                    candidates.append({"position":point,"status":"certified","total_bound_s":q})
                    if q<current-self.config["acceptance_margin_seconds"] and (best is None or q<best["one_measure_then_clear_time_upper_s"]):
                        best=evaluation
            self.decisions.append({"kind":"refine_or_clear","channel":channel,"position":self.position,
                                   "current_radius_m":mec(state.vertices)[1],"direct_bound_s":current,
                                   "candidates":candidates,"chosen":"measure" if best else "clear"})
            if best is not None:
                before=current
                response=self._act("measure",best["candidate"],channel,"source_task")
                self.refinements[channel]+=1
                self.planner_counters["accepted_refinements"]+=1
                if response["result"]!="direction":
                    raise EvidenceError("Guaranteed-direction candidate returned other feedback")
                continuation=branch_for_reading(best,response["bearing"])
                state.update_measure(self.position,response["result"],response["bearing"])
                promise=reprice(continuation,self.position,allow_reverse=False)
                if response["cost_s"]+promise["worst_remaining_time_upper_s"]>before+1e-5:
                    raise EvidenceError("Realized measurement violates stored continuation budget")
                continue
            self.planner_counters["direct_clear_tasks"]+=1
            for point in promise["clear_points"]:
                response=self._act("clear",point,channel,"source_task")
                self.clear_counts[channel]+=1
                state.update_clear(self.position,response["result"])
                if self.clear_counts[channel]>108:
                    raise EvidenceError("Source clear count exceeded 108")
                if response["result"]=="success":
                    break
            if state.status!="CLEARED":
                raise EvidenceError("An entire certified clear route failed")
        elapsed=self.virtual_time-start
        if elapsed>initial+1e-5:
            raise EvidenceError("Completed source task exceeded its initial commitment")
        self.tasks.append({"channel":channel,"type":"direction","cost_s":elapsed,
                           "initial_commitment_s":initial,"refinement_count":self.refinements[channel],
                           "clear_count":self.clear_counts[channel]})

    def _search_candidates(self):
        result=[]
        unknown=[s for s in self.states.values() if s.status=="UNKNOWN"]
        for index,point in enumerate(STATIONS):
            self.guard()
            available=[]
            for state in unknown:
                if (index,state.channel) in self.ledger: continue
                key=(state.channel,len(state.observations),index)
                if key not in self.overlap_cache:
                    self.overlap_cache[key]=state.overlap_fraction(point)
                available.append((self.overlap_cache[key],state.channel))
            available.sort(key=lambda pair:(-pair[0],pair[1]!=self.current_channel,pair[1]))
            for length in sorted(set(min(n,len(available)) for n in (1,4,len(available)))):
                if length==0:continue
                subset=available[:length]
                channel=self.current_channel; switches=0
                for _,j in subset:
                    switches+=int(j!=channel); channel=j
                cost=math.dist(self.position,point)/5+5*length+switches
                score=self.config["unknown_weight"]*sum(g for g,_ in subset)/cost
                result.append({"type":"search","station":index,"position":point,
                               "channels":[j for _,j in subset],"score":score,"cost_s":cost})
        return result

    def run(self):
        while True:
            self.guard()
            discovered=sum(s.status in ("ACTIVE","CLEARED") for s in self.states.values())
            if discovered==16:
                for state in self.states.values():
                    if state.status=="UNKNOWN":
                        state.status="ABSENT"
            if all(s.status in ("CLEARED","ABSENT") for s in self.states.values()):
                break
            options=self._search_candidates()
            for j,state in self.states.items():
                if state.status!="ACTIVE":continue
                if j not in self.seed_plans:
                    self.seed_plans[j]=self._cheap_plan(state,self._initial_plan(state))
                plan=reprice(self.seed_plans[j],self.position)
                cost=plan["worst_remaining_time_upper_s"]
                options.append({"type":"source","channel":j,
                                "score":self.config["active_weight"]/cost,"cost_s":cost})
            if not options:
                raise EvidenceError("Unresolved channels remain but no legal task exists")
            best=max(options,key=lambda o:(o["score"],-o["cost_s"],
                         o["type"]=="source",-o.get("channel",o.get("station",0))))
            self.decisions.append({"kind":"global_choice","position":self.position,"chosen":best,
                                   "known_active_count":sum(s.status=="ACTIVE" for s in self.states.values()),
                                   "unknown_count":sum(s.status=="UNKNOWN" for s in self.states.values())})
            if best["type"]=="source":
                self._process_source(best["channel"])
                continue
            for j in best["channels"]:
                if sum(s.status in ("ACTIVE","CLEARED") for s in self.states.values())==16:break
                if self.states[j].status!="UNKNOWN":continue
                key=(best["station"],j)
                if key in self.ledger:raise EvidenceError("A station/channel task repeated")
                response=self._act("measure",best["position"],j,"search")
                self.ledger.add(key)
                state=self.states[j]
                state.update_measure(self.position,response["result"],response.get("bearing"))
                if response["result"]=="near": self._immediate_near(j)
                if state.status=="UNKNOWN" and all((k,j) in self.ledger for k in range(7)):
                    state.status="ABSENT"
            if self.virtual_time>179610.4+1e-5:
                raise EvidenceError("Documented worst-time bound exceeded")
        return {"status":"completed","virtual_time_s":self.virtual_time,
                "controller_wall_time_s":time.perf_counter()-self._started,
                "phase_seconds":self.phase_seconds,
                "controller_cleared_count":sum(s.status=="CLEARED" for s in self.states.values()),
                "states":{str(j):s.status for j,s in self.states.items()},
                "search_measurements":len(self.ledger),
                "refinement_measurements":sum(self.refinements.values()),
                "clear_calls":sum(self.clear_counts.values()),
                "action_count":len(self.actions),"tasks":self.tasks,
                "planner_counters":self.planner_counters,"config":self.config}

