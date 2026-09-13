"""核算论文算法的100组本地成绩与正式统计；仅使用输入candidate字段。"""

import argparse
from collections import Counter
import csv
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COSTS = ("movement", "measurement", "channel_switch", "clear_success", "clear_failed")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def reference_rows(problem, batch=None, seed=None):
    # 成绩没有完整场景和原生成器，不能按种子伪称原批次重放。
    raise ValueError("最新文件仅为本地成绩记录，未附完整场景及生成器。请用summary复算，或validate --seed生成独立场景；旧历史批次不再提供。")


def local_summary(problem):
    path = ROOT / f"data/q{problem}_cases.json"
    raw = path.read_bytes()
    document = json.loads(raw.decode("utf-8-sig"))
    cases = document["cases"]
    require(document["status"] == "completed" and document.get("error") is None, "原测试未完整结束")
    require(len(cases) == document["config"]["case_count"] == 100, "本批应有100组场景")
    require(len({r["case_id"] for r in cases}) == 100, "重复案例编码")
    require(len({r["seed"] for r in cases}) == 100, "重复种子")
    rows = [r["candidate"] for r in cases]
    for case, row in zip(cases, rows):
        require(row["source_count"] == case["source_count"] > 0, "源数不符")
        require(row["completed"] and row["cleared_count"] == row["source_count"], "存在未完成案例")
        require(row["error"] is None and row["worker_exit_code"] == 0, "执行记录异常")
        require(row["audit_status"] == "AUDITED", "输入报告了未审计状态")
        if row.get("execution_audit_required"):
            require(row["v7_execution_audit_passed"] is True, "输入报告执行审计未通过")
        require(all(math.isfinite(row["costs_s"][k]) and row["costs_s"][k] >= 0 for k in COSTS), "费用无效")
        require(abs(math.fsum(row["costs_s"][k] for k in COSTS)-row["time_s"]) < 0.00002, "总费用不符")
        require(abs(row["costs_s"]["movement"]-row["distance_m"]/5) < 0.00002, "移动费不符")
        require(row["costs_s"]["measurement"] == 5*row["measure_count"], "检测费不符")
        require(row["costs_s"]["clear_success"] == 5*row["cleared_count"], "成功清除费不符")
        require(row["costs_s"]["clear_failed"] == 3*row["clear_failed"], "未命中费不符")
        require(float(row["costs_s"]["channel_switch"]).is_integer(), "换台计数无效")
    total = math.fsum(r["time_s"] for r in rows)
    sources = sum(r["source_count"] for r in rows)
    costs = {k: math.fsum(r["costs_s"][k] for r in rows) for k in COSTS}
    result = dict(
        scope="paper_algorithm_local_synthetic_not_official",
        source_field="candidate", benchmark_id=document["id"],
        input_file=path.relative_to(ROOT).as_posix(),
        input_sha256=hashlib.sha256(raw).hexdigest(),
        tested_version_sha256=document["versions"]["candidate"]["version_sha256"],
        policy=document["versions"]["candidate"]["policy"],
        cases=100, executions_used=100, sources=sources,
        cleared_sources=sum(r["cleared_count"] for r in rows),
        completed_cases=sum(r["completed"] for r in rows),
        clearance_rate=sum(r["cleared_count"] for r in rows)/sources,
        time_s=total, time_per_source_s=total/sources,
        case_time_mean_s=total/100,
        distance_m=math.fsum(r["distance_m"] for r in rows),
        measure_count=sum(r["measure_count"] for r in rows),
        clear_failed=sum(r["clear_failed"] for r in rows),
        channel_switch_count=int(costs["channel_switch"]),
        costs_s=costs, costs_pct={k:100*v/total for k,v in costs.items()},
        groups=dict(Counter(r["group"] for r in cases)),
        error_models=dict(Counter(r["error_model"] for r in cases)),
        source_count_groups=dict(sorted(Counter(r["source_count"] for r in cases).items())),
        controller_wall_mean_s=math.fsum(r["controller_wall_time_s"] for r in rows)/100,
        excluded_cases=[], supplemental_observations=[],
        audit_scope="复核成绩字段和费用恒等式；几何与执行审计状态沿用输入，未重跑原测试",
    )
    for key,target in (("time_s","time_s"), ("source_count","sources"),
                       ("cleared_count","cleared_sources"), ("seconds_per_source","time_per_source_s"),
                       ("measure_count","measure_count"), ("clear_failed","clear_failed"),
                       ("distance_m","distance_m")):
        require(math.isclose(document["summary"]["candidate"][key],result[target],
                             abs_tol=0.00002,rel_tol=1e-12),f"原汇总{key}不符")
    return result


def compute():
    results = {"scope":"paper_algorithm_local_results_and_separate_official_statistics"}
    for problem in (3,4):
        results[f"q{problem}"] = local_summary(problem)
    formal_path = ROOT / "results/formal_results.csv"
    if formal_path.exists():
        with formal_path.open(encoding="utf-8-sig",newline="") as stream:
            rows = list(csv.DictReader(stream))
        results["formal"] = {}
        for problem in (3,4):
            group = [r for r in rows if int(r["question"]) == problem]
            cleared = sum(int(r["cleared_count"]) for r in group)
            total = math.fsum(float(r["virtual_time_s"]) for r in group)
            results["formal"][f"q{problem}"] = dict(cases=len(group),cleared_sources=cleared,
                virtual_time_s=total,average_per_source_s=total/cleared if cleared else None,
                scope="official_statistics; total_source_count_not_disclosed")
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=ROOT/"results/summary.json")
    args = parser.parse_args(argv)
    result = compute()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with (args.output.parent/"local_results.csv").open("w",encoding="utf-8-sig",newline="") as stream:
        fields = ("question","case_id","seed","group","error_model","source_count",
                  "cleared_count","time_s","time_per_source_s","measure_count","clear_failed")
        writer = csv.DictWriter(stream,fieldnames=fields)
        writer.writeheader()
        for problem in (3,4):
            document = json.loads((ROOT/f"data/q{problem}_cases.json").read_text(encoding="utf-8-sig"))
            for case in document["cases"]:
                row = case["candidate"]
                writer.writerow(dict(question=problem,**{k:case[k] for k in fields[1:6]},
                    **{k:row[k] for k in ("cleared_count","time_s","measure_count","clear_failed")},
                    time_per_source_s=row["time_s"]/case["source_count"]))
    print(json.dumps(result,ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
