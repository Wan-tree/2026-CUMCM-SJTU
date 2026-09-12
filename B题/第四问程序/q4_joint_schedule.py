"""Q4 v7 interleaved search / service scheduling from public state only.

Mode full inserts whole source services among the remaining discovery stations.
Mode pair suspends after a COMPLETE certified pair and retains each source's
certificate and cumulative budget. Neither ordinary negatives nor scoring
geometry are certificates. No client internals or fixture data are accessed.
"""
from __future__ import annotations
import math
from q4_v5_base import Q4Controller as BaseController, EvidenceError, nearest_certified_clear
from q4_geometry import stations
from q4_route import optimize_remaining_station_order, station_route_length
from q4_shrink import ShrinkCertificate


class JointController(BaseController):
    def __init__(self, client, *, max_refinements=12, per_plan_s=.05,
                 joint_mode="pair", joint_passes=3, source_bias_s=0.0,
                 optical_max_points=3, optical_margin_s=1.0,
                 optical_score="mean", optical_exit=True):
        super().__init__(client, max_refinements=max_refinements, per_plan_s=per_plan_s)
        if joint_mode not in {"full", "pair", "pair_batch"}: raise ValueError("invalid joint mode")
        if type(joint_passes) is not int or not 0 <= joint_passes <= 8: raise ValueError("invalid passes")
        if not math.isfinite(source_bias_s) or not 0 <= source_bias_s <= 500: raise ValueError("invalid bias")
        self.joint_mode, self.joint_passes, self.source_bias_s = joint_mode, joint_passes, source_bias_s
        self._jobs = {}
        self._extra_counts = {j:0 for j in range(1,21)}
        if type(optical_max_points) is not int or not 0 <= optical_max_points <= 6:
            raise ValueError("optical_max_points must be an integer in [0,6]")
        if not math.isfinite(optical_margin_s) or optical_margin_s < 0:
            raise ValueError("optical_margin_s must be finite and nonnegative")
        if optical_score not in {"worst", "mean"}:
            raise ValueError("invalid optical cost score")
        if type(optical_exit) is not bool:
            raise ValueError("optical_exit must be boolean")
        self.optical_max_points = optical_max_points
        self.optical_margin_s = optical_margin_s
        self.optical_score, self.optical_exit = optical_score, optical_exit
        self._optical_exit_hint = None

    def _try_optical_cover(self, state, radius, rf_choice):
        """Finish a certified small cover atomically; samples only rank costs."""
        if (self.optical_max_points < 2 or radius > 20*self.optical_max_points
                or rf_choice.get("hypothesis_count", 0) == 0):
            return False
        from q4_clear_cover import plan_clear_cover, verify_cover
        hint = self._optical_exit_hint if self.optical_exit else None
        plan = plan_clear_cover(state.polygon, self.client.position,
                                max_points=self.optical_max_points, exit_hint=hint)
        if plan is None:
            return False
        verify_cover(plan, state.polygon)
        hypotheses = state.joint_hypotheses(max_positions=10)
        if len(hypotheses) > 24:
            hypotheses = [hypotheses[round(k*(len(hypotheses)-1)/23)] for k in range(24)]
        if not hypotheses:
            return False
        forecast = []
        for hypothesis in hypotheses:
            source = hypothesis["position"]
            cost, previous = 0., self.client.position
            for point in plan["clear_points"]:
                cost += math.dist(previous, point)/5.
                previous = point
                if math.dist(point, source) <= 20.:
                    cost += 5.
                    if hint is not None:
                        cost += math.dist(point, hint)/5.
                    forecast.append(cost)
                    break
                cost += 3.
            else:
                raise EvidenceError("A public hypothesis escaped the certified optical cover")
        optical_cost = (sum(forecast)/len(forecast) if self.optical_score == "mean"
                        else plan.get("route_with_exit_upper_s", plan["worst_remaining_time_upper_s"]))
        rf_cost = rf_choice["score"] + float(self.client.current_channel != state.channel)
        if hint is not None:
            rf_cost += sum(math.dist(h["position"], hint)/5. for h in hypotheses)/len(hypotheses)
        accepted = optical_cost + self.optical_margin_s < rf_cost
        self.decisions.append({"kind":"optical_cover_choice" if accepted else "optical_cover_rejected",
                               "channel":state.channel, "plan":plan,
                               "optical_cost_s":optical_cost, "rf_cost_s":rf_cost,
                               "optical_mean_s":sum(forecast)/len(forecast),
                               "score_mode":self.optical_score, "radius_m":radius,
                               "cost_scope":"public_history_forecast_not_pointwise_dominance"})
        if not accepted:
            return False
        # A failed individual disk is expected. The entire committed route
        # must succeed because every possible position has a certified disk.
        for index, point in enumerate(plan["clear_points"]):
            if math.hypot(*point) > 3000:
                raise EvidenceError("Optical cover exceeds the planning domain")
            if self._clear(state, point, {"type":"optical_cover", "plan":plan,
                                         "clear_index":index}, guaranteed=False):
                return True
        raise EvidenceError("Every disk of a complete optical cover failed")

    def _job(self, state):
        if state.channel not in self._jobs:
            self._jobs[state.channel] = ShrinkCertificate(*state.first_direction)
        cert = self._jobs[state.channel]
        cert.tighten_distance(state.range_bound(cert.anchor))
        return cert

    def _clear_model(self, state, cert):
        sc, sr = cert.circle()
        pc, pr = state.circle() if self.per_plan_s > 0 else (sc, sr)
        return (sc, sr, True) if sr <= pr else (pc, pr, False)

    def _entry_model(self, state):
        cert = self._job(state)
        center, radius, sector = self._clear_model(state, cert)
        if radius <= 20-1e-6:
            return {"entries":(center,), "exit":center, "rf":False, "fixed_s":5.0}
        estimate = self._entry_centroid(state.polygon, center)
        rounds = max(1, min(6-cert.rounds, math.ceil(math.log(max(radius,20.000001)/20)/math.log(2))))
        return {"entries":tuple(cert.probe_points()), "exit":estimate, "rf":True, "fixed_s":5.0*rounds+5.0}

    def _service_step(self, state):
        """One certified clear or one complete feedback pair; never half a pair."""
        if self.max_refinements != 12:
            return super()._service(state)
        cert = self._job(state)
        center, radius, use_sector = self._clear_model(state, cert)
        if radius <= 20-1e-6 and math.hypot(*center) <= 3000:
            center, radius = nearest_certified_clear(self.client.position,center,radius,state.polygon,sector=use_sector)
            self._clear(state,center,{"type":"sector_circle" if use_sector else "enclosing_polygon", "radius_bound_m":radius,"sector":cert.snapshot(),"vertices":state.polygon})
            return
        if cert.rounds >= 6 or self.refinements[state.channel]-self._extra_counts[state.channel]+2 > 12:
            raise EvidenceError("Persistent paired budget exhausted without clear certificate")
        if self.per_plan_s > 0:
            from q4_probe_planner import choose_pair
            choice=choose_pair(state,cert,self.client.position,6-cert.rounds)
            from q4_single_voi import choose_single
            extra=choose_single(state,cert,self.client.position,self._extra_counts[state.channel])
            if extra is not None:
                self._extra_counts[state.channel]+=1
                before_extra_polygon=list(state.polygon)
                before_extra_position=tuple(self.client.position)
                outcome=self._measure(state,extra['point'])
                self.decisions.append({"kind":"optional_single_measure","channel":state.channel,
                                       "outcome":outcome,"measure_index":len(self.measure_log)-1,
                                       "before_polygon":before_extra_polygon,"after_polygon":list(state.polygon),
                                       "before_position":before_extra_position,**extra})
                if outcome=="near": return
                cert.tighten_distance(state.range_bound(cert.anchor))
                center,radius,use_sector=self._clear_model(state,cert)
                if radius<=20-1e-6:
                    center,radius=nearest_certified_clear(self.client.position,center,radius,state.polygon,sector=use_sector)
                    self._clear(state,center,{"type":"sector_circle" if use_sector else "enclosing_polygon", "radius_bound_m":radius,"sector":cert.snapshot(),"vertices":state.polygon})
                    return
                choice=choose_pair(state,cert,self.client.position,6-cert.rounds)
            self.decisions.append({"kind":"adaptive_pair_choice","channel":state.channel,"remaining_rounds":6-cert.rounds,**choice})
            if self._try_optical_cover(state, radius, choice):
                return
        before=cert.snapshot()
        points=sorted(cert.probe_points(),key=lambda p:math.dist(self.client.position,p)); outcomes=[]
        for point in points:
            probe_range=state.range_bound(point)
            outcome=self._measure(state,point); outcomes.append(outcome)
            if outcome=="near": return
            if outcome=="direction":
                cert.positive(point,self.measure_log[-1]["bearing"])
                cert.tighten_distance(probe_range)
                break
        if outcomes==["no_signal","no_signal"]: cert.both_negative()
        state.restrict_range(cert.anchor,cert.distance)
        self.decisions.append({"kind":"paired_shrink","channel":state.channel,"round":cert.rounds,"before":before,"probes":points[:len(outcomes)],"outcomes":outcomes,"after":cert.snapshot(),"persistent":True,"cumulative_refinements":self.refinements[state.channel]})

    def _joint_order(self, active, remaining):
        """Directed route for every known source and all required future stations.

        A source node includes an entry, a public position estimate, and a full
        service proxy. Pair mode executes only its first bounded feedback step,
        then rebuilds this full-completion proxy using the actual observation.
        """
        canonical=stations(); sourcekeys=[("source",s.channel) for s in active]
        stationkeys=[("station",j) for j in remaining]
        model={key:self._entry_model(self.states[key[1]]) for key in sourcekeys}
        for key in stationkeys:
            p=canonical[key[1]]
            model[key]={"entries":(p,),"exit":p,"rf":False,"fixed_s":0.0}
        keys=sourcekeys+stationkeys
        if not keys: return [],0.0
        exits={key:model[key]["exit"] for key in keys}; exits[None]=self.client.position
        edge={}
        for before,point in exits.items():
            for after,item in model.items():
                entry=min(item["entries"],key=lambda p:math.dist(point,p))
                edge[before,after]=(math.dist(point,entry)+math.dist(entry,item["exit"]))/5.0+item["fixed_s"]
        def score(order):
            return math.fsum(edge[a,b] for a,b in zip([None]+order,order))
        route=list(stationkeys)
        for key in sorted(sourcekeys,key=lambda k:(edge[None,k],k)):
            route=min((route[:i]+[key]+route[i:] for i in range(len(route)+1)),key=lambda r:(score(r),tuple(r)))
        # A full-service-first route remains in the objective comparison.
        src=[]; todo=set(sourcekeys); previous=None
        while todo:
            item=min(todo,key=lambda k:(edge[previous,k],k)); src.append(item); todo.remove(item); previous=item
        candidates=[route,src+stationkeys]
        route=min(candidates,key=lambda r:(score(r),tuple(r)))
        for _ in range(self.joint_passes):
            best,bestcost=route,score(route)
            for left in range(len(route)-1):
                for right in range(left+1,len(route)):
                    proposal=route[:left]+route[left:right+1][::-1]+route[right+1:]
                    cost=score(proposal)
                    if cost < bestcost-1e-8: best,bestcost=proposal,cost
            if best is route: break
            route=best
        if self.source_bias_s and route[0][0]=="station" and sourcekeys:
            source=min(sourcekeys,key=lambda k:edge[None,k])
            proposal=[source]+[k for k in route if k!=source]
            if score(proposal)<=score(route)+self.source_bias_s: route=proposal
        return route,score(route)

    def run(self):
        if self.client.action("/enter").get("accepted") is not True: raise EvidenceError("Enter rejected")
        remaining=tuple(self.station_order); visited=[]; canonical=stations(); decisions=0
        while True:
            self._apply_count_bound()
            active=[s for s in self.states.values() if s.status=="ACTIVE"]
            unknown=[s for s in self.states.values() if s.status=="UNKNOWN"]
            if not active and not unknown: break
            if decisions>=25+16*7: raise EvidenceError("Joint task progress budget exhausted")
            remaining=optimize_remaining_station_order(self.client.position,remaining)
            needed=remaining if unknown else ()
            if self.joint_mode=="pair_batch" and active:
                route,cost=self._joint_order(active,())
            else:
                route,cost=self._joint_order(active,needed)
            if not route: raise EvidenceError("Unresolved ledger has no remaining task")
            kind,index=route[0]; decisions+=1
            self.decisions.append({"kind":"joint_task_choice","mode":self.joint_mode,"task":(kind,index),"route":route,"estimated_virtual_s":cost,"active_channels":[s.channel for s in active],"remaining_stations":remaining,"persistent_rounds":{j:c.rounds for j,c in self._jobs.items()}})
            if kind=="station":
                remaining=tuple(j for j in remaining if j!=index); visited.append(index)
                unknown.sort(key=lambda s:(s.channel!=self.client.current_channel,s.channel))
                for state in unknown:
                    self._apply_count_bound()
                    if state.status!="UNKNOWN": continue
                    self._measure(state,canonical[index],station_index=index)
                    if state.status=="ABSENT": self.absence_reasons[state.channel]="21_station_no_signal_certificate"
            else:
                state=self.states[index]
                self._optical_exit_hint = None
                if self.optical_exit and len(route) > 1:
                    next_kind, next_index = route[1]
                    if next_kind == "station":
                        self._optical_exit_hint = canonical[next_index]
                    else:
                        entry_model = self._entry_model(self.states[next_index])
                        self._optical_exit_hint = min(entry_model["entries"],
                            key=lambda p:math.dist(self.client.position,p))
                if self.joint_mode=="full": super()._service(state)
                else: self._service_step(state)
        self.station_order=tuple(visited)+tuple(remaining); self.route=[canonical[j] for j in self.station_order]
        cleared=sum(s.status=="CLEARED" for s in self.states.values())
        if not 10<=cleared<=16 or not all(s.status in {"CLEARED","ABSENT"} for s in self.states.values()): raise EvidenceError("Invalid final completion ledger")
        if any(n-self._extra_counts[j]>self.max_refinements or self._extra_counts[j]>3 for j,n in self.refinements.items()): raise EvidenceError("Cumulative source budget exceeded")
        result={"algorithm":"Q4-v7","joint_mode":self.joint_mode,"stop_reason":"all_channels_resolved","cleared_count":cleared,"station_order":list(self.station_order),"station_route_length_m":station_route_length(self.station_order),"measure_count":len(self.measure_log),"clear_count":len(self.clear_log),"extra_measurements":sum(self.refinements.values()),"fallback_sources":sorted(self.fallback_sources),"absence_reasons":self.absence_reasons,"states":{str(j):s.status for j,s in self.states.items()},"joint_task_count":decisions}
        if self.client.action("/exit").get("accepted") is not True: raise EvidenceError("Exit unconfirmed")
        return result
