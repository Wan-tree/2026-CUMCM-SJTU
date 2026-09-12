"""Strict local protocol fixture; never connects to the official simulator.

The test server binds only 127.0.0.1 and OS-selected port 0. Source truth is
owned by this fixture. HTTP responses contain only the documented fields.
This is a protocol test double, not an official simulation implementation.
"""
from __future__ import annotations

import copy
import json
import math
import threading
import time
import unicodedata
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from local_environment import SyntheticEnvironment


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def _identifier(value, maximum):
    return (isinstance(value, str) and 1 <= len(value.encode("utf-8")) <= maximum
            and not any(unicodedata.category(c) in {"Cc", "Cf"} for c in value))


class MockArena:
    """Session with strict request shape, idempotency, and integer microseconds."""

    def __init__(self, case, robot_id="TEST-TEAM", remaining_real_s=1200):
        self.environment = SyntheticEnvironment(case)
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
        return self.virtual_time_us / 1_000_000

    def response(self, accepted, **extra):
        return {"accepted": accepted,
                "real_timestamp_ms": int(time.time() * 1000),
                "virtual_time_s": self.virtual_time_s if accepted else 0,
                **extra}

    def _error(self, status, reason):
        self.protocol_errors.append({"status": status, "reason": reason})
        return status, self.response(False)

    def process(self, path, body, content_type="application/json"):
        # A client may retry one identical request, but must not overlap actions.
        if not self._lock.acquire(blocking=False):
            self.concurrent_conflicts += 1
            return 409, self.response(False)
        try:
            return self._process(path, body, content_type)
        finally:
            self._lock.release()

    def _process(self, path, body, content_type):
        if path not in {"/enter", "/measure", "/clear", "/exit"}:
            return self._error(404, "Exact protocol path required")
        if content_type.lower().replace(" ", "") not in {
                "application/json", "application/json;charset=utf-8"}:
            return self._error(415, "Unsupported Content-Type")
        if len(body) > 65536:
            return self._error(413, "Body too large")
        try:
            if body.startswith(b"\xef\xbb\xbf"):
                raise ValueError("UTF-8 BOM not allowed")
            payload = json.loads(body.decode("utf-8"), object_pairs_hook=_unique_object,
                                 parse_constant=lambda value: (_ for _ in ()).throw(
                                     ValueError("Nonfinite JSON literal")))
            if not isinstance(payload, dict):
                raise ValueError("JSON object required")
        except (UnicodeError, ValueError, TypeError):
            return self._error(400, "Malformed JSON")
        self.requests.append({"path": path, "payload": copy.deepcopy(payload),
                              "body_utf8": body.decode("utf-8")})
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
                if (isinstance(v, bool) or not isinstance(v, (int, float))
                        or not math.isfinite(v) or abs(v) > 2_000_000):
                    return self._error(400, "Invalid coordinate")
            channel = payload["channel"]
            if (isinstance(channel, bool) or not isinstance(channel, (int, float))
                    or not math.isfinite(channel) or int(channel) != channel
                    or not 1 <= channel <= 20):
                return self._error(400, "Invalid channel")
        request_id = payload["request_id"]
        fingerprint = (path, json.dumps(payload, ensure_ascii=False, sort_keys=True,
                                       separators=(",", ":")))
        if request_id in self.idempotency:
            previous = self.idempotency[request_id]
            if previous["fingerprint"] != fingerprint:
                return self._error(409, "Same request ID changed its action")
            self.replay_count += 1
            return previous["status"], copy.deepcopy(previous["response"])
        if path == "/enter":
            if self.entered or self.exited:
                return self._error(200, "Cannot reenter")
            self.entered = True
            response = self.response(True, max_virtual_duration_s=360000,
                                     max_real_duration_s=1200,
                                     remaining_real_duration_s=self.remaining_real_s)
        elif not self.entered or self.exited:
            return self._error(200, "Not an active entered session")
        elif path == "/exit":
            self.exited = True
            response = self.response(True, exit_reason="user_exit")
        else:
            point = payload["position"]
            result = getattr(self.environment, path[1:])(
                (point["x"], point["y"]), int(payload["channel"]))
            # Integer microsecond accumulation, independent of unrounded local
            # environment totals. Round each complete action's time increment.
            self.virtual_time_us += round(result["cost_s"] * 1_000_000)
            key = "measure_result" if path == "/measure" else "clear_result"
            extra = {key: result[key]}
            if key == "measure_result" and result[key] == "direction":
                extra["svd_deg"] = round(result["svd_deg"], 2) % 360
            response = self.response(True, **extra)
        self.actions.append({"path": path, "payload": copy.deepcopy(payload),
                             "response": copy.deepcopy(response)})
        self.idempotency[request_id] = {"fingerprint": fingerprint, "status": 200,
                                        "response": copy.deepcopy(response)}
        return 200, response


class _Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = False


class _Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = -1
        if not 0 <= length <= 65536:
            status, response = 413, self.server.arena.response(False)
        elif self.headers.get("Content-Encoding", "identity") != "identity":
            status, response = 415, self.server.arena.response(False)
        else:
            body = self.rfile.read(length)
            status, response = self.server.arena.process(
                self.path, body, self.headers.get("Content-Type", ""))
        data = json.dumps(response, ensure_ascii=False, allow_nan=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.send_error(405)


@contextmanager
def running_server(arena):
    """Always use an ephemeral port; port 2026 is never opened/contacted."""
    server = _Server(("127.0.0.1", 0), _Handler)
    if server.server_port == 2026:
        server.server_close()
        raise RuntimeError("Refusing the official simulator port even in tests")
    server.arena = arena
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield "http://127.0.0.1:" + str(server.server_port)
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


class InjectedTransport:
    """Use the same strict arena without opening sockets; inject response faults."""

    def __init__(self, arena, hook=None):
        self.arena = arena
        self.hook = hook
        self.calls = []

    def __call__(self, path, encoded_body, timeout):
        self.calls.append({"path": path, "body": encoded_body, "timeout": timeout})
        status, response = self.arena.process(path, encoded_body)
        if self.hook is not None:
            return self.hook(path, encoded_body, status, copy.deepcopy(response))
        return status, response
