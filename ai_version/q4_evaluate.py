"""问题四当前混合源策略的便携本地复算。

默认只复算正常样本 seed=8292100，不连接官方接口、不写动作日志。
python -B ai_version/q4_evaluate.py --seed 8292100
python -B ai_version/q4_evaluate.py --batch normal20
python -B ai_version/q4_evaluate.py --batch extended100
--output 可选，只保存紧凑汇总；原始逐例结果保持不变。
复算验证物理反馈、整数计费、真点保留和已有收缩/完整覆盖证书。
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import importlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
REFERENCES = HERE / "q4_results.json"
SUPPORT = HERE / "validation/q4_support"
PROGRAM = ROOT / "B题/第四问程序"
SUPPORT_FILES = ("evaluate_q4.py", "fixture_snapshot/local_environment.py",
                 "fixture_snapshot/local_http_mock.py")


def hashes(folder):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(folder.glob("*.py"))}


def source_digest(values):
    # Match the digest convention of the saved execution results.
    return hashlib.sha256(json.dumps(values, sort_keys=True).encode()).hexdigest()


def policy_from_source(folder):
    tree = ast.parse((folder / "run_q4.py").read_text(encoding="utf-8-sig"))
    node = next(n for n in tree.body if isinstance(n, ast.Assign) and
                any(isinstance(t, ast.Name) and t.id == "DEFAULT_POLICY" for t in n.targets))
    return ast.literal_eval(node.value)


def reference_rows(batch=None, seed=None):
    document = json.loads(REFERENCES.read_text(encoding="utf-8"))
    groups = (batch,) if batch else ("normal20", "extended100")
    rows = [{"reference_batch": group, **row}
            for group in groups for row in document[group]
            if seed is None or row["seed"] == seed]
    if not rows:
        raise ValueError("所选种子不在保存的逐例结果中")
    identities = [(r["seed"], r["distribution"], r["error_model"]) for r in rows]
    if len(set(identities)) != len(identities):
        raise ValueError("选择包含重复案例，请指定 --batch")
    return sorted(rows, key=lambda row: row["seed"])


def worker(reference):
    folder = PROGRAM.resolve()
    before = hashes(folder)
    digest = source_digest(before)
    sys.path[:0] = [str(folder), str(SUPPORT), str(SUPPORT / "fixture_snapshot")]
    evaluator = importlib.import_module("evaluate_q4")
    environment = importlib.import_module("local_environment")
    mock = importlib.import_module("local_http_mock")
    modules = {name: importlib.import_module(name) for name in evaluator.MODULES}
    evaluator.imported_sources(folder)
    policy = policy_from_source(folder)
    case = environment.generate_case(reference["seed"], reference["distribution"],
                                     reference["error_model"])
    case["evaluation_case_id"] = f"isolated_{reference['seed']}"
    arena = mock.MockArena(case, robot_id="Q4-ORDER-EVALUATION")
    trace, holder, violations = evaluator.PublicStateTrace(), {}, []

    def no_writes_or_network(event, fields):
        writing = (event == "open" and
                   (isinstance(fields[1], str) and any(c in fields[1] for c in "wax+")
                    or isinstance(fields[2], int) and fields[2] &
                    (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND)))
        if writing or event in {"os.mkdir", "os.rename", "os.remove", "os.rmdir",
                                "socket.connect", "socket.bind", "subprocess.Popen"}:
            violations.append(event)
            raise RuntimeError("本地复算的控制器进程禁止写文件及网络连接")

    sys.addaudithook(no_writes_or_network)

    def sample(path, body, status, response):
        if "controller" in holder:
            trace.sample(holder["controller"], len(arena.actions) - int(response.get("accepted") is True))
        return status, response

    client = evaluator.evaluation_client(modules["q4_client"].SerialClient, arena.robot_id,
                                          mock.InjectedTransport(arena, hook=sample))
    controller = modules["q4_controller"].Q4Controller(client, **policy)
    holder["controller"] = controller
    error, result = None, None
    started = time.perf_counter()
    try:
        result = controller.run()
    except Exception as exc:
        error = type(exc).__name__ + ": " + str(exc)
    wall = time.perf_counter() - started
    trace.sample(controller, len(arena.actions))
    audit = evaluator.independent_audit(arena, case, mock.MockArena, controller.states, trace.rows)
    certificates = evaluator.audit_certificates(controller, case, arena.actions, trace.rows)
    environment_summary = arena.environment.summary()
    unchanged = hashes(folder) == before
    resolved = len(controller.states) == 20 and all(
        state.status in {"CLEARED", "ABSENT"} for state in controller.states.values())
    completed = bool(not error and result and resolved and client.exited and arena.exited
                     and environment_summary["all_cleared"] and audit["passed"]
                     and certificates["passed"] and unchanged and not violations
                     and wall < 1200 and arena.virtual_time_s < 360000)
    physical = [{"path": a["path"], "position": a["payload"]["position"],
                 "channel": a["payload"]["channel"],
                 "result": a["response"].get("measure_result", a["response"].get("clear_result")),
                 "bearing": a["response"].get("svd_deg"),
                 "virtual_time_s": a["response"]["virtual_time_s"]}
                for a in arena.actions if a["path"] in {"/measure", "/clear"}]
    physical_hash = hashlib.sha256(json.dumps(physical, sort_keys=True,
                                              separators=(",", ":")).encode()).hexdigest()
    row = {"reference_batch": reference["reference_batch"], "seed": reference["seed"],
           "distribution": reference["distribution"], "error_model": reference["error_model"],
           "completed": completed, "error": error, "source_count": len(case["sources"]),
           "cleared_count": environment_summary["cleared_count"],
           "virtual_time_s": arena.virtual_time_s, "virtual_time_us": audit["quantized_total_us"],
           "controller_wall_s": wall, "costs_s": audit["costs_s"], "counts": audit["counts"],
           "physical_action_sha256": physical_hash,
           "audits": {"physical_billing": audit["passed"], "certificate_witnesses": certificates["passed"]},
           "audit_errors": {"physical": audit["errors"], "certificates": certificates["errors"]},
           "audit_scope": "Recomputed physical feedback/billing/state truth and existing certificate witnesses; original full execution theorem gates are not rerun.",
           "source_unchanged": unchanged, "io_violations": violations,
           "program_directory": folder.relative_to(ROOT).as_posix(), "policy": policy,
           "source_sha256": before, "source_digest": digest,
           "reference_source_digest": reference.get("source_digest"),
           "source_digest_matches_reference": digest == reference.get("source_digest")}
    fields = ("source_count", "cleared_count", "virtual_time_s", "virtual_time_us",
              "counts", "physical_action_sha256")
    matches = {key: row[key] == reference[key] for key in fields if key in reference}
    row["saved_result_check"] = {"fields_equal": matches,
                                    "virtual_difference_s": row["virtual_time_s"] - reference["virtual_time_s"],
                                    "all_comparable_fields_equal": all(matches.values())}
    row["reproduced"] = completed and all(matches.values())
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--seed", type=int)
    selection.add_argument("--batch", choices=("normal20", "extended100"))
    parser.add_argument("--output", type=Path)
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker:
        reference = json.loads(sys.stdin.read())
        row = worker(reference)
        print(json.dumps(row, ensure_ascii=False, separators=(",", ":"), allow_nan=False))
        return 0 if row["reproduced"] else 1
    seed = args.seed if args.seed is not None else (None if args.batch else 8292100)
    selected = reference_rows(args.batch, seed)
    rows = []
    for index, reference in enumerate(selected, 1):
        done = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()), "--worker"],
                              input=json.dumps(reference), capture_output=True, text=True,
                              encoding="utf-8", timeout=1250)
        if not done.stdout.strip():
            raise RuntimeError(done.stderr.strip() or "子进程未返回结果")
        row = json.loads(done.stdout)
        rows.append(row)
        print(f"{index}/{len(selected)} seed={reference['seed']} "
              f"T={row['virtual_time_s']:.6f} 相同动作={row['saved_result_check']['fields_equal']['physical_action_sha256']} "
              f"审计={row['completed']}", file=sys.stderr, flush=True)
    from recalculate_paper import summarize
    report = {"scope": "local_synthetic_not_official", "cases": rows,
              "summary": summarize(rows),
              "all_reproduced": all(row["reproduced"] for row in rows),
              "reference_results_sha256": hashlib.sha256(REFERENCES.read_bytes()).hexdigest(),
              "support_provenance": [{"original_path": "B题/第四问自动测试/support/" + name,
                                      "selected_path": (SUPPORT / name).relative_to(ROOT).as_posix(),
                                      "sha256": hashlib.sha256((SUPPORT / name).read_bytes()).hexdigest()}
                                     for name in SUPPORT_FILES]}
    encoded = json.dumps(report, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(encoded, encoding="utf-8")
    print(encoded, end="")
    return 0 if report["all_reproduced"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
