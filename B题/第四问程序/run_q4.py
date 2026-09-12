"""第四问 v7 入口：按附件2示例发送串行HTTP。--check仅检查配置。"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from q4_client import SerialClient
from q4_controller import Q4Controller

ROOT = Path(__file__).resolve().parent
MAINTENANCE_REVISION = "20260912-v7-21station-single-voi"
SOURCE_FILES = ("run_q4.py", "q4_client.py", "q4_controller.py",
                "q4_state.py", "q4_geometry.py", "q4_shrink.py", "q4_route.py", "q4_research.py", "q4_probe_planner.py", "q4_v5_base.py", "q4_joint_schedule.py", "q4_clear_cover.py", "q4_discovery_cover.py", "q4_single_voi.py")
DEFAULT_POLICY = {"max_refinements": 12, "per_plan_s": 0.05, "joint_mode": "pair", "joint_passes": 3, "source_bias_s": 0.0, "optical_max_points": 3, "optical_margin_s": 1.0, "optical_score": "mean", "optical_exit": True}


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
            print(f"已进入第四问 v7，本局剩余现实时间：{response['remaining_real_duration_s']} 秒。", flush=True)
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


def run_session(client, *, progress=True, exit_reserve_s=5.0, per_plan_s=.05, max_refinements=12, joint_mode="pair", joint_passes=3, source_bias_s=0.0, optical_max_points=3, optical_margin_s=1.0, optical_score="mean", optical_exit=True):
    """只运行一局。控制器正常进入/退出；异常时仅在通信状态明确时退出。"""
    if not math.isfinite(exit_reserve_s) or exit_reserve_s < 1:
        raise ValueError("exit_reserve_s must be finite and at least one second")
    if not math.isfinite(per_plan_s) or per_plan_s < 0:
        raise ValueError("per_plan_s must be finite and nonnegative")
    started = client.clock()
    adapter = SimulatorAdapter(client, progress=progress, exit_reserve_s=exit_reserve_s)
    controller = Q4Controller(adapter, per_plan_s=per_plan_s, max_refinements=max_refinements, joint_mode=joint_mode, joint_passes=joint_passes, source_bias_s=source_bias_s, optical_max_points=optical_max_points, optical_margin_s=optical_margin_s, optical_score=optical_score, optical_exit=optical_exit)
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
        "problem": "B-Q4-mixed-directional", "algorithm": "Q4-v7",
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
    parser = argparse.ArgumentParser(description="B题第四问 v7：请在模拟器问题4接口就绪后运行。")
    parser.add_argument("--config", type=Path, default=ROOT / "config.json")
    parser.add_argument("--robot-id", help="与模拟器当前登录相同的参赛队号")
    parser.add_argument("--base-url", help="本机模拟器地址")
    parser.add_argument("--plan-seconds", type=float, help="兼容开关：0关闭自适应探针及清除阶段多边形MEC比较，排序仍可使用MEC；不是严格超时")
    parser.add_argument("--max-refinements", type=int, help="每源认证后备检测上限，默认12；默认联合策略另允许最多3次择优单点补测；0为光学覆盖对照")
    parser.add_argument("--joint-mode", choices=("pair", "full", "pair_batch"), help="调度策略，默认pair；full/pair_batch用于对照")
    parser.add_argument("--joint-passes", type=int, help="任务路线改进轮数，默认3")
    parser.add_argument("--source-bias-seconds", type=float, help="服务优先容差，默认0秒")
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
        per_plan = args.plan_seconds if args.plan_seconds is not None else float(config.get("per_plan_s", .05))
        max_refinements = args.max_refinements if args.max_refinements is not None else config.get("max_refinements", 12)
        if type(max_refinements) is not int or not 0 <= max_refinements <= 12 or max_refinements % 2:
            raise ValueError("认证后备检测上限须为0至12的偶数。")
        if not math.isfinite(reserve) or reserve < 1 or not math.isfinite(per_plan) or per_plan < 0:
            raise ValueError("退出余量至少1秒，规划预算非负，均须有限。")
        joint_mode = args.joint_mode if args.joint_mode is not None else config.get("joint_mode", "pair")
        joint_passes = args.joint_passes if args.joint_passes is not None else config.get("joint_passes", 3)
        source_bias = args.source_bias_seconds if args.source_bias_seconds is not None else config.get("source_bias_s", 0.0)
        if joint_mode not in {"pair", "full", "pair_batch"} or type(joint_passes) is not int or not 0 <= joint_passes <= 8:
            raise ValueError("调度策略或改进轮数无效。")
        if not isinstance(source_bias, (float, int)) or not math.isfinite(source_bias) or not 0 <= source_bias <= 500:
            raise ValueError("服务优先容差须为0至500的有限数。")
        configuration_only = args.check and robot_id == "<参赛队号>"
        client = SerialClient("LOCAL-CONFIG-CHECK" if configuration_only else robot_id, base_url, request_timeout_s=config.get("request_timeout_s", 5.0),
                              retries=config.get("retries", 2))
        if args.check:
            print(f"Q4-v7本地配置检查通过：地址 {client.base_url}，规划预算 {per_plan} 秒。未向模拟器发送请求。")
            if configuration_only:
                print("参赛队号尚未填写；实际连接前请设置 --robot-id 或 config.json。")
            return 0
    except (ValueError, TypeError, OSError) as exc:
        parser.error(str(exc) + " 请检查config.json或命令行参数。")
    report = run_session(client, progress=not args.quiet, exit_reserve_s=reserve, per_plan_s=per_plan, max_refinements=max_refinements, joint_mode=joint_mode, joint_passes=joint_passes, source_bias_s=source_bias)
    return 0 if report["status"] == "completed" else 1


if __name__ == "__main__":
    if sys.version_info < (3, 10):
        raise SystemExit("请使用 Python 3.10 或更新版本。")
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    raise SystemExit(main())
