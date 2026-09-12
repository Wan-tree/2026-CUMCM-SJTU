# Asset Confirmation: existing q3_guarantees geometry/line panels, unchanged visual design.
# User-directed maintenance preserves the original 165 x 76 mm canvas, colors and layout.
"""七站接收覆盖与六轮圆心收缩的确定性图示。

仅生成 q3_guarantees.pdf / .png；不读取第二问结果或运行测试场景。
使用当前策略中的解析递推，并逐项核对正式程序的收缩函数。
"""

import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir())/"cumcm_q3_mpl"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ft2font import FT2Font
from matplotlib.patches import Circle

ROOT = Path(__file__).resolve().parent
OUT = ROOT/"figures"
OUT.mkdir(exist_ok=True)


def find_font():
    """Prefer the same TeX font; then use an installed Chinese font."""
    finder = shutil.which("kpsewhich")
    if finder:
        query = subprocess.run([finder, "gbsn00lp.ttf"], capture_output=True,
                               text=True, encoding="utf-8", errors="replace", timeout=15)
        font = Path(query.stdout.strip())
        if query.returncode == 0 and font.is_file():
            return font, "TeX font lookup"
    for family in ("AR PL SungtiL GB", "Microsoft YaHei", "SimSun",
                   "Noto Serif CJK SC", "Source Han Serif SC", "Noto Sans CJK SC"):
        try:
            font = Path(font_manager.findfont(font_manager.FontProperties(family=family),
                                             fallback_to_default=False))
            if font.is_file():
                return font, "installed Chinese font"
        except ValueError:
            continue
    raise RuntimeError("找不到中文字体；请安装 TeX 的 gbsn00lp.ttf 或常用中文字体。")


def analytic_geometry():
    delta_deg, margin = 1.005, 1e-7
    alpha = 1/(2*math.cos(math.radians(delta_deg)))
    radii = [1500*alpha+margin]
    for _ in range(6):
        radii.append(alpha*min(1500, radii[-1]+margin)+margin)
    assert all(radii[i+1] < radii[i] <= 1000 for i in range(6))
    assert radii[5] > 19.5 and radii[6] < 19.5
    assert (max(radii)-min(radii))/(sum(radii)/len(radii)) > .1
    # Continuous coverage: sixfold symmetry reduces the outer annulus to
    # r in [1000,1800], angle in [-30deg,30deg] about its closest outer station.
    # Squared distance is convex in r and largest at angle magnitude 30deg.
    # The inner disk is covered by the station at the origin.
    worst = max(math.sqrt(r*r+1130**2-2*r*1130*math.cos(math.pi/6))
                for r in (1000., 1800.))
    assert worst < 1000
    return {"delta_deg": delta_deg, "floating_margin_m": margin, "alpha": alpha,
            "radii_m": radii, "station_radius_m": 1130, "receiver_radius_m": 1000,
            "target_radius_m": 1800, "clear_threshold_m": 19.5,
            "outer_annulus_max_distance_m": worst}


def validate_program(geometry):
    sys.path.insert(0, str(ROOT.parent/"第三问程序"))
    import q3_shrink
    assert geometry["delta_deg"] == q3_shrink.DELTA_DEG
    assert geometry["floating_margin_m"] == q3_shrink.FLOAT_MARGIN
    assert geometry["clear_threshold_m"] == q3_shrink.CLEAR_RADIUS
    initial = q3_shrink.circle_from_direction((0, 0), 0)["radius"]
    assert math.isclose(initial, geometry["radii_m"][0], rel_tol=0, abs_tol=1e-12)
    for before, after in zip(geometry["radii_m"], geometry["radii_m"][1:]):
        assert math.isclose(q3_shrink.next_radius(before), after, rel_tol=0, abs_tol=1e-12)
    assert q3_shrink.shrink_steps(initial) == 6


def check_text_glyphs(fig, font_path):
    cmap = FT2Font(str(font_path)).get_charmap()
    text = "".join(item.get_text() for item in fig.findobj(matplotlib.text.Text))
    missing = sorted({ch for ch in text if not ch.isspace() and ord(ch) not in cmap})
    assert not missing, f"字体缺字: {missing}"


def save(fig, name):
    fig.savefig(OUT/f"{name}.pdf", facecolor="white")
    fig.savefig(OUT/f"{name}.png", dpi=300, facecolor="white")
    plt.close(fig)


font_path, font_method = find_font()
font_manager.fontManager.addfont(str(font_path))
FONT = font_manager.FontProperties(fname=str(font_path)).get_name()
STYLE = {"font.family": FONT, "font.size": 8, "axes.labelsize": 8,
         "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans"],
         "axes.titlesize": 9, "xtick.labelsize": 7, "ytick.labelsize": 7,
         "pdf.fonttype": 42, "ps.fonttype": 42, "axes.unicode_minus": False,
         "axes.spines.top": False, "axes.spines.right": False,
         "axes.linewidth": .8, "xtick.direction": "out", "ytick.direction": "out",
         "legend.frameon": False,
         "figure.facecolor": "white", "savefig.facecolor": "white"}
BLUE, ORANGE = "#0072B2", "#D55E00"
geometry = analytic_geometry()
validate_program(geometry)

with plt.rc_context(STYLE):
    fig, axes = plt.subplots(1,2, figsize=(165/25.4, 76/25.4), layout='constrained')
    ax,bx=axes
    stations = [(0.,0.)]+[(1130*math.cos(k*math.pi/3),1130*math.sin(k*math.pi/3)) for k in range(6)]
    for i,(x,y) in enumerate(stations):
        ax.add_patch(Circle((x,y),1000,fill=False,edgecolor=BLUE,alpha=.7,lw=.65))
        ax.plot(x,y,'o',color='black',ms=2.5)
        ax.annotate(str(i),(x,y),xytext=(4,4),textcoords='offset points',fontsize=7)
    ax.add_patch(Circle((0,0),1800,fill=False,edgecolor='black',lw=1.1,linestyle='--'))
    ax.set(xlim=(-2250,2250),ylim=(-2100,2100),aspect='equal',
           xlabel='x / 米',ylabel='y / 米',title='(a) 七站的1000米接收覆盖')
    ax.set_xticks([-1800,0,1800]);ax.set_yticks([-1800,0,1800])
    radii=geometry['radii_m']
    bx.plot(range(7),radii,'o-',c=BLUE,ms=4,lw=1.2,label='圆半径上界')
    bx.axhline(19.5,c=ORANGE,linestyle='--',lw=1,label='清除阈值 19.5米')
    bx.set_yscale('log',base=2)
    bx.set(xlabel='首次发现后的圆心补测次数',ylabel='半径 / 米（对数刻度）',
           title='(b) 圆心收缩的确定性后备',xticks=range(7),ylim=(8,1100))
    bx.set_yticks([12.5,25,50,100,200,400,800],['12.5','25','50','100','200','400','800'])
    bx.legend(loc='upper right',fontsize=7,frameon=False)
    bx.grid(axis='y',lw=.5,color='#DDDDDD')
    fig.canvas.draw()
    check_text_glyphs(fig, font_path)
    save(fig,'q3_guarantees')

(OUT/"provenance.json").write_text(json.dumps({
    "source": "Analytic seven-station coordinates and sector-circle recurrence",
    "program_validation": "third-question q3_shrink.circle_from_direction, next_radius, shrink_steps",
    "outputs": ["q3_guarantees.pdf", "q3_guarantees.png"],
    "output_width_mm": 165, "output_height_mm": 76,
    "formats": ["vector PDF", "300 dpi PNG"],
    "matplotlib": matplotlib.__version__,
    "font": {"family": FONT, "file_name": font_path.name, "lookup": font_method},
    "geometry": geometry,
    "transformations": ["analytic station circles", "six recursive radius updates",
                        "base-2 logarithmic radius axis"],
    "interpretation": "Deterministic geometry only; no simulated or official scores",
    "style": "Preserved existing blue/orange, labels, line styles and canvas",
    "randomness": "none"
}, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print(json.dumps({"output": "q3_guarantees", "geometry": geometry,
                  "font": FONT, "program_check": "passed"}, ensure_ascii=False))
