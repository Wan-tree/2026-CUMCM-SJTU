"""Q4: multi-sided discovery, bounded active sensing, certified optical fallback.

Only public action responses reach this controller. General no-signal readings
never delete position disks. A complete symmetric probe pair is a special,
proved exception that contracts distance about its original positive anchor.
"""
from __future__ import annotations

import math

from q4_geometry import stations
from q4_state import ChannelState
from q4_shrink import ShrinkCertificate
from q4_route import (optimize_station_order, optimize_remaining_station_order,
                      station_route_length)


class EvidenceError(RuntimeError):
    """A guaranteed action or the finite completion ledger was contradicted."""


def nearest_certified_clear(current, center, radius, vertices, *, sector):
    """Move a certified center towards the robot while preserving enclosure.

    For a sector certificate, use the entire certified disk. For a polygon
    certificate, intersect the segment with every vertex's radius-20 disk.
    Distance convexity then encloses every interior point, not just vertices.
    """
    limit = 20.0 - 2e-6
    dx, dy = current[0] - center[0], current[1] - center[1]
    distance2 = dx * dx + dy * dy
    if distance2 == 0 or radius > limit:
        return center, radius
    if sector:
        fraction = min(1.0, max(0.0, (limit - radius) / math.sqrt(distance2)))
    else:
        fraction = 1.0
        for vertex in vertices:
            vx, vy = center[0] - vertex[0], center[1] - vertex[1]
            dot = vx * dx + vy * dy
            slack = limit * limit - vx * vx - vy * vy
            if slack < 0:
                return center, radius
            discriminant = math.sqrt(dot * dot + distance2 * slack)
            # Avoid cancellation when the usable forward distance is tiny.
            root = (slack / (discriminant + dot) if dot >= 0 and discriminant + dot > 0
                    else (discriminant - dot) / distance2)
            fraction = min(fraction, max(0.0, root))
    fraction *= 1.0 - 1e-12
    candidate = center[0] + fraction * dx, center[1] + fraction * dy
    bound = (radius + math.dist(candidate, center) if sector
             else max(math.dist(candidate, point) for point in vertices) + 1e-8)
    if bound > 20.0 - 1e-6 or math.hypot(*candidate) > 3000:
        return center, radius
    return candidate, math.nextafter(bound, math.inf)


class Q4Controller:
    def __init__(self, client, *, max_refinements=12, per_plan_s=.05):
        if (type(max_refinements) is not int or not 0 <= max_refinements <= 12
                or max_refinements % 2):
            raise ValueError("max_refinements must be an even integer in [0,12]")
        if not math.isfinite(per_plan_s) or per_plan_s < 0:
            raise ValueError("per_plan_s must be finite and nonnegative")
        self.client = client
        self.max_refinements, self.per_plan_s = max_refinements, per_plan_s
        self.states = {j: ChannelState(j) for j in range(1, 21)}
        self.station_order = optimize_station_order()
        canonical_stations = stations()
        self.route = [canonical_stations[index] for index in self.station_order]
        self.decisions, self.measure_log, self.clear_log = [], [], []
        self.refinements = {j: 0 for j in self.states}
        self.fallback_sources = set()
        self.absence_reasons = {}

    def _measure(self, state, point, *, station_index=None):
        point = tuple(point)
        if math.hypot(*point) > 3000 + 1e-7:
            raise EvidenceError("Measurement outside the proved 3000 m planning bound")
        # Check accepted independently, even for an injected local environment.
        response = self.client.action("/measure", point, state.channel)
        if response.get("accepted") is not True:
            raise EvidenceError("Rejected action cannot update the observation ledger")
        result = response["measure_result"]
        if station_index is None:
            self.refinements[state.channel] += 1
            state.extra_measurements = self.refinements[state.channel]
        state.observe(point, result, response.get("svd_deg"), station_index=station_index)
        self._apply_count_bound()  # New confirmed sources apply the 16-source bound immediately.
        self.measure_log.append({"channel": state.channel, "point": point,
                                 "result": result, "bearing": response.get("svd_deg"),
                                 "station_index": station_index})
        if result == "near":
            self._clear(state, point, {"type": "near", "radius_bound_m": 5.0})
        return result

    def _clear(self, state, point, certificate, *, guaranteed=True):
        response = self.client.action("/clear", tuple(point), state.channel)
        if response.get("accepted") is not True:
            raise EvidenceError("Rejected clear cannot update source state")
        success = response["clear_result"] == "success"
        self.clear_log.append({"channel": state.channel, "point": tuple(point),
                               "success": success, "certificate": certificate})
        if success:
            state.mark_cleared()
        elif guaranteed:
            raise EvidenceError("A near/enclosing-circle clear failed; inspect protocol and geometry")
        else:
            state.record_failed_clear(point)
        return success

    def _known_count(self):
        return sum(s.status in {"ACTIVE", "CLEARED"} for s in self.states.values())

    def _apply_count_bound(self):
        known = self._known_count()
        if known > 16:
            raise EvidenceError("More than 16 distinct channels contradict the problem")
        if known == 16:
            for j, state in self.states.items():
                if state.status == "UNKNOWN":
                    state.status = "ABSENT"
                    self.absence_reasons[j] = "16_distinct_sources_confirmed"

    def _service(self, state):
        anchor, bearing = state.first_direction
        certificate = ShrinkCertificate(anchor, bearing)
        rounds = 0
        while state.status == "ACTIVE":
            certificate.tighten_distance(state.range_bound(certificate.anchor))
            sector_center, sector_radius = certificate.circle()
            center, radius = (state.circle() if self.per_plan_s > 0
                              else (sector_center, sector_radius))
            use_sector = sector_radius <= radius
            if use_sector:
                center, radius = sector_center, sector_radius
            if radius <= 20 - 1e-6 and math.hypot(*center) <= 3000:
                center, radius = nearest_certified_clear(
                    self.client.position, center, radius, state.polygon, sector=use_sector)
                self._clear(state, center, {"type": "sector_circle" if use_sector else "enclosing_polygon",
                                           "radius_bound_m": radius,
                                           "sector": certificate.snapshot(),
                                           "vertices": state.polygon})
                return
            if (rounds >= 6 or
                    self.refinements[state.channel]+2 > self.max_refinements):
                break
            if self.max_refinements == 12 and self.per_plan_s > 0:
                from q4_probe_planner import choose_pair
                choice = choose_pair(state, certificate, self.client.position, 6-rounds)
                self.decisions.append({"kind": "adaptive_pair_choice", "channel": state.channel,
                                       "remaining_rounds": 6-rounds, **choice})
            before = certificate.snapshot()
            points = sorted(certificate.probe_points(), key=lambda p: math.dist(self.client.position, p))
            outcomes = []
            for point in points:
                # Save the pre-observation outer bound. The norm is convex,
                # so checking every polygon vertex bounds every source in it.
                probe_range = state.range_bound(point)
                outcome = self._measure(state, point)
                outcomes.append(outcome)
                if outcome == "near":
                    return
                if outcome == "direction":
                    # The whole old sector is within beta*d of EITHER probe.
                    certificate.positive(point, self.measure_log[-1]["bearing"])
                    certificate.tighten_distance(probe_range)
                    break
            if outcomes == ["no_signal", "no_signal"]:
                certificate.both_negative()
            state.restrict_range(certificate.anchor, certificate.distance)
            rounds += 1
            self.decisions.append({"kind": "paired_shrink", "channel": state.channel,
                                   "round": rounds, "before": before,
                                   "probes": points[:len(outcomes)], "outcomes": outcomes,
                                   "after": certificate.snapshot()})
        if state.status == "CLEARED":
            return
        if self.max_refinements == 12:
            raise EvidenceError("Six paired contractions did not produce the proved optical certificate")
        self.fallback_sources.add(state.channel)
        cells = state.fallback_cells()
        skipped = 0
        for cell in cells:
            if state.certain_cell_impossible(cell):
                skipped += 1
                continue
            if self._clear(state, cell["center"], {"type": "fixed_first_bearing_cell",
                                                   "cell_index": cell["index"],
                                                   "vertices": cell["polygon"]}, guaranteed=False):
                self.decisions.append({"kind": "fallback_complete", "channel": state.channel,
                                       "skipped_cells": skipped, "success_cell": cell["index"]})
                return
        raise EvidenceError("All fixed 108 optical cells exhausted without success")

    def run(self):
        if self.client.action("/enter").get("accepted") is not True:
            raise EvidenceError("Enter rejected")
        remaining = tuple(self.station_order)
        visited = []
        canonical_stations = stations()
        while remaining:
            remaining = optimize_remaining_station_order(self.client.position, remaining)
            station_index, remaining = remaining[0], remaining[1:]
            station = canonical_stations[station_index]
            visited.append(station_index)
            self._apply_count_bound()
            unknown = [s for s in self.states.values() if s.status == "UNKNOWN"]
            unknown.sort(key=lambda s: (s.channel != self.client.current_channel, s.channel))
            for state in unknown:
                self._apply_count_bound()
                if state.status != "UNKNOWN":
                    continue
                self._measure(state, station, station_index=station_index)
                if state.status == "ABSENT":
                    self.absence_reasons[state.channel] = "25_station_no_signal_certificate"
            # Complete this station's batch before advancing. Keep the tail
            # from its start as a candidate, preserving the travel potential.
            while active := [s for s in self.states.values() if s.status == "ACTIVE"]:
                self._remaining_station_ids = remaining
                terminal_order = optimize_remaining_station_order(self.client.position, remaining)
                terminal = (canonical_stations[terminal_order[0]] if terminal_order
                            and any(s.status == "UNKNOWN" for s in self.states.values()) else None)
                self._service(self._batch_service_order(active, terminal)[0])
            if all(s.status in {"CLEARED", "ABSENT"} for s in self.states.values()):
                break
        self.station_order = tuple(visited) + tuple(remaining)
        self.route = [canonical_stations[index] for index in self.station_order]
        self._apply_count_bound()
        complete = all(s.status in {"CLEARED", "ABSENT"} for s in self.states.values())
        cleared = sum(s.status == "CLEARED" for s in self.states.values())
        if not complete or not 10 <= cleared <= 16:
            raise EvidenceError("Finite search ended without a valid full completion ledger")
        result = {"stop_reason": "all_channels_resolved", "cleared_count": cleared,
                  "algorithm": "Q4-v5",
                  "station_order": list(self.station_order),
                  "station_route_length_m": station_route_length(self.station_order),
                  "measure_count": len(self.measure_log), "clear_count": len(self.clear_log),
                  "extra_measurements": sum(self.refinements.values()),
                  "fallback_sources": sorted(self.fallback_sources),
                  "absence_reasons": self.absence_reasons,
                  "states": {str(j): s.status for j,s in self.states.items()}}
        if self.client.action("/exit").get("accepted") is not True:
            raise EvidenceError("Exit unconfirmed")
        return result


    def _terminal_service_order(self, active, terminal):
        """Rank a station batch by public enclosure centers and its next station.

        This affects order only. Each source still uses the existing complete
        service, and all active channels finish before the next search station.
        Enclosure centers are estimates for travel cost, never certificates of
        position or absence. The bounded two-opt loop is deterministic.
        """
        if len(active) <= 1:
            return list(active)
        circles = {s.channel: s.circle() for s in active}
        centers = {channel: circle[0] for channel, circle in circles.items()}
        states = {s.channel: s for s in active}
        start = self.client.position

        def cost(order):
            points = [start] + [centers[channel] for channel in order]
            if terminal is not None:
                points.append(terminal)
            return sum(math.dist(a, b) for a, b in zip(points, points[1:]))

        remaining = set(states)
        order, point = [], start
        while remaining:
            channel = min(remaining, key=lambda j: (math.dist(point, centers[j]), j))
            order.append(channel)
            point = centers[channel]
            remaining.remove(channel)
        # Predict the former local heuristic one completed source at a time.
        # Choose the cheaper initial path under the SAME estimated objective.
        remaining, original, point = set(states), [], start
        while remaining:
            channel = min(remaining, key=lambda j: (circles[j][1] > 20 - 1e-6,
                          math.dist(point, centers[j]) + circles[j][1], j))
            original.append(channel)
            point = centers[channel]
            remaining.remove(channel)
        if cost(original) < cost(order):
            order = original
        for _ in range(8):
            best, best_cost = order, cost(order)
            for left in range(len(order) - 1):
                for right in range(left + 1, len(order)):
                    candidate = order[:left] + order[left:right + 1][::-1] + order[right + 1:]
                    candidate_cost = cost(candidate)
                    if candidate_cost < best_cost - 1e-9:
                        best, best_cost = candidate, candidate_cost
            if best is order:
                break
            order = best
        return [states[channel] for channel in order]

    @staticmethod
    def _entry_centroid(polygon, fallback):
        """Uniform-area position estimate for scoring only, never a certificate."""
        cross = [a[0] * b[1] - a[1] * b[0]
                 for a, b in zip(polygon, polygon[1:] + polygon[:1])]
        area2 = math.fsum(cross)
        if abs(area2) < 1e-7:
            return fallback
        pairs = list(zip(polygon, polygon[1:] + polygon[:1]))
        return tuple(math.fsum((a[axis] + b[axis]) * weight
                              for (a, b), weight in zip(pairs, cross)) / (3.0 * area2)
                     for axis in (0, 1))

    def _entry_model(self, state):
        # Estimate the standard legal entry; adaptive service may choose another pair.
        cert = ShrinkCertificate(*state.first_direction)
        cert.tighten_distance(state.range_bound(cert.anchor))
        sector_center, sector_radius = cert.circle()
        center, radius = state.circle() if self.per_plan_s > 0 else (sector_center, sector_radius)
        if sector_radius <= radius:
            center, radius = sector_center, sector_radius
        if radius <= 20 - 1e-6:
            return {'entries': (center,), 'exit': center, 'rf': False, 'fixed_s': 5.0}
        estimate = self._entry_centroid(state.polygon, center)
        # This is a cheap cost estimate, not an assumed physical response.
        rounds = max(1, min(6, math.ceil(math.log(max(radius, 20.000001) / 20) / math.log(2))))
        return {'entries': tuple(cert.probe_points()), 'exit': estimate,
                'rf': True, 'fixed_s': 5.0 * rounds + 5.0}

    def _entry_plan(self, active, start, remaining, current_channel):
        if not active:
            return [], 0.0
        lookup = {s.channel: s for s in active}
        model = {s.channel: self._entry_model(s) for s in active}
        canonical = stations()
        # Remaining route depends only on the estimated last service exit.
        tail_s = {}
        for channel, item in model.items():
            tail = optimize_remaining_station_order(item['exit'], remaining)
            chain = [item['exit']] + [canonical[index] for index in tail]
            tail_s[channel] = math.fsum(math.dist(a, b) for a, b in zip(chain, chain[1:])) / 5.0

        def step(point, receiver, channel):
            item = model[channel]
            entry = min(item['entries'], key=lambda p: math.dist(point, p))
            cost = (math.dist(point, entry) + math.dist(entry, item['exit'])) / 5.0
            cost += item['fixed_s'] + int(item['rf'] and receiver != channel)
            return cost, item['exit'], channel if item['rf'] else receiver

        def total(order):
            point, receiver, result = start, current_channel, 0.0
            for channel in order:
                delta, point, receiver = step(point, receiver, channel)
                result += delta
            return result + tail_s[order[-1]]

        def greedy(first=None):
            point, receiver, todo, order = start, current_channel, set(lookup), []
            if first is not None:
                _, point, receiver = step(point, receiver, first)
                order.append(first)
                todo.remove(first)
            while todo:
                channel = min(todo, key=lambda j: (step(point, receiver, j)[0], j))
                _, point, receiver = step(point, receiver, channel)
                order.append(channel)
                todo.remove(channel)
            return order

        # Keep the previous center-based ordering as a scored candidate.
        terminal = canonical[remaining[0]] if remaining else None
        original = [s.channel for s in self._terminal_service_order(active, terminal)]
        candidates = [original, greedy()] + [greedy(j) for j in sorted(lookup)]
        order = min(candidates, key=lambda route: (total(route), tuple(route)))
        for _ in range(8):
            best, best_cost = order, total(order)
            for left in range(len(order) - 1):
                for right in range(left + 1, len(order)):
                    candidate = order[:left] + order[left:right + 1][::-1] + order[right + 1:]
                    cost = total(candidate)
                    if cost < best_cost - 1e-9:
                        best, best_cost = candidate, cost
            if best is order:
                break
            order = best
        return [lookup[channel] for channel in order], total(order)

    def _batch_service_order(self, active, terminal):
        remaining = (getattr(self, '_remaining_station_ids', ())
                     if any(s.status == 'UNKNOWN' for s in self.states.values()) else ())
        order, cost = self._entry_plan(active, self.client.position, remaining, self.client.current_channel)
        self.decisions.append({'kind': 'service_entry_order',
                               'channels': [s.channel for s in order],
                               'estimated_virtual_s': cost, 'remaining_station_ids': list(remaining),
                               'estimator': 'standard_probe_entry_then_area_centroid'})
        return order
