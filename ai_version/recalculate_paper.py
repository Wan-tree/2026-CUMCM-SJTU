"""Recalculate absolute manuscript statistics from saved local cases.

This standard-library script does not run or contact the official simulator.
Run --update-tex to refresh the numeric-macro block in main_ai.tex.
"""
from pathlib import Path
from collections import Counter
import argparse
import hashlib
import json
import math
import re

ROOT = Path(__file__).resolve().parent
COSTS = ("movement", "measurement", "channel_switch", "clear_success", "clear_failed")


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8-sig"))


def summarize(rows):
    assert rows and len({r["seed"] for r in rows}) == len(rows)
    assert all(r["completed"] and r["cleared_count"] == r["source_count"] for r in rows)
    assert all(all(r["audits"].values()) for r in rows)
    assert all(r.get("default_action_bounds_passed", True) for r in rows)
    for r in rows:
        assert abs(math.fsum(r["costs_s"][c] for c in COSTS) - r["virtual_time_s"]) < .002
        c = r["counts"]
        assert r["costs_s"]["measurement"] == 5*c["measure"]
        assert r["costs_s"]["channel_switch"] == c["channel_switch"]
        assert r["costs_s"]["clear_success"] == 5*c["clear_success"]
        assert r["costs_s"]["clear_failed"] == 3*c.get("clear_failed", 0)
    total = math.fsum(r["virtual_time_s"] for r in rows)
    sources = sum(r["source_count"] for r in rows)
    shortest = min(rows, key=lambda r: r["virtual_time_s"])
    longest = max(rows, key=lambda r: r["virtual_time_s"])
    fastest_per_source = min(rows, key=lambda r: r["virtual_time_s"]/r["source_count"])
    slowest_per_source = max(rows, key=lambda r: r["virtual_time_s"]/r["source_count"])
    wall = [r.get("controller_wall_s", r.get("wall_s", 0)) for r in rows]
    return {
        "cases": len(rows), "sources": sources,
        "cleared_sources": sum(r["cleared_count"] for r in rows),
        "completed_cases": sum(r["completed"] for r in rows),
        "all_audits_passed": True,
        "time_s": total, "time_per_source_s": total/sources,
        "case_time_mean_s": total/len(rows),
        "case_time_min_s": shortest["virtual_time_s"],
        "case_time_max_s": longest["virtual_time_s"],
        "shortest_case": {k: shortest[k] for k in ("seed", "source_count", "virtual_time_s")},
        "longest_case": {k: longest[k] for k in ("seed", "source_count", "virtual_time_s")},
        "case_time_per_source_min_s": min(r["virtual_time_s"]/r["source_count"] for r in rows),
        "case_time_per_source_max_s": max(r["virtual_time_s"]/r["source_count"] for r in rows),
        "fastest_case_per_source": {**{k: fastest_per_source[k] for k in ("seed", "source_count", "virtual_time_s")},
                                    "time_per_source_s": fastest_per_source["virtual_time_s"]/fastest_per_source["source_count"]},
        "slowest_case_per_source": {**{k: slowest_per_source[k] for k in ("seed", "source_count", "virtual_time_s")},
                                    "time_per_source_s": slowest_per_source["virtual_time_s"]/slowest_per_source["source_count"]},
        "costs_s": {c: math.fsum(r["costs_s"][c] for r in rows) for c in COSTS},
        "costs_per_source_s": {c: math.fsum(r["costs_s"][c] for r in rows)/sources for c in COSTS},
        "costs_pct": {c: 100*math.fsum(r["costs_s"][c] for r in rows)/total for c in COSTS},
        "counts": dict(sum((Counter(r["counts"]) for r in rows), Counter())),
        "error_models": dict(Counter(r["error_model"] for r in rows)),
        "distributions": dict(Counter(r.get("distribution", "uniform") for r in rows)),
        "controller_wall_mean_s": math.fsum(wall)/len(rows),
        "controller_wall_max_s": max(wall),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--update-tex", action="store_true")
    args = ap.parse_args()
    q3, q4 = read("q3_results.json"), read("q4_results.json")
    batches = {"q3": q3["cases"], "q4_normal20": q4["normal20"],
               "q4_extended100": q4["extended100"]}
    result = {"scope": "Local computations and synthetic cases, not official scores",
              **{name: summarize(rows) for name, rows in batches.items()}}
    assert [result[k]["cases"] for k in batches] == [20, 20, 100]
    macros = {}
    integer_fields = ("cases", "sources", "cleared_sources", "completed_cases")
    decimal_fields = ("time_s", "time_per_source_s", "case_time_mean_s", "case_time_min_s",
                      "case_time_max_s", "case_time_per_source_min_s", "case_time_per_source_max_s",
                      "controller_wall_mean_s", "controller_wall_max_s")
    for batch in batches:
        stats = result[batch]
        for field in integer_fields:
            macros[f"{batch}.{field}"] = str(stats[field])
        for field in decimal_fields:
            macros[f"{batch}.{field}"] = f"{stats[field]:.2f}"
        for field in ("time_s", "case_time_mean_s", "case_time_min_s", "case_time_max_s"):
            macros[f"{batch}.{field}.precise"] = f"{stats[field]:.6f}"
        for category in ("costs_s", "costs_per_source_s", "costs_pct"):
            for cost, value in stats[category].items():
                macros[f"{batch}.{category}.{cost}"] = f"{value:.3f}"
        for count, value in stats["counts"].items():
            macros[f"{batch}.counts.{count}"] = str(value)
    inputs = ("q3_results.json", "q4_results.json", "question2_results.json", "q4_geometry_results.json")
    result["input_sha256"] = {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in inputs}
    result["claims"] = macros
    (ROOT/"paper_computations.json").write_text(json.dumps(result, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    if args.update_tex:
        target = ROOT.parent/"main_ai.tex"
        text = target.read_text(encoding="utf-8-sig")
        block = "% BEGIN COMPUTED CLAIMS\n"+r"\providecommand{\ClaimValue}[1]{\csname claim:#1\endcsname}"+"\n"
        block += "\n".join(r"\expandafter\def\csname claim:"+k+r"\endcsname{"+v+"}" for k, v in sorted(macros.items()))
        block += "\n% END COMPUTED CLAIMS"
        if "% BEGIN COMPUTED CLAIMS" in text:
            text = re.sub(r"% BEGIN COMPUTED CLAIMS.*?% END COMPUTED CLAIMS", lambda _: block, text, flags=re.S)
        else:
            text = text.replace(r"\begin{document}", block+"\n\n"+r"\begin{document}", 1)
        target.write_text(text, encoding="utf-8")
    print(json.dumps({k: result[k] for k in batches}, ensure_ascii=False))


if __name__ == "__main__":
    main()

