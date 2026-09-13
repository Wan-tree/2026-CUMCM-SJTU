"""问题四：联合搜索与服务调度，保留完整几何证书和逐源检测预算。"""

from __future__ import annotations
import math
from .geometry import stations
from .state import ChannelState, ShrinkCertificate, EvidenceError
from .coverage import plan_clear_cover, verify_cover
from .planning import (
    choose_pair,
    choose_single,
    optimize_station_order,
    optimize_remaining_station_order,
    station_route_length,
)


def nearest_certified_clear(current, center, radius, vertices, *, sector):
    """沿当前方向靠近机器狗，逐顶点或整圆验证清除覆盖。"""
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
            root = (
                slack / (discriminant + dot)
                if dot >= 0 and discriminant + dot > 0
                else (discriminant - dot) / distance2
            )
            fraction = min(fraction, max(0.0, root))
    fraction *= 1.0 - 1e-12
    candidate = center[0] + fraction * dx, center[1] + fraction * dy
    bound = (
        radius + math.dist(candidate, center)
        if sector
        else max(math.dist(candidate, point) for point in vertices) + 1e-8
    )
    if bound > 20.0 - 1e-6 or math.hypot(*candidate) > 3000:
        return center, radius
    return candidate, math.nextafter(bound, math.inf)


class Q4Controller:
    def __init__(
        self,
        client,
        *,
        max_refinements=12,
        per_plan_s=0.05,
        joint_mode="pair",
        joint_passes=3,
        source_bias_s=0.0,
        optical_max_points=3,
        optical_margin_s=1.0,
        optical_score="mean",
        optical_exit=True,
    ):
        if type(max_refinements) is not int or not 0 <= max_refinements <= 12 or max_refinements % 2:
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
        if joint_mode not in {"full", "pair", "pair_batch"}:
            raise ValueError("invalid joint mode")
        if type(joint_passes) is not int or not 0 <= joint_passes <= 8:
            raise ValueError("invalid passes")
        if not math.isfinite(source_bias_s) or not 0 <= source_bias_s <= 500:
            raise ValueError("invalid bias")
        self.joint_mode, self.joint_passes, self.source_bias_s = joint_mode, joint_passes, source_bias_s
        self._jobs = {}
        self._extra_counts = {j: 0 for j in range(1, 21)}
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
        self.measure_log.append(
            {
                "channel": state.channel,
                "point": point,
                "result": result,
                "bearing": response.get("svd_deg"),
                "station_index": station_index,
            }
        )
        if result == "near":
            self._clear(state, point, {"type": "near", "radius_bound_m": 5.0})
        return result

    def _clear(self, state, point, certificate, *, guaranteed=True):
        response = self.client.action("/clear", tuple(point), state.channel)
        if response.get("accepted") is not True:
            raise EvidenceError("Rejected clear cannot update source state")
        success = response["clear_result"] == "success"
        self.clear_log.append(
            {
                "channel": state.channel,
                "point": tuple(point),
                "success": success,
                "certificate": certificate,
            }
        )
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

    @staticmethod
    def _entry_centroid(polygon, fallback):
        """Uniform-area position estimate for scoring only, never a certificate."""
        cross = [a[0] * b[1] - a[1] * b[0] for a, b in zip(polygon, polygon[1:] + polygon[:1])]
        area2 = math.fsum(cross)
        if abs(area2) < 1e-7:
            return fallback
        pairs = list(zip(polygon, polygon[1:] + polygon[:1]))
        return tuple(
            math.fsum((a[axis] + b[axis]) * weight for (a, b), weight in zip(pairs, cross))
            / (3.0 * area2)
            for axis in (0, 1)
        )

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
        if radius <= 20 - 1e-6:
            return {"entries": (center,), "exit": center, "rf": False, "fixed_s": 5.0}
        estimate = self._entry_centroid(state.polygon, center)
        rounds = max(
            1, min(6 - cert.rounds, math.ceil(math.log(max(radius, 20.000001) / 20) / math.log(2)))
        )
        return {
            "entries": tuple(cert.probe_points()),
            "exit": estimate,
            "rf": True,
            "fixed_s": 5.0 * rounds + 5.0,
        }

    def _clear_enclosure(self, state, certificate, center, radius, sector):
        """同一清除执行路径同时处理扇形圆和多边形外包圆。"""
        center, radius = nearest_certified_clear(
            self.client.position, center, radius, state.polygon, sector=sector
        )
        self._clear(
            state,
            center,
            {
                "type": "sector_circle" if sector else "enclosing_polygon",
                "radius_bound_m": radius,
                "sector": certificate.snapshot(),
                "vertices": state.polygon,
            },
        )

    def _paired_measure(self, state, certificate, *, persistent=False):
        """完成当前认证探针对；只有双阴性才能施加距离收缩。"""
        before = certificate.snapshot()
        points = sorted(certificate.probe_points(), key=lambda p: math.dist(self.client.position, p))
        outcomes = []
        for point in points:
            probe_range = state.range_bound(point)
            outcome = self._measure(state, point)
            outcomes.append(outcome)
            if outcome == "near":
                return False
            if outcome == "direction":
                certificate.positive(point, self.measure_log[-1]["bearing"])
                certificate.tighten_distance(probe_range)
                break
        if outcomes == ["no_signal", "no_signal"]:
            certificate.both_negative()
        state.restrict_range(certificate.anchor, certificate.distance)
        decision = {
            "kind": "paired_shrink",
            "channel": state.channel,
            "round": certificate.rounds,
            "before": before,
            "probes": points[: len(outcomes)],
            "outcomes": outcomes,
            "after": certificate.snapshot(),
        }
        if persistent:
            decision.update(persistent=True, cumulative_refinements=self.refinements[state.channel])
        self.decisions.append(decision)
        return True

    def _service_full(self, state):
        """完整服务模式；低检测预算时保留固定 108 格光学后备。"""
        certificate = ShrinkCertificate(*state.first_direction)
        while state.status == "ACTIVE":
            certificate.tighten_distance(state.range_bound(certificate.anchor))
            center, radius, sector = self._clear_model(state, certificate)
            if radius <= 20 - 1e-6 and math.hypot(*center) <= 3000:
                self._clear_enclosure(state, certificate, center, radius, sector)
                return
            if certificate.rounds >= 6 or self.refinements[state.channel] + 2 > self.max_refinements:
                break
            if self.max_refinements == 12 and self.per_plan_s > 0:
                choice = choose_pair(state, certificate, self.client.position, 6 - certificate.rounds)
                self.decisions.append(
                    {
                        "kind": "adaptive_pair_choice",
                        "channel": state.channel,
                        "remaining_rounds": 6 - certificate.rounds,
                        **choice,
                    }
                )
            if not self._paired_measure(state, certificate):
                return
        if state.status == "CLEARED":
            return
        if self.max_refinements == 12:
            raise EvidenceError(
                "Six paired contractions did not produce the proved optical certificate"
            )
        self.fallback_sources.add(state.channel)
        skipped = 0
        for cell in state.fallback_cells():
            if state.certain_cell_impossible(cell):
                skipped += 1
                continue
            if self._clear(
                state,
                cell["center"],
                {
                    "type": "fixed_first_bearing_cell",
                    "cell_index": cell["index"],
                    "vertices": cell["polygon"],
                },
                guaranteed=False,
            ):
                self.decisions.append(
                    {
                        "kind": "fallback_complete",
                        "channel": state.channel,
                        "skipped_cells": skipped,
                        "success_cell": cell["index"],
                    }
                )
                return
        raise EvidenceError("All fixed 108 optical cells exhausted without success")

    def _try_optical_cover(self, state, radius, rf_choice):
        """Finish a certified small cover atomically; samples only rank costs."""
        if (
            self.optical_max_points < 2
            or radius > 20 * self.optical_max_points
            or rf_choice.get("hypothesis_count", 0) == 0
        ):
            return False
        hint = self._optical_exit_hint if self.optical_exit else None
        plan = plan_clear_cover(
            state.polygon, self.client.position, max_points=self.optical_max_points, exit_hint=hint
        )
        if plan is None:
            return False
        verify_cover(plan, state.polygon)
        hypotheses = state.scoring_hypotheses()
        if not hypotheses:
            return False
        forecast = []
        for hypothesis in hypotheses:
            source = hypothesis["position"]
            cost, previous = 0.0, self.client.position
            for point in plan["clear_points"]:
                cost += math.dist(previous, point) / 5.0
                previous = point
                if math.dist(point, source) <= 20.0:
                    cost += 5.0
                    if hint is not None:
                        cost += math.dist(point, hint) / 5.0
                    forecast.append(cost)
                    break
                cost += 3.0
            else:
                raise EvidenceError("A public hypothesis escaped the certified optical cover")
        optical_cost = (
            sum(forecast) / len(forecast)
            if self.optical_score == "mean"
            else plan.get("route_with_exit_upper_s", plan["worst_remaining_time_upper_s"])
        )
        rf_cost = rf_choice["score"] + float(self.client.current_channel != state.channel)
        if hint is not None:
            rf_cost += sum(math.dist(h["position"], hint) / 5.0 for h in hypotheses) / len(hypotheses)
        accepted = optical_cost + self.optical_margin_s < rf_cost
        self.decisions.append(
            {
                "kind": "optical_cover_choice" if accepted else "optical_cover_rejected",
                "channel": state.channel,
                "plan": plan,
                "optical_cost_s": optical_cost,
                "rf_cost_s": rf_cost,
                "optical_mean_s": sum(forecast) / len(forecast),
                "score_mode": self.optical_score,
                "radius_m": radius,
                "cost_scope": "public_history_forecast_not_pointwise_dominance",
            }
        )
        if not accepted:
            return False
        # A failed individual disk is expected. The entire committed route
        # must succeed because every possible position has a certified disk.
        for index, point in enumerate(plan["clear_points"]):
            if math.hypot(*point) > 3000:
                raise EvidenceError("Optical cover exceeds the planning domain")
            if self._clear(
                state,
                point,
                {"type": "optical_cover", "plan": plan, "clear_index": index},
                guaranteed=False,
            ):
                return True
        raise EvidenceError("Every disk of a complete optical cover failed")

    def _service_step(self, state):
        """One certified clear or one complete feedback pair; never half a pair."""
        if self.max_refinements != 12:
            return self._service_full(state)
        cert = self._job(state)
        center, radius, use_sector = self._clear_model(state, cert)
        if radius <= 20 - 1e-6 and math.hypot(*center) <= 3000:
            self._clear_enclosure(state, cert, center, radius, use_sector)
            return
        if (
            cert.rounds >= 6
            or self.refinements[state.channel] - self._extra_counts[state.channel] + 2 > 12
        ):
            raise EvidenceError("Persistent paired budget exhausted without clear certificate")
        if self.per_plan_s > 0:
            choice = choose_pair(state, cert, self.client.position, 6 - cert.rounds)
            extra = choose_single(state, cert, self.client.position, self._extra_counts[state.channel])
            if extra is not None:
                self._extra_counts[state.channel] += 1
                before_extra_polygon = list(state.polygon)
                before_extra_position = tuple(self.client.position)
                outcome = self._measure(state, extra["point"])
                self.decisions.append(
                    {
                        "kind": "optional_single_measure",
                        "channel": state.channel,
                        "outcome": outcome,
                        "measure_index": len(self.measure_log) - 1,
                        "before_polygon": before_extra_polygon,
                        "after_polygon": list(state.polygon),
                        "before_position": before_extra_position,
                        **extra,
                    }
                )
                if outcome == "near":
                    return
                cert.tighten_distance(state.range_bound(cert.anchor))
                center, radius, use_sector = self._clear_model(state, cert)
                if radius <= 20 - 1e-6:
                    self._clear_enclosure(state, cert, center, radius, use_sector)
                    return
                choice = choose_pair(state, cert, self.client.position, 6 - cert.rounds)
            self.decisions.append(
                {
                    "kind": "adaptive_pair_choice",
                    "channel": state.channel,
                    "remaining_rounds": 6 - cert.rounds,
                    **choice,
                }
            )
            if self._try_optical_cover(state, radius, choice):
                return
        self._paired_measure(state, cert, persistent=True)

    def _joint_order(self, active, remaining):
        """对全部源和必要站点比较完整费用路线；每次执行后据实重排。"""
        canonical = stations()
        sourcekeys = [("source", s.channel) for s in active]
        stationkeys = [("station", j) for j in remaining]
        model = {key: self._entry_model(self.states[key[1]]) for key in sourcekeys}
        for key in stationkeys:
            p = canonical[key[1]]
            model[key] = {"entries": (p,), "exit": p, "rf": False, "fixed_s": 0.0}
        keys = sourcekeys + stationkeys
        if not keys:
            return [], 0.0
        exits = {key: model[key]["exit"] for key in keys}
        exits[None] = self.client.position
        edge = {}
        for before, point in exits.items():
            for after, item in model.items():
                entry = min(item["entries"], key=lambda p: math.dist(point, p))
                edge[before, after] = (
                    math.dist(point, entry) + math.dist(entry, item["exit"])
                ) / 5.0 + item["fixed_s"]

        def score(order):
            return math.fsum(edge[a, b] for a, b in zip([None] + order, order))

        route = list(stationkeys)
        for key in sorted(sourcekeys, key=lambda k: (edge[None, k], k)):
            route = min(
                (route[:i] + [key] + route[i:] for i in range(len(route) + 1)),
                key=lambda r: (score(r), tuple(r)),
            )
        # A full-service-first route remains in the objective comparison.
        src = []
        todo = set(sourcekeys)
        previous = None
        while todo:
            item = min(todo, key=lambda k: (edge[previous, k], k))
            src.append(item)
            todo.remove(item)
            previous = item
        candidates = [route, src + stationkeys]
        route = min(candidates, key=lambda r: (score(r), tuple(r)))
        for _ in range(self.joint_passes):
            best, bestcost = route, score(route)
            for left in range(len(route) - 1):
                for right in range(left + 1, len(route)):
                    proposal = route[:left] + route[left : right + 1][::-1] + route[right + 1 :]
                    cost = score(proposal)
                    if cost < bestcost - 1e-8:
                        best, bestcost = proposal, cost
            if best is route:
                break
            route = best
        if self.source_bias_s and route[0][0] == "station" and sourcekeys:
            source = min(sourcekeys, key=lambda k: edge[None, k])
            proposal = [source] + [k for k in route if k != source]
            if score(proposal) <= score(route) + self.source_bias_s:
                route = proposal
        return route, score(route)

    def run(self):
        if self.client.action("/enter").get("accepted") is not True:
            raise EvidenceError("Enter rejected")
        remaining = tuple(self.station_order)
        visited = []
        canonical = stations()
        decisions = 0
        while True:
            self._apply_count_bound()
            active = [s for s in self.states.values() if s.status == "ACTIVE"]
            unknown = [s for s in self.states.values() if s.status == "UNKNOWN"]
            if not active and not unknown:
                break
            if decisions >= 25 + 16 * 7:
                raise EvidenceError("Joint task progress budget exhausted")
            remaining = optimize_remaining_station_order(self.client.position, remaining)
            needed = remaining if unknown else ()
            if self.joint_mode == "pair_batch" and active:
                route, cost = self._joint_order(active, ())
            else:
                route, cost = self._joint_order(active, needed)
            if not route:
                raise EvidenceError("Unresolved ledger has no remaining task")
            kind, index = route[0]
            decisions += 1
            self.decisions.append(
                {
                    "kind": "joint_task_choice",
                    "mode": self.joint_mode,
                    "task": (kind, index),
                    "route": route,
                    "estimated_virtual_s": cost,
                    "active_channels": [s.channel for s in active],
                    "remaining_stations": remaining,
                    "persistent_rounds": {j: c.rounds for j, c in self._jobs.items()},
                }
            )
            if kind == "station":
                remaining = tuple(j for j in remaining if j != index)
                visited.append(index)
                unknown.sort(key=lambda s: (s.channel != self.client.current_channel, s.channel))
                for state in unknown:
                    self._apply_count_bound()
                    if state.status != "UNKNOWN":
                        continue
                    self._measure(state, canonical[index], station_index=index)
                    if state.status == "ABSENT":
                        self.absence_reasons[state.channel] = "21_station_no_signal_certificate"
            else:
                state = self.states[index]
                self._optical_exit_hint = None
                if self.optical_exit and len(route) > 1:
                    next_kind, next_index = route[1]
                    if next_kind == "station":
                        self._optical_exit_hint = canonical[next_index]
                    else:
                        entry_model = self._entry_model(self.states[next_index])
                        self._optical_exit_hint = min(
                            entry_model["entries"], key=lambda p: math.dist(self.client.position, p)
                        )
                if self.joint_mode == "full":
                    self._service_full(state)
                else:
                    self._service_step(state)
        self.station_order = tuple(visited) + tuple(remaining)
        self.route = [canonical[j] for j in self.station_order]
        cleared = sum(s.status == "CLEARED" for s in self.states.values())
        if not 10 <= cleared <= 16 or not all(
            s.status in {"CLEARED", "ABSENT"} for s in self.states.values()
        ):
            raise EvidenceError("Invalid final completion ledger")
        if any(
            n - self._extra_counts[j] > self.max_refinements or self._extra_counts[j] > 3
            for j, n in self.refinements.items()
        ):
            raise EvidenceError("Cumulative source budget exceeded")
        result = {
            "algorithm": "Q4",
            "joint_mode": self.joint_mode,
            "stop_reason": "all_channels_resolved",
            "cleared_count": cleared,
            "station_order": list(self.station_order),
            "station_route_length_m": station_route_length(self.station_order),
            "measure_count": len(self.measure_log),
            "clear_count": len(self.clear_log),
            "extra_measurements": sum(self.refinements.values()),
            "fallback_sources": sorted(self.fallback_sources),
            "absence_reasons": self.absence_reasons,
            "states": {str(j): s.status for j, s in self.states.items()},
            "joint_task_count": decisions,
        }
        if self.client.action("/exit").get("accepted") is not True:
            raise EvidenceError("Exit unconfirmed")
        return result
