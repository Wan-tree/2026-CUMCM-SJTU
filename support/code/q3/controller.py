"""第三问全向源控制；只接受公开反馈，不读场景真值。"""
from __future__ import annotations

import math
import time
from collections import OrderedDict
from client import ProtocolError, UncertainTransportError
from .state import ChannelState, continuation_cost, shrink_steps
from .geometry import finite_point
from .coverage import build_regions, residual_vertices, closest_cover_point, verify_region_certificate, DISTANCE_MARGIN, RECEPTION_LOWER
from .planning import open_route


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


class Q3Controller:
    """责任区发现、信息更新、源内清除与任务调度的完整闭环。"""

    def __init__(self, client, *, per_plan_s=.35, max_refinements=12):
        """现行策略固定；仅开放运行预算，不携带历史算法对照开关。"""
        if not math.isfinite(per_plan_s) or per_plan_s < 0:
            raise ValueError('规划预算须为非负有限数值')
        if isinstance(max_refinements, bool) or not isinstance(max_refinements, int) or not 6 <= max_refinements <= 16:
            raise ValueError('补测额度须为 6～16 的整数，保留六步收缩保证')
        self.client = client
        self.max_refinements = max_refinements
        self.states = {j: ChannelState(j) for j in range(1, 21)}
        self.stations = [(0., 0.)] + [(1130 * math.cos(k * math.pi / 3),
                                     1130 * math.sin(k * math.pi / 3)) for k in range(6)]
        self.ledger = {j: set() for j in self.states}
        self.refinements, self.clear_attempts = {}, {}
        self.budget = RealTimeBudget(client, per_plan_s=per_plan_s)
        self.circles, self.shared_counts, self.offaxis_counts = {}, {}, {}
        self.decisions, self.absence_reasons = [], {}
        self.stop_reason, self._exit_hint = None, None
        self._route_node_cache, self._region_cache = {}, {}
        self._shared_region_cache = OrderedDict()
        self.discovery_regions = build_regions(self.stations)
        self.region_done = {j: set() for j in self.states}
        self._circle_cost, self._circle_steps = continuation_cost, shrink_steps

    def remaining_request_bound(self):
        unknown = [s for s in self.states.values() if s.status == "UNKNOWN"]
        active = [s for s in self.states.values() if s.status == "ACTIVE"]
        cleared = sum(s.status == "CLEARED" for s in self.states.values())
        search = sum(7 - len(self.ledger[s.channel]) for s in unknown)
        undiscovered = min(len(unknown), max(0, 16 - cleared - len(active)))
        possible = min(16 - cleared, len(active) + len(unknown))
        return 5 * max(0, possible) + search + sum(self.max_refinements - self.refinements.get(s.channel, 0) + 1
                            for s in active) + undiscovered * (self.max_refinements + 1)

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

    def _observe(self, channel, position, station_index=None):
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
            self.refinements[channel], self.clear_attempts[channel] = 0, 0
        self._resolve_absences()
        self.budget.max_observed_execution_s = max(self.budget.max_observed_execution_s, self.client.clock() - execution_started)
        return response

    def _resolve_counts(self):
        confirmed = sum(s.status in {"ACTIVE", "CLEARED"} for s in self.states.values())
        if confirmed > 16:
            raise PlanningInvariantError("Observed source count violates Q3's maximum of 16.")
        for state in self.states.values():
            if state.status == "UNKNOWN" and (confirmed == 16 or len(self.ledger[state.channel]) == 7):
                state.status = "ABSENT"
                self.absence_reasons[state.channel] = "sixteen_sources_confirmed" if confirmed == 16 else "seven_covering_stations_all_negative"

    def _cost(self, channel, circle=None, position=None, tuner=None):
        return self._circle_cost(circle or self.circles[channel],
                                 self.client.position if position is None else position,
                                 self.client.current_channel if tuner is None else tuner, channel)

    def _circle_eligible(self, channel, circle):
        return (circle["radius"] <= 1000. and
                self._circle_steps(circle["radius"]) <=
                self.max_refinements - self.refinements.get(channel, 0))

    def _tighten_circle(self, channel, deadline):
        from .state import circle_from_vertices
        if time.monotonic() >= deadline:
            return
        vertices = (vertex for cell in self.states[channel].cells for vertex in cell)
        circle = circle_from_vertices(vertices, deadline=deadline)
        if circle is not None and self._circle_eligible(channel, circle):
            if (circle["radius"] <= self.circles[channel]["radius"] and
                    self._cost(channel, circle) < self._cost(channel) - 1e-7):
                self.circles[channel] = circle

    def _measure_circle(self, channel, position, station_index=None):
        from .state import circle_from_direction, distance_upper
        from .state import circle_polygon, polygon_halfplanes
        execution_started = self.client.clock()

        def completed(response):
            self.budget.max_observed_execution_s = max(
                self.budget.max_observed_execution_s,
                self.client.clock() - execution_started)
            return response

        was_active = self.states[channel].status == "ACTIVE"
        previous = self.circles.get(channel)
        upper = distance_upper(previous, position) if previous is not None else 1500.
        if was_active and self.refinements[channel] >= self.max_refinements:
            raise PlanningInvariantError("No remaining measurement allowance")
        response = self._observe(channel, position, station_index)
        if response is None:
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

    def _share_measurements(self, position):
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

    def _finish_circle(self, channel):
        from .state import CLEAR_RADIUS, distance_upper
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

    def _remaining_regions(self, channel):
        return set(range(len(self.discovery_regions))) - self.region_done[channel]

    def _region_vertices(self, state, index):
        # ChannelState replaces cells whenever it clips/excludes geometry.
        # Identity plus observation count therefore names the current version;
        # retaining the reference also prevents accidental object-id reuse.
        cached = self._region_cache.get(state.channel)
        count = len(state.observations)
        if (cached is None or cached['cells'] is not state.cells
                or cached['observation_count'] != count):
            # Different UNKNOWN channels often have identical complete
            # geometry. Reuse only a key containing EVERY cell coordinate;
            # observation counts or locations alone cannot establish equality.
            geometry_key = tuple(tuple(finite_point(vertex) for vertex in cell)
                                 for cell in state.cells)
            shared = self._shared_region_cache.get(geometry_key)
            if shared is None:
                shared = {}
                self._shared_region_cache[geometry_key] = shared
                if len(self._shared_region_cache) > 64:
                    self._shared_region_cache.popitem(last=False)
            else:
                self._shared_region_cache.move_to_end(geometry_key)
            cached = {'cells': state.cells, 'observation_count': count,
                      'geometry_key': geometry_key, 'regions': shared}
            self._region_cache[state.channel] = cached
        if index not in cached['regions']:
            cached['regions'][index] = tuple(residual_vertices(state.cells, self.discovery_regions[index]))
        return cached['regions'][index]

    def _covered_regions(self, state, position):
        # Match the geometry module's certificate, reusing only its residual
        # vertices. _measure independently reconstructs every accepted region.
        position = finite_point(position)
        covered = {}
        for index in sorted(self._remaining_regions(state.channel)):
            vertices = self._region_vertices(state, index)
            upper = max((math.dist(vertex, position) for vertex in vertices), default=0.)
            upper = upper + DISTANCE_MARGIN if vertices else 0.
            if upper < RECEPTION_LOWER:
                covered[index] = {
                    'kind': 'whole_discovery_region' if vertices else 'empty_discovery_region',
                    'region_index': index, 'point': list(position),
                    'requires_measurement': bool(vertices),
                    'vertices': [list(vertex) for vertex in vertices],
                    'distance_upper': upper, 'reception_radius_lower_m': RECEPTION_LOWER,
                }
        return covered

    def _empty_regions(self, state):
        for k in sorted(self._remaining_regions(state.channel)):
            if not self._region_vertices(state, k):
                self.region_done[state.channel].add(k)
                self.decisions.append({"kind": "discovery_region_empty", "channel": state.channel,
                    "region": k, "observation_count": len(state.observations)})

    def _resolve_absences(self):
        self._resolve_counts()
        for channel, state in self.states.items():
            count = len(self.discovery_regions)
            if state.status == "UNKNOWN" and count and len(self.region_done[channel]) == count:
                state.status = "ABSENT"
                self.absence_reasons[channel] = ("seven_responsibility_regions_certified_negative" if count == 7
                                                else "responsibility_regions_certified_negative")

    def _measure(self, channel, position, station_index=None):
        state = self.states[channel]
        certificates = {}
        if state.status == "UNKNOWN":
            certificates = self._covered_regions(state, position)
            for k, certificate in certificates.items():
                if not verify_region_certificate(certificate, state.cells, self.discovery_regions, position):
                    raise ValueError("Unverified responsibility region")
        try:
            response = self._measure_circle(channel, position, station_index)
        finally:
            self._region_cache.pop(channel, None)
        if response and response['measure_result'] == 'no_signal' and certificates:
            for k, certificate in certificates.items():
                self.region_done[channel].add(k)
                self.decisions.append({"kind": "discovery_region_negative", "channel": channel,
                    "region": k, "position": list(position), "certificate": certificate,
                    "observation_count": len(state.observations)})
            self._resolve_absences()
        return response

    def _scan_replacement_here(self, position):
        if math.dist(position, self.client.position) > 1e-6:
            return
        choices = []
        for state in self.states.values():
            if state.status != 'UNKNOWN':
                continue
            self._empty_regions(state)
            covered = self._covered_regions(state, position)
            count = sum(bool(c['requires_measurement']) for c in covered.values())
            if count:
                choices.append((state.channel != self.client.current_channel, -count, state.channel))
        self._resolve_absences()
        for _, _, channel in sorted(choices):
            if self.states[channel].status != 'UNKNOWN':
                continue
            if math.dist(position, self.client.position) > 1e-6:
                break
            response = self._measure(channel, position)
            if response is None:
                return
            if response['measure_result'] == 'near':
                self._process_source(channel)
                if self.stop_reason:
                    return

    def _after_scan_batch(self, position):
        self._scan_replacement_here(position)
        if self.stop_reason is None:
            self._share_measurements(position)

    def _after_service(self):
        if self.stop_reason is None:
            self._after_scan_batch(self.client.position)

    def _routing_nodes(self, state, deadline):
        fallback = tuple(self.circles[state.channel]["center"])
        cached = self._route_node_cache.get(state.channel)
        if cached is not None and cached[0] is state.cells and cached[1] == fallback:
            return cached[2]
        from .planning import route_nodes
        nodes = route_nodes(state, fallback, deadline)
        self._route_node_cache[state.channel] = (state.cells, fallback, nodes)
        return nodes

    def _routing_point(self, state, deadline):
        from .planning import mean
        return mean(self._routing_nodes(state,deadline))

    def _source_point(self, state):
        return self._routing_point(state, self._deadline())

    def _open_route(self, points, start, deadline):
        scenarios = {}
        for key, point in points.items():
            channel = key if isinstance(key, int) else key[1] if key[0] == 'source' else None
            scenarios[key] = (self._routing_nodes(self.states[channel], deadline)
                              if channel is not None else [(point, 1.)])
        return open_route(points, start, deadline, scenarios)

    def _select_work(self, active, unknown, deadline):
        for state in unknown:
            self._empty_regions(state)
        self._resolve_absences()
        unknown = [s for s in unknown if s.status == 'UNKNOWN']
        points = {('source', s.channel): self._source_point(s) for s in active}
        region_channels = {}
        if unknown:
            for k, region in enumerate(self.discovery_regions):
                channels = [s.channel for s in unknown if k not in self.region_done[s.channel]]
                if not channels:
                    continue
                vertices = [p for j in channels for p in self._region_vertices(self.states[j], k)]
                point = tuple(region['station'])
                if time.monotonic() < deadline:
                    candidate = closest_cover_point(vertices, self.client.position, deadline=deadline)
                    if candidate is not None:
                        point = candidate
                points['region', k] = point
                region_channels[k] = channels
        if not points:
            return None, None
        route, length = self._open_route(points, self.client.position, deadline)
        self._exit_hint = points[route[1]] if len(route) > 1 else None
        kind, index = route[0]
        record = {'method': 'responsibility_region_route', 'proxy_route': route,
                  'proxy_movement_m': length, 'global_optimality_claim': False}
        if kind == 'source':
            return None, (index, {'kind': 'source_schedule', 'first': index, **record})
        point = points['region', index]
        channels = region_channels[index]
        channels.sort(key=lambda j: (j != self.client.current_channel, j))
        # A replacement position is deliberately NOT marked as a station visit.
        region = self.discovery_regions[index]
        original_station = region.get('station_index', index)
        station = original_station if math.dist(point, self.stations[original_station]) < 1e-7 else None
        return {'station': station, 'region': index, 'position': point, 'channels': channels,
                'gain': 0., 'score': 0., 'virtual_cost_s': math.dist(point, self.client.position) / 5 + 6 * len(channels),
                'prefix_length': len(channels), **record}, None

    def _clear_route(self, channel, plan):
        from .coverage import verify_cover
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
        from .state import CLEAR_RADIUS
        state = self.states[channel]
        origin = self.client.virtual_time_s
        while state.status == "ACTIVE":
            if not self._check_action_window():
                return
            self._tighten_circle(channel, self._deadline())
            circle = self.circles[channel]
            if time.monotonic() < (deadline := self._deadline()):
                from .coverage import plan_clear_cover
                hint = self._exit_hint
                plan = plan_clear_cover(state.vertices, self.client.position,
                                        max_points=6, deadline=deadline,
                                        exit_hint=hint, allow_outside=True)
                circle_score = self._cost(channel) + (math.dist(circle["center"], hint) / 5 if hint else 0.)
                if plan and plan.get("route_with_exit_upper_s", plan["worst_remaining_time_upper_s"]) <= circle_score + 1e-8:
                    self._clear_route(channel, plan)
                    break
            if circle["radius"] <= CLEAR_RADIUS:
                # The retained executor also chooses the near side of the safe
                # clear disk. Its one-action guarantee remains applicable.
                self._finish_circle(channel)
                break
            point = circle["center"]
            if time.monotonic() < (deadline := self._deadline()):
                from .planning import choose_measure
                extra = {"positive_positions": state.positive, "extended_candidates": True}
                extra["terminal_cover_points"] = 6
                proposed = choose_measure(state.vertices, circle, self.client.position,
                                          self.client.current_channel, channel,
                                          self.max_refinements - self.refinements.get(channel, 0),
                                          deadline=deadline,
                                          observed_positions=[row["position"] for row in state.observations], **extra)
                if (proposed and proposed.get("certified_reception") and
                        proposed.get("estimated_improvement", 0.) >= 0.):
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
        if state.status != "CLEARED":
            return
        if (self.decisions and self.decisions[-1].get("kind") == "source_completed"
                and self.decisions[-1].get("channel") == channel):
            self.decisions.pop()
        self.decisions.append({"kind": "source_completed", "channel": channel,
                               "method": "performance_hybrid", "actual_time_s": self.client.virtual_time_s - origin,
                               "extra_measurements": self.refinements[channel],
                               "shared_measurements": self.shared_counts.get(channel, 0),
                               "offaxis_measurements": self.offaxis_counts.get(channel, 0),
                               "clear_attempts": self.clear_attempts[channel]})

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
