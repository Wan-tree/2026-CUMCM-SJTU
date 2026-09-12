"""Performance policy experiments; every executed clearance has a full cover.

Route/scenario scores rank choices only. Completion rests on the retained
circle, a finite observation allowance, and certified whole-region covers.
No scene truth, source count, reception radius or error field is read here.
"""
from __future__ import annotations

import math
import time


def open_route(points, start, deadline=math.inf, scenarios=None):
    """Deterministic multistart nearest-neighbour and open-path 2-opt."""
    keys = sorted(points)
    if not keys:
        return [], 0.
    if scenarios is None:
        distance = {(i, j): math.dist(points[i], points[j]) for i in keys for j in keys}
        entry = {i: math.dist(start, points[i]) for i in keys}
    else:
        distance = {(i,j): (0. if i==j else sum(a*b*math.dist(p,q)
            for p,a in scenarios[i] for q,b in scenarios[j])) for i in keys for j in keys}
        entry = {i:sum(w*math.dist(start,p) for p,w in scenarios[i]) for i in keys}

    def length(route):
        return entry[route[0]] + sum(distance[a, b] for a, b in zip(route, route[1:]))

    best = None
    seeds = sorted(keys, key=lambda k: (entry[k], k))[:6]
    for first in seeds:
        pending = set(keys) - {first}
        route = [first]
        while pending:
            nxt = min(pending, key=lambda k: (distance[route[-1], k], k))
            route.append(nxt)
            pending.remove(nxt)
        for _ in range(12):
            improved = False
            for a in range(len(route) - 1):
                for b in range(a + 1, len(route)):
                    before = entry[route[a]] if a == 0 else distance[route[a - 1], route[a]]
                    after = entry[route[b]] if a == 0 else distance[route[a - 1], route[b]]
                    if b + 1 < len(route):
                        before += distance[route[b], route[b + 1]]
                        after += distance[route[a], route[b + 1]]
                    if after < before - 1e-8:
                        route[a:b + 1] = reversed(route[a:b + 1])
                        improved = True
                if time.monotonic() >= deadline:
                    break
            if not improved or time.monotonic() >= deadline:
                break
        candidate = (length(route), route)
        if best is None or candidate < best:
            best = candidate
        if time.monotonic() >= deadline:
            break
    return best[1], best[0]


class PerformanceMixin:
    """Optional enhancements; zero flags reproduce the retained v4 policy."""

    def __init__(self, *args, cover_points=0, active_measure=False, route_mode="legacy",
                 share_anywhere=False, station_radius=1200., active_gain=0.,
                 extended_measure=False, exit_aware=False, clear_outside=False,
                 terminal_cover_points=0, service_quantum=0, share_on_yield=True,
                 source_proxy="center", **kwargs):
        if source_proxy not in {'center', 'mean', 'expected'}:
            raise ValueError('Unknown source_proxy')
        if isinstance(service_quantum, bool) or not isinstance(service_quantum, int) or service_quantum < 0:
            raise ValueError('service_quantum must be a nonnegative integer')
        if not 0 <= cover_points <= 6:
            raise ValueError("cover_points must be between 0 and 6")
        if not 0 <= terminal_cover_points <= cover_points:
            raise ValueError("terminal_cover_points must not exceed executable cover_points")
        if route_mode not in {"legacy", "active", "joint"}:
            raise ValueError("Unknown route_mode")
        # These radii retain the seven-station geometric coverage proof.
        if not 1130. <= station_radius <= 1500.:
            raise ValueError("station_radius must retain seven-station coverage")
        super().__init__(*args, **kwargs)
        self.cover_points = int(cover_points)
        self.active_measure = bool(active_measure)
        self.route_mode, self.share_anywhere = route_mode, bool(share_anywhere)
        self.active_gain = float(active_gain)
        self.extended_measure, self.exit_aware = bool(extended_measure), bool(exit_aware)
        self.clear_outside, self._exit_hint = bool(clear_outside), None
        self.terminal_cover_points = int(terminal_cover_points)
        self.offaxis_counts = {}
        self.service_quantum = int(service_quantum)
        self.share_on_yield = bool(share_on_yield)
        self.source_proxy = source_proxy
        self._yielded_last = False
        self._segment_cost = {}
        self._route_node_cache = {}
        self.stations = [(0., 0.)] + [(station_radius * math.cos(k * math.pi / 3),
                                     station_radius * math.sin(k * math.pi / 3)) for k in range(6)]

    @property
    def performance_enabled(self):
        return self.use_shrink and bool(self.cover_points or self.active_measure)

    def remaining_request_bound(self):
        bound = super().remaining_request_bound()
        if self.use_shrink and self.cover_points > 1:
            cleared = sum(s.status == "CLEARED" for s in self.states.values())
            possible = min(16 - cleared, sum(s.status in {"ACTIVE", "UNKNOWN"}
                                            for s in self.states.values()))
            bound += max(0, possible) * (self.cover_points - 1)
        return bound

    def _select_active(self, active, deadline):
        if not self.use_shrink or self.route_mode == "legacy":
            return super()._select_active(active, deadline)
        points = {s.channel: self._routing_point(s, deadline) for s in active}
        route, length = self._open_route(points, self.client.position, deadline)
        chosen = route[0]
        self._exit_hint = points[route[1]] if len(route) > 1 else None
        return chosen, {"method": "open_path_multistart_2opt", "first": chosen,
                        "proxy_route": route, "proxy_movement_m": length,
                        "global_optimality_claim": False}, 1. / self._cost(chosen)

    def _select_work(self, active, unknown, deadline):
        if not self.use_shrink or self.route_mode != "joint":
            return super()._select_work(active, unknown, deadline)
        points = {("source", s.channel): self._routing_point(s,deadline) for s in active}
        for k, p in enumerate(self.stations):
            if any(k not in self.ledger[s.channel] for s in unknown):
                points["station", k] = p
        route, length = self._open_route(points, self.client.position, deadline)
        if not route:
            return None, None
        kind, index = route[0]
        self._exit_hint = points[route[1]] if len(route) > 1 else None
        record = {"method": "joint_open_path_2opt", "proxy_route": route,
                  "proxy_movement_m": length, "global_optimality_claim": False}
        if kind == "source":
            return None, (index, {"kind": "source_schedule", "first": index, **record})
        channels = [s.channel for s in unknown if index not in self.ledger[s.channel]]
        channels.sort(key=lambda j: (j != self.client.current_channel, j))
        cost = math.dist(self.client.position, self.stations[index]) / 5 + 6 * len(channels)
        return {"station": index, "position": self.stations[index], "channels": channels,
                "gain": 0., "score": 0., "virtual_cost_s": cost,
                "prefix_length": len(channels), **record}, None

    def _after_service(self):
        if self._yielded_last and not self.share_on_yield:
            self._yielded_last = False
            return
        if self.share_anywhere and self.stop_reason is None:
            self._after_scan_batch(self.client.position)

    def _routing_nodes(self, state, deadline):
        fallback = tuple(self.circles[state.channel]["center"])
        cached = self._route_node_cache.get(state.channel)
        if cached is not None and cached[0] is state.cells and cached[1] == fallback:
            return cached[2]
        from q3_route_scenarios import route_nodes
        nodes = route_nodes(state, fallback, deadline)
        self._route_node_cache[state.channel] = (state.cells, fallback, nodes)
        return nodes

    def _routing_point(self, state, deadline):
        if self.source_proxy == "center":
            return self.circles[state.channel]["center"]
        from q3_route_scenarios import mean
        return mean(self._routing_nodes(state,deadline))

    def _source_point(self, state):
        """Compatibility hook for responsibility-region joint scheduling."""
        return self._routing_point(state,self._deadline())

    def _open_route(self, points, start, deadline):
        scenarios = None
        if self.source_proxy == "expected":
            scenarios = {}
            for key,point in points.items():
                channel = key if isinstance(key,int) else key[1] if key[0]=="source" else None
                scenarios[key] = (self._routing_nodes(self.states[channel],deadline)
                                  if channel is not None else [(point,1.)])
        return open_route(points,start,deadline,scenarios)

    def _clear_route(self, channel, plan):
        from q3_controller import PlanningInvariantError
        from q3_clear_cover import verify_cover
        vertices = self.states[channel].vertices
        if not verify_cover(plan, vertices):
            raise PlanningInvariantError("Optical route does not certify the complete feasible region")
        self.decisions.append({"kind": "optical_cover", "channel": channel, "plan": plan})
        origin = self.client.virtual_time_s
        for point in plan["clear_points"]:
            if not self._check_action_window():
                return
            started = self.client.clock()
            response = self.client.action("/clear", point, channel)
            self.clear_attempts[channel] += 1
            self.states[channel].update_clear(point, response["clear_result"])
            self.budget.max_observed_execution_s = max(self.budget.max_observed_execution_s,
                                                       self.client.clock() - started)
            if self.states[channel].status == "CLEARED":
                if self.client.virtual_time_s - origin > plan["worst_remaining_time_upper_s"] + 1e-5:
                    raise PlanningInvariantError("Optical route exceeded its certified cost")
                return
        raise PlanningInvariantError("Every point of a certified optical cover failed")

    def _process_source(self, channel):
        if not self.performance_enabled:
            return super()._process_source(channel)
        from q3_controller import PlanningInvariantError
        from q3_shrink import CLEAR_RADIUS
        state = self.states[channel]
        origin = self.client.virtual_time_s
        segment_measures = 0
        self._yielded_last = False
        while state.status == "ACTIVE":
            if not self._check_action_window():
                return
            self._tighten_circle(channel, self._deadline())
            circle = self.circles[channel]
            if self.cover_points and time.monotonic() < (deadline := self._deadline()):
                from q3_clear_cover import plan_clear_cover
                hint = self._exit_hint if self.exit_aware else None
                plan = plan_clear_cover(state.vertices, self.client.position,
                                        max_points=self.cover_points, deadline=deadline,
                                        exit_hint=hint, allow_outside=self.clear_outside)
                circle_score = self._cost(channel) + (math.dist(circle["center"], hint) / 5 if hint else 0.)
                if plan and plan.get("route_with_exit_upper_s", plan["worst_remaining_time_upper_s"]) <= circle_score + 1e-8:
                    self._clear_route(channel, plan)
                    break
            if circle["radius"] <= CLEAR_RADIUS:
                # The retained executor also chooses the near side of the safe
                # clear disk. Its one-action guarantee remains applicable.
                super()._process_source(channel)
                break
            point = circle["center"]
            if self.active_measure and time.monotonic() < (deadline := self._deadline()):
                from q3_active_measure import choose_measure
                extra = ({"positive_positions": state.positive, "extended_candidates": True}
                         if self.extended_measure else {})
                if self.terminal_cover_points:
                    extra["terminal_cover_points"] = self.terminal_cover_points
                proposed = choose_measure(state.vertices, circle, self.client.position,
                                          self.client.current_channel, channel,
                                          self.max_refinements - self.refinements.get(channel, 0),
                                          deadline=deadline,
                                          observed_positions=[row["position"] for row in state.observations], **extra)
                if (proposed and proposed.get("certified_reception") and
                        proposed.get("estimated_improvement", 0.) >= self.active_gain):
                    point = proposed["point"]
                    if math.dist(point, circle["center"]) > 1e-6:
                        self.offaxis_counts[channel] = self.offaxis_counts.get(channel, 0) + 1
                    self.decisions.append({**proposed, "kind": "active_measure_choice", "channel": channel,
                                           "candidate_kind": proposed.get("kind"),
                                           "certificate_circle": dict(circle),
                                           "source_hull": state.vertices,
                                           "observation_count": len(state.observations),
                                           "start_position": list(self.client.position),
                                           "start_channel": self.client.current_channel,
                                           "measurements_used": self.refinements[channel]})
            response = self._measure(channel, point)
            if response is None:
                return
            if response["measure_result"] == "no_signal":
                raise PlanningInvariantError("Certified reception point returned no_signal")
            segment_measures += 1
            if (self.service_quantum > 0 and segment_measures >= self.service_quantum
                    and state.status == "ACTIVE" and self.circles[channel]["radius"] > CLEAR_RADIUS):
                self._yielded_last = True
                self._segment_cost[channel] = self._segment_cost.get(channel,0.) + self.client.virtual_time_s - origin
                self.decisions.append({"kind":"service_yield", "channel":channel,
                    "segment_time_s":self.client.virtual_time_s-origin,
                    "extra_measurements":self.refinements[channel],
                    "share_on_yield":self.share_on_yield})
                return
        if state.status != "CLEARED":
            return
        if (self.decisions and self.decisions[-1].get("kind") == "source_completed"
                and self.decisions[-1].get("channel") == channel):
            self.decisions.pop()
        self.decisions.append({"kind": "source_completed", "channel": channel,
                               "method": "performance_hybrid", "actual_time_s": self._segment_cost.pop(channel,0.) + self.client.virtual_time_s - origin,
                               "extra_measurements": self.refinements[channel],
                               "shared_measurements": self.shared_counts.get(channel, 0),
                               "offaxis_measurements": self.offaxis_counts.get(channel, 0),
                               "clear_attempts": self.clear_attempts[channel]})
