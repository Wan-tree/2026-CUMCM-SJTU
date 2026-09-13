"""绘制论文算法的100组本地成绩；仅使用candidate字段，无筛除或补点。"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import MaxNLocator

from validation.summary import ROOT, compute

BLUE = "#356889"
GOLD = "#946F27"
MM = 1 / 25.4


def chinese_font(path):
    if path:
        font_manager.fontManager.addfont(str(path))
        return font_manager.FontProperties(fname=str(path)).get_name()
    # Optional local TeX font; other platforms use their installed fonts.
    tex_font = Path("/usr/local/texlive/2024/texmf-dist/fonts/truetype/public/arphic-ttf/gbsn00lp.ttf")
    if tex_font.exists():
        return chinese_font(tex_font)
    installed = {f.name for f in font_manager.fontManager.ttflist}
    for name in ("Noto Serif CJK SC", "Source Han Serif SC", "SimSun", "Songti SC", "Microsoft YaHei"):
        if name in installed:
            return name
    raise RuntimeError("需要中文字体；请用 --font 指定宋体或 Noto Serif CJK SC 字体文件")


def axes_style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#E4E7EB", linewidth=0.4)
    ax.set_axisbelow(True)
    ax.tick_params(length=2.5, width=0.6, pad=2)


def save(fig, name, details, png_dir):
    path = ROOT / "figures" / f"{name}.pdf"
    fig.savefig(path, bbox_inches=None, facecolor="white", metadata={
        "Title": name, "Author": "", "Subject": json.dumps(details, ensure_ascii=True)
    })
    if png_dir:
        png_dir.mkdir(parents=True, exist_ok=True)
        fig.savefig(png_dir / f"{name}.png", dpi=400, bbox_inches=None, facecolor="white")
    plt.close(fig)
    return {"file": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), **details}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font", type=Path, help="可选中文字体文件")
    parser.add_argument("--png-dir", type=Path, help="可选预览输出；正式图件只输出PDF")
    args = parser.parse_args(argv)
    summary = compute()  # Fail before plotting if records or fees are inconsistent.
    font = chinese_font(args.font)
    manifest = dict(scope="paper_algorithm_all100_local_not_official", figures=[])
    with mpl.rc_context({
        "font.family": [font, "DejaVu Serif"], "font.size": 8,
        "axes.labelsize": 8.3, "xtick.labelsize": 7.2, "ytick.labelsize": 7.2,
        "legend.fontsize": 6.8, "axes.linewidth": 0.6, "axes.unicode_minus": False,
        "pdf.fonttype": 42, "ps.fonttype": 42, "savefig.transparent": False,
        "figure.facecolor": "white", "axes.facecolor": "white",
    }):
        for problem in (3, 4):
            result = summary[f"q{problem}"]
            document = json.loads((ROOT / result["input_file"]).read_text(encoding="utf-8-sig"))
            rows = document["cases"]
            details = dict(
                problem=problem, input_file=result["input_file"], input_sha256=result["input_sha256"],
                cases=100, exclusions=[], supplementary_values=[],
                size_mm=[78, 57], matplotlib_version=mpl.__version__, font=font,
                source_count_groups=result["source_count_groups"],
                source_field="candidate",
                tested_version_sha256=result["tested_version_sha256"],
            )
            fig, ax = plt.subplots(figsize=(78 * MM, 57 * MM))
            fig.subplots_adjust(left=0.19, right=0.97, bottom=0.21, top=0.86)
            axes_style(ax)
            ns = [r["source_count"] for r in rows]
            ts = [r["candidate"]["time_s"] / r["source_count"] for r in rows]
            ax.scatter(ns, ts, s=13, color=BLUE, alpha=0.60, edgecolors="none", label="本地测试案例", zorder=3)
            groups = sorted(set(ns))
            means = [math.fsum(t for n, t in zip(ns, ts) if n == g) / ns.count(g) for g in groups]
            ax.plot(groups, means, "s--", color=GOLD, markersize=3.5, linewidth=0.9,
                    label="同源数算术均值", zorder=4)
            ax.set_xticks(groups)
            ax.set_xlim(min(groups)-0.4, max(groups)+0.4)
            ax.set_xlabel("场景总源数 / 个", labelpad=3)
            ax.set_ylabel("每源平均虚拟时间 / 秒", labelpad=3)
            ax.yaxis.set_label_coords(-0.18, 0.5)
            ax.yaxis.set_major_locator(MaxNLocator(nbins=5))
            counts = Counter(ns)
            for g in groups:
                ax.text(g, 1.035, f"{counts[g]}", transform=ax.get_xaxis_transform(), ha="center", fontsize=6.7)
            ax.text(-0.19, 1.035, "$n$", transform=ax.transAxes, fontsize=7)
            ax.legend(loc="upper right", frameon=False, handlelength=1.8, labelspacing=0.25)
            manifest["figures"].append(save(fig, f"q{problem}_source_time", {
                **details, "transformation": "all100 candidate time_s/source_count; unweighted arithmetic mean within each source count; raw points; no regression, jitter or CI",
                "group_means_s": dict(zip(groups, means)),
            }, args.png_dir))

    path = ROOT / "results/figure_manifest.json"
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("已绘制2张论文算法的全量100组矢量PDF；无样本筛除或补点。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
