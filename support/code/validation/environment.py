"""自建离线环境；生成分布与空间误差保持历史案例语义，非官方模拟器。"""

import copy
import hashlib
import json
import math
import random
import threading
import time
import unicodedata

Q3_VERSION = "q3-synthetic-environment-1"
Q4_VERSION = "q4-independent-environment-1"
GENERATOR_VERSION = "q4-portable-random-generator-2"
ARENA_RADIUS_M = 1800.0
Q3_ERRORS = {"smooth", "hashed", "constant", "zero"}
Q4_ERRORS = {"smooth", "hashed", "constant_plus", "constant_minus", "zero"}


def _seed(*parts):
    raw = json.dumps(parts, ensure_ascii=True, separators=(",", ":")).encode()
    return int.from_bytes(hashlib.sha256(raw).digest(), "big")


def _point(value):
    if isinstance(value, dict) and set(value) == {"x", "y"}:
        value = (value["x"], value["y"])
    if not isinstance(value, (tuple, list)) or len(value) != 2:
        raise ValueError("A point must contain exactly two coordinates")
    if any(
        (
            isinstance(x, bool)
            or not isinstance(x, (int, float))
            or (not math.isfinite(x))
            or (abs(x) > 2000000)
            for x in value
        )
    ):
        raise ValueError("Coordinates must be finite numbers within +/-2000000")
    return tuple((0.0 if x == 0 else float(x) for x in value))


def _channel(value):
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or (not math.isfinite(value))
        or (int(value) != value)
        or (not 1 <= value <= 20)
    ):
        raise ValueError("Channel must be an integer in 1..20")
    return int(value)


def generate_q3(seed, distribution="uniform", error_model="smooth"):
    if distribution not in {"uniform", "edge_cluster"}:
        raise ValueError("distribution must be uniform or edge_cluster")
    if error_model not in Q3_ERRORS:
        raise ValueError("Unsupported error_model")
    rng = random.Random(_seed(Q3_VERSION, "case", seed))
    count = rng.randint(10, 16)
    channels = rng.sample(range(1, 21), count)
    cluster_angles = (
        [rng.uniform(0, 2 * math.pi) for _ in range(3)] if distribution == "edge_cluster" else []
    )
    sources = []
    for channel in channels:
        if distribution == "uniform":
            radius = ARENA_RADIUS_M * math.sqrt(rng.random())
            angle = rng.uniform(0, 2 * math.pi)
        else:
            radius = ARENA_RADIUS_M * math.sqrt(rng.uniform(0.8**2, 1.0))
            angle = rng.choice(cluster_angles) + rng.gauss(0.0, 0.08)
        sources.append(
            {
                "channel": channel,
                "position": [radius * math.cos(angle), radius * math.sin(angle)],
                "reception_radius_m": rng.uniform(1000.0, 1500.0),
            }
        )
    sources.sort(key=lambda item: item["channel"])
    return {
        "schema_version": Q3_VERSION,
        "kind": "SELF_CONSTRUCTED_CASE_NOT_OFFICIAL",
        "seed": seed,
        "distribution": distribution,
        "error_model": error_model,
        "error_amplitude_deg": 1.0,
        "sources": sources,
        "distribution_description": {
            "source_count": "Uniform integer 10..16; channels sampled without replacement from 1..20.",
            "position": (
                "Area-uniform disk: radius=1800*sqrt(U), angle=Uniform[0,2*pi)."
                if distribution == "uniform"
                else "Self-chosen stress distribution: three Gaussian angular clusters, sigma=0.08 rad; area-uniform radius in [1440,1800]."
            ),
            "reception_radius": "Independent Uniform[1000,1500], fixed per source.",
            "error": "Self-chosen deterministic spatial field; raw error bounded by +/-1 degree, followed by rounding the bearing to 0.01 degree.",
        },
    }


def generate_q4(seed, distribution="mixed_random", error_model="smooth"):
    allowed = {"mixed_random", "outward_ring", "grid_nodes", "bearing_wrap", "all_omni"}
    if distribution not in allowed or error_model not in Q4_ERRORS:
        raise ValueError("Unsupported distribution or error model")
    rng = random.Random(_seed(GENERATOR_VERSION, seed, distribution))
    count = 16 if distribution == "outward_ring" else rng.randint(10, 16)
    channels = sorted(rng.sample(range(1, 21), count))
    directional_channels = set(rng.sample(channels, rng.randint(1, count - 1)))
    nodes = [
        (700.0 * x, 700.0 * y)
        for x in range(-2, 3)
        for y in range(-2, 3)
        if math.hypot(700 * x, 700 * y) <= 1800
    ]
    rng.shuffle(nodes)
    sources = []
    for index, channel in enumerate(channels):
        angle = rng.uniform(0, 2 * math.pi)
        radius = 1800 * math.sqrt(rng.random())
        position = [radius * math.cos(angle), radius * math.sin(angle)]
        facing = rng.uniform(0, 360) if channel in directional_channels else None
        reception = rng.uniform(1000, 1500)
        if distribution == "outward_ring":
            angle = 2 * math.pi * index / count
            position = [1799.0 * math.cos(angle), 1799.0 * math.sin(angle)]
            facing, reception = (math.degrees(angle), 1000.0)
        elif distribution == "grid_nodes":
            position = list(nodes[index])
            facing = index % 4 * 90.0 if index % 3 else None
            reception = 1000.0
        elif distribution == "bearing_wrap":
            position = [100 + index * 100.0, (-1.0 if index % 2 else 1.0) * 1e-06]
            facing = 90.0 if index % 3 else None
            reception = 1000.0 if index % 2 else 1500.0
        elif distribution == "all_omni":
            facing = None
        sources.append(
            {
                "channel": channel,
                "position": position,
                "reception_radius_m": reception,
                "direction_deg": facing,
            }
        )
    return {
        "schema_version": Q4_VERSION,
        "generator_version": GENERATOR_VERSION,
        "kind": "SELF_CONSTRUCTED_CASE_NOT_OFFICIAL",
        "seed": seed,
        "distribution": distribution,
        "error_model": error_model,
        "sources": sources,
        "stress_only": distribution in {"outward_ring", "all_omni"},
        "assumptions": {
            "population": "10..16; unique channels sampled from 1..20",
            "direction": "null denotes omnidirectional; otherwise source-to-dog closed 180-degree half-plane",
            "random_position": "Area-uniform in radius-1800 disk for mixed_random and all_omni",
            "error": "Deterministic at each channel and point, raw bound +/-1 degree, rounded bearing to 0.01 degree",
            "time": "Each complete action increment rounded to nearest microsecond",
            "official_status": "No official simulator, practice result, or formal opportunity used",
        },
    }


class Environment:
    """真值仅由验证器持有；响应只含协议公开字段。"""

    def __init__(self, case):
        self._case = copy.deepcopy(case)
        self._seed = case.get("seed", 0)
        self.problem = 3 if case["schema_version"] == Q3_VERSION else 4
        self._error_model = case.get("error_model", "smooth")
        allowed = Q3_ERRORS if self.problem == 3 else Q4_ERRORS
        if self._error_model not in allowed:
            raise ValueError("Unsupported error model")
        self._amplitude = float(case.get("error_amplitude_deg", 1))
        if not math.isfinite(self._amplitude) or not 0 <= self._amplitude <= 1:
            raise ValueError("Raw angle error amplitude must be in [0,1]")
        self._fields, self.sources, self.cleared = {}, {}, set()
        for item in case["sources"]:
            channel, point = _channel(item["channel"]), _point(item["position"])
            radius, heading = float(item["reception_radius_m"]), item.get("direction_deg")
            if channel in self.sources or math.hypot(*point) > 1800 + 1e-9:
                raise ValueError("Duplicate channel or source outside target disk")
            if not math.isfinite(radius) or not 1000 <= radius <= 1500:
                raise ValueError("Reception radius must be in [1000,1500]")
            if heading is not None and (isinstance(heading, bool) or not math.isfinite(heading)):
                raise ValueError("Direction must be a finite angle or null")
            self.sources[channel] = dict(
                position=point,
                radius=radius,
                heading=None if heading is None else float(heading) % 360,
            )
        if len(self.sources) > 16:
            raise ValueError("At most 16 sources")
        self.position, self.current_channel = (0.0, 0.0), 1

    def measure(self, position, channel):
        position, channel = _point(position), _channel(channel)
        source = self.sources.get(channel)
        result = {"measure_result": "no_signal"}
        if source and channel not in self.cleared:
            dx, dy = position[0] - source["position"][0], position[1] - source["position"][1]
            distance = (math.dist(position, source["position"]) if self.problem == 3
                        else math.hypot(dx, dy))
            heading = source["heading"]
            front = (
                heading is None
                or dx * math.cos(math.radians(heading)) + dy * math.sin(math.radians(heading))
                >= -1e-10
            )
            if distance <= source["radius"] and front:
                if distance <= 5:
                    result = {"measure_result": "near"}
                else:
                    bearing = math.degrees(math.atan2(-dy, -dx))
                    if self.problem == 3:
                        bearing %= 360.0
                    error = (
                        self._q3_error(position, channel)
                        if self.problem == 3
                        else self._q4_error(position, channel)
                    )
                    result = {
                        "measure_result": "direction",
                        "svd_deg": round((bearing + error) % 360, 2) % 360,
                    }
        movement, switch = math.dist(self.position, position) / 5, int(channel != self.current_channel)
        cost = movement + 5 + switch if self.problem == 3 else movement + switch + 5
        self.position, self.current_channel = position, channel
        return {"cost_s": cost, **result}

    def clear(self, position, channel):
        position, channel = _point(position), _channel(channel)
        source = self.sources.get(channel)
        success = (
            source is not None
            and channel not in self.cleared
            and math.dist(position, source["position"]) <= 20
        )
        if success:
            self.cleared.add(channel)
        cost = math.dist(self.position, position) / 5 + (5 if success else 3)
        self.position = position
        return {"cost_s": cost, "clear_result": "success" if success else "no_target_in_range"}

    def summary(self):
        return {
            "cleared_count": len(self.cleared),
            "total_source_count": len(self.sources),
            "all_cleared": len(self.cleared) == len(self.sources),
        }

    def _q3_error(self, position, channel):
        position = tuple((0.0 if coordinate == 0 else float(coordinate) for coordinate in position))
        if self._error_model == "zero":
            return 0.0
        if self._error_model == "hashed":
            coordinate_key = tuple((float(v).hex() for v in position))
            rng = random.Random(_seed(Q3_VERSION, self._seed, channel, coordinate_key))
            return self._amplitude * rng.uniform(-1.0, 1.0)
        if channel not in self._fields:
            rng = random.Random(_seed(Q3_VERSION, "field", self._seed, channel))
            bias = rng.uniform(-0.25, 0.25)
            waves = []
            for _ in range(6):
                weight = rng.uniform(0.2, 1.0)
                angle = rng.uniform(0, 2 * math.pi)
                wavelength = math.exp(rng.uniform(math.log(150.0), math.log(3000.0)))
                frequency = 2 * math.pi / wavelength
                waves.append(
                    (
                        weight,
                        frequency * math.cos(angle),
                        frequency * math.sin(angle),
                        rng.uniform(0, 2 * math.pi),
                    )
                )
            self._fields[channel] = (bias, waves, rng.uniform(-1.0, 1.0))
        bias, waves, constant = self._fields[channel]
        if self._error_model == "constant":
            return self._amplitude * constant
        numerator = bias + sum(
            (
                weight * math.sin(kx * position[0] + ky * position[1] + phase)
                for weight, kx, ky, phase in waves
            )
        )
        denominator = abs(bias) + sum((abs(wave[0]) for wave in waves))
        return self._amplitude * max(-1.0, min(1.0, numerator / denominator))

    def _q4_error(self, position, channel):
        if self._error_model == "zero":
            return 0.0
        if self._error_model == "constant_plus":
            return 1.0
        if self._error_model == "constant_minus":
            return -1.0
        if self._error_model == "hashed":
            key = tuple(((0.0 if v == 0 else float(v)).hex() for v in position))
            return random.Random(_seed(self._case.get("seed", 0), channel, key)).uniform(-1, 1)
        if channel not in self._fields:
            rng = random.Random(_seed(Q4_VERSION, "field", self._case.get("seed", 0), channel))
            self._fields[channel] = [
                (
                    rng.uniform(0.1, 1),
                    rng.uniform(-0.02, 0.02),
                    rng.uniform(-0.02, 0.02),
                    rng.uniform(0, 2 * math.pi),
                )
                for _ in range(5)
            ]
        waves = self._fields[channel]
        return sum(
            (
                w * math.sin(kx * position[0] + ky * position[1] + phase)
                for w, kx, ky, phase in waves
            )
        ) / sum((w for w, *_ in waves))


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def _identifier(value, maximum):
    return (
        isinstance(value, str)
        and 1 <= len(value.encode("utf-8")) <= maximum
        and (not any((unicodedata.category(c) in {"Cc", "Cf"} for c in value)))
    )


class MockArena:

    def __init__(self, case, robot_id="TEST-TEAM", remaining_real_s=1200):
        self.environment = Environment(case)
        self.robot_id = robot_id
        self.remaining_real_s = remaining_real_s
        self.entered = False
        self.exited = False
        self.virtual_time_us = 0
        self.requests = []
        self.actions = []
        self.idempotency = {}
        self.protocol_errors = []
        self.replay_count = 0
        self.concurrent_conflicts = 0
        self._lock = threading.Lock()

    @property
    def virtual_time_s(self):
        return self.virtual_time_us / 1000000

    def response(self, accepted, **extra):
        return {
            "accepted": accepted,
            "real_timestamp_ms": int(time.time() * 1000),
            "virtual_time_s": self.virtual_time_s if accepted else 0,
            **extra,
        }

    def _error(self, status, reason):
        self.protocol_errors.append({"status": status, "reason": reason})
        return (status, self.response(False))

    def process(self, path, body, content_type="application/json"):
        if not self._lock.acquire(blocking=False):
            self.concurrent_conflicts += 1
            return (409, self.response(False))
        try:
            return self._process(path, body, content_type)
        finally:
            self._lock.release()

    def _process(self, path, body, content_type):
        if path not in {"/enter", "/measure", "/clear", "/exit"}:
            return self._error(404, "Exact protocol path required")
        if content_type.lower().replace(" ", "") not in {
            "application/json",
            "application/json;charset=utf-8",
        }:
            return self._error(415, "Unsupported Content-Type")
        if len(body) > 65536:
            return self._error(413, "Body too large")
        try:
            if body.startswith(b"\xef\xbb\xbf"):
                raise ValueError("UTF-8 BOM not allowed")
            payload = json.loads(
                body.decode("utf-8"),
                object_pairs_hook=_unique_object,
                parse_constant=lambda value: (_ for _ in ()).throw(
                    ValueError("Nonfinite JSON literal")
                ),
            )
            if not isinstance(payload, dict):
                raise ValueError("JSON object required")
        except (UnicodeError, ValueError, TypeError):
            return self._error(400, "Malformed JSON")
        expected = {"arena_id", "robot_id", "request_id"}
        if path in {"/measure", "/clear"}:
            expected |= {"position", "channel"}
        if set(payload) - expected:
            return self._error(200, "Unknown top-level fields")
        if expected - set(payload):
            return self._error(400, "Missing required fields")
        if not _identifier(payload["robot_id"], 64) or not _identifier(payload["request_id"], 128):
            return self._error(400, "Invalid identifier")
        if not isinstance(payload["arena_id"], str):
            return self._error(400, "arena_id must be a string")
        if payload["arena_id"] != "default" or payload["robot_id"] != self.robot_id:
            return self._error(200, "Wrong arena/team")
        if path in {"/measure", "/clear"}:
            point = payload["position"]
            if not isinstance(point, dict) or {"x", "y"} - set(point):
                return self._error(400, "Missing coordinates")
            if set(point) - {"x", "y"}:
                return self._error(200, "Unknown position fields")
            for v in point.values():
                if (
                    isinstance(v, bool)
                    or not isinstance(v, (int, float))
                    or (not math.isfinite(v))
                    or (abs(v) > 2000000)
                ):
                    return self._error(400, "Invalid coordinate")
            channel = payload["channel"]
            if (
                isinstance(channel, bool)
                or not isinstance(channel, (int, float))
                or (not math.isfinite(channel))
                or (int(channel) != channel)
                or (not 1 <= channel <= 20)
            ):
                return self._error(400, "Invalid channel")
        request_id = payload["request_id"]
        fingerprint = (
            path,
            json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")),
        )
        if request_id in self.idempotency:
            previous = self.idempotency[request_id]
            if previous["fingerprint"] != fingerprint:
                return self._error(409, "Same request ID changed its action")
            self.replay_count += 1
            return (previous["status"], copy.deepcopy(previous["response"]))
        if path == "/enter":
            if self.entered or self.exited:
                return self._error(200, "Cannot reenter")
            self.entered = True
            response = self.response(
                True,
                max_virtual_duration_s=360000,
                max_real_duration_s=1200,
                remaining_real_duration_s=self.remaining_real_s,
            )
        elif not self.entered or self.exited:
            return self._error(200, "Not an active entered session")
        elif path == "/exit":
            self.exited = True
            response = self.response(True, exit_reason="user_exit")
        else:
            point = payload["position"]
            result = getattr(self.environment, path[1:])(
                (point["x"], point["y"]), int(payload["channel"])
            )
            self.virtual_time_us += round(result["cost_s"] * 1000000)
            key = "measure_result" if path == "/measure" else "clear_result"
            extra = {key: result[key]}
            if key == "measure_result" and result[key] == "direction":
                extra["svd_deg"] = round(result["svd_deg"], 2) % 360
            response = self.response(True, **extra)
        self.actions.append(
            {"path": path, "payload": copy.deepcopy(payload), "response": copy.deepcopy(response)}
        )
        self.idempotency[request_id] = {
            "fingerprint": fingerprint,
            "status": 200,
            "response": copy.deepcopy(response),
        }
        return (200, response)

    def transport(self, path, encoded_body, timeout):
        return self.process(path, encoded_body)
