"""B 题统一入口：几何计算、模拟器控制及离线复核。"""
from __future__ import annotations

import argparse
import importlib
import json
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from client import SerialClient

Q4_POLICY = dict(max_refinements=12, per_plan_s=.05, joint_mode="pair",
                 joint_passes=3, source_bias_s=0., optical_max_points=3,
                 optical_margin_s=1., optical_score="mean", optical_exit=True)


class DeadlineReached(RuntimeError):
    """预留退出时间后已不能执行新动作。"""


class AccountingError(RuntimeError):
    """反馈中的计费与题面公式不一致。"""


class SimulatorAdapter:
    """共用逐动作费用检查；只在控制台显示进度，不写日志。"""

    def __init__(self, client, *, progress=True, exit_reserve_s=5.):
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
                raise DeadlineReached("现实运行时间即将截止，预留退出时间。")
            movement = math.dist(client.position, position) / 5
            switch = int(channel != client.current_channel) if path == "/measure" else 0
            if before + movement + 5 + switch >= client.max_virtual_duration_s - 1e-5:
                raise DeadlineReached("下一动作可能达到虚拟时间上限。")
        response = client.action(path, position, channel)
        if path == "/enter" and self.progress:
            print(f"已进入模拟器，剩余现实时间 {response['remaining_real_duration_s']} 秒。", flush=True)
        if physical:
            result = response["measure_result" if path == "/measure" else "clear_result"]
            expected = movement + (5 + switch if path == "/measure" else (5 if result == "success" else 3))
            actual = client.virtual_time_s - before
            self.action_count += 1
            if abs(actual - expected) > 5e-6:
                raise AccountingError(f"单步费用不符：server={actual:.9f}, model={expected:.9f}")
            if self.progress:
                bearing = f"，示向度 {response['svd_deg']:.2f}°" if result == "direction" else ""
                print(f"[{self.action_count:03d}] {path} 频道 {channel:02d}，{result}{bearing}，"
                      f"累计 {client.virtual_time_s:.2f} 秒", flush=True)
        return response


def run_session(problem, client, *, progress=True, exit_reserve_s=5., **policy):
    """运行一局；通信状态明确时才允许异常退出，禁止重复执行歧义动作。"""
    if problem not in (3, 4):
        raise ValueError("在线控制只适用于问题三、四")
    if not math.isfinite(exit_reserve_s) or exit_reserve_s < 1:
        raise ValueError("退出余量须为至少 1 秒的有限数值")
    adapter = SimulatorAdapter(client, progress=progress, exit_reserve_s=exit_reserve_s)
    module = importlib.import_module(f"q{problem}.controller")
    controller = getattr(module, f"Q{problem}Controller")(adapter, **policy)
    if problem == 3:
        controller.budget.exit_margin_s = exit_reserve_s
    started = client.clock()
    result, failure, reason = None, None, "not_started"
    try:
        result = controller.run()
        reason = result["stop_reason"]
    except (Exception, KeyboardInterrupt) as exc:
        failure = {"type": type(exc).__name__, "message": str(exc)}
        reason = ("interrupted" if isinstance(exc, KeyboardInterrupt) else
                  "deadline" if isinstance(exc, DeadlineReached) else "error")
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
    resolved = len(states) == 20 and all(s in ("CLEARED", "ABSENT") for s in states.values())
    cleared = sorted({h["payload"]["channel"] for h in client.history
                      if h["path"] == "/clear" and h["response"].get("clear_result") == "success"})
    if resolved and not 10 <= len(cleared) <= 16:
        failure = failure or {"type": "EvidenceError", "message": "终止判定与 10～16 个源不一致。"}
        resolved = False
    complete = resolved and client.exited and failure is None
    summary = dict(problem=problem, status="completed" if complete else "incomplete",
                   stop_reason=reason, all_channels_resolved=resolved,
                   cleared_count=len(cleared), cleared_channels=cleared,
                   server_virtual_time_s=client.virtual_time_s,
                   average_per_source_s=client.virtual_time_s / len(cleared) if cleared else None,
                   program_runtime_s_local=elapsed, exit_confirmed=client.exited,
                   request_state_uncertain=client.poisoned, request_rejected=client.rejected,
                   session_blocked=client.blocked, states=states, failure=failure,
                   extra_measurements=sum(controller.refinements.values()), controller_summary=result)
    if progress:
        print("全部频道已判定并退出。" if complete else "未确认完整完成。", flush=True)
        print(f"清除 {len(cleared)} 个；虚拟时间 {client.virtual_time_s:.6f} 秒；"
              f"本地运行时间 {elapsed:.3f} 秒。", flush=True)
        if cleared:
            print(f"平均 {summary['average_per_source_s']:.3f} 秒/源。", flush=True)
        if failure:
            print(f"停止原因：{failure['type']}: {failure['message']}", flush=True)
    return summary


def control_main(problem, argv):
    parser = argparse.ArgumentParser(description=f"问题{problem}模拟器控制；队号仅在运行时传入。")
    parser.add_argument("--robot-id", "--robot_id", help="模拟器当前登录的参赛队号")
    parser.add_argument("--base-url", help="本机模拟器地址，默认 http://127.0.0.1:2026")
    parser.add_argument("--config", type=Path, help="可选 JSON 配置文件")
    parser.add_argument("--plan-seconds", type=float, help="问题三为每轮规划预算；问题四的 0 关闭可选探针")
    parser.add_argument("--max-refinements", type=int, help="每源后备补测额度，默认 12")
    parser.add_argument("--check", action="store_true", help="离线检查配置，不连接模拟器")
    parser.add_argument("--quiet", action="store_true", help="关闭控制台进度")
    if problem == 4:
        parser.add_argument("--joint-mode", choices=("pair", "full", "pair_batch"))
        parser.add_argument("--joint-passes", type=int)
        parser.add_argument("--source-bias-seconds", type=float)
    args = parser.parse_args(argv)
    try:
        config = json.loads(args.config.read_text(encoding="utf-8-sig")) if args.config else {}
        if not isinstance(config, dict):
            raise ValueError("配置须为 JSON 对象")
        policy = dict(Q4_POLICY) if problem == 4 else dict(per_plan_s=.35, max_refinements=12)
        for name in policy:
            if name in config:
                policy[name] = config[name]
        flags = {"plan_seconds": "per_plan_s", "max_refinements": "max_refinements",
                 "joint_mode": "joint_mode", "joint_passes": "joint_passes",
                 "source_bias_seconds": "source_bias_s"}
        for flag, key in flags.items():
            value = getattr(args, flag, None)
            if value is not None:
                policy[key] = value
        per_plan = policy["per_plan_s"]
        reserve = float(config.get("exit_reserve_s", 5.))
        if not math.isfinite(per_plan) or per_plan < 0 or not math.isfinite(reserve) or reserve < 1:
            raise ValueError("规划预算非负，退出余量至少 1 秒，均须有限")
        robot_id = args.robot_id if args.robot_id is not None else config.get("robot_id")
        if robot_id is None:
            if not args.check:
                raise ValueError("请用 --robot-id 传入模拟器当前登录的队号")
            robot_id = "CONFIG-CHECK"
        client = SerialClient(robot_id, args.base_url or config.get("base_url", "http://127.0.0.1:2026"),
                              request_timeout_s=config.get("request_timeout_s", 5.), retries=config.get("retries", 2))
        if args.check:
            module = importlib.import_module(f"q{problem}.controller")
            getattr(module, f"Q{problem}Controller")(client, **policy)
            print(f"问题{problem}配置检查通过；地址 {client.base_url}；未发送请求。")
            return 0
        result = run_session(problem, client, progress=not args.quiet, exit_reserve_s=reserve, **policy)
    except (ValueError, TypeError, OSError) as exc:
        parser.error(str(exc))
    return 0 if result["status"] == "completed" else 1


def main(argv=None):
    commands = {"q1": "q1", "q2": "q2", "validate": "validation.evaluate",
                "geometry": "validation.geometry", "summary": "validation.summary"}
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in {"-h", "--help"}:
        print("用法：python code/run.py {q1,q2,q3,q4,validate,geometry,summary} [参数]\n"
              "子命令后加 --help 查看输入和运行方式。")
        return 0
    command = argv.pop(0)
    if command in ("q3", "q4"):
        return control_main(int(command[1]), argv)
    if command not in commands:
        raise SystemExit(f"未知命令：{command}")
    return importlib.import_module(commands[command]).main(argv)


if __name__ == "__main__":
    if sys.version_info < (3, 10):
        raise SystemExit("请使用 Python 3.10 或更新版本。")
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
