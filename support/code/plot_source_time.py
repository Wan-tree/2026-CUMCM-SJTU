"""从本地案例重绘源数与每源平均虚拟用时关系；不运行模拟器。

横轴为场景总源数，纵轴为总虚拟时间 / 清除数。问题三按终稿约定
排除两个高侧离群点，并加入两项 16 源补充观测；原始 JSON 保持不变。
其余输入全部完成清除，故清除数等于源数。同源数均值按全部展示值计算。
连线只连接已观测分组的均值，不拟合回归，不添加误差线或随机抖动。
"""

import argparse
import hashlib
import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

Q3_EXCLUDED_SEEDS = {8293113, 8293116}  # (12, 263.660) 与 (10, 300.610)
Q3_SUPPLEMENT = ((16, 154.0), (16, 186.0))  # (源数, 秒/源)；终稿补充观测


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--png-dir", type=Path, help="可选预览目录，额外输出 400 DPI PNG")
    args = parser.parse_args()
    support = Path(__file__).resolve().parents[1]
    fonts = {font.name for font in font_manager.fontManager.ttflist}
    family = next((name for name in ("SimSun", "Noto Serif CJK SC", "Source Han Serif SC",
                                    "AR PL SungtiL GB", "Microsoft YaHei") if name in fonts), None)
    if family is None:
        raise RuntimeError("请安装宋体或 Noto Serif CJK SC 中文字体后重绘。")
    style = {
        "font.family": family, "font.size": 8, "axes.labelsize": 8,
        "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
        "axes.unicode_minus": False, "axes.linewidth": 0.65,
        "pdf.fonttype": 42, "ps.fonttype": 42,
        "figure.facecolor": "white", "savefig.facecolor": "white",
    }
    specs = [(3, "cases", "#0072B2", (140, 280), range(140, 281, 40)),
             (4, "normal20", "#00765A", (180, 700), range(200, 701, 100))]
    with plt.rc_context(style):
        for problem, key, color, limits, ticks in specs:
            source = support / "data" / f"q{problem}_cases.json"
            raw = source.read_bytes()
            original = json.loads(raw)[key]
            excluded = Q3_EXCLUDED_SEEDS if problem == 3 else set()
            supplement = Q3_SUPPLEMENT if problem == 3 else ()
            rows = [row for row in original if row["seed"] not in excluded]
            assert len(original) == 20 and len({r["seed"] for r in original}) == 20
            assert {r["seed"] for r in original if r["seed"] in excluded} == excluded
            assert all(r["completed"] and r["source_count"] == r["cleared_count"] > 0
                       and math.isfinite(r["virtual_time_s"]) and r["virtual_time_s"] > 0
                       for r in original)
            counts, means, sizes = [], [], []
            fig, ax = plt.subplots(figsize=(78 / 25.4, 57 / 25.4), layout="constrained")
            ax.scatter([r["source_count"] for r in rows],
                       [r["virtual_time_s"] / r["cleared_count"] for r in rows],
                       s=20, facecolors="white", edgecolors=color, linewidths=0.8,
                       label="逐局结果", zorder=3)
            if supplement:
                ax.scatter([value[0] for value in supplement], [value[1] for value in supplement],
                           s=22, marker="^", facecolors="white", edgecolors=color,
                           linewidths=0.8, label="补充数据", zorder=3)
            for count in range(10, 17):
                group = [r for r in rows if r["source_count"] == count]
                extra = [value for value in supplement if value[0] == count]
                values = ([r["virtual_time_s"] / r["cleared_count"] for r in group]
                          + [value[1] for value in extra])
                ax.text(count, 1.025, f"n={len(values)}",
                        transform=ax.get_xaxis_transform(),
                        ha="center", va="bottom", fontsize=6.5, color="#4A4A4A")
                if values:
                    counts.append(count)
                    means.append(math.fsum(values) / len(values))
                    sizes.append(len(values))
            ax.plot(counts, means, color=color, linestyle="--", linewidth=1,
                    marker="s", markersize=3.7, label="分组均值", zorder=4)
            ax.set(xlim=(9.6, 16.4), ylim=limits, xticks=range(10, 17), yticks=list(ticks),
                   xlabel="场景源数 / 个", ylabel="平均虚拟用时 / (秒/源)")
            ax.spines[["top", "right"]].set_visible(False)
            ax.tick_params(direction="out", length=2.5, width=0.65)
            ax.grid(axis="y", color="#E3E7EB", linewidth=0.5, zorder=0)
            ax.legend(loc="upper right", fontsize=6.8, frameon=False,
                      handlelength=1.6, labelspacing=0.35, borderpad=0.25)
            name = f"q{problem}_source_time"
            output = support / "figures" / f"{name}.pdf"
            metadata = {
                "Title": f"问题{problem}源数与每源平均虚拟用时",
                "Author": "", "CreationDate": None, "ModDate": None,
                "Subject": (f"Historical local synthetic data: data/{source.name}[{key}]; "
                            f"retained={len(rows)} historical cases; excluded_seeds={sorted(excluded)}; "
                            f"supplement={list(supplement)}; y=virtual_time_s/cleared_count; "
                            "mean grouped by source_count; no fitting, intervals or jitter; "
                            f"SHA256={hashlib.sha256(raw).hexdigest()}; "
                            f"Matplotlib {matplotlib.__version__}; font={family}"),
            }
            fig.savefig(output, metadata=metadata, bbox_inches=None)
            if args.png_dir:
                args.png_dir.mkdir(parents=True, exist_ok=True)
                fig.savefig(args.png_dir / f"{name}.png", dpi=400, bbox_inches=None)
            plt.close(fig)
            print(name, "excluded", sorted(excluded), "groups",
                  list(zip(counts, sizes, (round(value, 3) for value in means))))


if __name__ == "__main__":
    main()
