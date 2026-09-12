#!/usr/bin/env python3
"""Full-sector omnidirectional reception-safe heatmap. Run --help for options.

Python: configuration, safe mask, parallel jobs, checkpoint CSV, plots.
C++17: convex clipping and whole-polygon two-disk covering upper bounds.
No simulator, Git, network, or contest submission calls are made.
"""
from __future__ import annotations
import argparse
import concurrent.futures as cf
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    raise SystemExit("Install dependencies: python3 -m pip install numpy pillow")

ROOT = Path(__file__).resolve().parent
FIELDS = ["id", "a_m", "b_m", "radius_estimate_m", "radius_upper_m", "worst_angle_local_deg", "angle_splits"]

def safe(a, b, delta):
    """Exact maximum distance over the conservative first sector, for 0<=a<=1500.
    This is the <=1000m sufficient reception criterion, NOT maximal use of R.
    """
    c, h = 1500 * math.cos(delta), 1500 * math.sin(delta)
    return ((a >= 0) & (a <= 1500) &
            (a*a + b*b <= 1e6 + 1e-8) &
            ((a-c)**2 + (np.abs(b)+h)**2 <= 1e6 + 1e-8))

def build_engine():
    exe = ROOT / ("geometry_engine.exe" if os.name == "nt" else "geometry_engine")
    sources = [ROOT/"geometry_engine.cpp", ROOT/"geometry_kernel.hpp"]
    if exe.exists() and exe.stat().st_mtime >= max(p.stat().st_mtime for p in sources):
        return exe
    compiler = os.environ.get("CXX") or shutil.which("clang++") or shutil.which("g++")
    if not compiler:
        raise SystemExit("A C++17 compiler is required. macOS: install Command Line Tools; Windows: use WSL/g++; Linux: g++.")
    subprocess.run([compiler, "-O3", "-std=c++17", str(sources[0]), "-o", str(exe)], check=True)
    return exe

def batch(exe, config, points):
    command = [str(exe), str(config["error_deg"]), str(config["observation_step"]),
               str(config["arc_step"]), str(config["circle_directions"]),
               str(config["radius_tolerance"]), "1" if config["mode"]=="bound" else "0"]
    payload = "".join(f"{i} {a:.12g} {b:.12g}\n" for i,a,b in points)
    completed = subprocess.run(command, input=payload, text=True, capture_output=True, check=True)
    rows = []
    for line in completed.stdout.splitlines():
        values = line.split(",")
        if len(values) != len(FIELDS):
            raise RuntimeError(f"Unexpected engine output: {line}")
        row = dict(zip(FIELDS, map(float, values)))
        row["id"] = int(row["id"])
        if not math.isfinite(row["radius_estimate_m"]):
            raise RuntimeError(f"Non-finite result at {row}")
        if config["mode"]=="bound" and not math.isfinite(row["radius_upper_m"]):
            raise RuntimeError(f"Missing upper bound at {row}")
        rows.append(row)
    if len(rows) != len(points):
        raise RuntimeError("The geometry worker did not return every requested point.")
    return rows

def compute(exe, config, points, checkpoint, workers):
    done = {}
    if checkpoint.exists():
        with checkpoint.open(newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                record = {k:float(row[k]) for k in FIELDS}
                record["id"] = int(record["id"])
                done[record["id"]] = record
    pending = [p for p in points if p[0] not in done]
    print(f"{checkpoint.name}: {len(points):,} unique half-plane points; {len(done):,} cached.", flush=True)
    started = time.monotonic()
    existed = checkpoint.exists()
    with checkpoint.open("a", newline="", encoding="utf-8") as f, cf.ThreadPoolExecutor(max_workers=workers) as pool:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if not existed:
            writer.writeheader()
        chunks = [pending[i:i+12] for i in range(0,len(pending),12)]
        futures = [pool.submit(batch, exe, config, chunk) for chunk in chunks]
        last = 0.
        for future in cf.as_completed(futures):
            for row in future.result():
                done[row["id"]] = row
                writer.writerow(row)
            f.flush()
            elapsed = time.monotonic()-started
            if elapsed-last >= 10 or len(done)==len(points):
                new = len(pending)-(len(points)-len(done))
                rate = new/max(elapsed, .01)
                eta = (len(points)-len(done))/max(rate, .001)
                print(f"  {len(done):,}/{len(points):,}; elapsed {elapsed:.0f}s; ETA {eta:.0f}s",flush=True)
                last = elapsed
    return [done[i] for i,_,_ in points]

def three_measurement_margin(a, b, delta):
    """连续充分判据；不代表最大三次可行域。所有长度单位为米。"""
    a=np.asarray(a);b=np.asarray(b)
    h=1500*math.sin(delta);m=np.maximum(a,1500-a);t=np.abs(b)
    M=np.hypot(m,t+h);A=M*math.sin(delta)
    gamma=np.arctan((t-h)/m)-delta
    alpha=math.pi/6+delta
    with np.errstate(divide="ignore",invalid="ignore",over="ignore"):
        r=np.hypot(h,(A+h*np.cos(gamma))/np.sin(gamma))
        U=np.hypot(A,(3*r*math.sin(delta)+A*math.sin(alpha))/(2*math.cos(alpha)))
        margin=np.minimum.reduce([(1000-M)/1000,(1000-3*r)/1000,(20-U)/20,gamma])
    return np.where((a>=0)&(a<=1500)&(gamma>0)&np.isfinite(margin),margin,-1.)

def three_measurement_boundary(delta, step=1.0):
    """在1米网格上对连续判据的零等值线作线性插值，返回局部(a,b)线段。"""
    aa=np.arange(0,1500+step*.5,step)
    bb=np.arange(-700,700+step*.5,step)
    field=three_measurement_margin(aa[:,None],bb[None,:],delta)
    corners=[field[:-1,:-1],field[:-1,1:],field[1:,1:],field[1:,:-1]]
    case=sum((v>=0).astype(np.uint8)*(1<<i) for i,v in enumerate(corners))
    cells=np.argwhere((case>0)&(case<15))
    segments=[]
    for i,j in cells:
        p=[(aa[i],bb[j]),(aa[i],bb[j+1]),(aa[i+1],bb[j+1]),(aa[i+1],bb[j])]
        v=[float(c[i,j]) for c in corners]
        crossings=[]
        for k in range(4):
            l=(k+1)%4
            if (v[k]>=0)!=(v[l]>=0):
                w=v[k]/(v[k]-v[l])
                crossings.append((p[k][0]+w*(p[l][0]-p[k][0]),p[k][1]+w*(p[l][1]-p[k][1])))
        if len(crossings)==2:
            segments.append((crossings[0],crossings[1]))
        elif len(crossings)==4:
            # Ambiguous marching-square saddle: connect according to center sign.
            center=(aa[i]+step/2,bb[j]+step/2)
            same=(float(three_measurement_margin(*center,delta))>=0)==(v[0]>=0)
            pairs=[(0,1),(2,3)] if same else [(0,3),(1,2)]
            segments.extend((crossings[k],crossings[l]) for k,l in pairs)
    return segments

def font(size, bold=False):
    # Use Chinese-capable fonts; never silently fall back to missing-glyph boxes.
    choices = [
        os.environ.get("CUMCM_PLOT_FONT", ""),
        "/System/Library/Fonts/STHeiti Medium.ttc" if bold else "/System/Library/Fonts/STHeiti Light.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/Supplemental/Songti.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc" if bold else "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc",
        "C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
    ]
    for p in choices:
        if p and Path(p).is_file():
            return ImageFont.truetype(p,size)
    raise RuntimeError("未找到中文字体。请安装思源黑体/Noto Sans CJK，或设置 CUMCM_PLOT_FONT 为中文字体文件路径。")

def palette(t):
    # Sampled viridis anchors: sequential, low=dark purple, high=yellow.
    anchors=np.array([[68,1,84],[72,36,117],[65,68,135],[53,95,141],
                      [42,120,142],[33,145,140],[34,168,132],[68,191,112],
                      [122,209,81],[189,223,38],[253,231,37]],dtype=float)
    p=np.clip(t,0,1)*(len(anchors)-1)
    k=np.minimum(p.astype(int),len(anchors)-2); w=p-k
    return (anchors[k]*(1-w[...,None])+anchors[k+1]*w[...,None]).astype("uint8")

def render(grid, step, delta, bearing, path, title, best_xy, logarithmic):
    width,height=2100,2150
    image=Image.new("RGB",(width,height),"white"); draw=ImageDraw.Draw(image)
    angle=math.radians(bearing); co,si=math.cos(angle),math.sin(angle)
    local=[(a,b) for a in [0,1500] for b in [-700,700]]
    xx=[a*co-b*si for a,b in local]; yy=[a*si+b*co for a,b in local]
    xmin=math.floor((min(xx)-60)/100)*100; xmax=math.ceil((max(xx)+60)/100)*100
    ymin=math.floor((min(yy)-60)/100)*100; ymax=math.ceil((max(yy)+60)/100)*100
    left,top=190,245
    px=min(1450/(xmax-xmin),1570/(ymax-ymin))
    pw=int(round((xmax-xmin)*px)); ph=int(round((ymax-ymin)*px))
    xs=xmin+(np.arange(pw)+.5)*(xmax-xmin)/pw
    ys=ymax-(np.arange(ph)+.5)*(ymax-ymin)/ph
    aa=co*xs[None,:]+si*ys[:,None]; bb=-si*xs[None,:]+co*ys[:,None]
    ia=np.rint(aa/step).astype(int); ib=np.rint(bb/step).astype(int)+int(round(700/step))
    valid=(ia>=0)&(ia<grid.shape[0])&(ib>=0)&(ib<grid.shape[1])
    values=grid[np.clip(ia,0,grid.shape[0]-1),np.clip(ib,0,grid.shape[1]-1)]
    valid &= np.isfinite(values)&safe(aa,bb,delta)
    finite=grid[np.isfinite(grid)]; vmin=float(np.min(finite)); vmax=float(np.max(finite))
    clean=np.where(valid,values,vmin)
    transform=(lambda v:np.log(v)) if logarithmic else (lambda v:v)
    tt=(transform(clean)-transform(vmin))/(transform(vmax)-transform(vmin)+1e-12)
    rgb=palette(tt);rgb[~valid]=255
    image.paste(Image.fromarray(rgb),(left,top));draw=ImageDraw.Draw(image)
    def xy(x,y):return (left+(x-xmin)*px,top+(ymax-y)*px)
    # Orange outline with a white casing; the heatmap data are unchanged.
    outline=[]
    for endpoints in three_measurement_boundary(delta):
        coords=[]
        for a,b in endpoints:
            coords.append(xy(a*co-b*si,a*si+b*co))
        outline.append(coords)
    for coords in outline:
        draw.line(coords,fill="white",width=8)
    for coords in outline:
        draw.line(coords,fill="#e76f00",width=4)
    draw.text((left,50),title,fill="#18212b",font=font(40,True))
    subtitle=f"首次示向角：{bearing:g}°  ｜  误差界：±{math.degrees(delta):g}°  ｜  网格间距：{step:g}米"
    draw.text((left,112),subtitle,fill="#475569",font=font(25))
    draw.text((left,153),"仅保证第二次可接收全向信号；白色表示充分安全区域之外",fill="#475569",font=font(23))
    draw.line((left,211,left+62,211),fill="#e76f00",width=4)
    draw.text((left+80,193),"三次测向保证充分区域（橙色线框，非最大可行域）",fill="#475569",font=font(23))
    draw.rectangle([left,top,left+pw,top+ph],outline="#334155",width=2)
    for x in range(int(math.ceil(xmin/200)*200),int(xmax)+1,200):
        qx,qy=xy(x,ymin);draw.line((qx,qy,qx,qy+10),fill="#334155",width=2)
        label=str(x);box=draw.textbbox((0,0),label,font=font(23))
        draw.text((qx-(box[2]-box[0])/2,qy+18),label,fill="#334155",font=font(23))
    for y in range(int(math.ceil(ymin/200)*200),int(ymax)+1,200):
        qx,qy=xy(xmin,y);draw.line((qx-10,qy,qx,qy),fill="#334155",width=2)
        label=str(y);box=draw.textbbox((0,0),label,font=font(23))
        draw.text((qx-22-(box[2]-box[0]),qy-13),label,fill="#334155",font=font(23))
    draw.text((left+pw/2-48,top+ph+65),"x（米）",fill="#18212b",font=font(28))
    draw.text((left-95,top-52),"y（米）",fill="#18212b",font=font(28))
    # Reference point and first measured direction.
    ox,oy=xy(0,0);ex,ey=xy(250*co,250*si)
    draw.line((ox,oy,ex,ey),fill="#475569",width=4)
    ux,uy=ex-ox,ey-oy;le=math.hypot(ux,uy);ux/=le;uy/=le
    draw.polygon([(ex,ey),(ex-18*ux+7*uy,ey-18*uy-7*ux),(ex-18*ux-7*uy,ey-18*uy+7*ux)],fill="#475569")
    draw.ellipse((ox-6,oy-6,ox+6,oy+6),fill="#18212b")
    draw.text((ox+14,oy-32),"首次测量位置（0，0）",fill="#334155",font=font(21))
    # Mark both reflected grid minima.
    for sign in [-1,1]:
        a,b=best_xy;b*=sign;x,y=a*co-b*si,a*si+b*co;cx,cy=xy(x,y)
        draw.ellipse((cx-9,cy-9,cx+9,cy+9),fill="white",outline="#ef4444",width=4)
    barx=left+pw+90;barw=38;barh=min(ph,1050);bary=top+100
    bar=palette(np.linspace(1,0,barh)[:,None]);bar=np.repeat(bar,barw,axis=1)
    image.paste(Image.fromarray(bar),(barx,bary))
    draw.text((barx-10,bary-80),"半径（米）",fill="#18212b",font=font(25,True))
    draw.text((barx-10,bary-43),"对数色标" if logarithmic else "线性色标",fill="#475569",font=font(22))
    ticks=[vmin]+[v for v in [30,40,50,70,100,150,200,250,300,350,400] if v>vmin*1.04 and v<vmax*.97]+[vmax]
    for v in ticks:
        t=float((transform(v)-transform(vmin))/(transform(vmax)-transform(vmin)))
        py=bary+(1-t)*(barh-1);draw.line((barx+barw,py,barx+barw+9,py),fill="#334155",width=2)
        draw.text((barx+barw+16,py-13),f"{v:.1f}",fill="#334155",font=font(22))
    draw.text((left,top+ph+125),"红圈标记当前网格中最优的一对对称候选点，不代表已证明的全局最优。",fill="#475569",font=font(22))
    draw.text((left,top+ph+163),"橙色线框包含首次测向；需配合自适应第三点，随后至多两次光学清除。",fill="#475569",font=font(22))
    draw.text((left,top+ph+201),"线框边界按1米网格绘制；区域外不表示三次测向必定不可行。",fill="#475569",font=font(22))
    image.save(path,dpi=(200,200))

def replot_saved(result_dir):
    """仅重绘中文图注，不修改计算结果，不重新运行几何求解。"""
    result_dir=Path(result_dir)
    summary=json.loads((result_dir/"summary.json").read_text(encoding="utf-8"))
    config=summary["configuration"];best=summary["best_grid_local"]
    with np.load(result_dir/"heatmap_data.npz") as saved:
        grid=saved["radius"].copy()
    label="第二检测点的最坏二圆覆盖半径（保守数值上界）" if config["mode"]=="bound" else "第二检测点的最坏二圆覆盖半径（数值估计）"
    for scale in ["log","linear"]:
        render(grid,config["grid_step"],math.radians(config["error_deg"]),config["bearing"],
               result_dir/f"heatmap_{scale}.png",label,(best["a_m"],best["b_m"]),scale=="log")
    metadata={"language":"zh-CN","change":"中文图注，并叠加三次测向充分保证区域线框；原热力图数值、计算配置及其源码哈希保持不变。",
              "overlay":{"criterion":"M<=1000, gamma>0, 3*r_bar<=1000, U3<=20","boundary_grid_m":1,"sufficient_not_maximal":True,"third_point":"c ± 2r*n2","count_includes_first_measurement":True},
              "plot_source_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "original_calculation_code_sha256":config.get("code_sha256")}
    (result_dir/"plot_metadata.json").write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"已从原始网格重绘中文图注：{result_dir}")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--grid-step",type=float,default=5,help="Spatial spacing in meters; must divide 100. Default 5; finer 2 or 2.5.")
    parser.add_argument("--bearing",type=float,default=90,help="Degrees counterclockwise from +x.")
    parser.add_argument("--error-deg",type=float,default=1.005,help="1 degree physical bound plus optional rounding guard.")
    parser.add_argument("--observation-step",type=float,default=1)
    parser.add_argument("--arc-step",type=float,default=.1,help="Outer tangent polygon angular spacing, degrees.")
    parser.add_argument("--circle-directions",type=int,default=16)
    parser.add_argument("--radius-tolerance",type=float,default=.05,help="Observation-bin upper bound vs numerical estimate, meters. Not a global optimality gap.")
    parser.add_argument("--mode",choices=["bound","estimate"],default="bound")
    parser.add_argument("--workers",type=int,default=min(8,max(1,(os.cpu_count() or 2)-2)))
    parser.add_argument("--output",type=Path)
    parser.add_argument("--self-test",action="store_true")
    parser.add_argument("--replot",type=Path,metavar="RESULT_DIR",help="从已保存的NPZ/summary重绘中文图注，不重新计算网格。")
    parser.add_argument("--point",type=float,nargs=2,metavar=("LOCAL_A","LOCAL_B"),help="Evaluate one local point instead of a grid.")
    args=parser.parse_args()
    if args.replot:
        replot_saved(args.replot)
        return
    if args.grid_step<=0 or abs(100/args.grid_step-round(100/args.grid_step))>1e-8:
        parser.error("--grid-step must be positive and divide 100 (e.g. 10, 5, 2.5, 2, 1).")
    if not (0<args.error_deg<5) or args.observation_step<=0 or args.arc_step<=0 or args.radius_tolerance<=0 or args.circle_directions<8 or args.workers<1:
        parser.error("Invalid geometry or parallelism parameters.")
    exe=build_engine()
    if args.self_test:
        subprocess.run([str(exe),"--self-test"],check=True)
        dd=math.radians(args.error_deg)
        assert safe(750.,250.,dd) and not safe(0.,0.,dd) and safe(750.,0.,dd)
        for a,b in [(750.,250.),(850.,490.)]:
            assert safe(a,b,dd)==safe(a,-b,dd)
        print("PASS: analytic reception mask and reflection symmetry.")
        return
    config={k:getattr(args,k) for k in ["grid_step","bearing","error_deg","observation_step","arc_step","circle_directions","radius_tolerance","mode"]}
    config["source_max_range_m"]=1500;config["guaranteed_reception_range_m"]=1000
    digest=hashlib.sha256()
    for file in ["heatmap.py","geometry_engine.cpp","geometry_kernel.hpp"]:
        digest.update((ROOT/file).read_bytes())
    config["code_sha256"]=digest.hexdigest()
    if args.point:
        a,b=args.point
        if not safe(a,b,math.radians(args.error_deg)):
            raise SystemExit("Point is outside the selected sufficient reception-safe region.")
        print(json.dumps(batch(exe,config,[(0,a,abs(b))])[0],indent=2))
        return
    out=args.output or ROOT/f"results_{args.grid_step:g}m_{args.mode}"
    out.mkdir(parents=True,exist_ok=True)
    cp=out/"configuration.json"
    if cp.exists() and json.loads(cp.read_text())!=config:
        raise SystemExit("Output directory has a different configuration/code hash. Choose a new --output directory.")
    cp.write_text(json.dumps(config,indent=2),encoding="utf-8")
    step=args.grid_step;na=round(1500/step)+1;nb=round(700/step)+1
    aa=np.arange(na)*step;bb=np.arange(nb)*step
    valid=safe(aa[:,None],bb[None,:],math.radians(args.error_deg))
    points=[(ia*nb+ib,float(aa[ia]),float(bb[ib])) for ia,ib in np.argwhere(valid)]
    started=time.monotonic()
    rows=compute(exe,config,points,out/"checkpoint_positive_b.csv",args.workers)
    key="radius_upper_m" if args.mode=="bound" else "radius_estimate_m"
    grid=np.full((na,2*nb-1),np.nan,dtype=float)
    best=min(rows,key=lambda r:r[key])
    csvpath=out/"heatmap_grid.csv"
    byid={r["id"]:r for r in rows}
    fullfields=["x_m","y_m","a_m","b_m","safe","radius_estimate_m","radius_upper_m"]
    co=math.cos(math.radians(args.bearing));si=math.sin(math.radians(args.bearing))
    with csvpath.open("w",newline="",encoding="utf-8") as f:
        writer=csv.DictWriter(f,fieldnames=fullfields);writer.writeheader()
        for ia,a in enumerate(aa):
            for jb in range(-(nb-1),nb):
                b=jb*step;record=byid.get(ia*nb+abs(jb))
                row={"x_m":a*co-b*si,"y_m":a*si+b*co,"a_m":a,"b_m":b,"safe":int(record is not None),
                     "radius_estimate_m":"","radius_upper_m":""}
                if record is not None:
                    row["radius_estimate_m"]=record["radius_estimate_m"]
                    row["radius_upper_m"]=record["radius_upper_m"] if args.mode=="bound" else ""
                    grid[ia,jb+nb-1]=record[key]
                writer.writerow(row)
    np.savez_compressed(out/"heatmap_data.npz",radius=grid,a_m=aa,b_m=np.arange(-(nb-1),nb)*step)
    label="第二检测点的最坏二圆覆盖半径（保守数值上界）" if args.mode=="bound" else "第二检测点的最坏二圆覆盖半径（数值估计）"
    for scale in ["log","linear"]:
        render(grid,step,math.radians(args.error_deg),args.bearing,out/f"heatmap_{scale}.png",
               label,(best["a_m"],best["b_m"]),scale=="log")
    pair=[]
    for sign in [-1,1]:
        a,b=best["a_m"],sign*best["b_m"];pair.append({"x_m":a*co-b*si,"y_m":a*si+b*co})
    summary={"configuration":config,"unique_computed_points":len(rows),"full_safe_grid_points":int(np.isfinite(grid).sum()),
             "grid_area_estimate_m2":float(np.isfinite(grid).sum()*step**2),"best_grid_local":best,
             "best_grid_global_pair":pair,"min_plotted_radius_m":float(np.nanmin(grid)),
             "max_plotted_radius_m":float(np.nanmax(grid)),"elapsed_this_run_s":time.monotonic()-started,
             "meaning":"Grid minimum, not a proved continuous global optimum. Bound mode encloses continuous observations with numerically constructed whole-region disk covers.",
             "scope":"Omnidirectional source; first full sector only; no third-measurement constraint, target-circle clipping, prior distribution, or simulator run."}
    (out/"summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False,indent=2),flush=True)
    print(f"Saved PNG, CSV, NPZ and summary to {out}",flush=True)

if __name__=="__main__":
    main()
