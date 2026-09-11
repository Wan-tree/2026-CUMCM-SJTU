"""Independent local Q3 environment; not the official simulator.

Only measure(position, channel) and clear(position, channel) are actions.
Movement is charged inside them, matching the published interface. There is
no independent move action. The runner may inspect summary()/export_case_truth()
after execution; the planner must receive only feedback and public state.

Generated distributions and spatial error fields are explicit modeling choices,
not claims about the official hidden-case generator. This module does not model
HTTP, request IDs, concurrency, real-time windows, or automatic timeout rejection.
"""

from __future__ import annotations

import copy
import hashlib
import json
import math
from pathlib import Path
import random

VERSION = "q3-synthetic-environment-1"
ARENA_RADIUS_M = 1800.0
MOVE_SPEED_M_S = 5.0
COORDINATE_LIMIT_M = 2_000_000.0
ERROR_MODELS = {"smooth", "hashed", "constant", "zero"}


def _stable_seed(*parts):
    payload = json.dumps(parts, ensure_ascii=True, separators=(",", ":")).encode("utf-8")
    return int.from_bytes(hashlib.sha256(payload).digest(), "big")


def _point(value):
    if isinstance(value, dict):
        if "x" not in value or "y" not in value:
            raise ValueError("Position requires x and y.")
        values = (value["x"], value["y"])
    elif isinstance(value, (tuple, list)) and len(value) == 2:
        values = value
    else:
        raise ValueError("Position must be a two-coordinate sequence or x/y mapping.")
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in values):
        raise ValueError("Position coordinates must be numbers, not booleans.")
    result = tuple(float(v) for v in values)
    if any(not math.isfinite(v) or abs(v) > COORDINATE_LIMIT_M for v in result):
        raise ValueError("Position coordinates must be finite and within +/-2000000 m.")
    return tuple(0.0 if v == 0 else v for v in result)


def _channel(value):
    if (isinstance(value, bool) or not isinstance(value, (int, float))
            or not math.isfinite(value) or int(value) != value or not 1 <= value <= 20):
        raise ValueError("Channel must be an integer from 1 to 20.")
    return int(value)


def generate_case(seed, distribution="uniform", error_model="smooth"):
    """Return runner-owned truth: N~DiscreteUniform(10..16), unique channels.

    uniform: independent area-uniform positions in the radius-1800 disk.
    edge_cluster: three angular clusters in the outer 80%-100% radius annulus.
    R is independently drawn from Uniform[1000,1500] and then stays fixed.
    """
    if distribution not in {"uniform", "edge_cluster"}:
        raise ValueError("distribution must be uniform or edge_cluster")
    if error_model not in ERROR_MODELS:
        raise ValueError("Unsupported error_model")
    rng = random.Random(_stable_seed(VERSION, "case", seed))
    count = rng.randint(10, 16)
    channels = rng.sample(range(1, 21), count)
    cluster_angles = [rng.uniform(0, 2 * math.pi) for _ in range(3)] if distribution == "edge_cluster" else []
    sources = []
    for channel in channels:
        if distribution == "uniform":
            radius = ARENA_RADIUS_M * math.sqrt(rng.random())
            angle = rng.uniform(0, 2 * math.pi)
        else:
            radius = ARENA_RADIUS_M * math.sqrt(rng.uniform(0.8 ** 2, 1.0))
            angle = rng.choice(cluster_angles) + rng.gauss(0.0, 0.08)
        sources.append({"channel": channel,
                        "position": [radius * math.cos(angle), radius * math.sin(angle)],
                        "reception_radius_m": rng.uniform(1000.0, 1500.0)})
    sources.sort(key=lambda item: item["channel"])
    return {
        "schema_version": VERSION,
        "kind": "SELF_CONSTRUCTED_CASE_NOT_OFFICIAL",
        "seed": seed,
        "distribution": distribution,
        "error_model": error_model,
        "error_amplitude_deg": 1.0,
        "sources": sources,
        "distribution_description": {
            "source_count": "Uniform integer 10..16; channels sampled without replacement from 1..20.",
            "position": ("Area-uniform disk: radius=1800*sqrt(U), angle=Uniform[0,2*pi)."
                         if distribution == "uniform" else
                         "Self-chosen stress distribution: three Gaussian angular clusters, sigma=0.08 rad; area-uniform radius in [1440,1800]."),
            "reception_radius": "Independent Uniform[1000,1500], fixed per source.",
            "error": "Self-chosen deterministic spatial field; raw error bounded by +/-1 degree, followed by rounding the bearing to 0.01 degree.",
        },
    }


class SyntheticEnvironment:
    """Local state machine. Private truth is never included in action feedback.

    Constructors also accept 0..16-source unit fixtures; generate_case always
    generates complete 10..16-source cases. summary and export_case_truth are
    runner-only reporting methods and must not be exposed to a planner.
    """

    def __init__(self, case):
        self._case = copy.deepcopy(case)
        self._seed = self._case.get("seed", 0)
        self._error_model = self._case.get("error_model", "smooth")
        if self._error_model not in ERROR_MODELS:
            raise ValueError("Unsupported error model")
        self._amplitude = float(self._case.get("error_amplitude_deg", 1.0))
        if not math.isfinite(self._amplitude) or not 0 <= self._amplitude <= 1:
            raise ValueError("Raw angle error amplitude must be between 0 and 1 degree.")
        self._sources = {}
        for source in self._case["sources"]:
            channel = _channel(source["channel"])
            position = _point(source["position"])
            radius = float(source["reception_radius_m"])
            if channel in self._sources or math.hypot(*position) > ARENA_RADIUS_M + 1e-9:
                raise ValueError("Duplicate source channel or source outside the target disk.")
            if not math.isfinite(radius) or not 1000 <= radius <= 1500:
                raise ValueError("Source reception radius must be in [1000,1500].")
            self._sources[channel] = {"position": position, "reception_radius_m": radius,
                                      "cleared": False, "first_detection_time_s": None,
                                      "clear_time_s": None}
        if len(self._sources) > 16:
            raise ValueError("At most 16 sources are allowed.")
        self._position, self._current_channel, self._virtual_time = (0.0, 0.0), 1, 0.0
        self._log, self._fields = [], {}

    @property
    def position(self):
        return self._position

    @property
    def current_channel(self):
        return self._current_channel

    @property
    def virtual_time(self):
        return self._virtual_time

    @property
    def log(self):
        return copy.deepcopy(self._log)

    def public_state(self):
        return {"position": self.position, "current_channel": self.current_channel,
                "virtual_time_s": self.virtual_time}

    def _error_at(self, position, channel):
        position = tuple(0.0 if coordinate == 0 else float(coordinate) for coordinate in position)
        if self._error_model == "zero":
            return 0.0
        if self._error_model == "hashed":
            coordinate_key = tuple(float(v).hex() for v in position)
            rng = random.Random(_stable_seed(VERSION, self._seed, channel, coordinate_key))
            return self._amplitude * rng.uniform(-1.0, 1.0)
        if channel not in self._fields:
            rng = random.Random(_stable_seed(VERSION, "field", self._seed, channel))
            bias = rng.uniform(-0.25, 0.25)
            waves = []
            for _ in range(6):
                weight = rng.uniform(0.2, 1.0)
                angle = rng.uniform(0, 2 * math.pi)
                wavelength = math.exp(rng.uniform(math.log(150.0), math.log(3000.0)))
                frequency = 2 * math.pi / wavelength
                waves.append((weight, frequency * math.cos(angle),
                              frequency * math.sin(angle), rng.uniform(0, 2 * math.pi)))
            self._fields[channel] = (bias, waves, rng.uniform(-1.0, 1.0))
        bias, waves, constant = self._fields[channel]
        if self._error_model == "constant":
            return self._amplitude * constant
        numerator = bias + sum(weight * math.sin(kx * position[0] + ky * position[1] + phase)
                               for weight, kx, ky, phase in waves)
        denominator = abs(bias) + sum(abs(wave[0]) for wave in waves)
        # L1 normalization supplies a global bound, not a sampled normalization.
        return self._amplitude * max(-1.0, min(1.0, numerator / denominator))

    def _record(self, action, position, channel, result, operation_s, switch_s, bearing=None):
        before_position, before_channel = self._position, self._current_channel
        distance = math.dist(before_position, position)
        movement_s = distance / MOVE_SPEED_M_S
        cost = movement_s + operation_s + switch_s
        before_time = self._virtual_time
        self._position = position
        if action == "measure":
            self._current_channel = channel
        self._virtual_time += cost
        response = {"accepted": True, "result": result, "position": position,
                    "current_channel": self._current_channel, "cost_s": cost,
                    "movement_cost_s": movement_s, "switch_cost_s": switch_s,
                    "operation_cost_s": operation_s, "virtual_time_s": self._virtual_time}
        response["measure_result" if action == "measure" else "clear_result"] = result
        if bearing is not None:
            response["bearing"] = bearing
            response["svd_deg"] = bearing
        row = {"action_index": len(self._log) + 1, "action": action,
               "position_before": before_position, "position": position,
               "channel": channel, "current_channel_before": before_channel,
               "current_channel_after": self._current_channel,
               "distance_m": distance, "virtual_time_before_s": before_time, **response}
        self._log.append(row)
        return copy.deepcopy(response)

    def measure(self, position, channel):
        position, channel = _point(position), _channel(channel)
        source = self._sources.get(channel)
        bearing = None
        if source is None or source["cleared"]:
            result = "no_signal"
        else:
            distance = math.dist(position, source["position"])
            if distance > source["reception_radius_m"]:
                result = "no_signal"
            elif distance <= 5.0:
                result = "near"
            else:
                result = "direction"
                true_bearing = math.degrees(math.atan2(source["position"][1] - position[1],
                                                       source["position"][0] - position[0])) % 360.0
                bearing = round((true_bearing + self._error_at(position, channel)) % 360.0, 2) % 360.0
        response = self._record("measure", position, channel, result, 5.0,
                                0.0 if channel == self._current_channel else 1.0, bearing)
        if source is not None and result in {"near", "direction"} and source["first_detection_time_s"] is None:
            source["first_detection_time_s"] = self._virtual_time
        return response

    def clear(self, position, channel):
        position, channel = _point(position), _channel(channel)
        source = self._sources.get(channel)
        success = (source is not None and not source["cleared"]
                   and math.dist(position, source["position"]) <= 20.0)
        result = "success" if success else "no_target_in_range"
        response = self._record("clear", position, channel, result, 5.0 if success else 3.0, 0.0)
        if success:
            source["cleared"] = True
            source["clear_time_s"] = self._virtual_time
        return response

    def summary(self):
        """POST-RUN ONLY: exposes true source count for runner evaluation."""
        counts = {key: 0 for key in ("measure", "clear", "direction", "near", "no_signal",
                                    "clear_success", "clear_failed", "channel_switch")}
        costs = {key: 0.0 for key in ("movement", "measurement", "channel_switch",
                                      "clear_failed", "clear_success")}
        for row in self._log:
            counts[row["action"]] += 1
            counts["channel_switch"] += int(row["switch_cost_s"] > 0)
            costs["movement"] += row["movement_cost_s"]
            costs["channel_switch"] += row["switch_cost_s"]
            if row["action"] == "measure":
                counts[row["result"]] += 1
                costs["measurement"] += row["operation_cost_s"]
            else:
                kind = "clear_success" if row["result"] == "success" else "clear_failed"
                counts[kind] += 1
                costs[kind] += row["operation_cost_s"]
        per_source = []
        for channel, source in sorted(self._sources.items()):
            detected, cleared = source["first_detection_time_s"], source["clear_time_s"]
            per_source.append({"channel": channel, "cleared": source["cleared"],
                               "first_detection_time_s": detected, "clear_time_s": cleared,
                               "elapsed_since_first_detection_s":
                                   None if detected is None or cleared is None else cleared - detected})
        cleared_count = sum(source["cleared"] for source in self._sources.values())
        return {"report_scope": "RUNNER_POST_RUN_ONLY", "virtual_time_s": self._virtual_time,
                "cleared_count": cleared_count, "total_source_count": len(self._sources),
                "all_cleared": cleared_count == len(self._sources), "counts": counts,
                "costs_s": costs, "total_distance_m": sum(row["distance_m"] for row in self._log),
                "per_source_outcomes": per_source,
                "exceeded_100_virtual_hours": self._virtual_time > 100 * 3600}

    def export_case_truth(self):
        """POST-RUN/runner only; never include this in planner input or logs."""
        return copy.deepcopy(self._case)


def _fixture(position=(0.0, 0.0), radius=1000.0, channel=1, error_model="zero"):
    return {"schema_version": VERSION, "kind": "UNIT_FIXTURE_NOT_FULL_CONTEST_CASE", "seed": 42,
            "error_model": error_model, "sources": [{"channel": channel, "position": list(position),
                                                       "reception_radius_m": radius}]}


def run_checks():
    results = []
    cases = [generate_case(seed) for seed in range(32)]
    for case in cases:
        assert 10 <= len(case["sources"]) <= 16
        assert len({s["channel"] for s in case["sources"]}) == len(case["sources"])
        assert all(math.hypot(*s["position"]) <= 1800 and 1000 <= s["reception_radius_m"] <= 1500
                   for s in case["sources"])
        assert case == generate_case(case["seed"])
    edge = generate_case(20260911, "edge_cluster")
    assert all(1440 - 1e-8 <= math.hypot(*s["position"]) <= 1800 for s in edge["sources"])
    results.append({"check": "complete_case_generation_and_reproducibility", "cases": 32, "status": "PASS"})

    boundary_count = 0
    for radius in (1000.0, 1250.0, 1500.0):
        env = SyntheticEnvironment(_fixture(radius=radius))
        for distance, expected in ((5 - 1e-6, "near"), (5.0, "near"), (5 + 1e-6, "direction"),
                                   (radius - 1e-6, "direction"), (radius, "direction"),
                                   (radius + 1e-6, "no_signal")):
            response = env.measure((distance, 0), 1)
            assert response["result"] == expected
            assert ("bearing" in response) == (expected == "direction")
            boundary_count += 1
    results.append({"check": "inclusive_near_and_reception_boundaries", "cases": boundary_count, "status": "PASS"})

    env = SyntheticEnvironment(_fixture())
    env.measure((0, 0), 2)
    assert env.clear((20 + 1e-6, 0), 1)["result"] == "no_target_in_range"
    success = env.clear((20.0, 0), 1)
    assert success["result"] == "success" and success["operation_cost_s"] == 5
    assert env.current_channel == 2 and success["switch_cost_s"] == 0
    repeated = env.clear((20, 0), 1)
    assert repeated["result"] == "no_target_in_range" and repeated["operation_cost_s"] == 3
    assert env.measure((0, 0), 1)["result"] == "no_signal"
    results.append({"check": "inclusive_clear_boundary_one_time_clear_and_channel_state", "status": "PASS"})

    error_checks = 0
    for model in ERROR_MODELS:
        env = SyntheticEnvironment(_fixture((1000.0, 0.0), 1500.0, error_model=model))
        first = env.measure((100, 200), 1)
        env.measure((300, 400), 2)
        again = env.measure((100.0, 200.0), 1)
        twin = SyntheticEnvironment(env.export_case_truth()).measure((100, 200), 1)
        assert first["bearing"] == again["bearing"] == twin["bearing"]
        for x in range(-1000, 2001, 200):
            for y in range(-1000, 1001, 200):
                position = (float(x), float(y))
                error = env._error_at(position, 1)  # Test-only access, never planner input.
                assert abs(error) <= 1.0
                response = env.measure(position, 1)
                if response["result"] == "direction":
                    truth = math.degrees(math.atan2(-y, 1000 - x)) % 360
                    diff = (response["bearing"] - truth + 180) % 360 - 180
                    assert abs(diff) <= 1.005 + 1e-9
                    error_checks += 1
        assert env._error_at((0.0, 0.0), 1) == env._error_at((-0.0, 0.0), 1)
    results.append({"check": "fixed_spatial_error_reproducibility_and_rounded_bound", "direction_checks": error_checks,
                    "models": sorted(ERROR_MODELS), "status": "PASS"})

    env = SyntheticEnvironment(_fixture((1500, 0), 1500))
    costs = [env.measure((300, 400), 1)["cost_s"], env.measure((300, 400), 2)["cost_s"],
             env.clear((300, 0), 3)["cost_s"], env.measure((300, 0), 2)["cost_s"]]
    assert costs == [105.0, 6.0, 83.0, 5.0] and env.virtual_time == 199.0
    env.clear((1500, 0), 1)
    env.clear((1500, 0), 1)
    summary = env.summary()
    counts = summary["counts"]
    recomputed = (summary["total_distance_m"] / 5 + 5 * counts["measure"]
                  + counts["channel_switch"] + 3 * counts["clear_failed"] + 5 * counts["clear_success"])
    assert abs(recomputed - env.virtual_time) < 1e-9
    assert abs(sum(summary["costs_s"].values()) - env.virtual_time) < 1e-9
    assert abs(sum(row["cost_s"] for row in env.log) - env.virtual_time) < 1e-9
    assert env.current_channel == 2
    results.append({"check": "official_example_costs_and_independent_recount", "first_four_costs_s": costs,
                    "first_four_total_s": 199.0, "final_total_s": recomputed, "status": "PASS"})

    forbidden = {"sources", "reception_radius_m", "true_bearing", "error_deg", "seed", "total_source_count"}
    assert all(not (set(row) & forbidden) for row in env.log)
    assert not (set(env.public_state()) & forbidden)
    copied = env.log
    copied[0]["result"] = "tampered"
    assert env.log[0]["result"] != "tampered"
    exported = env.export_case_truth()
    exported["sources"][0]["position"][0] = 0
    assert env.export_case_truth()["sources"][0]["position"][0] == 1500
    before = env.public_state(), env.log
    for position, channel in [((math.nan, 0), 1), ((2_000_001, 0), 1), ((0, 0), 21), ((0, 0), True)]:
        try:
            env.measure(position, channel)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid input was accepted")
        assert (env.public_state(), env.log) == before
    # Positions outside the target disk remain legal for actions.
    assert env.measure((3000, 0), 20)["accepted"]
    results.append({"check": "feedback_truth_separation_copies_and_input_validation", "status": "PASS"})

    return {"schema_version": VERSION, "status": "PASS", "official_simulator_called": False,
            "scope": "Local rule implementation checks; no complete controller performance tested here.",
            "checks": results, "generated_case_seeds_checked": list(range(32)),
            "distribution_and_error_are_self_designed": True,
            "limitations": ["No HTTP/idempotency/concurrency implementation.",
                            "No automatic real-time or 100-hour action rejection; runner must report deadlines separately.",
                            "summary and export_case_truth expose hidden truth and are runner-only, not planner inputs.",
                            "Smooth error uses L1-normalized six Fourier sine waves plus bias; it is not the official error distribution."],
            "source_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}


if __name__ == "__main__":
    report = run_checks()
    output = Path(__file__).with_name("q3_synthetic_environment_checks.json")
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"output": str(output), "status": report["status"],
                      "check_groups": len(report["checks"])}, ensure_ascii=False, indent=2))
