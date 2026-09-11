"""B 题附件 2 的串行 HTTP 客户端，仅使用 Python 标准库。

导入本模块不会连接模拟器。所有请求须由调用者显式调用 ``action``。
``transport(path, encoded_body, timeout) -> (http_status, response_dict)``
可以替换为离线假服务；正式连接只允许本机回环地址，不使用代理或重定向。
"""
from __future__ import annotations

import copy
import http.client
import ipaddress
import json
import math
from pathlib import Path
import threading
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import uuid


class ProtocolError(RuntimeError):
    """协议拒绝、反馈无效或本地调用顺序错误。"""


class SessionBlockedError(ProtocolError):
    """本会话已拒绝后续新动作，不能在异常处理器中再发送 /exit。"""


class UncertainTransportError(ProtocolError):
    """动作可能已执行；未确认原请求之前，不得发送另一个新动作。"""


def _identifier(value, maximum_bytes):
    if not isinstance(value, str):
        raise ValueError("标识符必须是字符串。")
    try:
        encoded = value.encode("utf-8")
    except UnicodeEncodeError as error:
        raise ValueError("标识符必须是有效 UTF-8。") from error
    if (not 1 <= len(encoded) <= maximum_bytes
            or any(unicodedata.category(c) in {"Cc", "Cf"} for c in value)):
        raise ValueError(f"标识符须占 1～{maximum_bytes} 个 UTF-8 字节，且不能含控制/格式字符。")
    return value


def _number(value, name, *, minimum=None, maximum=None):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} 必须是有限数值。")
    try:
        finite = math.isfinite(value)
    except OverflowError as error:
        raise ValueError(f"{name} 超出数值范围。") from error
    if not finite:
        raise ValueError(f"{name} 必须是有限数值。")
    if minimum is not None and value < minimum:
        raise ValueError(f"{name} 小于允许范围。")
    if maximum is not None and value > maximum:
        raise ValueError(f"{name} 大于允许范围。")
    return float(value)


def _point(position):
    if not isinstance(position, (tuple, list)) or len(position) != 2:
        raise ValueError("position 必须是两个坐标构成的 tuple/list。")
    return tuple(_number(v, "坐标", minimum=-2_000_000, maximum=2_000_000)
                 for v in position)


def _loopback_url(base_url):
    if not isinstance(base_url, str):
        raise ValueError("服务地址必须是字符串。")
    if any(unicodedata.category(c) in {"Cc", "Cf"} for c in base_url):
        raise ValueError("服务地址不能包含控制/格式字符。")
    parts = urllib.parse.urlsplit(base_url)
    if (parts.scheme not in {"http", "https"} or not parts.hostname
            or parts.username is not None or parts.password is not None
            or parts.path not in {"", "/"} or parts.query or parts.fragment):
        raise ValueError("服务地址必须是无路径、无认证信息的本机 http(s) 地址。")
    hostname = parts.hostname
    if hostname.lower() == "localhost":
        hostname = "127.0.0.1"  # 不进行可受外部配置影响的 DNS 解析。
    try:
        address = ipaddress.ip_address(hostname)
        port = parts.port
    except ValueError as error:
        raise ValueError("仅接受 localhost 或本机回环 IP 地址。") from error
    if not address.is_loopback or (port is not None and not 1 <= port <= 65535):
        raise ValueError("仅接受本机回环地址和有效端口。")
    hostname = f"[{address.compressed}]" if address.version == 6 else address.compressed
    return f"{parts.scheme}://{hostname}" + (f":{port}" if port is not None else "")


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, msg, headers, newurl):
        return None


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"响应 JSON 含重复键：{key}")
        result[key] = value
    return result


def _reject_constant(value):
    raise ValueError(f"响应 JSON 含非标准数值：{value}")


class HTTPTransport:
    """完整读完响应才返回；连接错误由 SerialClient 使用原请求重试。"""

    def __init__(self, base_url="http://127.0.0.1:2026"):
        self.base_url = _loopback_url(base_url)
        self._opener = urllib.request.build_opener(
            urllib.request.ProxyHandler({}), _NoRedirect())

    def __call__(self, path, encoded_body, timeout):
        if path not in {"/enter", "/measure", "/clear", "/exit"}:
            raise ValueError("不支持的模拟器路径。")
        request = urllib.request.Request(
            self.base_url + path, data=encoded_body,
            headers={"Content-Type": "application/json; charset=utf-8"}, method="POST")
        try:
            response = self._opener.open(request, timeout=timeout)
        except urllib.error.HTTPError as error:
            response = error  # HTTP 错误也必须读完其 JSON 响应。
        status = response.code
        try:
            with response:
                raw = response.read(1_048_577)
                if len(raw) > 1_048_576:
                    raise UncertainTransportError("响应异常过大，无法确认本动作的执行状态。")
                content_length = response.headers.get("Content-Length")
                if content_length is not None:
                    expected_length = int(content_length)
                    if expected_length != len(raw):
                        raise UncertainTransportError("HTTP 响应体不完整。")
            decoded = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object,
                                 parse_constant=_reject_constant)
        except (OSError, http.client.HTTPException, UncertainTransportError,
                UnicodeError, ValueError) as error:
            # 例如 HTTP 400 即使返回了损坏的错误体，也是确定的拒绝；不能当作
            # 新的网络歧义不断重试。状态码和错误会进入 SerialClient 的响应日志。
            if 300 <= status <= 499:
                return status, {"accepted": False, "http_body_error": str(error)}
            raise UncertainTransportError("未获得完整有效的 JSON 响应，原动作可能已执行。") from error
        return status, decoded


def _loggable(value):
    """即使无效响应含 NaN 或非 JSON 类型，也保留可读的错误证据。"""
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        return value if math.isfinite(value) else repr(value)
    if isinstance(value, dict):
        return {str(key): _loggable(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [_loggable(item) for item in value]
    return repr(value)


class SerialClient:
    """一次只允许一个动作；歧义重试保持相同路径、ID 和请求体字节。

    ``history`` 保存已确认执行的逻辑动作；JSONL 则逐条记录所有发送尝试、
    响应与错误。拒绝不会把客户端虚拟时刻重置成响应中的 0。
    """

    def __init__(self, robot_id, base_url="http://127.0.0.1:2026", *,
                 request_timeout_s=5., retries=2, log_path=None,
                 transport=None, clock=time.monotonic):
        self.robot_id = _identifier(robot_id, 64)
        if (not robot_id.strip() or "<" in robot_id or ">" in robot_id
                or robot_id.strip() in {"参赛队号", "你们自己的参赛队号", "YOUR_TEAM_ID", "ROBOT_ID"}):
            raise ValueError("请使用模拟器中实际登录的参赛队号，不能使用示例占位符。")
        self.base_url = _loopback_url(base_url)
        self.request_timeout_s = _number(request_timeout_s, "请求超时")
        if self.request_timeout_s <= 0:
            raise ValueError("请求超时必须大于 0。")
        if isinstance(retries, bool) or not isinstance(retries, int) or retries < 0:
            raise ValueError("retries 必须是非负整数。")
        self.retries = retries
        self.transport = transport if transport is not None else HTTPTransport(self.base_url)
        self.clock = clock
        self.log_path = Path(log_path) if log_path is not None else None
        self._lock = threading.Lock()
        self._prefix = uuid.uuid4().hex
        self._counter = 0
        self.entered = self.exited = self.poisoned = self.blocked = self.rejected = False
        self.stop_reason = None
        self.position, self.current_channel, self.virtual_time_s = (0., 0.), 1, 0.
        self.real_deadline, self.max_virtual_duration_s = math.inf, 360000.
        self.max_observed_call_s = 0.
        self.history = []

    @property
    def usable(self):
        """当前是否还能安全发送新动作（进入前亦可用于发送 /enter）。"""
        return (not self.poisoned and not self.blocked and not self.exited
                and self.clock() < self.real_deadline
                and self.virtual_time_s < self.max_virtual_duration_s)

    def _journal(self, kind, **fields):
        if self.log_path is None:
            return
        entry = {"event": kind, "monotonic_s": self.clock(), **fields}
        try:
            self.log_path.parent.mkdir(parents=True, exist_ok=True)
            with self.log_path.open("a", encoding="utf-8", newline="\n") as handle:
                handle.write(json.dumps(_loggable(entry), ensure_ascii=False,
                                        allow_nan=False, separators=(",", ":")) + "\n")
                handle.flush()
        except (OSError, ValueError) as error:
            self.blocked = True
            self.stop_reason = "日志写入失败，停止后续动作。"
            raise SessionBlockedError(self.stop_reason) from error

    def _cannot_send(self, message, *, uncertain=False):
        self.stop_reason = message
        if uncertain:
            self.poisoned = True
            raise UncertainTransportError(message)
        self.blocked = True
        raise SessionBlockedError(message)

    def _guard(self, path):
        if self.poisoned:
            raise UncertainTransportError("上一动作执行状态未确认；禁止发送新动作，包括 /exit。")
        if self.blocked:
            raise SessionBlockedError(self.stop_reason or "会话已停止，不能继续发送请求。")
        if self.exited:
            raise SessionBlockedError("本会话已退出。")
        if path == "/enter" and self.entered:
            raise ProtocolError("同一客户端只能进入一次。")
        if path != "/enter" and not self.entered:
            raise ProtocolError("请先成功调用 /enter。")
        if self.clock() >= self.real_deadline:
            self._cannot_send("现实截止时刻已到，不再发送新动作或 /exit。")
        if self.virtual_time_s >= self.max_virtual_duration_s:
            self._cannot_send("虚拟时间已到上限，不再发送新动作或 /exit。")

    def action(self, path, position=None, channel=None):
        if not self._lock.acquire(blocking=False):
            raise ProtocolError("禁止并发发送不同动作；请等待上一请求完整结束。")
        try:
            if path not in {"/enter", "/measure", "/clear", "/exit"}:
                raise ValueError("不支持的模拟器路径。")
            self._guard(path)
            if path in {"/measure", "/clear"}:
                position = _point(position)
                if isinstance(channel, bool) or not isinstance(channel, int) or not 1 <= channel <= 20:
                    raise ValueError("频道必须是 1～20 的整数。")
            elif position is not None or channel is not None:
                raise ValueError("/enter 和 /exit 不接受 position 或 channel 参数。")
            self._counter += 1
            payload = {"arena_id": "default", "robot_id": self.robot_id,
                       "request_id": _identifier(f"q3-{self._prefix}-{self._counter}", 128)}
            if path in {"/measure", "/clear"}:
                payload.update(position={"x": position[0], "y": position[1]}, channel=channel)
            encoded = json.dumps(payload, ensure_ascii=False, separators=(",", ":"),
                                 allow_nan=False).encode("utf-8")
            started = self.clock()  # 最初发送前的时刻；重试 /enter 不能推迟截止时刻。
            pending_uncertain = False
            for attempt in range(1, self.retries + 2):
                remaining = self.real_deadline - self.clock()
                if remaining <= 0:
                    self._journal("deadline", path=path, request_id=payload["request_id"],
                                  pending_uncertain=pending_uncertain)
                    self._cannot_send("现实截止已到，停止请求。", uncertain=pending_uncertain)
                timeout = min(self.request_timeout_s, remaining)
                self._journal("request", path=path, payload=payload, attempt=attempt,
                              timeout_s=timeout)
                # 写日志也耗现实时间，因此写完后再次核对发送边界。
                remaining = self.real_deadline - self.clock()
                if remaining <= 0:
                    self._cannot_send("写入日志后现实截止已到，本次请求未发送。",
                                      uncertain=pending_uncertain)
                timeout = min(timeout, remaining)
                call_started = self.clock()
                # 从调用传输层之前直到本地确认完成，始终标记“执行状态待确认”。
                # 这样 Ctrl+C 落在任意 Python 指令之间也不会误发 /exit。
                self.poisoned = True
                try:
                    try:
                        status, response = self.transport(path, encoded, timeout)
                    finally:
                        self.max_observed_call_s = max(
                            self.max_observed_call_s, self.clock() - call_started)
                except (OSError, http.client.HTTPException, UncertainTransportError,
                        UnicodeError, json.JSONDecodeError) as error:
                    pending_uncertain = True
                    self.poisoned = True  # 日志写入失败或用户中断时亦不会漏掉歧义状态。
                    self._journal("transport_error", path=path, request_id=payload["request_id"],
                                  attempt=attempt, error_type=type(error).__name__, error=str(error))
                    if attempt > self.retries:
                        self._cannot_send("网络/响应异常重试耗尽；原动作可能已执行，禁止后续请求。",
                                          uncertain=True)
                    continue
                except BaseException as error:
                    # Ctrl+C 等中断可能发生于服务已经执行但尚未读完响应之时。
                    self.poisoned = True
                    try:
                        self._journal("interrupted", path=path, request_id=payload["request_id"],
                                      attempt=attempt, error_type=type(error).__name__, error=str(error))
                    except Exception:
                        pass  # 保留原中断；发送前的 request 日志已记下待确认请求。
                    raise
                self.poisoned = True  # 在完整验证响应之前，绝不允许误发异常退出请求。
                self._journal("response", path=path, request_id=payload["request_id"],
                              attempt=attempt, http_status=status, response=response)
                if isinstance(status, bool) or not isinstance(status, int):
                    self._cannot_send("响应缺少有效 HTTP 状态，执行状态不明。", uncertain=True)
                if 500 <= status <= 599:
                    pending_uncertain = True
                    if attempt > self.retries:
                        self._cannot_send(f"HTTP {status} 重试耗尽；执行状态不明。", uncertain=True)
                    continue
                if status != 200:
                    self.rejected = True
                    self.poisoned = False
                    self._cannot_send(f"模拟器拒绝请求：HTTP {status}。本会话停止。")
                if not isinstance(response, dict) or type(response.get("accepted")) is not bool:
                    self._cannot_send("HTTP 200 响应缺少合法 accepted 字段。", uncertain=True)
                if response["accepted"] is False:
                    self.rejected = True
                    self.poisoned = False
                    self._cannot_send("模拟器返回 accepted=false；保留上次虚拟时刻并停止会话。")
                try:
                    self._accept_response(path, response, position, channel, started)
                except (ValueError, TypeError, OverflowError) as error:
                    self.stop_reason = "模拟器已接受动作，但返回字段不符合附件 2；停止后续请求。"
                    self._journal("protocol_error", path=path, request_id=payload["request_id"],
                                  attempt=attempt, error=str(error))
                    raise ProtocolError(self.stop_reason) from error
                self.history.append({"path": path, "payload": copy.deepcopy(payload),
                                     "response": copy.deepcopy(response), "attempts": attempt,
                                     "real_elapsed_s": self.clock() - started})
                self.poisoned = False
                return response
            raise AssertionError("无法到达的重试分支。")
        finally:
            self._lock.release()

    def _accept_response(self, path, response, position, channel, started):
        # 验证完成后才一次性提交本地状态。服务按微秒累计；不做浮点物理计费等式判断。
        _number(response.get("real_timestamp_ms"), "real_timestamp_ms", minimum=0)
        virtual = _number(response.get("virtual_time_s"), "virtual_time_s", minimum=0)
        if virtual < self.virtual_time_s:
            raise ValueError("accepted=true 的虚拟时间发生倒退。")
        if path == "/enter":
            duration = _number(response.get("remaining_real_duration_s"),
                               "remaining_real_duration_s", minimum=0, maximum=1200)
            maximum = _number(response.get("max_virtual_duration_s"), "max_virtual_duration_s")
            max_real = _number(response.get("max_real_duration_s"), "max_real_duration_s")
            if virtual != 0 or duration != int(duration) or maximum <= 0 or max_real <= 0 or duration > max_real:
                raise ValueError("/enter 返回的初始时刻或时间限制无效。")
            self.real_deadline = started + duration
            self.max_virtual_duration_s = maximum
            self.entered = True
        elif path == "/measure":
            result = response.get("measure_result")
            if result not in {"no_signal", "near", "direction"}:
                raise ValueError("measure_result 无效。")
            if result == "direction":
                bearing = _number(response.get("svd_deg"), "svd_deg", minimum=0)
                if bearing >= 360:
                    raise ValueError("svd_deg 必须属于 [0, 360)。")
            elif "svd_deg" in response:
                raise ValueError("只有 direction 响应可以携带 svd_deg。")
            self.position, self.current_channel = position, channel
        elif path == "/clear":
            if response.get("clear_result") not in {"success", "no_target_in_range"}:
                raise ValueError("clear_result 无效。")
            self.position = position  # /clear 始终保留测向机当前频道。
        elif path == "/exit":
            if response.get("exit_reason") != "user_exit" or virtual != self.virtual_time_s:
                raise ValueError("/exit 原因或虚拟时刻无效。")
            self.exited = True
        self.virtual_time_s = virtual
