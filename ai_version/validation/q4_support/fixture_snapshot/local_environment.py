"""Independent Q4 physical fixture. SELF-CONSTRUCTED, NOT OFFICIAL.

The controller receives LocalClient, which supplies documented feedback and
public robot state only. Source truth and complete action traces belong to the
test runner. This implementation intentionally does not import Q3 geometry,
Q4 geometry, state updates, or controller inference.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import random
import time

VERSION = "q4-independent-environment-1"
GENERATOR_VERSION = "q4-portable-random-generator-2"
ERROR_MODELS = {"zero", "smooth", "hashed", "constant_plus", "constant_minus"}


def _seed(*parts):
    raw = json.dumps(parts, ensure_ascii=True, separators=(",", ":")).encode()
    return int.from_bytes(hashlib.sha256(raw).digest(), "big")


def _point(value):
    if isinstance(value, dict) and set(value) == {"x", "y"}:
        value = value["x"], value["y"]
    if not isinstance(value, (tuple, list)) or len(value) != 2:
        raise ValueError("A point must contain exactly two coordinates")
    if any(isinstance(x, bool) or not isinstance(x, (int, float)) or
           not math.isfinite(x) or abs(x) > 2000000 for x in value):
        raise ValueError("Coordinates must be finite numbers within +/-2000000")
    return tuple(0.0 if x == 0 else float(x) for x in value)


def _channel(value):
    if (isinstance(value, bool) or not isinstance(value, (int, float)) or
            not math.isfinite(value) or int(value) != value or not 1 <= value <= 20):
        raise ValueError("Channel must be an integer in 1..20")
    return int(value)


def generate_case(seed, distribution="mixed_random", error_model="smooth"):
    """A reproducible, disclosed artificial distribution, not official cases.

    Full cases have 10..16 sources with different channels. Grid-node sources
    use the 700 m square lattice. outward_ring deliberately removes reception
    at every point inside the source ring for outward radial antennas.
    """
    allowed = {"mixed_random", "outward_ring", "grid_nodes", "bearing_wrap", "all_omni"}
    if distribution not in allowed or error_model not in ERROR_MODELS:
        raise ValueError("Unsupported distribution or error model")
    rng = random.Random(_seed(GENERATOR_VERSION, seed, distribution))
    count = 16 if distribution == "outward_ring" else rng.randint(10, 16)
    channels = sorted(rng.sample(range(1, 21), count))
    directional_channels = set(rng.sample(channels, rng.randint(1, count - 1)))
    nodes = [(700.0 * x, 700.0 * y) for x in range(-2, 3) for y in range(-2, 3)
             if math.hypot(700 * x, 700 * y) <= 1800]
    rng.shuffle(nodes)
    sources = []
    for index, channel in enumerate(channels):
        angle = rng.uniform(0, 2 * math.pi)
        radius = 1800 * math.sqrt(rng.random())
        position = [radius * math.cos(angle), radius * math.sin(angle)]
        # Unlike the original unit fixture, randomly choose both the count
        # and identities of directional sources. Each ordinary mixed case
        # contains at least one of each source type.
        facing = rng.uniform(0, 360) if channel in directional_channels else None
        reception = rng.uniform(1000, 1500)
        if distribution == "outward_ring":
            angle = 2 * math.pi * index / count
            position = [1799.0 * math.cos(angle), 1799.0 * math.sin(angle)]
            facing, reception = math.degrees(angle), 1000.0
        elif distribution == "grid_nodes":
            position = list(nodes[index])
            facing = (index % 4) * 90.0 if index % 3 else None
            reception = 1000.0
        elif distribution == "bearing_wrap":
            # Sources just above/below the east axis produce angles crossing
            # 0/360 under rounding and the constant +/-1-degree fields.
            position = [100 + index * 100.0, (-1.0 if index % 2 else 1.0) * 1e-6]
            facing = 90.0 if index % 3 else None
            reception = 1000.0 if index % 2 else 1500.0
        elif distribution == "all_omni":
            facing = None
        sources.append({"channel": channel, "position": position,
                        "reception_radius_m": reception, "direction_deg": facing})
    return {"schema_version": VERSION, "generator_version": GENERATOR_VERSION,
            "kind": "SELF_CONSTRUCTED_CASE_NOT_OFFICIAL",
            "seed": seed, "distribution": distribution, "error_model": error_model,
            "sources": sources,
            "stress_only": distribution in {"outward_ring", "all_omni"},
            "assumptions": {
                "population": "10..16; unique channels sampled from 1..20",
                "direction": "null denotes omnidirectional; otherwise source-to-dog closed 180-degree half-plane",
                "random_position": "Area-uniform in radius-1800 disk for mixed_random and all_omni",
                "error": "Deterministic at each channel and point, raw bound +/-1 degree, rounded bearing to 0.01 degree",
                "time": "Each complete action increment rounded to nearest microsecond",
                "official_status": "No official simulator, practice result, or formal opportunity used"}}


def benchmark_cases():
    specs = [(2026091100 + i, "mixed_random", model) for i, model in enumerate(
        ["smooth", "hashed", "constant_plus", "constant_minus", "smooth", "hashed"])]
    specs += [(2026091120, "outward_ring", "smooth"),
              (2026091121, "outward_ring", "constant_plus"),
              (2026091130, "grid_nodes", "hashed"),
              (2026091131, "grid_nodes", "constant_minus"),
              (2026091140, "bearing_wrap", "constant_plus"),
              (2026091141, "bearing_wrap", "constant_minus"),
              (2026091150, "all_omni", "smooth"),
              (2026091151, "all_omni", "hashed")]
    return [generate_case(*spec) for spec in specs]


class SyntheticEnvironment:
    """Runner-owned physical world; truth is never placed in feedback."""

    def __init__(self, case):
        self._case = copy.deepcopy(case)
        self._error_model = case.get("error_model", "zero")
        if self._error_model not in ERROR_MODELS:
            raise ValueError("Unsupported error model")
        self._sources = {}
        self._fields = {}
        for item in case["sources"]:
            channel = _channel(item["channel"])
            position = _point(item["position"])
            reception = float(item["reception_radius_m"])
            facing = item.get("direction_deg")
            if channel in self._sources or math.hypot(*position) > 1800 + 1e-9:
                raise ValueError("Duplicate channel or source outside target disk")
            if not math.isfinite(reception) or not 1000 <= reception <= 1500:
                raise ValueError("Reception radius must be in [1000,1500]")
            if facing is not None and (not math.isfinite(facing) or isinstance(facing, bool)):
                raise ValueError("Direction must be a finite angle or null")
            self._sources[channel] = {"position": position, "reception_radius_m": reception,
                                      "direction_deg": None if facing is None else float(facing) % 360,
                                      "cleared": False}
        if len(self._sources) > 16:
            raise ValueError("At most 16 sources; unit fixtures may contain fewer than 10")
        self.position = (0.0, 0.0)
        self.current_channel = 1
        self._virtual_us = 0
        self._log = []

    @property
    def virtual_time_s(self):
        return self._virtual_us / 1_000_000

    @property
    def log(self):
        return copy.deepcopy(self._log)

    def _error_at(self, position, channel):
        """L1-normalized smooth field or a reproducible point hash."""
        if self._error_model == "zero":
            return 0.0
        if self._error_model == "constant_plus":
            return 1.0
        if self._error_model == "constant_minus":
            return -1.0
        if self._error_model == "hashed":
            key = tuple((0.0 if v == 0 else float(v)).hex() for v in position)
            return random.Random(_seed(self._case.get("seed", 0), channel, key)).uniform(-1, 1)
        if channel not in self._fields:
            rng = random.Random(_seed(VERSION, "field", self._case.get("seed", 0), channel))
            self._fields[channel] = [(rng.uniform(.1, 1), rng.uniform(-.02, .02),
                                      rng.uniform(-.02, .02), rng.uniform(0, 2 * math.pi))
                                     for _ in range(5)]
        waves = self._fields[channel]
        return sum(w * math.sin(kx * position[0] + ky * position[1] + phase)
                   for w, kx, ky, phase in waves) / sum(w for w, *_ in waves)

    def _measurement(self, point, channel):
        source = self._sources.get(channel)
        if source is None or source["cleared"]:
            return {"measure_result": "no_signal"}
        dx, dy = point[0] - source["position"][0], point[1] - source["position"][1]
        distance = math.hypot(dx, dy)
        if distance > source["reception_radius_m"]:
            return {"measure_result": "no_signal"}
        if source["direction_deg"] is not None:
            facing = math.radians(source["direction_deg"])
            # Source -> dog, deliberately opposite to the bearing direction.
            # 1e-10 m only absorbs trig roundoff at the closed 90-degree edge.
            if dx * math.cos(facing) + dy * math.sin(facing) < -1e-10:
                return {"measure_result": "no_signal"}
        if distance <= 5.0:
            return {"measure_result": "near"}
        bearing = math.degrees(math.atan2(-dy, -dx))
        return {"measure_result": "direction",
                "svd_deg": round((bearing + self._error_at(point, channel)) % 360, 2) % 360}

    def action(self, path, position, channel):
        if path not in {"/measure", "/clear"}:
            raise ValueError("Physical action must be /measure or /clear")
        position, channel = _point(position), _channel(channel)
        before_position, before_channel, before_time = self.position, self.current_channel, self.virtual_time_s
        movement_s = math.dist(position, self.position) / 5.0
        switch_s = int(path == "/measure" and channel != self.current_channel)
        if path == "/measure":
            result = self._measurement(position, channel)
            operation_s = 5
            self.current_channel = channel
        else:
            source = self._sources.get(channel)
            success = (source is not None and not source["cleared"] and
                       math.dist(position, source["position"]) <= 20.0)
            result = {"clear_result": "success" if success else "no_target_in_range"}
            operation_s = 3 + 2 * int(success)
            if success:
                source["cleared"] = True
        self.position = position
        cost_us = round((movement_s + switch_s + operation_s) * 1_000_000)
        self._virtual_us += cost_us
        response = {"accepted": True, "real_timestamp_ms": int(time.time() * 1000),
                    "virtual_time_s": self.virtual_time_s, **result}
        self._log.append({"action_index": len(self._log) + 1, "path": path,
                          "position_before": before_position, "position": position,
                          "channel_before": before_channel, "channel": channel,
                          "channel_after": self.current_channel, "virtual_time_before_s": before_time,
                          "movement_s": movement_s, "switch_s": switch_s,
                          "operation_s": operation_s, "cost_us": cost_us,
                          "response": copy.deepcopy(response)})
        return response

    def export_case_truth(self):
        return copy.deepcopy(self._case)

    def summary(self):
        success = sum(s["cleared"] for s in self._sources.values())
        counts = {"measure": 0, "clear_success": 0, "clear_failed": 0, "channel_switch": 0}
        for row in self._log:
            counts["channel_switch"] += row["switch_s"]
            if row["path"] == "/measure":
                counts["measure"] += 1
            else:
                counts["clear_success" if row["response"]["clear_result"] == "success" else "clear_failed"] += 1
        return {"not_official": True, "total_source_count": len(self._sources),
                "cleared_count": success, "all_cleared": success == len(self._sources),
                "virtual_time_s": self.virtual_time_s, "counts": counts}


class LocalClient:
    """Public-state client facade for the independent test environment."""

    def __init__(self, environment, remaining_real_s=1200):
        self._dispatch = environment.action
        self.position = (0.0, 0.0)
        self.current_channel = 1
        self.virtual_time_s = 0.0
        self.entered = self.exited = self.poisoned = self.blocked = self.rejected = False
        self.clock = time.monotonic
        self.real_deadline = math.inf
        self.max_virtual_duration_s = 360000.0
        self.max_observed_call_s = 0.0
        self.remaining_real_s = remaining_real_s
        self.audit_hook = None
        self.session_log = []

    @property
    def safe_to_exit(self):
        return self.entered and not self.exited and self.clock() < self.real_deadline

    def remaining_real_time_s(self):
        return max(0.0, self.real_deadline - self.clock())

    def action(self, path, position=None, channel=None):
        if self.audit_hook is not None:
            self.audit_hook()
        start = self.clock()
        if path == "/enter" and not self.entered and not self.exited:
            self.entered = True
            self.real_deadline = start + self.remaining_real_s
            response = {"accepted": True, "real_timestamp_ms": int(time.time() * 1000),
                        "virtual_time_s": 0.0, "max_virtual_duration_s": 360000,
                        "max_real_duration_s": 1200, "remaining_real_duration_s": self.remaining_real_s}
        elif not self.entered or self.exited:
            raise RuntimeError("Local test client requires one active entered session")
        elif path == "/exit":
            self.exited = True
            response = {"accepted": True, "real_timestamp_ms": int(time.time() * 1000),
                        "virtual_time_s": self.virtual_time_s, "exit_reason": "user_exit"}
        else:
            if start >= self.real_deadline or self.virtual_time_s >= self.max_virtual_duration_s:
                raise RuntimeError("Local test deadline exceeded")
            response = self._dispatch(path, position, channel)
            self.position = _point(position)
            if path == "/measure":
                self.current_channel = _channel(channel)
            self.virtual_time_s = response["virtual_time_s"]
        self.max_observed_call_s = max(self.max_observed_call_s, self.clock() - start)
        self.session_log.append({"path": path, "position": position, "channel": channel,
                                 "response": copy.deepcopy(response)})
        return response
