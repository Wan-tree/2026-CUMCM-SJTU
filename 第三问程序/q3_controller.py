"""第三问控制器；协议客户端见 q3_client.py，启动入口为 run_q3.py。

保留 v4 的圆心收缩保证，Q3Controller 接入可选的 v5 性能策略。
本模块导入不连接模拟器。
"""
from __future__ import annotations
import math
import time

from q3_client import ProtocolError, UncertainTransportError
from q3_cost_to_clear import (MEC, fixed_initial_plan, one_measure_then_clear,
                              plan_direct_clear, reprice_plan)
from q3_state import ChannelState

STATIONS = [(0.0, 0.0)] + [(1200 * math.cos(k * math.pi / 3),
                            1200 * math.sin(k * math.pi / 3)) for k in range(6)]


class PlanningInvariantError(RuntimeError):
    pass


class RealTimeBudget:
    """Reserve execution time for the entire remaining mission before planning.

    Network latency has no deterministic finite bound. This is a conservative
    empirical reserve, not a claim of guaranteed completion under network loss.
    """

    def __init__(self, client, *, per_plan_s=0.35, per_request_floor_s=0.025,
                 latency_multiplier=4., exit_margin_s=2.):
        self.client = client
        self.per_plan_s = per_plan_s
        self.per_request_floor_s = per_request_floor_s
        self.latency_multiplier = latency_multiplier
        self.exit_margin_s = exit_margin_s
        self.max_observed_execution_s = 0.

    def request_allowance(self):
        return max(self.per_request_floor_s, self.latency_multiplier * self.client.max_observed_call_s,
                   2 * self.max_observed_execution_s)

    def reserve(self, remaining_requests):
        return (remaining_requests + 1) * self.request_allowance() + self.exit_margin_s

    def plan_deadline(self, remaining_requests):
        now = self.client.clock()
        spare = self.client.real_deadline - now - self.reserve(remaining_requests)
        return now + max(0., min(self.per_plan_s, spare))

    def can_send_action(self):
        return self.client.real_deadline - self.client.clock() > self.exit_margin_s + self.request_allowance()


def _route_cost(route, position):
    return (math.dist(position, route[0]) + sum(math.dist(a, b) for a, b in zip(route, route[1:]))) / 5 + 3 * (len(route) - 1) + 5


def _near_plan(position):
    return {"status": "certified", "method": "observed_near",
            "clear_points": [tuple(position)], "clear_count_upper": 1,
            "worst_remaining_time_upper_s": 5., "entry_distance_m": 0.,
            "between_distance_m": 0., "movement_time_s": 0., "operation_time_upper_s": 5.,
            "coverage_certificate": {"kind": "observed_near", "radius_m": 5., "center": tuple(position)}}


def scan_batch_candidates(stations, unknown, ledger, position, current_channel,
                          *, deadline=math.inf, clock=time.monotonic):
    """All prefix lengths, current-channel-first, gain from feasible-area overlap.

    ``g`` is a spatial ranking heuristic, not a probability of source existence.
    At equal gain prefer the current tuner, since that avoids its first switch.
    """
    candidates = []
    for station_index, point in enumerate(stations):
        if clock() >= deadline:
            break
        items = []
        for state in unknown:
            if station_index in ledger[state.channel]:
                continue
            if clock() >= deadline:
                break
            items.append((state.channel, state.overlap_fraction(point, 1000.)))
        orderings = [sorted(items, key=lambda item: (-item[1], item[0])),
                     sorted(items, key=lambda item: (item[0] != current_channel, -item[1], item[0]))]
        seen = set()
        for ordering_name, ordered in zip(("gain_first", "current_first"), orderings):
            gain, switching, tuner = 0., 0, current_channel
            for length, (channel, overlap) in enumerate(ordered, 1):
                gain += overlap
                switching += int(tuner != channel)
                tuner = channel
                cost = math.dist(position, point) / 5 + 5 * length + switching
                channels = tuple(item[0] for item in ordered[:length])
                if channels in seen:
                    continue
                seen.add(channels)
                candidates.append({"station": station_index, "position": point,
                                   "channels": list(channels), "ordering": ordering_name,
                                   "gain": gain, "virtual_cost_s": cost,
                                   "score": gain / cost, "prefix_length": length})
    return candidates


def choose_source(plans, position, *, pool_size=4, deadline=math.inf, clock=time.monotonic):
    """Bounded two-task lookahead plus an explicit heuristic remaining tail.

    Every possible successful clear endpoint of task one is considered; the
    worst of their continuation estimates is used. Task-two and later route
    ends are a heuristic for ranking only. No scheduling score certifies a
    globally optimal order or an adaptive mission-wide bound.
    """
    costs = {channel: _route_cost(plan["clear_points"], position) for channel, plan in plans.items()}
    shortlist = sorted(plans, key=lambda channel: (costs[channel], channel))[:pool_size]
    if len(shortlist) < 2:
        return shortlist[0], {"method": "single_active", "ranking_cost_s": costs[shortlist[0]]}
    best = None
    for first in shortlist:
        for second in shortlist:
            if first == second:
                continue
            if clock() >= deadline:
                return (best[1], best[2]) if best else (shortlist[0], {"method": "deadline_greedy_fallback", "ranking_cost_s": costs[shortlist[0]]})
            route = plans[first]["clear_points"]
            travelled, previous, worst = 0., position, 0.
            for index, endpoint in enumerate(route):
                if clock() >= deadline:
                    return (best[1], best[2]) if best else (shortlist[0], {"method": "deadline_greedy_fallback", "ranking_cost_s": costs[shortlist[0]]})
                travelled += math.dist(previous, endpoint) / 5
                previous = endpoint
                subtotal = travelled + 3 * index + 5 + _route_cost(plans[second]["clear_points"], endpoint)
                tail_position = plans[second]["clear_points"][-1]
                remaining = set(plans) - {first, second}
                # Cheap tail makes the three-single-point counterexample
                # visible; exact DP/TSP is deliberately outside this policy.
                while remaining:
                    following = min(remaining, key=lambda c: (_route_cost(plans[c]["clear_points"], tail_position), c))
                    subtotal += _route_cost(plans[following]["clear_points"], tail_position)
                    tail_position = plans[following]["clear_points"][-1]
                    remaining.remove(following)
                worst = max(worst, subtotal)
            record = {"method": "two_task_all_first_success_endpoints_with_greedy_tail",
                      "first": first, "second": second, "ranking_cost_s": worst,
                      "first_endpoint_count": len(route), "global_optimality_claim": False}
            key = (worst, costs[first], first, second)
            if best is None or key < best[0]:
                best = (key, first, record)
    return best[1], best[2]


def choose_feedback_branch(action, result, bearing=None):
    possible = []
    for branch in action["branches"]:
        branch_result = branch.get("measure_result", branch.get("result", "direction"))
        if branch_result != result:
            continue
        if result == "near":
            possible.append(branch)
        elif result == "direction":
            interval = branch.get("bearing_bin_deg", branch.get("readout_bin_deg"))
            if interval is None:
                continue
            low, high = interval
            center = (low + high) / 2
            unwrapped = bearing + 360 * round((center - bearing) / 360)
            if low - 1e-8 <= unwrapped <= high + 1e-8:
                possible.append(branch)
    if not possible:
        raise PlanningInvariantError("Actual feedback is absent from the pre-certified branches.")
    return min(possible, key=lambda b: b["clear_plan"]["worst_remaining_time_upper_s"])["clear_plan"]


class _RouteController:
    """Twenty channel ledgers, finite coverage fallback and bounded refinements."""

    def __init__(self, client, *, state_factory=ChannelState, per_plan_s=.35,
                 enable_refinements=True, max_refinements=8, max_clear_points=108):
        if not 0 <= max_refinements <= 16 or not 1 <= max_clear_points <= 108:
            raise ValueError("Policy bounds require refinements <= 16 and clears <= 108.")
        self.client = client
        self.stations = STATIONS
        self.states = {channel: state_factory(channel) for channel in range(1, 21)}
        self.ledger = {channel: set() for channel in self.states}
        self.stored_plans, self.refinements, self.clear_attempts = {}, {}, {}
        self.budget = RealTimeBudget(client, per_plan_s=per_plan_s)
        self.enable_refinements, self.max_refinements = enable_refinements, max_refinements
        self.max_clear_points = max_clear_points
        self.decisions, self.absence_reasons = [], {}
        self.stop_reason = None

    def remaining_request_bound(self):
        unknown = [s for s in self.states.values() if s.status == "UNKNOWN"]
        active = [s for s in self.states.values() if s.status == "ACTIVE"]
        cleared = sum(s.status == "CLEARED" for s in self.states.values())
        search = sum(7 - len(self.ledger[s.channel]) for s in unknown)
        undiscovered = min(len(unknown), max(0, 16 - cleared - len(active)))
        # A cheaper refinement can still select a route with MORE clear
        # points. Reserve the full remaining cap until the route is locked.
        active_requests = sum(108 - self.clear_attempts.get(s.channel, 0) +
                              self.max_refinements - self.refinements.get(s.channel, 0) for s in active)
        return search + active_requests + undiscovered * (108 + self.max_refinements)

    def _deadline(self):
        # Geometry uses time.monotonic; production clock is the same. Test
        # clocks are used only for budget checks with optimisation disabled.
        deadline = self.budget.plan_deadline(self.remaining_request_bound())
        return time.monotonic() + max(0., deadline - self.client.clock())

    def _check_action_window(self):
        if not self.budget.can_send_action():
            self.stop_reason = "insufficient_real_time_for_another_action"
            return False
        return True

    def _measure(self, channel, position, station_index=None):
        if not self._check_action_window():
            return None
        execution_started = self.client.clock()
        response = self.client.action("/measure", position, channel)
        state = self.states[channel]
        was_unknown = state.status == "UNKNOWN"
        result = response["measure_result"]
        state.update_measure(position, result, response.get("svd_deg"))
        if state.status == "ABSENT":
            self.absence_reasons[channel] = "conservative_feasible_cells_proved_empty"
        if station_index is not None:
            self.ledger[channel].add(station_index)
        if was_unknown and state.status == "ACTIVE":
            if result == "near":
                plan = _near_plan(position)
            else:
                plan = fixed_initial_plan(position, response["svd_deg"], position)
            if plan["status"] != "certified" or len(plan["clear_points"]) > 108:
                raise PlanningInvariantError("First observation has no certified fallback.")
            self.stored_plans[channel] = plan
            self.refinements[channel], self.clear_attempts[channel] = 0, 0
        self._resolve_absences()
        self.budget.max_observed_execution_s = max(self.budget.max_observed_execution_s, self.client.clock() - execution_started)
        return response

    def _resolve_absences(self):
        confirmed = sum(s.status in {"ACTIVE", "CLEARED"} for s in self.states.values())
        if confirmed > 16:
            raise PlanningInvariantError("Observed source count violates Q3's maximum of 16.")
        for state in self.states.values():
            if state.status == "UNKNOWN" and (confirmed == 16 or len(self.ledger[state.channel]) == 7):
                state.status = "ABSENT"
                self.absence_reasons[state.channel] = "sixteen_sources_confirmed" if confirmed == 16 else "seven_covering_stations_all_negative"

    def _improve_direct(self, state, incumbent, deadline):
        if time.monotonic() >= deadline:
            return incumbent
        attempt = plan_direct_clear(state.vertices, self.client.position, max_clear_points=self.max_clear_points,
                                    cells=state.cells, deadline=deadline)
        if attempt["status"] == "certified" and attempt["worst_remaining_time_upper_s"] < incumbent["worst_remaining_time_upper_s"]:
            return attempt
        return incumbent

    def _measure_candidates(self, state):
        center = MEC(state.vertices)[0]
        observation = state.first_observation
        angle = math.radians(observation[1]) if observation else 0.
        normal = (-math.sin(angle), math.cos(angle))
        points = [center, self.client.position]
        for distance in (200., -200., 400., -400.):
            points.append((center[0] + distance * normal[0], center[1] + distance * normal[1]))
        points = points[2:4] + points[:2] + points[4:]
        seen = set()
        for point in points:
            norm = math.hypot(*point)
            projected = tuple(v * min(1., 1800. / norm) for v in point) if norm else (0., 0.)
            key = tuple(round(v, 9) for v in projected)
            already_measured = any(math.dist(projected, row["position"]) < 1e-7 for row in state.observations)
            if key not in seen and not already_measured:
                seen.add(key)
                yield projected

    def _process_source(self, channel):
        state = self.states[channel]
        route = reprice_plan(self.stored_plans[channel], self.client.position)
        commitment = route["worst_remaining_time_upper_s"]
        origin_virtual = self.client.virtual_time_s
        original_commitment = commitment
        source_action_count = 0
        while state.status == "ACTIVE":
            if (state.near_position is not None and len(route["clear_points"]) == 1
                    and math.dist(self.client.position, state.near_position) <= 1e-7
                    and math.dist(route["clear_points"][0], self.client.position) <= 1e-7):
                # Already at a location certified <=5 m from the source.
                # Five seconds is the minimum possible remaining clear cost.
                break
            deadline = self._deadline()
            now = time.monotonic()
            direct_deadline = now + (deadline - now) * .3 if self.enable_refinements else deadline
            route = self._improve_direct(state, route, direct_deadline)
            commitment = min(commitment, route["worst_remaining_time_upper_s"])
            self.stored_plans[channel] = route
            best_action = None
            if self.enable_refinements and self.refinements[channel] < self.max_refinements and time.monotonic() < deadline:
                constraints = state.bounding_constraints()
                candidates = list(self._measure_candidates(state))
                for index, candidate in enumerate(candidates):
                    if time.monotonic() >= deadline:
                        break
                    candidate_deadline = time.monotonic() + (deadline - time.monotonic()) / (len(candidates) - index)
                    action = one_measure_then_clear(constraints, self.client.position, candidate,
                        max_clear_points=self.max_clear_points,
                        switch_channel=self.client.current_channel != channel,
                        angle_bin_width_deg=15., refinement_levels=1, deadline=candidate_deadline,
                        cells=state.cells, parent_plan=route)
                    if action["status"] == "certified" and action["one_measure_then_clear_time_upper_s"] < commitment - 1e-7:
                        if best_action is None or action["one_measure_then_clear_time_upper_s"] < best_action["one_measure_then_clear_time_upper_s"]:
                            best_action = action
            if best_action is None:
                break
            before = self.client.virtual_time_s
            response = self._measure(channel, best_action["candidate"])
            if response is None:
                return
            self.refinements[channel] += 1
            source_action_count += 1
            realized_cost = self.client.virtual_time_s - before
            commitment -= realized_cost
            route = choose_feedback_branch(best_action, response["measure_result"], response.get("svd_deg"))
            route = reprice_plan(route, self.client.position)
            # The official server accumulates integer microseconds. Allow
            # at most one microsecond per executed action, plus float error.
            if route["worst_remaining_time_upper_s"] > commitment + 2e-6 + source_action_count * 1e-6:
                raise PlanningInvariantError("Realized branch violates the saved decreasing commitment.")
            self.stored_plans[channel] = route
            self.decisions.append({"kind": "accepted_refinement", "channel": channel,
                                   "remaining_commitment_s": commitment, "actual_measure_cost_s": realized_cost})
        if len(route["clear_points"]) > 108:
            raise PlanningInvariantError("Clear route exceeds the source action cap.")
        # From here onwards the route is immutable: no more measurement or
        # other source can interrupt a possibly partly traversed cover.
        pending = list(route["clear_points"])
        while pending and state.status == "ACTIVE":
            if not self._check_action_window():
                return
            position = pending.pop(0)
            before = self.client.virtual_time_s
            execution_started = self.client.clock()
            response = self.client.action("/clear", position, channel)
            source_action_count += 1
            self.clear_attempts[channel] += 1
            state.update_clear(position, response["clear_result"])
            self.budget.max_observed_execution_s = max(self.budget.max_observed_execution_s, self.client.clock() - execution_started)
            commitment -= self.client.virtual_time_s - before
            if pending and state.status == "ACTIVE":
                if _route_cost(pending, position) > commitment + 2e-5 + source_action_count * 1e-6:
                    raise PlanningInvariantError("Failed clear violated its saved suffix budget.")
                self.stored_plans[channel] = {**route, "clear_points": list(pending),
                                             "clear_count_upper": len(pending),
                                             "worst_remaining_time_upper_s": _route_cost(pending, position)}
        if state.status != "CLEARED":
            raise PlanningInvariantError("Certified route completed without clearing a confirmed source.")
        actual = self.client.virtual_time_s - origin_virtual
        if actual > original_commitment + 3e-5 + source_action_count * 1e-6:
            raise PlanningInvariantError("Source execution exceeded its original certified commitment.")
        self.decisions.append({"kind": "source_completed", "channel": channel,
                               "original_commitment_s": original_commitment, "actual_time_s": actual,
                               "extra_measurements": self.refinements[channel], "clear_attempts": self.clear_attempts[channel]})

    def _select_active(self, active, deadline):
        plans = {s.channel: self.stored_plans[s.channel] for s in active}
        chosen, record = choose_source(plans, self.client.position, deadline=deadline)
        return chosen, record, 1. / _route_cost(plans[chosen]["clear_points"], self.client.position)

    def _after_scan_batch(self, position):
        pass

    def _after_service(self):
        pass

    def _select_work(self, active, unknown, deadline):
        batches = scan_batch_candidates(self.stations, unknown, self.ledger, self.client.position,
                                        self.client.current_channel, deadline=deadline) if unknown else []
        selected = max(batches, key=lambda b: (b["score"], b["gain"], -b["virtual_cost_s"],
                                               -b["station"])) if batches else None
        if active:
            chosen, record, active_score = self._select_active(active, deadline)
            if selected is None or active_score >= selected["score"]:
                return None, (chosen, {"kind": "source_schedule", "active_score": active_score,
                                      "best_scan_score": selected["score"] if selected else None, **record})
        return selected, None

    def run(self):
        if not self.client.entered:
            self.client.action("/enter")
        try:
            while self.stop_reason is None:
                self._resolve_absences()
                active = [s for s in self.states.values() if s.status == "ACTIVE"]
                unknown = [s for s in self.states.values() if s.status == "UNKNOWN"]
                if not active and not unknown:
                    self.stop_reason = "all_channels_resolved"
                    break
                if not self._check_action_window():
                    break
                deadline = self._deadline()
                selected, source_work = self._select_work(active, unknown, deadline)
                if source_work is not None:
                    chosen, record = source_work
                    self.decisions.append(record)
                    self._process_source(chosen)
                    if self.stop_reason is None:
                        self._after_service()
                    continue
                if unknown:
                    if selected is None:
                        # No optimisation time: deterministic complete-scan
                        # fallback, requiring no feasible-area calculations.
                        stations_left = [(math.dist(self.client.position, point), index, point)
                                          for index, point in enumerate(self.stations)
                                         if any(index not in self.ledger[s.channel] for s in unknown)]
                        if not stations_left:
                            raise PlanningInvariantError("Unresolved channels have no unvisited discovery station.")
                        _, index, point = min(stations_left)
                        channels = [s.channel for s in unknown if index not in self.ledger[s.channel]]
                        channels.sort(key=lambda c: (c != self.client.current_channel, c))
                        selected = {"station": index, "position": point, "channels": channels,
                                    "gain": 0., "score": 0., "virtual_cost_s": 0.,
                                    "prefix_length": len(channels), "deadline_fallback": True}
                    self.decisions.append({"kind": "scan_batch", **selected})
                    for channel in selected["channels"]:
                        if self.states[channel].status != "UNKNOWN":
                            continue
                        response = self._measure(channel, selected["position"], selected["station"])
                        if response is None:
                            break
                        if response["measure_result"] == "near":
                            self._process_source(channel)
                            if self.stop_reason:
                                break
                    if self.stop_reason is None:
                        self._after_scan_batch(selected["position"])
            if self.client.entered and self.client.usable:
                self.client.action("/exit")
        except (ProtocolError, UncertainTransportError, PlanningInvariantError):
            # A failed/unknown exchange must not be followed by a fresh action.
            raise
        return {"scope": "Q3 omnidirectional policy; official performance not measured",
                "stop_reason": self.stop_reason, "all_resolved": all(s.status in {"CLEARED", "ABSENT"} for s in self.states.values()),
                "channels": {str(c): s.status for c, s in self.states.items()},
                "clear_count": sum(s.status == "CLEARED" for s in self.states.values()),
                "virtual_time_s": self.client.virtual_time_s, "accepted_requests": len(self.client.history),
                "measure_count": sum(h["path"] == "/measure" for h in self.client.history),
                "clear_attempt_count": sum(self.clear_attempts.values()), "extra_measurements": dict(self.refinements),
                "absence_reasons": self.absence_reasons,
                "max_real_call_s": self.client.max_observed_call_s, "decisions": self.decisions}


class V4Controller(_RouteController):
    """Certified adaptive-circle service; optional shared-station observations.

    The route executor remains available for explicit no-refinement regression
    runs. Normal operation always retains a six-measure circle policy, even
    when optional planning has no wall-clock allowance.
    """

    def __init__(self, client, *, state_factory=ChannelState, per_plan_s=.35,
                 enable_refinements=True, max_refinements=8, max_clear_points=108,
                 policy_variant="shared"):
        if policy_variant not in {"v3", "shrink", "schedule", "shared"}:
            raise ValueError("Unknown Q3 evaluation policy variant")
        super().__init__(client, state_factory=state_factory, per_plan_s=per_plan_s,
                         enable_refinements=enable_refinements,
                         max_refinements=max_refinements, max_clear_points=max_clear_points)
        from q3_shrink import continuation_cost, shrink_steps
        self._circle_cost, self._circle_steps = continuation_cost, shrink_steps
        self.policy_variant = policy_variant
        self.use_shrink = enable_refinements and max_refinements >= 6 and policy_variant != "v3"
        self.circles, self.shared_counts = {}, {}

    def remaining_request_bound(self):
        if not self.use_shrink:
            return super().remaining_request_bound()
        unknown = [s for s in self.states.values() if s.status == "UNKNOWN"]
        active = [s for s in self.states.values() if s.status == "ACTIVE"]
        cleared = sum(s.status == "CLEARED" for s in self.states.values())
        search = sum(7 - len(self.ledger[s.channel]) for s in unknown)
        undiscovered = min(len(unknown), max(0, 16 - cleared - len(active)))
        return search + sum(self.max_refinements - self.refinements.get(s.channel, 0) + 1
                            for s in active) + undiscovered * (self.max_refinements + 1)

    def _cost(self, channel, circle=None, position=None, tuner=None):
        return self._circle_cost(circle or self.circles[channel],
                                 self.client.position if position is None else position,
                                 self.client.current_channel if tuner is None else tuner, channel)

    def _circle_eligible(self, channel, circle):
        return (circle["radius"] <= 1000. and
                self._circle_steps(circle["radius"]) <=
                self.max_refinements - self.refinements.get(channel, 0))

    def _tighten_circle(self, channel, deadline):
        from q3_shrink import circle_from_vertices
        if time.monotonic() >= deadline:
            return
        vertices = (vertex for cell in self.states[channel].cells for vertex in cell)
        circle = circle_from_vertices(vertices, deadline=deadline)
        if circle is not None and self._circle_eligible(channel, circle):
            if (circle["radius"] <= self.circles[channel]["radius"] and
                    self._cost(channel, circle) < self._cost(channel) - 1e-7):
                self.circles[channel] = circle

    def _measure(self, channel, position, station_index=None):
        from q3_shrink import circle_from_direction, distance_upper
        from q3_state import circle_polygon, polygon_halfplanes
        execution_started = self.client.clock()

        def completed(response):
            self.budget.max_observed_execution_s = max(
                self.budget.max_observed_execution_s,
                self.client.clock() - execution_started)
            return response

        was_active = self.states[channel].status == "ACTIVE"
        previous = self.circles.get(channel)
        upper = distance_upper(previous, position) if previous is not None else 1500.
        if self.use_shrink and was_active and self.refinements[channel] >= self.max_refinements:
            raise PlanningInvariantError("No remaining measurement allowance")
        response = super()._measure(channel, position, station_index)
        if response is None or not self.use_shrink:
            return completed(response)
        if was_active:
            self.refinements[channel] += 1
        state = self.states[channel]
        if state.status != "ACTIVE":
            return completed(response)
        result = response["measure_result"]
        proposed = None
        if result == "near":
            proposed = {"center": list(position), "radius": 5.0000001}
        elif result == "direction":
            proposed = circle_from_direction(position, response["svd_deg"], upper)
        if proposed is not None:
            # This circle is derived from valid angular/range evidence. Clip
            # only with its OUTER polygon, preserving all true positions.
            state._clip(polygon_halfplanes(circle_polygon(proposed["center"], proposed["radius"])))
            state._check_empty()
            if previous is None or (proposed["radius"] <= previous["radius"] and
                                    self._circle_eligible(channel, proposed) and
                                    self._cost(channel, proposed) <= self._cost(channel, previous)):
                self.circles[channel] = proposed
        if channel not in self.circles:
            raise PlanningInvariantError("Active source has no adaptive circle certificate")
        self._tighten_circle(channel, self._deadline())
        if not self._circle_eligible(channel, self.circles[channel]):
            raise PlanningInvariantError("Circle policy cannot finish within remaining measurement allowance")
        self.decisions.append({"kind": "circle_certificate", "channel": channel,
                               "circle": self.circles[channel],
                               "measurements_used": self.refinements[channel],
                               "remaining_measure_upper": self._circle_steps(self.circles[channel]["radius"]),
                               "observation_count": len(state.observations)})
        return completed(response)

    def _select_active(self, active, deadline):
        if not self.use_shrink or self.policy_variant == "shrink":
            return super()._select_active(active, deadline)
        channels = [s.channel for s in active]
        costs = {j: self._cost(j) for j in channels}
        # Two starting tasks plus a greedy continuation. Circle centers stand
        # in for future endpoints solely to rank tasks, never to certify cost.
        shortlist = sorted(channels, key=lambda j: (costs[j], j))[:4]
        best = None
        for first in shortlist:
            seconds = [j for j in shortlist if j != first] or [None]
            for second in seconds:
                if time.monotonic() >= deadline and best is not None:
                    break
                ranking = costs[first]
                endpoint = self.circles[first]["center"]
                remaining = set(channels) - {first}
                if second is not None:
                    ranking += self._cost(second, position=endpoint, tuner=first)
                    endpoint = self.circles[second]["center"]
                    remaining.remove(second)
                while remaining:
                    following = min(remaining, key=lambda j: (self._cost(j, position=endpoint), j))
                    ranking += self._cost(following, position=endpoint)
                    endpoint = self.circles[following]["center"]
                    remaining.remove(following)
                candidate = (ranking, costs[first], first)
                if best is None or candidate < best:
                    best = candidate
        first = best[2]
        return first, {"method": "adaptive_circle_two_tasks_greedy_tail",
                       "first": first, "ranking_cost_s": best[0],
                       "certified_service_upper_s": costs[first],
                       "global_optimality_claim": False}, 1. / costs[first]

    def _after_scan_batch(self, position):
        if not self.use_shrink or self.policy_variant != "shared":
            return
        # This bounded heuristic buys at most two observations per source at
        # an already reached station. It admits no_signal and preserves the
        # old circle. Its <=12 s/source cost is charged separately from the
        # later continuous source-service commitment.
        if math.dist(position, self.client.position) > 1e-7:
            return
        choices = []
        for channel, state in self.states.items():
            if state.status != "ACTIVE" or self.shared_counts.get(channel, 0) >= 2:
                continue
            if self.refinements[channel] >= self.max_refinements - 6:
                continue
            circle = self.circles[channel]
            if circle["radius"] <= 19.5 or math.dist(position, circle["center"]) > 1000.:
                continue
            if any(math.dist(position, row["position"]) < 1e-7 for row in state.observations):
                continue
            first = state.first_observation
            if first is None or math.dist(position, first[0]) < 200.:
                continue
            choices.append(channel)
        choices.sort(key=lambda j: (j != self.client.current_channel, self._cost(j), j))
        for channel in choices:
            before = self.client.virtual_time_s
            response = self._measure(channel, position)
            if response is None:
                return
            self.shared_counts[channel] = self.shared_counts.get(channel, 0) + 1
            self.decisions.append({"kind": "shared_station_measure", "channel": channel,
                                   "position": list(position), "result": response["measure_result"],
                                   "actual_cost_s": self.client.virtual_time_s - before,
                                   "shared_count": self.shared_counts[channel]})
            if response["measure_result"] == "near":
                self._process_source(channel)
                if self.stop_reason:
                    return

    def _process_source(self, channel):
        if not self.use_shrink:
            return super()._process_source(channel)
        from q3_shrink import CLEAR_RADIUS, distance_upper
        state = self.states[channel]
        self._tighten_circle(channel, self._deadline())
        origin = self.client.virtual_time_s
        initial = self._cost(channel)
        commitment = initial
        action_count = 0
        while state.status == "ACTIVE":
            if not self._check_action_window():
                return
            circle = self.circles[channel]
            if self._cost(channel) > commitment + 1e-5 + action_count * 1e-6:
                raise PlanningInvariantError("Adaptive policy exceeded its remaining commitment")
            if circle["radius"] <= CLEAR_RADIUS:
                # Any point within CLEAR_RADIUS-r of c guarantees clearance.
                center = circle["center"]
                dist = math.dist(center, self.client.position)
                inset = min(dist, max(0., CLEAR_RADIUS - circle["radius"]))
                point = tuple(center[k] + (self.client.position[k] - center[k]) * inset / dist
                              for k in (0, 1)) if dist else tuple(center)
                norm = math.hypot(*point)
                if norm > 1800.:
                    point = tuple(v * 1800. / norm for v in point)
                execution_started = self.client.clock()
                response = self.client.action("/clear", point, channel)
                action_count += 1
                self.clear_attempts[channel] += 1
                state.update_clear(point, response["clear_result"])
                self.budget.max_observed_execution_s = max(
                    self.budget.max_observed_execution_s,
                    self.client.clock() - execution_started)
                if state.status != "CLEARED":
                    raise PlanningInvariantError("Certified adaptive-circle clearance failed")
                break
            point = circle["center"]
            if distance_upper(circle, point) > 1000.:
                raise PlanningInvariantError("Adaptive measurement does not guarantee reception")
            before = self.client.virtual_time_s
            response = self._measure(channel, point)
            if response is None:
                return
            action_count += 1
            if response["measure_result"] == "no_signal":
                raise PlanningInvariantError("Guaranteed-reception circle measurement returned no_signal")
            spent = self.client.virtual_time_s - before
            commitment -= spent
            if self._cost(channel) > commitment + 1e-5 + action_count * 1e-6:
                raise PlanningInvariantError("Observed circle branch exceeded its certified continuation")
            self.decisions.append({"kind": "accepted_refinement", "method": "circle_contraction",
                                   "channel": channel, "actual_measure_cost_s": spent,
                                   "remaining_commitment_s": commitment})
        actual = self.client.virtual_time_s - origin
        if actual > initial + 1e-5 + action_count * 1e-6:
            raise PlanningInvariantError("Adaptive service exceeded its original commitment")
        self.decisions.append({"kind": "source_completed", "channel": channel,
                                "method": "adaptive_circle", "original_commitment_s": initial,
                                "actual_time_s": actual, "extra_measurements": self.refinements[channel],
                                "shared_measurements": self.shared_counts.get(channel, 0),
                                "clear_attempts": self.clear_attempts[channel]})


from q3_performance import PerformanceMixin
from q3_region_policy import RegionDiscoveryMixin


class Q3Controller(RegionDiscoveryMixin, PerformanceMixin, V4Controller):
    """Q3 controller with explicitly configurable performance improvements."""
