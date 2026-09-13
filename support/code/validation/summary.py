"""核算原始本地逐例记录；历史计时不冒充当前重构程序的新测试。"""

import argparse
from collections import Counter
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COSTS = ("movement", "measurement", "channel_switch", "clear_success", "clear_failed")


def summarize(rows):
    assert rows and len({r["seed"] for r in rows}) == len(rows)
    assert all((r["completed"] and r["cleared_count"] == r["source_count"] for r in rows))
    assert all((all(r["audits"].values()) for r in rows))
    assert all((r.get("default_action_bounds_passed", True) for r in rows))
    for r in rows:
        assert abs(math.fsum((r["costs_s"][c] for c in COSTS)) - r["virtual_time_s"]) < 0.002
        c = r["counts"]
        assert r["costs_s"]["measurement"] == 5 * c["measure"]
        assert r["costs_s"]["channel_switch"] == c["channel_switch"]
        assert r["costs_s"]["clear_success"] == 5 * c["clear_success"]
        assert r["costs_s"]["clear_failed"] == 3 * c.get("clear_failed", 0)
    total = math.fsum((r["virtual_time_s"] for r in rows))
    sources = sum((r["source_count"] for r in rows))
    shortest = min(rows, key=lambda r: r["virtual_time_s"])
    longest = max(rows, key=lambda r: r["virtual_time_s"])
    fastest_per_source = min(rows, key=lambda r: r["virtual_time_s"] / r["source_count"])
    slowest_per_source = max(rows, key=lambda r: r["virtual_time_s"] / r["source_count"])
    wall = [r.get("controller_wall_s", r.get("wall_s", 0)) for r in rows]
    return {
        "cases": len(rows),
        "sources": sources,
        "cleared_sources": sum((r["cleared_count"] for r in rows)),
        "completed_cases": sum((r["completed"] for r in rows)),
        "all_audits_passed": True,
        "time_s": total,
        "time_per_source_s": total / sources,
        "case_time_mean_s": total / len(rows),
        "case_time_min_s": shortest["virtual_time_s"],
        "case_time_max_s": longest["virtual_time_s"],
        "shortest_case": {k: shortest[k] for k in ("seed", "source_count", "virtual_time_s")},
        "longest_case": {k: longest[k] for k in ("seed", "source_count", "virtual_time_s")},
        "case_time_per_source_min_s": min((r["virtual_time_s"] / r["source_count"] for r in rows)),
        "case_time_per_source_max_s": max((r["virtual_time_s"] / r["source_count"] for r in rows)),
        "fastest_case_per_source": {
            **{k: fastest_per_source[k] for k in ("seed", "source_count", "virtual_time_s")},
            "time_per_source_s": fastest_per_source["virtual_time_s"]
            / fastest_per_source["source_count"],
        },
        "slowest_case_per_source": {
            **{k: slowest_per_source[k] for k in ("seed", "source_count", "virtual_time_s")},
            "time_per_source_s": slowest_per_source["virtual_time_s"]
            / slowest_per_source["source_count"],
        },
        "costs_s": {c: math.fsum((r["costs_s"][c] for r in rows)) for c in COSTS},
        "costs_per_source_s": {
            c: math.fsum((r["costs_s"][c] for r in rows)) / sources for c in COSTS
        },
        "costs_pct": {c: 100 * math.fsum((r["costs_s"][c] for r in rows)) / total for c in COSTS},
        "counts": dict(sum((Counter(r["counts"]) for r in rows), Counter())),
        "error_models": dict(Counter((r["error_model"] for r in rows))),
        "distributions": dict(Counter((r.get("distribution", "uniform") for r in rows))),
        "controller_wall_mean_s": math.fsum(wall) / len(rows),
        "controller_wall_max_s": max(wall),
    }


def reference_rows(problem, batch=None, seed=None):
    document = json.loads((ROOT / f"data/q{problem}_cases.json").read_text(encoding="utf-8-sig"))
    if problem == 3:
        if batch not in (None, "normal20"):
            raise ValueError("问题三仅有 normal20 历史案例")
        rows = document["cases"]
    else:
        groups = (batch,) if batch else ("normal20", "extended100")
        rows = [{"reference_batch": group, **row} for group in groups for row in document[group]]
    if seed is not None:
        rows = [row for row in rows if row["seed"] == seed]
    if not rows:
        raise ValueError("指定条件没有已保存的历史案例")
    keys = [(row["seed"], row["distribution"], row["error_model"]) for row in rows]
    if len(keys) != len(set(keys)):
        raise ValueError("案例重复，请明确 --batch")
    return sorted(rows, key=lambda row: row["seed"])


def compute():
    results = {"scope": "historical_local_synthetic_not_official"}
    for name, problem, batch in (
        ("q3", 3, "normal20"),
        ("q4_normal20", 4, "normal20"),
        ("q4_extended100", 4, "extended100"),
    ):
        results[name] = summarize(reference_rows(problem, batch))
    formal_path = ROOT / "results/formal_results.csv"
    if formal_path.exists():
        with formal_path.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        results["formal"] = {}
        for problem in (3, 4):
            group = [row for row in rows if int(row["question"]) == problem]
            sources = sum(int(row["cleared_count"]) for row in group)
            total = math.fsum(float(row["virtual_time_s"]) for row in group)
            results["formal"][f"q{problem}"] = dict(
                cases=len(group),
                cleared_sources=sources,
                virtual_time_s=total,
                average_per_source_s=total / sources if sources else None,
                scope="official_statistics; total_source_count_not_disclosed",
            )
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "results/summary.json")
    args = parser.parse_args(argv)
    result = compute()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
