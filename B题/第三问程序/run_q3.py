"""第三问机器狗入口。只有执行 main/run_session 才连接模拟器。Python 3.10+。"""
from __future__ import annotations

import argparse
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
import sys
import time
import traceback
import uuid

sys.dont_write_bytecode = True
from q3_client import SerialClient
from q3_policy import Q3Policy

ROOT = Path(__file__).resolve().parent


class DeadlineReached(RuntimeError):
    pass


class AccountingError(RuntimeError):
    pass


def save_json(path, value):
    path = Path(path)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2,
                                    allow_nan=False) + "\n", encoding="utf-8")
    temporary.replace(path)


class SimulatorAdapter:
    """Map official feedback to the policy without exposing any hidden truth.

    The policy uses exact geometric costs for its mathematical promises.
    Server times are authoritative for reported scores. Each accepted physical
    action may differ by microseconds because the server accumulates integers.
    """
    def __init__(self, client, *, progress=True):
        self.client = client
        self.progress = progress
        self.actions = []

    def _action(self, path, point, channel):
        client = self.client
        before_position, before_channel = client.position, client.current_channel
        before_time = client.virtual_time_s
        movement = math.dist(before_position, point) / 5
        maximum_cost = movement + 5 + (int(channel != before_channel) if path == "/measure" else 0)
        if before_time + maximum_cost >= client.max_virtual_duration_s - 1e-5:
            raise DeadlineReached("本次动作可能达到虚拟时间上限，停止发送新动作。")
        response = client.action(path, point, channel)
        result = response["measure_result" if path == "/measure" else "clear_result"]
        expected = movement + (5 + int(channel != before_channel) if path == "/measure"
                               else (5 if result == "success" else 3))
        actual = client.virtual_time_s - before_time
        entry = {"path": path, "position": point, "channel": channel, "result": result,
                 "bearing": response.get("svd_deg"), "server_cost_s": actual,
                 "model_cost_s": expected, "server_virtual_time_s": client.virtual_time_s}
        self.actions.append(entry)
        if abs(actual - expected) > 5e-6:
            raise AccountingError(f"模拟器单步费用与题面不符：server={actual:.9f}, model={expected:.9f}")
        if self.progress:
            bearing = f"，示向度 {response['svd_deg']:.2f}°" if result == "direction" else ""
            print(f"[{len(self.actions):03d}] {path} 频道 {channel:02d}，{result}{bearing}，"
                  f"累计 {client.virtual_time_s:.2f} 秒", flush=True)
        return {"result": result, "bearing": response.get("svd_deg"), "cost_s": expected,
                "server_virtual_time_s": client.virtual_time_s}

    def measure(self, point, channel):
        return self._action("/measure", point, channel)

    def clear(self, point, channel):
        return self._action("/clear", point, channel)


def run_session(client, output_dir, *, progress=True, exit_reserve_s=5.0):
    """One explicit run: enter, solve, exit when communication is confirmed.

    No automatic restart, no case selection, and no attempt to enter a second
    test. An unresolved request prohibits exit or any different new action.
    """
    if not math.isfinite(exit_reserve_s) or exit_reserve_s < 1:
        raise ValueError("exit_reserve_s must be finite and at least one second")
    output = Path(output_dir).resolve()
    output.mkdir(parents=True, exist_ok=True)
    if (output / "summary.json").exists():
        raise ValueError("输出目录已有结果，请换一个新目录，避免覆盖旧测试。")
    if client.log_path is None:
        client.log_path = output / "http_events.jsonl"
    started = client.clock()
    policy = None
    adapter = SimulatorAdapter(client, progress=progress)
    result = None
    failure = None
    stop_reason = "not_started"
    enter_response = None
    exit_response = None

    def guard():
        if client.real_deadline - client.clock() <= exit_reserve_s:
            raise DeadlineReached("现实运行时间即将截止，预留退出时间。")

    def can_optimize():
        # Empirical execution reserve. Network time is not a guaranteed bound.
        used = len(adapter.actions)
        reserve = max(30., (1996 - used + 1) * max(.02, 2 * client.max_observed_call_s))
        return client.real_deadline - client.clock() > reserve

    try:
        enter_response = client.action("/enter")
        if progress:
            print(f"已进入第三问，本局剩余现实时间：{enter_response['remaining_real_duration_s']} 秒。", flush=True)
        policy = Q3Policy(adapter.measure, adapter.clear, guard_callback=guard,
                          can_optimize=can_optimize)
        result = policy.run()
        stop_reason = "all_channels_resolved"
    except KeyboardInterrupt:
        failure = {"type": "KeyboardInterrupt", "message": "用户中断程序。"}
        stop_reason = "interrupted"
    except Exception as exc:
        failure = {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc()}
        stop_reason = "deadline" if isinstance(exc, DeadlineReached) else "error"

    # Never issue /exit after an uncertain, rejected or expired transaction.
    communication_ok = not (client.poisoned or getattr(client, "blocked", False)
                            or getattr(client, "rejected", False))
    if client.entered and not client.exited and communication_ok and client.clock() < client.real_deadline:
        try:
            exit_response = client.action("/exit")
        except (Exception, KeyboardInterrupt) as exc:
            exit_failure = {"type": type(exc).__name__, "message": str(exc)}
            if failure is None:
                failure = exit_failure
            else:
                failure["exit_failure"] = exit_failure

    elapsed = client.clock() - started
    states = {str(j): state.status for j, state in policy.states.items()} if policy else {}
    all_resolved = len(states) == 20 and all(s in ("CLEARED", "ABSENT") for s in states.values())
    successful_channels = {entry["payload"]["channel"] for entry in client.history
                           if entry["path"] == "/clear" and entry["response"].get("accepted") is True
                           and entry["response"].get("clear_result") == "success"}
    cleared = len(successful_channels)
    if all_resolved and not 10 <= cleared <= 16:
        failure = failure or {"type": "EvidenceError", "message": "终止判定与题目10～16个源的条件不一致。"}
        all_resolved = False
    exit_confirmed = bool(client.exited)
    completed = all_resolved and exit_confirmed and failure is None
    summary = {
        "problem": "B-Q3-omnidirectional", "status": "completed" if completed else "incomplete",
        "stop_reason": stop_reason, "all_channels_resolved": all_resolved,
        "cleared_count": cleared, "cleared_channels": sorted(successful_channels),
        "server_virtual_time_s": client.virtual_time_s,
        "average_per_source_s": client.virtual_time_s / cleared if cleared else None,
        "program_runtime_s_local": elapsed,
        "program_runtime_note": "本地首次enter请求至结束的单调时钟估计；正式表格核对模拟器显示值。",
        "exit_confirmed": exit_confirmed, "exit_response": exit_response,
        "enter_response": enter_response, "failure": failure,
        "request_state_uncertain": client.poisoned,
        "request_rejected": bool(getattr(client, "rejected", False)),
        "session_blocked": bool(getattr(client, "blocked", False)),
        "states": states, "policy_summary": result,
        "model_virtual_time_s": policy.virtual_time if policy else 0.,
        "source_count": None, "clearance_ratio": None,
        "truth_note": "接口不返回总源数。演练结束后从模拟器界面取得总数，才能计算清除比例。",
        "official_test_case_code": None,
        "log_note": "本地JSON日志不替代模拟器导出的正式加密日志。",
    }
    save_json(output / "summary.json", summary)
    save_json(output / "http_accepted.json", client.history)
    save_json(output / "actions.json", adapter.actions)
    save_json(output / "policy_actions.json", policy.actions if policy else [])
    save_json(output / "decisions.json", policy.decisions if policy else [])
    save_json(output / "states.json", {str(j): state.snapshot() for j, state in policy.states.items()} if policy else {})
    if progress:
        print("已完成全部频道判定并退出。" if completed else "本次未确认完整完成，请查看日志及模拟器提示。", flush=True)
        average = f"{summary['average_per_source_s']:.2f} 秒/源" if cleared else "无成功清除，未定义"
        print(f"成功清除 {cleared} 个；累计虚拟时间 {client.virtual_time_s:.2f} 秒；平均 {average}。", flush=True)
        if failure:
            print(f"停止原因：{failure['type']}: {failure['message']}", flush=True)
        print(f"结果已保存：{output}", flush=True)
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description="B题第三问：全向干扰源自动搜索、定位与清除。请在模拟器接口就绪后运行。")
    parser.add_argument("--config", type=Path, default=ROOT / "config.json", help="配置文件")
    parser.add_argument("--robot-id", help="与模拟器当前登录完全相同的参赛队号")
    parser.add_argument("--base-url", help="本机模拟器地址，默认http://127.0.0.1:2026")
    parser.add_argument("--output", type=Path, help="本次日志的新目录")
    parser.add_argument("--quiet", action="store_true", help="不逐步打印动作")
    parser.add_argument("--check", action="store_true", help="只检查本地配置和模块，不访问模拟器")
    args = parser.parse_args(argv)
    try:
        config = json.loads(args.config.read_text(encoding="utf-8-sig")) if args.config.exists() else {}
        if not isinstance(config, dict):
            raise ValueError("配置文件应为JSON对象。")
        robot_id = args.robot_id if args.robot_id is not None else config.get("robot_id", "")
        base_url = args.base_url if args.base_url is not None else config.get("base_url", "http://127.0.0.1:2026")
        reserve = float(config.get("exit_reserve_s", 5.0))
        if not math.isfinite(reserve) or reserve < 1:
            raise ValueError("exit_reserve_s至少为1秒且必须是有限值。")
        client = SerialClient(robot_id, base_url,
                              request_timeout_s=config.get("request_timeout_s", 5.0),
                              retries=config.get("retries", 2))
        if args.check:
            print(f"本地配置检查通过：队号 {robot_id}，地址 {base_url}。未向模拟器发送请求。")
            return 0
        output = (args.output or ROOT / "logs" / (datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:8])).resolve()
        if output.exists() and any(output.iterdir()):
            raise ValueError("输出目录非空，请换一个新目录。")
        output.mkdir(parents=True, exist_ok=True)
        client.log_path = output / "http_events.jsonl"
        files = ("run_q3.py", "q3_client.py", "q3_policy.py", "q3_planner.py", "q3_state.py", "q3_geometry.py")
        save_json(output / "run_manifest.json", {"robot_id": robot_id, "base_url": base_url,
                  "python": sys.version, "algorithm": "Q3-v2-finite-candidate-with-deadline-guards",
                  "source_sha256": {name: hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in files}})
    except (ValueError, TypeError, OSError) as exc:
        parser.error(str(exc) + " 请先在config.json填写实际参赛队号，或使用--robot-id。")
    summary = run_session(client, output, progress=not args.quiet, exit_reserve_s=reserve)
    return 0 if summary["status"] == "completed" else 1


if __name__ == "__main__":
    if sys.version_info < (3, 10):
        raise SystemExit("请使用 Python 3.10 或更新版本。")
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
