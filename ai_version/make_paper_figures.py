# Asset Confirmation: q1-q4 geometry and contraction panels; user main.tex reference, visual adapt.
# Palette: academic-classic baseline; explicit main.tex palette and SimSun override below.
# Figure contract: deterministic geometry; quantitative_grid; vector PDF and 300 dpi PNG.
# Confirmation: exempt because the user specified the reference style and delegated figure selection.
# CUMCM Figure Skill Typography Baseline — COPY VERBATIM, place at TOP of script
import matplotlib as mpl
from matplotlib import font_manager as fm

FIG_SIZE = (7.2, 4.5)  # adjustable; no fixed physical width
BASE_FONT_SIZE = 8
DPI = 300
USE_CHINESE_LABELS = True
ACADEMIC_LATIN_FONTS = ["Arial", "Helvetica", "Liberation Sans"]
CJK_FONT_CANDIDATES = [
    "Microsoft YaHei", "Source Han Sans SC", "Noto Sans CJK SC", "SimHei",
]
_installed_fonts = {font.name for font in fm.fontManager.ttflist}
CJK_FONT = next((font for font in CJK_FONT_CANDIDATES if font in _installed_fonts), None)
FONT_STACK = (
    ([CJK_FONT] if USE_CHINESE_LABELS and CJK_FONT else [])
    + ACADEMIC_LATIN_FONTS
    + [font for font in CJK_FONT_CANDIDATES if font != CJK_FONT]
)

mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": FONT_STACK,
    "axes.unicode_minus": False,
    "font.size": BASE_FONT_SIZE,
    "axes.titlesize": 8,
    "axes.labelsize": 8,
    "xtick.labelsize": 7,
    "ytick.labelsize": 7,
    "legend.fontsize": 8,
    "figure.titlesize": 9,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.linewidth": 0.6,
    "xtick.direction": "out",
    "ytick.direction": "out",
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "legend.frameon": False,
})

# CUMCM Figure Skill Academic Color Palette -- COPY VERBATIM
CATEGORICAL = ["#2166AC", "#B2182B", "#1B7837", "#F1A340", "#762A83", "#666666"]
CATEGORICAL_EXTENDED = [
    "#2166AC", "#B2182B", "#1B7837", "#F1A340", "#762A83", "#666666",
    "#4393C3", "#D6604D", "#5AAE61", "#B35806", "#9970AB", "#999999",
]
DIVERGING   = ["#2166AC", "#F7F7F7", "#B2182B"]
SEQUENTIAL  = ["#F7FBFF", "#6BAED6", "#08306B"]
ACCENT_RED  = "#B2182B"
GREY        = "#999999"
BLACK       = "#222222"


# Optional CUMCM semantic aliases; all map to the inherited Academic palette.
BASELINE    = CATEGORICAL[5]
PROPOSED    = CATEGORICAL[0]
OPTIMAL     = CATEGORICAL[3]
RISK        = ACCENT_RED
UNCERTAINTY = SEQUENTIAL[1]
NEUTRAL     = GREY

# CUMCM Figure Skill Export Baseline — COPY VERBATIM
mpl.rcParams.update({
    "pdf.fonttype": 42,         # TrueType font embedding
    "svg.fonttype": "none",     # editable text in SVG
    "savefig.bbox": "tight",    # trim whitespace
    "savefig.dpi": 300,
})

def save_cumcm_figure(fig, filename):
    """CUMCM export: vector PDF + 300dpi PNG preview."""
    fig.savefig(f"{filename}.pdf", bbox_inches="tight", dpi=300)
    fig.savefig(f"{filename}.png", bbox_inches="tight", dpi=300)

import argparse
import hashlib
import json
import math
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Polygon, Rectangle
from matplotlib.ticker import MaxNLocator

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'figures'
# User-specified visual reference: main.tex / figs. Keep its blue points,
# pale region fills, gold dashed circles and serif Chinese typography.
BLUE, ROSE, GOLD = '#487daf', '#db647d', '#aa8300'
INK, LIGHT = '#292929', '#aab3bd'
mpl.rcParams.update({'font.family': 'serif', 'font.serif': ['SimSun', 'Times New Roman'],
                     'mathtext.fontset': 'stix', 'axes.labelcolor': INK,
                     'xtick.color': INK, 'ytick.color': INK})


def compose_figure(panel_funcs, panel_types, archetype, output_prefix,
                   size=(7.2, 3.0), ncols=2, footer=None):
    """Compact GridSpec composition adapted from the CUMCM compose engine.

    User-prescribed equal panels replace the optional hero layout. Each callback
    draws vector primitives; no rendered panel images are embedded in the PDF.
    """
    assert len(panel_funcs) == len(panel_types) and panel_funcs
    nrows = math.ceil(len(panel_funcs) / ncols)
    fig = plt.figure(figsize=size)
    gs = GridSpec(nrows, ncols, figure=fig, left=.08, right=.985,
                  top=.89, bottom=.16 if footer else .14,
                  wspace=.42, hspace=.56)
    for i, func in enumerate(panel_funcs):
        ax = fig.add_subplot(gs[i // ncols, i % ncols])
        func(ax)
        ax.text(-.12, 1.08, f'({chr(97+i)})', transform=ax.transAxes,
                fontsize=8, va='bottom')
    if footer:
        fig.legend(handles=footer, loc='lower center', bbox_to_anchor=(.5, -.01),
                   ncol=len(footer), columnspacing=1.5, handlelength=1.8, fontsize=8)
    save_cumcm_figure(fig, output_prefix)
    plt.close(fig)


def axes_xy(ax, equal=True):
    ax.set_xlabel('x / 米')
    ax.set_ylabel('y / 米')
    if equal:
        ax.set_aspect('equal', adjustable='box')
    ax.xaxis.set_major_locator(MaxNLocator(nbins=4))
    ax.yaxis.set_major_locator(MaxNLocator(nbins=4))


def line_legend(color, text, marker=None, ls='-'):
    return Line2D([], [], color=color, marker=marker, linestyle=ls,
                  markersize=4, linewidth=1, label=text)


def json_read(name):
    return json.loads((ROOT/name).read_text(encoding='utf-8'))


def q1(data):
    keys = ['orthogonal', 'equilateral', 'extra_observation']
    names = ['两次正交观测', '三次三角形观测', '增加一次纵向观测']
    panels = []
    for key, name in zip(keys, names):
        obs = np.asarray(data['observations'][key])
        g = np.array([0., 0.]) if key == 'orthogonal' else np.array([0., 6*math.sqrt(3)])
        def layout(ax, obs=obs, g=g, name=name):
            axes_xy(ax)
            for i, p in enumerate(obs[:, :2]):
                ax.plot([p[0], g[0]], [p[1], g[1]], ':', color=LIGHT, lw=.8)
                ax.annotate(f'$S_{i+1}$', p, xytext=(4, 4), textcoords='offset points', fontsize=7)
            ax.scatter(*obs[:, :2].T, s=20, color=BLUE, zorder=3)
            ax.scatter(*g, marker='*', s=65, color=INK, zorder=4)
            lo = np.min(np.vstack([obs[:, :2], g]), axis=0)
            hi = np.max(np.vstack([obs[:, :2], g]), axis=0)
            center=(lo+hi)/2; span=max(hi-lo)*1.32
            ax.set_xlim(center[0]-span/2, center[0]+span/2)
            ax.set_ylim(center[1]-span/2, center[1]+span/2)
            ax.set_title(name, pad=9)
        panels.append(layout)
    for key in keys:
        r = data['results'][key]
        v = np.asarray(r['vertices']); center = np.asarray(r['center'])
        g = np.array([0., 0.]) if key == 'orthogonal' else np.array([0., 6*math.sqrt(3)])
        # Verify drawn diameter, circle and labels against the saved geometry.
        diam=max(np.linalg.norm(a-b) for a in v for b in v)
        assert abs(diam-r['diameter']) < 1e-9
        assert abs(max(np.linalg.norm(v-center, axis=1))-r['radius_needed']) < 1e-9
        def region(ax, r=r, v=v, center=center, g=g):
            axes_xy(ax)
            color=BLUE if r['covered'] else ROSE
            ax.add_patch(Polygon(v, closed=True, facecolor=color, alpha=.15, edgecolor='none'))
            vv=np.vstack([v,v[0]])
            ax.plot(*vv.T, color=color, lw=1.2, marker='o', ms=3)
            ax.add_patch(Circle(center, r['radius'], fill=False, edgecolor=GOLD, ls='--', lw=1.1))
            ax.scatter(*g, marker='*', s=65, color=INK, zorder=4)
            ax.scatter(*center, marker='+', s=35, color=GOLD, zorder=4)
            endpoints=np.asarray(r['endpoints'])
            ax.plot(*endpoints.T, ':', lw=.8, color=LIGHT)
            extent=np.vstack([v, center-r['radius'], center+r['radius']])
            lo=extent.min(axis=0);hi=extent.max(axis=0);c=(lo+hi)/2;span=max(hi-lo)*1.2
            ax.set_xlim(c[0]-span/2,c[0]+span/2);ax.set_ylim(c[1]-span/2,c[1]+span/2)
            state='覆盖成立' if r['covered'] else '覆盖失败'
            ax.set_title(f'{state}，D = {r["diameter"]:.2f}米', pad=9)
        panels.append(region)
    legend=[line_legend(BLUE,'检测点','o','None'), line_legend(ROSE,'定位区域'),
            line_legend(GOLD,'直径圆',ls='--'),line_legend(INK,'真实源','*','None'),
            line_legend(GOLD,'圆心','+','None')]
    compose_figure(panels, ['scatter']*6, 'quantitative_grid', OUT/'q1_geometry',
                   size=(7.2,5.5),ncols=3,footer=legend)


def q2(data):
    delta=math.radians(1); q=np.array([840.,550.])
    phi=np.linspace(-math.pi,math.pi,1801)
    centers=np.array([[rho*math.cos(delta), sign*rho*math.sin(delta)]
                      for rho in [5,1000] for sign in [-1,1]])
    # Radial boundary of the intersection from an interior point.
    origin=np.array([500.,0.]); unit=np.column_stack([np.cos(phi),np.sin(phi)])
    limits=[]
    for c in centers:
        diff=origin-c; b=unit@diff
        limits.append(-b+np.sqrt(b*b+1000**2-np.dot(diff,diff)))
    radius=np.min(limits,axis=0);boundary=origin+radius[:,None]*unit
    assert np.max(np.linalg.norm(boundary[:,None,:]-centers[None,:,:],axis=2))<=1000+1e-8
    assert max(np.linalg.norm(q-c) for c in centers)<1000
    def safe(ax):
        axes_xy(ax)
        for c in centers:
            ax.add_patch(Circle(c,1000,fill=False,color=LIGHT,lw=.7,ls=':'))
        ax.fill(*boundary.T,color=BLUE,alpha=.16)
        ax.plot(*boundary.T,color=BLUE,lw=1.1)
        arc=np.linspace(-delta,delta,81)
        source_sector=np.vstack([np.column_stack([1500*np.cos(arc),1500*np.sin(arc)]),
                                 np.column_stack([5*np.cos(arc[::-1]),5*np.sin(arc[::-1])])])
        ax.add_patch(Polygon(source_sector,closed=True,facecolor=ROSE,edgecolor=ROSE,alpha=.45,lw=.8))
        ax.scatter(0,0,s=24,color=BLUE,zorder=4)
        ax.annotate('$S$',(0,0),xytext=(-12,10),textcoords='offset points')
        ax.scatter(*q,s=34,color=GOLD,zorder=5)
        ax.scatter(q[0],-q[1],s=28,facecolor='white',edgecolor=GOLD,zorder=5)
        ax.annotate('(840, 550)',q,xytext=(-65,13),textcoords='offset points',fontsize=8)
        ax.text(260,-250,'保证接收域',color=BLUE,fontsize=9)
        ax.annotate('首次定位区域',(1300,0),xytext=(1020,350),
                    arrowprops={'arrowstyle':'-','color':LIGHT,'lw':.8},fontsize=8)
        ax.set_xlim(-160,1700);ax.set_ylim(-960,960)
        ax.set_title('四圆约束与第二检测点',pad=9)
    worked=data['worked_update'];poly=np.asarray(worked['polygon_vertices_m'])
    assert len(poly)==4 and worked['source_containment_verified']
    assert abs(max(np.linalg.norm(a-b) for a in poly for b in poly)-worked['diameter_upper_m'])<1e-9
    def posterior(ax):
        axes_xy(ax)
        xs=np.linspace(1160,1260,101)
        ax.fill_between(xs,-xs*math.tan(delta),xs*math.tan(delta),color=LIGHT,alpha=.15)
        ax.plot(xs,xs*math.tan(delta),':',color=LIGHT,lw=.8)
        ax.plot(xs,-xs*math.tan(delta),':',color=LIGHT,lw=.8)
        ax.fill(*poly.T,color=ROSE,alpha=.18)
        pp=np.vstack([poly,poly[0]]);ax.plot(*pp.T,color=ROSE,marker='o',ms=3,lw=1.2)
        a,b=max(((a,b) for a in poly for b in poly),key=lambda ab:np.linalg.norm(ab[0]-ab[1]))
        ax.plot([a[0],b[0]],[a[1],b[1]],'--',color=GOLD,lw=1.1)
        ax.scatter(*worked['source_m'],marker='*',s=65,color=INK,zorder=5)
        ax.annotate('真实源',(1200,0),xytext=(-36,-18),textcoords='offset points',fontsize=8)
        ax.text(1208,35,'D = 71.0049米',ha='center',fontsize=9)
        ax.set_xlim(1168,1260);ax.set_ylim(-46,46)
        ax.set_title('一次有效反馈后的定位区域（放大）',pad=9)
    compose_figure([safe,posterior],['scatter']*2,'quantitative_grid',OUT/'q2_geometry',size=(7.2,3.25))


def q3():
    delta=math.radians(1.005);alpha=1/(2*math.cos(delta));margin=1e-7
    radii=[1500*alpha+margin]
    for _ in range(6): radii.append(alpha*min(1500,radii[-1]+margin)+margin)
    assert radii[5]>19.5 and radii[6]<19.5
    assert (max(radii)-min(radii))/np.mean(radii)>.1
    stations=np.array([[0.,0.]]+[[1130*math.cos(k*math.pi/3),1130*math.sin(k*math.pi/3)] for k in range(6)])
    def cover(ax):
        axes_xy(ax)
        for s in stations: ax.add_patch(Circle(s,1000,fill=False,color=BLUE,alpha=.5,lw=.8))
        ax.add_patch(Circle((0,0),1800,fill=False,color=INK,lw=1.2,ls='--'))
        for ang in np.arange(6)*math.pi/3+math.pi/6:
            # Voronoi boundary between adjacent peripheral sites, outside center cell.
            low=1130/(2*math.cos(math.pi/6))
            ax.plot([low*math.cos(ang),1800*math.cos(ang)],
                    [low*math.sin(ang),1800*math.sin(ang)],':',color=LIGHT,lw=.7)
        verts=np.array([[1130/(2*math.cos(math.pi/6))*math.cos(t),
                         1130/(2*math.cos(math.pi/6))*math.sin(t)]
                        for t in np.arange(7)*math.pi/3+math.pi/6])
        ax.plot(*verts.T,':',color=LIGHT,lw=.7)
        ax.scatter(*stations.T,s=20,color=BLUE,zorder=4)
        ax.plot([0,1130],[0,0],color=GOLD,lw=1.1)
        ax.text(570,110,'1130米',ha='center',color=GOLD)
        ax.set_xlim(-2250,2250);ax.set_ylim(-2250,2250)
        ax.set_title('七站接收圆与责任区',pad=9)
    def shrink(ax):
        ax.plot(range(7),radii,'o-',color=BLUE,ms=4,lw=1.2)
        ax.axhline(19.5,color=GOLD,ls='--',lw=1.1)
        ax.set_yscale('log',base=2)
        ticks=[12.5,25,50,100,200,400,800]
        ax.set_yticks(ticks,labels=[str(t) for t in ticks])
        ax.set_ylim(9,1100);ax.set_xlim(-.3,6.5)
        ax.set_xticks(range(7));ax.set_xlabel('圆心补测次数');ax.set_ylabel('包围圆半径 / 米（对数刻度）')
        ax.annotate('750.12',(0,radii[0]),xytext=(8,6),textcoords='offset points')
        ax.annotate('11.7314',(6,radii[6]),xytext=(-61,6),textcoords='offset points')
        ax.text(.3,22,'清除阈值 19.5米',color=GOLD)
        ax.set_title('圆心补测的半径递推',pad=9)
    compose_figure([cover,shrink],['scatter','line'],'quantitative_grid',OUT/'q3_geometry',size=(7.2,3.2))


def q4(data):
    stations=np.asarray(data['station_coordinates_m']);assert stations.shape==(21,2)
    de=math.radians(data['probe_pair']['delta_deg'])
    beta=max(math.hypot(.5,.08),math.hypot(math.cos(de)-.5,math.sin(de)+.08))
    assert abs(beta-data['probe_pair']['beta'])<1e-12
    def layout(ax):
        axes_xy(ax)
        ax.add_patch(Circle((0,0),1800,fill=False,color=INK,lw=1.1,ls='--'))
        for s in stations: ax.add_patch(Circle(s,1000,fill=False,color=BLUE,alpha=.15,lw=.55))
        ax.scatter(*stations.T,s=15,color=BLUE,zorder=3)
        ax.scatter(0,0,s=24,color=GOLD,zorder=4)
        ax.set_xlim(-2900,2900);ax.set_ylim(-2900,2900)
        ax.set_title('21站布局',pad=9)
    def feedback(qx,positive):
        def draw(ax):
            axes_xy(ax,False)
            # Both examples face west; vertical dashed line is the emitting half-plane boundary.
            ax.add_patch(Rectangle((-50,-200),qx+50,400,facecolor=BLUE,alpha=.06))
            ax.axvline(qx,color=INK,ls='--',lw=.8)
            p=np.array([750.,-120.]);p2=np.array([750.,120.]);g=np.array([qx,0.])
            xs=np.array([0.,1500.]);ax.fill_between(xs,-xs*math.tan(de),xs*math.tan(de),color=ROSE,alpha=.22)
            ax.plot([0,750],[0,-120],color=BLUE,lw=1)
            if not positive: ax.plot([750,750],[-120,120],color=BLUE,lw=1)
            ax.scatter(0,0,color=BLUE,s=22,zorder=5)
            ax.annotate('$A$',(0,0),xytext=(-1,10),textcoords='offset points')
            ax.scatter(*g,color=INK,marker='*',s=60,zorder=5)
            ax.annotate(f'q=({qx}, 0)',g,xytext=(.54,.65),textcoords='axes fraction',
                        fontsize=7,ha='center',bbox={'facecolor':'white','edgecolor':'none','pad':1},
                        arrowprops={'arrowstyle':'-','color':LIGHT,'lw':.6})
            ax.scatter(*p,color=GOLD,s=23,zorder=5)
            ax.scatter(*p2,facecolor=GOLD if not positive else 'white',edgecolor=GOLD,s=23,zorder=5)
            ax.annotate('$P_-$',p,xytext=(5,-7),textcoords='offset points')
            ax.annotate('$P_+$',p2,xytext=(5,2),textcoords='offset points')
            ax.annotate('',xy=(qx-160,90),xytext=(qx-10,90),arrowprops={'arrowstyle':'->','color':BLUE,'lw':1})
            ax.set_xlim(-80,1570);ax.set_ylim(-210,210)
            ax.set_xticks([0,750,1500]);ax.set_yticks([-120,0,120])
            ax.set_title('首测正反馈' if positive else '两个测点均为负反馈',pad=9)
            ax.text(.04,.03,'d\u2032 = \u03b2d = 763.9113米' if positive else 'd\u2032 = \u03b1d = 750.1154米',
                    transform=ax.transAxes,fontsize=7,
                    bbox={'facecolor':'white','edgecolor':'none','pad':1})
        return draw
    compose_figure([layout,feedback(1200,True),feedback(300,False)],['scatter']*3,
                   'quantitative_grid',OUT/'q4_geometry',size=(7.2,2.55),ncols=3)


def main():
    OUT.mkdir(exist_ok=True)
    q1data=json_read('question1.json');q2data=json_read('question2_results.json');q4data=json_read('q4_geometry_results.json')
    q1(q1data);q2(q2data);q3();q4(q4data)
    names=['q1_geometry','q2_geometry','q3_geometry','q4_geometry']
    source_names=['question1.json','question2_results.json','q3_results.json','q4_geometry_results.json']
    sources={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in source_names}
    info={'scope':'Deterministic geometry from saved model calculations, no random sampling',
          'style_reference':'main.tex and figs: blue stations, pale regions, gold dashed circles, white background',
          'source_sha256':sources,'outputs':[n+ext for n in names for ext in ['.pdf','.png']],
          'format':'vector PDF and 300 dpi PNG','q1_cases':list(q1data['observations']),
          'q2_second_point_m':[840,550],'q4_station_count':21,
          'q4_feedback_panels':'x/y scales differ to show the narrow sector and probe offset; axes carry actual meters',
          'confirmation':'免确认（用户明确指定main.tex图形风格并授权合理配图）'}
    (OUT/'paper_figures.json').write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(info,ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
