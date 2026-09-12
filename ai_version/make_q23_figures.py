"""Publication figures from analytic geometry and saved offline results.
No smoothing, hidden runs or simulated official performance. Outputs 165 mm wide.
"""
import json
import math
import os
from pathlib import Path

os.environ.setdefault('MPLCONFIGDIR', '/private/tmp/cumcm_q23_mpl')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Circle, Polygon
import numpy as np

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'figures'
OUT.mkdir(exist_ok=True)
font_manager.fontManager.addfont('/usr/local/texlive/2024/texmf-dist/fonts/truetype/public/arphic-ttf/gbsn00lp.ttf')
FONT = font_manager.FontProperties(fname='/usr/local/texlive/2024/texmf-dist/fonts/truetype/public/arphic-ttf/gbsn00lp.ttf').get_name()
data = json.loads((ROOT/'question2_results.json').read_text())
STYLE = {'font.family': FONT, 'font.size': 8, 'axes.labelsize': 8,
         'axes.titlesize': 9, 'xtick.labelsize': 7, 'ytick.labelsize': 7,
         'pdf.fonttype': 42, 'ps.fonttype': 42, 'axes.unicode_minus': False,
         'axes.spines.top': False, 'axes.spines.right': False,
         'figure.facecolor': 'white', 'savefig.facecolor': 'white'}
BLUE, ORANGE = '#0072B2', '#D55E00'


def save(fig, name):
    fig.savefig(OUT/f'{name}.pdf', facecolor='white')
    fig.savefig(OUT/f'{name}.png', dpi=300, facecolor='white')
    plt.close(fig)


with plt.rc_context(STYLE):
    fig, axes = plt.subplots(1, 2, figsize=(165/25.4, 82/25.4), layout='constrained',
                             gridspec_kw={'width_ratios':[1.12, 1]})
    ax, bx = axes
    delta = math.radians(1)
    a = np.linspace(-90, 2130, 760)
    b = np.linspace(-1070, 1070, 730)
    aa, bb = np.meshgrid(a, b)

    def disk(offset):
        return ((aa-offset*math.cos(delta))**2
                + (np.abs(bb)+offset*math.sin(delta))**2)-1000**2

    two, near = disk(1000), disk(5)
    uniform = np.maximum(aa**2+bb**2-1000**2, disk(1500))
    exact = np.maximum(near, two)
    ax.contourf(a, b, exact, levels=[-1e9, 0], colors=['#DBEAF3'])
    ax.contour(a, b, exact, levels=[0], colors=[BLUE], linewidths=1.1)
    ax.contour(a, b, two, levels=[0], colors=[BLUE], linewidths=1,
               linestyles=[(0, (5, 2, 1, 2))])
    ax.contour(a, b, uniform, levels=[0], colors=['#7F7F7F'], linewidths=.9,
               linestyles=[(0, (4, 2))])
    along = aa*math.cos(delta)-np.abs(bb)*math.sin(delta)
    disc = along**2-(aa**2+bb**2)+1000**2
    reach = np.where((disc >= 0) & (two <= 0), along-np.sqrt(np.maximum(disc, 0)), np.nan)
    lines = ax.contour(a, b, reach, levels=[25, 100, 300, 600], colors=['#7F7F7F'],
                       linewidths=.55, linestyles=[(0, (1, 2))])
    ax.clabel(lines, fmt='%d', fontsize=6, inline_spacing=2)
    angles = np.linspace(-delta, delta, 60)
    poly = [(0, 0)]+list(zip(1500*np.cos(angles), 1500*np.sin(angles)))
    ax.add_patch(Polygon(poly, facecolor='#F5D8CA', edgecolor=ORANGE, linewidth=.8))
    ax.plot([0, 1500], [0, 0], '--', color=ORANGE, lw=.7)
    guaranteed, best = data['guaranteed'], data['best']
    ax.scatter([0, 750], [0, 250], marker='o', s=16, c='black', zorder=5)
    ax.scatter([guaranteed['a_m']], [guaranteed['b_m']], marker='*', s=80, c=BLUE,
               zorder=6, label='保证接收域较优点')
    ax.scatter([best['a_m']], [best['b_m']], marker='D', s=26, c=ORANGE, zorder=6,
               label='扩展域较优点')
    ax.annotate('首次检测点', (0, 0), (-70, -235), fontsize=7)
    ax.annotate('基线 (750,250)', (750, 250), (300, 305), fontsize=7,
                arrowprops={'arrowstyle': '-', 'lw': .5})
    ax.annotate(f"({guaranteed['a_m']},{guaranteed['b_m']})", (guaranteed['a_m'],
                guaranteed['b_m']), (600, 655), fontsize=7,
                arrowprops={'arrowstyle': '-', 'lw': .5})
    ax.annotate(f"({best['a_m']},{best['b_m']})", (best['a_m'], best['b_m']),
                (1170, 690), fontsize=7, arrowprops={'arrowstyle': '-', 'lw': .5})
    ax.annotate('统一1000米域', (765, -640), (655, -800), fontsize=7,
                color='#5A5A5A', arrowprops={'arrowstyle': '-', 'lw': .5,
                                             'color': '#5A5A5A'})
    ax.text(295, -530, '精确保证接收域', color='#004C78', fontsize=7.5)
    ax.text(1615, -150, '两圆域', color='#004C78', fontsize=7.5)
    ax.text(-70, 985, '虚点线：无信号可达半径 / 米', color='#5A5A5A', fontsize=6.5)
    ax.set(xlim=(-90, 2130), ylim=(-1070, 1070), xlabel='沿示向位移 a / 米',
           ylabel='侧向位移 b / 米', title='(a) 候选域层次与选点', aspect='equal')
    ax.set_xticks([0, 500, 1000, 1500, 2000])
    ax.set_yticks([-1000, -500, 0, 500, 1000])
    ax.legend(loc='lower right', fontsize=6.5, frameon=False, handletextpad=.2)
    rows = data['comparisons']
    for i, row in enumerate(rows):
        empty = row['no_signal_upper_m'] <= 0
        bx.plot(row['direction_upper_m'], i if empty else i-.13, 'o', color=BLUE,
                ms=4.5, zorder=4)
        if not empty:
            bx.plot(row['no_signal_upper_m'], i+.13, 's', color=ORANGE, ms=4, zorder=4)
        bx.text(row['objective_upper_m']*1.09, i, f"{row['objective_upper_m']:.2f}",
                va='center', fontsize=7)
    bx.plot([], [], 'o', color=BLUE, ms=4.5, label='示向度分支上界')
    bx.plot([], [], 's', color=ORANGE, ms=4, label='无信号分支上界')
    bx.set_yticks(range(len(rows)), [f"({r['a_m']},{r['b_m']})" for r in rows])
    bx.set_xscale('log')
    bx.set(xlim=(80, 1600), ylim=(-.6, len(rows)-.4),
           xlabel='最坏后验直径上界 / 米（对数刻度）', title='(b) 候选点的分支上界比较')
    bx.set_xticks([100, 200, 400, 800], ['100', '200', '400', '800'])
    bx.invert_yaxis()
    bx.legend(loc='lower right', fontsize=6.5, frameon=False)
    bx.grid(axis='x', color='#DDDDDD', linewidth=.5)
    bx.set_axisbelow(True)
    save(fig, 'q2_design')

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
    radii=data['q3_fallback_radii_m']
    bx.plot(range(7),radii,'o-',c=BLUE,ms=4,lw=1.2,label='圆半径上界')
    bx.axhline(19.5,c=ORANGE,linestyle='--',lw=1,label='清除阈值 19.5米')
    bx.set_yscale('log',base=2)
    bx.set(xlabel='首次发现后的圆心补测次数',ylabel='半径 / 米（对数刻度）',
           title='(b) 圆心收缩的确定性后备',xticks=range(7),ylim=(8,1100))
    bx.set_yticks([12.5,25,50,100,200,400,800],['12.5','25','50','100','200','400','800'])
    bx.legend(loc='upper right',fontsize=7,frameon=False)
    bx.grid(axis='y',lw=.5,color='#DDDDDD')
    save(fig,'q3_guarantees')

(OUT/'provenance.json').write_text(json.dumps(dict(
    source='ai_version/question2_results.json and analytic station coordinates',
    output_width_mm=165, formats=['vector PDF','300 dpi PNG'],
    matplotlib=matplotlib.__version__, transformations=[
        'analytic contours of the four domain definitions',
        'analytic no_signal reach contours inside the two-disk domain',
        'saved candidate values without smoothing',
        'base-10 logarithmic diameter axis', 'base-2 logarithmic radius axis'],
    interpretation='Offline geometry and proof illustrations; no official simulator outcomes',
    style='scientific-visualization skill; blue/orange plus markers and dash styles'),
    ensure_ascii=False,indent=2)+'\n')
print('Created q2_design and q3_guarantees figures.')
