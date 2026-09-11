"""Reproducible stdlib-only protocol/integration tests, never official tests.

Usage: python tests/verify_program.py --output tests/verification_report.json
Only a local mock on OS-selected port 0 is opened. All fault tests inject an
in-memory transport. No test uses or connects to port 2026.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import time
import traceback
import uuid

sys.dont_write_bytecode = True
TEST_ROOT = Path(__file__).resolve().parent
PROGRAM_ROOT = TEST_ROOT.parent
sys.path.insert(0, str(PROGRAM_ROOT))
sys.path.insert(0, str(TEST_ROOT))

from local_environment import generate_case
from local_http_mock import InjectedTransport, MockArena, running_server
from q3_client import ProtocolError, SerialClient
from run_q3 import run_session


FIXED_SEED = 2026091101
EXPECTED_VIRTUAL_TIME_S = 5286.53190930794
TEAM = "TEST-TEAM"
# Passed only to the client's URL validator when transport is injected. No
# network transport is built for these tests, and this address is not contacted.
UNUSED_INJECTED_URL = "http://127.0.0.1:1"


def require(value, message):
    if not value:
        raise AssertionError(message)


def dump(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2,
                                    allow_nan=False) + "\n", encoding="utf-8")


def fixture_case(count=0, *, near=False):
    return {"seed": 20260911, "error_model": "zero", "error_amplitude_deg": 0,
            "sources": [{"channel": j, "position": [0, 0] if near else [500, 0],
                         "reception_radius_m": 1000}
                        for j in range(1, count + 1)]}


def injected_client(transport, output, *, clock=time.monotonic, retries=2):
    return SerialClient(TEAM, UNUSED_INJECTED_URL, transport=transport, retries=retries,
                        clock=clock, log_path=output / "http_events.jsonl")


def expect_protocol_error(action, message):
    try:
        action()
    except ProtocolError as exc:
        return {"type": type(exc).__name__, "message": str(exc)}
    raise AssertionError(message)


def audit_official_shapes(arena):
    """No private synthetic-environment field may cross the HTTP boundary."""
    base = {"accepted", "real_timestamp_ms", "virtual_time_s"}
    ids = []
    for action in arena.actions:
        path, response = action["path"], action["response"]
        expected = set(base)
        if path == "/enter":
            expected |= {"max_virtual_duration_s", "max_real_duration_s", "remaining_real_duration_s"}
        elif path == "/measure":
            expected.add("measure_result")
            if response["measure_result"] == "direction":
                expected.add("svd_deg")
                require(0 <= response["svd_deg"] < 360, "Bearing outside [0,360)")
                require(abs(100 * response["svd_deg"] - round(100 * response["svd_deg"])) < 1e-8,
                        "Bearing not rounded to two decimals")
        elif path == "/clear":
            expected.add("clear_result")
        elif path == "/exit":
            expected.add("exit_reason")
        require(set(response) == expected, "Fixture exposed fields absent from the official response")
        ids.append(action["payload"]["request_id"])
    require(len(ids) == len(set(ids)), "Different logical actions shared a request ID")
    require(arena.concurrent_conflicts == 0, "Concurrent new actions were sent")


def full_http_case(output):
    case = generate_case(FIXED_SEED, distribution="uniform", error_model="smooth")
    dump(output / "case_truth_test_only.json", case)
    arena = MockArena(case, robot_id=TEAM)
    with running_server(arena) as base_url:
        require(not base_url.endswith(":2026"), "Official port must never be tested")
        # --check must not issue /enter or consume a mock action.
        check = subprocess.run([sys.executable, "-B", "-X", "utf8", str(PROGRAM_ROOT / "run_q3.py"),
                                "--robot-id", TEAM, "--base-url", base_url, "--check"],
                               cwd=PROGRAM_ROOT, text=True, encoding="utf-8",
                               capture_output=True, timeout=30)
        require(check.returncode == 0, "CLI configuration check failed: " + check.stderr)
        require(not arena.requests, "--check made a network request")
        started = time.monotonic()
        process = subprocess.run([sys.executable, "-B", "-X", "utf8", str(PROGRAM_ROOT / "run_q3.py"),
                                  "--robot-id", TEAM, "--base-url", base_url,
                                  "--output", str(output / "session"), "--quiet"],
                                 cwd=PROGRAM_ROOT, text=True, encoding="utf-8",
                                 capture_output=True, timeout=1200)
        elapsed = time.monotonic() - started
    (output / "stdout.txt").write_text(process.stdout, encoding="utf-8")
    (output / "stderr.txt").write_text(process.stderr, encoding="utf-8")
    dump(output / "mock_requests.json", arena.requests)
    dump(output / "mock_actions.json", arena.actions)
    report = json.loads((output / "session" / "summary.json").read_text(encoding="utf-8"))
    require(process.returncode == 0, "CLI did not complete: " + str(report.get("failure")))
    require(report["status"] == "completed", "Full Q3 case was not completed")
    require(report["cleared_count"] == 11, "Expected 11 confirmed clearances")
    truth_summary = arena.environment.summary()
    require(truth_summary["total_source_count"] == 11 and truth_summary["cleared_count"] == 11,
            "Environment truth does not confirm 11/11")
    require(report["all_channels_resolved"] and len(report["states"]) == 20,
            "Not every channel was resolved")
    require(report["exit_confirmed"] and arena.exited, "Session did not confirm /exit")
    require(report["failure"] is None, "Successful report retained an unexplained failure")
    require(abs(arena.virtual_time_s - EXPECTED_VIRTUAL_TIME_S) < .001,
            "Policy changed the fixed benchmark route or accounting unexpectedly")
    require(report["server_virtual_time_s"] == arena.virtual_time_s,
            "Reported score did not use server time")
    require(math.isclose(report["average_per_source_s"], arena.virtual_time_s / 11,
                         rel_tol=0, abs_tol=1e-9), "Wrong mean denominator")
    require(not arena.protocol_errors, "Strict mock rejected a request")
    require(arena.replay_count == 0, "Unexpected retry in a healthy run")
    audit_official_shapes(arena)
    return {"seed": FIXED_SEED, "sources": 11, "cleared": 11,
            "virtual_time_s": arena.virtual_time_s,
            "average_per_source_s": report["average_per_source_s"],
            "server_action_count_including_enter_exit": len(arena.actions),
            "wall_runtime_s": elapsed, "http_base_url": base_url,
            "transport": "urllib over 127.0.0.1 ephemeral HTTP port",
            "official_field_shapes_verified": True, "microsecond_accounting": True,
            "cli_check_sent_no_requests": True}


def lost_response_replay(output):
    arena = MockArena(fixture_case(), TEAM)
    dropped = False

    def hook(path, body, status, response):
        nonlocal dropped
        if path == "/measure" and not dropped:
            dropped = True
            raise TimeoutError("Injected response loss after server executed the measurement")
        return status, response

    transport = InjectedTransport(arena, hook)
    client = injected_client(transport, output)
    client.action("/enter")
    response = client.action("/measure", (300, 400), 2)
    measure_calls = [c for c in transport.calls if c["path"] == "/measure"]
    require(len(measure_calls) == 2 and measure_calls[0]["body"] == measure_calls[1]["body"],
            "Lost response retry changed original ID or body")
    require(arena.replay_count == 1 and len(arena.environment.log) == 1, "Retry executed twice")
    require(arena.virtual_time_s == 106 and client.virtual_time_s == 106,
            "Retry duplicated movement or detection charge")
    require(response["measure_result"] == "no_signal" and not client.poisoned,
            "Successful replay did not resolve transaction uncertainty")
    client.action("/exit")
    audit_official_shapes(arena)
    return {"same_request_bytes": True, "attempts": 2, "executions": 1,
            "virtual_time_s": client.virtual_time_s, "exit_confirmed": client.exited}


def rejection_preserves_state(output):
    arena = MockArena(fixture_case(), TEAM)
    base = InjectedTransport(arena)
    calls = []
    measure_count = 0

    def transport(path, body, timeout):
        nonlocal measure_count
        calls.append(path)
        if path == "/measure":
            measure_count += 1
            if measure_count == 2:
                # A refusal really does not execute or advance the environment.
                return 200, arena.response(False)
        return base(path, body, timeout)

    client = injected_client(transport, output)
    client.action("/enter")
    client.action("/measure", (300, 400), 2)
    error = expect_protocol_error(lambda: client.action("/measure", (400, 400), 3),
                                  "accepted=false was incorrectly accepted")
    require(client.virtual_time_s == 106 and arena.virtual_time_s == 106,
            "Rejected response reset the last confirmed time to zero")
    require(client.position == (300., 400.) and client.current_channel == 2,
            "Rejected action changed local position/channel")
    count = len(calls)
    expect_protocol_error(lambda: client.action("/exit"), "Client exited after a blocked transaction")
    expect_protocol_error(lambda: client.action("/clear", (0, 0), 1),
                          "Client sent a new action after a blocked transaction")
    require(len(calls) == count and client.blocked, "Blocked client performed another transport call")
    return {"virtual_time_preserved_s": 106, "blocked": client.blocked,
            "post_rejection_transport_calls": 0, "error": error}


def near_immediate_clear(output):
    # Ten valid co-located channels make a full problem-3 fixture. This tests
    # immediate near handling, not average random-case performance.
    arena = MockArena(fixture_case(10, near=True), TEAM)
    transport = InjectedTransport(arena)
    client = injected_client(transport, output)
    report = run_session(client, output / "session", progress=False)
    near_count = 0
    for index, row in enumerate(arena.actions):
        if row["response"].get("measure_result") == "near":
            near_count += 1
            following = arena.actions[index + 1]
            require(following["path"] == "/clear", "near did not immediately trigger /clear")
            require(following["payload"]["position"] == row["payload"]["position"]
                    and following["payload"]["channel"] == row["payload"]["channel"],
                    "near clear moved or changed the target channel")
            require(following["response"]["clear_result"] == "success", "near clearance failed")
    require(near_count == 10 and report["cleared_count"] == 10
            and report["status"] == "completed", "Ten near targets were not completed")
    require(arena.environment.current_channel == client.current_channel,
            "/clear incorrectly changed the measuring channel")
    return {"near_count": 10, "immediate_same_point_clears": 10,
            "status": report["status"], "exit_confirmed": report["exit_confirmed"]}


class FakeClock:
    def __init__(self):
        self.value = 0.

    def __call__(self):
        return self.value


def short_deadline_exit(output):
    clock = FakeClock()
    arena = MockArena(fixture_case(10, near=True), TEAM, remaining_real_s=2)
    transport = InjectedTransport(arena)
    client = injected_client(transport, output, clock=clock)
    report = run_session(client, output / "session", progress=False)
    require(report["status"] == "incomplete" and not report["all_channels_resolved"],
            "Short time allowance was falsely called complete")
    require([r["path"] for r in arena.actions] == ["/enter", "/exit"],
            "Short deadline did not reserve a safe exit")
    require(client.real_deadline == 2 and report["exit_confirmed"],
            "Ignored remaining_real_duration_s")
    require(report["cleared_count"] == 0 and report["average_per_source_s"] is None,
            "Zero-clear mean must remain undefined")
    return {"remaining_real_duration_s": 2, "actions": ["/enter", "/exit"],
            "status": report["status"], "undefined_average_is_null": True}


def expired_deadline_stops(output):
    clock = FakeClock()
    arena = MockArena(fixture_case(10, near=True), TEAM, remaining_real_s=8)

    def hook(path, body, status, response):
        if path == "/measure":
            clock.value = 9.  # First accepted response arrives after the deadline.
        return status, response

    transport = InjectedTransport(arena, hook)
    client = injected_client(transport, output, clock=clock)
    report = run_session(client, output / "session", progress=False)
    require(report["status"] == "incomplete" and not report["exit_confirmed"],
            "Expired session claimed successful completion/exit")
    require([r["path"] for r in arena.actions] == ["/enter", "/measure"],
            "A new request was issued after the known deadline")
    require(report["cleared_count"] == 0 and report["server_virtual_time_s"] == 5,
            "Last confirmed post-deadline feedback was lost or invented")
    return {"deadline_s": 8, "response_arrival_s": 9,
            "post_deadline_requests": 0, "exit_confirmed": False,
            "status": report["status"]}


def invalid_feedback_stops(output):
    outcomes = []
    for mutation in ("missing_bearing", "invalid_clear_result", "wrong_physical_cost"):
        sub = output / mutation
        sub.mkdir()
        arena = MockArena(fixture_case(10, near=mutation != "missing_bearing"), TEAM)

        def hook(path, body, status, response):
            if mutation == "missing_bearing" and path == "/measure":
                response.pop("svd_deg", None)
            elif mutation == "invalid_clear_result" and path == "/clear":
                response["clear_result"] = "not-an-official-result"
            elif mutation == "wrong_physical_cost" and path == "/measure":
                response["virtual_time_s"] += 1  # Forces adapter accounting rejection.
            return status, response

        transport = InjectedTransport(arena, hook)
        client = injected_client(transport, sub)
        report = run_session(client, sub / "session", progress=False)
        require(report["status"] == "incomplete" and report["failure"] is not None,
                "Malformed feedback was falsely treated as completed")
        require(report["cleared_count"] == 0 and not report["all_channels_resolved"],
                "Malformed feedback invented confirmed clearances")
        if mutation != "wrong_physical_cost":
            require(client.poisoned and not report["exit_confirmed"],
                    "Unvalidated accepted response did not stop new requests")
            require(not any(row["path"] == "/exit" for row in arena.actions),
                    "Malformed response was followed by /exit")
        outcomes.append({"mutation": mutation, "status": report["status"],
                         "cleared_count": 0, "failure_type": report["failure"]["type"],
                         "exit_confirmed": report["exit_confirmed"]})
    return {"mutations": outcomes}


def uncertainty_exhaustion_stops(output):
    arena = MockArena(fixture_case(10, near=True), TEAM)

    def hook(path, body, status, response):
        if path == "/measure":
            raise TimeoutError("All copies of the accepted response are lost")
        return status, response

    transport = InjectedTransport(arena, hook)
    client = injected_client(transport, output, retries=1)
    report = run_session(client, output / "session", progress=False)
    measurement_calls = [r for r in transport.calls if r["path"] == "/measure"]
    require(len(measurement_calls) == 2
            and measurement_calls[0]["body"] == measurement_calls[1]["body"],
            "Uncertain retry used a different body")
    require(arena.virtual_time_s == 5 and len(arena.environment.log) == 1,
            "An unconfirmed repeated request executed twice")
    require(report["status"] == "incomplete" and report["request_state_uncertain"]
            and report["cleared_count"] == 0 and not report["exit_confirmed"],
            "Uncertain request was converted into a false success")
    require(not any(row["path"] == "/exit" for row in arena.actions),
            "An unresolved action was followed by /exit")
    return {"executions": 1, "attempts": 2, "status": report["status"],
            "server_time_s": arena.virtual_time_s,
            "last_confirmed_client_time_s": report["server_virtual_time_s"],
            "no_following_exit": True}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="JSON test report path")
    args = parser.parse_args(argv)
    report_path = args.output.resolve()
    report_path.parent.mkdir(parents=True, exist_ok=True)
    artifacts = report_path.parent / (report_path.stem + "_artifacts_" + uuid.uuid4().hex[:8])
    artifacts.mkdir()
    tests = [("full_http_fixed_seed", full_http_case),
             ("lost_response_same_id_replay", lost_response_replay),
             ("accepted_false_preserves_time_and_blocks", rejection_preserves_state),
             ("near_immediate_clear", near_immediate_clear),
             ("short_deadline_safe_exit", short_deadline_exit),
             ("expired_deadline_no_new_requests", expired_deadline_stops),
             ("invalid_feedback_never_claims_complete", invalid_feedback_stops),
             ("retry_exhaustion_forbids_exit", uncertainty_exhaustion_stops)]
    results = []
    started = time.monotonic()
    for name, test in tests:
        directory = artifacts / name
        directory.mkdir()
        test_started = time.monotonic()
        try:
            details = test(directory)
            result = {"name": name, "status": "PASS", "details": details}
        except Exception as exc:
            result = {"name": name, "status": "FAIL", "error_type": type(exc).__name__,
                      "error": str(exc), "traceback": traceback.format_exc()}
        result["elapsed_s"] = time.monotonic() - test_started
        results.append(result)
        print(json.dumps({"test": name, "status": result["status"],
                          "elapsed_s": round(result["elapsed_s"], 3),
                          "error": result.get("error")}, ensure_ascii=False), flush=True)
    files = [PROGRAM_ROOT / name for name in ("run_q3.py", "q3_client.py", "q3_policy.py",
             "q3_planner.py", "q3_state.py", "q3_geometry.py")]
    files += [TEST_ROOT / name for name in ("verify_program.py", "local_http_mock.py", "local_environment.py")]
    report = {"status": "PASS" if all(r["status"] == "PASS" for r in results) else "FAIL",
              "scope": "Self-constructed local protocol tests; no official simulator access",
              "official_test_opportunities_used": 0,
              "network_scope": "127.0.0.1 ephemeral test port selected using bind port 0 only",
              "python": sys.version, "artifacts": str(artifacts),
              "elapsed_s": time.monotonic() - started,
              "source_sha256": {str(path.relative_to(PROGRAM_ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                                for path in files},
              "results": results}
    dump(report_path, report)
    print("Report: " + str(report_path), flush=True)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
