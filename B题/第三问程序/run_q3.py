"""第三问 v6 入口：按附件2示例发送串行HTTP。--check仅检查配置。"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from q3_client import SerialClient
from q3_controller import Q3Controller

ROOT = Path(__file__).resolve().parent
MAINTENANCE_REVISION = "20260912-no-runtime-logs"
SOURCE_FILES = ("run_q3.py", "q3_client.py", "q3_controller.py",
                "q3_cost_to_clear.py", "q3_state.py", "q3_geometry.py", "q3_shrink.py",
                "q3_performance.py", "q3_clear_cover.py", "q3_active_measure.py",
                "q3_discovery_regions.py", "q3_region_policy.py",
                "q3_route_scenarios.py", "q3_range_posterior.py")


# Selected on development cases, frozen before holdout evaluation.
DEFAULT_POLICY = {'enable_refinements': True, 'max_refinements': 12, 'max_clear_points': 108, 'cover_points': 6, 'active_measure': True, 'route_mode': 'joint', 'share_anywhere': True, 'station_radius': 1130, 'extended_measure': True, 'terminal_cover_points': 6, 'exit_aware': True, 'clear_outside': True, 'region_search': True, 'source_proxy': 'expected', 'service_quantum': 0}

class DeadlineReached(RuntimeError):
    pass


class AccountingError(RuntimeError):
    pass


class SimulatorAdapter:
    """代理公开客户端状态，独立核对逐动作费用；服务器时间用于最终成绩。"""

    def __init__(self, client, *, progress=True, exit_reserve_s=5.0):
        self.client, self.progress = client, progress
        self.exit_reserve_s = exit_reserve_s
        self.action_count = 0

    def __getattr__(self, name):
        return getattr(self.client, name)

    def action(self, path, position=None, channel=None):
        client = self.client
        physical = path in {"/measure", "/clear"}
        before = client.virtual_time_s
        if physical:
            if client.real_deadline - client.clock() <= self.exit_reserve_s:
                raise DeadlineReached("现实运行时间即将截止，停止新动作并预留退出时间。")
            movement = math.dist(client.position, position) / 5
            switch = int(channel != client.current_channel) if path == "/measure" else 0
            if before + movement + 5 + switch >= client.max_virtual_duration_s - 1e-5:
                raise DeadlineReached("下一动作可能达到虚拟时间上限，停止新动作。")
        response = client.action(path, position, channel)
        if path == "/enter" and self.progress:
            print(f"已进入第三问 v6，本局剩余现实时间：{response['remaining_real_duration_s']} 秒。", flush=True)
        if physical:
            result = response["measure_result" if path == "/measure" else "clear_result"]
            expected = movement + (5 + switch if path == "/measure" else (5 if result == "success" else 3))
            actual = client.virtual_time_s - before
            self.action_count += 1
            if abs(actual - expected) > 5e-6:
                raise AccountingError(f"模拟器单步费用与题面不符：server={actual:.9f}, model={expected:.9f}")
            if self.progress:
                bearing = f"，示向度 {response['svd_deg']:.2f}°" if result == "direction" else ""
                print(f"[{self.action_count:03d}] {path} 频道 {channel:02d}，{result}{bearing}，"
                      f"累计 {client.virtual_time_s:.2f} 秒", flush=True)
        return response


def run_session(client, *, progress=True, exit_reserve_s=5.0, per_plan_s=.35):
    """只运行一局。控制器正常进入/退出；异常时仅在通信状态明确时退出。"""
    if not math.isfinite(exit_reserve_s) or exit_reserve_s < 1:
        raise ValueError("exit_reserve_s must be finite and at least one second")
    if not math.isfinite(per_plan_s) or per_plan_s < 0:
        raise ValueError("per_plan_s must be finite and nonnegative")
    started = client.clock()
    adapter = SimulatorAdapter(client, progress=progress, exit_reserve_s=exit_reserve_s)
    controller = Q3Controller(adapter, per_plan_s=per_plan_s, **DEFAULT_POLICY)
    controller.budget.exit_margin_s = exit_reserve_s
    result, failure = None, None
    stop_reason = "not_started"
    try:
        result = controller.run()
        stop_reason = result["stop_reason"]
    except KeyboardInterrupt:
        failure = {"type": "KeyboardInterrupt", "message": "用户中断程序。"}
        stop_reason = "interrupted"
    except Exception as exc:
        failure = {"type": type(exc).__name__, "message": str(exc)}
        stop_reason = "deadline" if isinstance(exc, DeadlineReached) else "error"
    if client.entered and client.usable:
        try:
            client.action("/exit")
        except (Exception, KeyboardInterrupt) as exc:
            exit_failure = {"type": type(exc).__name__, "message": str(exc)}
            if failure is None:
                failure = exit_failure
            else:
                failure["exit_failure"] = exit_failure
    elapsed = client.clock() - started
    states = {str(j): state.status for j, state in controller.states.items()}
    all_resolved = all(s in ("CLEARED", "ABSENT") for s in states.values())
    successful_channels = {h["payload"]["channel"] for h in client.history
                           if h["path"] == "/clear" and h["response"].get("clear_result") == "success"}
    cleared = len(successful_channels)
    if all_resolved and not 10 <= cleared <= 16:
        failure = failure or {"type": "EvidenceError", "message": "终止判定与题目10～16个源不一致。"}
        all_resolved = False
    completed = all_resolved and client.exited and failure is None
    enter_response = next((h["response"] for h in client.history if h["path"] == "/enter"), None)
    exit_response = next((h["response"] for h in client.history if h["path"] == "/exit"), None)
    summary = {
        "problem": "B-Q3-omnidirectional", "algorithm": "Q3-v6", "policy": dict(DEFAULT_POLICY),
        "maintenance_revision": MAINTENANCE_REVISION,
        "status": "completed" if completed else "incomplete", "stop_reason": stop_reason,
        "all_channels_resolved": all_resolved, "cleared_count": cleared,
        "cleared_channels": sorted(successful_channels), "server_virtual_time_s": client.virtual_time_s,
        "average_per_source_s": client.virtual_time_s / cleared if cleared else None,
        "program_runtime_s_local": elapsed,
        "program_runtime_note": "本地首次enter请求至结束的估计；正式表格核对模拟器显示值。",
        "exit_confirmed": client.exited, "exit_response": exit_response,
        "enter_response": enter_response, "failure": failure,
        "request_state_uncertain": client.poisoned, "request_rejected": client.rejected,
        "session_blocked": client.blocked, "states": states, "controller_summary": result,
        "extra_measurements": sum(controller.refinements.values()),
        "source_count": None, "clearance_ratio": None,
        "truth_note": "接口不返回总源数；演练结束后从模拟器界面取得总数再计算清除比例。",
        "official_test_case_code": None,
    }
    if progress:
        print("已完成全部频道判定并退出。" if completed else "本次未确认完整完成，请查看下面的停止原因及模拟器提示。", flush=True)
        average = f"{summary['average_per_source_s']:.2f} 秒/源" if cleared else "无成功清除，未定义"
        print(f"成功清除 {cleared} 个；累计虚拟时间 {client.virtual_time_s:.2f} 秒；平均 {average}。", flush=True)
        if failure:
            print(f"停止原因：{failure['type']}: {failure['message']}", flush=True)
    return summary


def main(argv=None):
    parser = argparse.ArgumentParser(description="B题第三问 v6：请在模拟器问题3接口就绪后运行。")
    parser.add_argument("--config", type=Path, default=ROOT / "config.json")
    parser.add_argument("--robot-id", help="与模拟器当前登录相同的参赛队号")
    parser.add_argument("--base-url", help="本机模拟器地址")
    parser.add_argument("--plan-seconds", type=float, help="每轮规划预算，默认0.35秒；0仅用安全后备")
    parser.add_argument("--check", action="store_true", help="仅检查配置，不发送请求")
    parser.add_argument("--quiet", action="store_true", help="关闭控制台进度与结果打印")
    args = parser.parse_args(argv)
    try:
        config = json.loads(args.config.read_text(encoding="utf-8-sig")) if args.config.exists() else {}
        if not isinstance(config, dict):
            raise ValueError("配置须为JSON对象。")
        robot_id = args.robot_id if args.robot_id is not None else config.get("robot_id", "<参赛队号>")
        base_url = args.base_url if args.base_url is not None else config.get("base_url", "http://127.0.0.1:2026")
        reserve = float(config.get("exit_reserve_s", 5.0))
        per_plan = args.plan_seconds if args.plan_seconds is not None else float(config.get("per_plan_s", .35))
        if not math.isfinite(reserve) or reserve < 1 or not math.isfinite(per_plan) or per_plan < 0:
            raise ValueError("退出余量至少1秒，规划预算非负，均须有限。")
        client = SerialClient(robot_id, base_url, request_timeout_s=config.get("request_timeout_s", 5.0),
                              retries=config.get("retries", 2))
        if args.check:
            print(f"v6本地配置检查通过：地址 {client.base_url}，规划预算 {per_plan} 秒。未向模拟器发送请求。")
            return 0
    except (ValueError, TypeError, OSError) as exc:
        parser.error(str(exc) + " 请检查config.json或命令行参数。")
    report = run_session(client, progress=not args.quiet, exit_reserve_s=reserve, per_plan_s=per_plan)
    return 0 if report["status"] == "completed" else 1


if __name__ == "__main__":
    if sys.version_info < (3, 10):
        raise SystemExit("请使用 Python 3.10 或更新版本。")
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
