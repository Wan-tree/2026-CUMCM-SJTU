"""Loopback protocol fixture for Q4; never uses an official service.

Only the protocol test-double shape is adapted from Q3 tests. All physical
feedback is evaluated by the independent local_environment implementation.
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

from local_environment import LocalClient, SyntheticEnvironment


def _unique(pairs):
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
    def __init__(self, case, robot_id="TEST-TEAM", remaining_real_s=1200):
        self.environment = SyntheticEnvironment(case)
        self.client = LocalClient(self.environment, remaining_real_s)
        self.robot_id = robot_id
        self.requests, self.actions, self.protocol_errors = [], [], []
        self.idempotency = {}
        self.replay_count = self.concurrent_conflicts = 0
        self._lock = threading.Lock()

    @property
    def entered(self):
        return self.client.entered

    @property
    def exited(self):
        return self.client.exited

    @property
    def virtual_time_s(self):
        return self.client.virtual_time_s

    def response(self, accepted, **extra):
        return {"accepted": accepted, "real_timestamp_ms": int(time.time() * 1000),
                "virtual_time_s": self.virtual_time_s if accepted else 0, **extra}

    def _error(self, status, reason):
        self.protocol_errors.append({"status": status, "reason": reason})
        return status, self.response(False)

    def process(self, path, body, content_type="application/json"):
        if not self._lock.acquire(blocking=False):
            self.concurrent_conflicts += 1
            return 409, self.response(False)
        try:
            return self._process(path, body, content_type)
        finally:
            self._lock.release()

    def _process(self, path, body, content_type):
        if path not in {"/enter", "/measure", "/clear", "/exit"}:
            return self._error(404, "Unknown exact path")
        if content_type.lower().replace(" ", "") not in {
                "application/json", "application/json;charset=utf-8"}:
            return self._error(415, "Unsupported content type")
        if len(body) > 65536:
            return self._error(413, "Oversized JSON")
        try:
            if body.startswith(b"\xef\xbb\xbf"):
                raise ValueError("BOM")
            payload = json.loads(body.decode("utf-8"), object_pairs_hook=_unique,
                                 parse_constant=lambda _: (_ for _ in ()).throw(ValueError("Nonfinite")))
            if not isinstance(payload, dict):
                raise ValueError("Object required")
        except (UnicodeError, ValueError, TypeError):
            return self._error(400, "Malformed JSON")
        self.requests.append({"path": path, "payload": copy.deepcopy(payload)})
        required = {"arena_id", "robot_id", "request_id"}
        if path in {"/measure", "/clear"}:
            required |= {"position", "channel"}
        if required - set(payload):
            return self._error(400, "Missing field")
        if set(payload) - required:
            return self._error(200, "Unknown field")
        if not _identifier(payload["robot_id"], 64) or not _identifier(payload["request_id"], 128):
            return self._error(400, "Invalid identifier")
        if payload["arena_id"] != "default" or payload["robot_id"] != self.robot_id:
            return self._error(200, "Wrong arena/team")
        if path in {"/measure", "/clear"}:
            point, channel = payload["position"], payload["channel"]
            if not isinstance(point, dict) or {"x", "y"} - set(point):
                return self._error(400, "Missing coordinates")
            if set(point) - {"x", "y"}:
                return self._error(200, "Unknown coordinate field")
            if any(isinstance(x, bool) or not isinstance(x, (int, float)) or
                   not math.isfinite(x) or abs(x) > 2000000 for x in point.values()):
                return self._error(400, "Invalid coordinates")
            if (isinstance(channel, bool) or not isinstance(channel, (int, float)) or
                    not math.isfinite(channel) or int(channel) != channel or not 1 <= channel <= 20):
                return self._error(400, "Invalid channel")
        fingerprint = (path, json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":")))
        request_id = payload["request_id"]
        if request_id in self.idempotency:
            old_fingerprint, status, response = self.idempotency[request_id]
            if old_fingerprint != fingerprint:
                return self._error(409, "Changed content under existing ID")
            self.replay_count += 1
            return status, copy.deepcopy(response)
        try:
            response = self.client.action(path, payload.get("position"), payload.get("channel"))
        except (ValueError, RuntimeError) as exc:
            return self._error(200, str(exc))
        self.actions.append({"path": path, "payload": copy.deepcopy(payload),
                             "response": copy.deepcopy(response)})
        self.idempotency[request_id] = fingerprint, 200, copy.deepcopy(response)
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
            status, response = self.server.arena.process(
                self.path, self.rfile.read(length), self.headers.get("Content-Type", ""))
        encoded = json.dumps(response, ensure_ascii=False, allow_nan=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(encoded)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self):
        self.send_error(405)


@contextmanager
def running_server(arena):
    """Bind only loopback on an ephemeral port and refuse official port 2026."""
    server = _Server(("127.0.0.1", 0), _Handler)
    if server.server_port == 2026:
        server.server_close()
        raise RuntimeError("Refusing official simulator port")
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
    def __init__(self, arena, hook=None):
        self.arena, self.hook, self.calls = arena, hook, []

    def __call__(self, path, encoded_body, timeout):
        self.calls.append({"path": path, "body": encoded_body, "timeout": timeout})
        status, response = self.arena.process(path, encoded_body)
        return self.hook(path, encoded_body, status, copy.deepcopy(response)) if self.hook else (status, response)
