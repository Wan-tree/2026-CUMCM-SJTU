#!/usr/bin/env python3
"""Optional 1 m local refinement around a completed heatmap's best grid point."""
import argparse
import json
import math
from pathlib import Path
import heatmap

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("results",type=Path)
    p.add_argument("--step",type=float,default=1)
    p.add_argument("--window",type=float,default=10)
    p.add_argument("--workers",type=int,default=8)
    args=p.parse_args()
    if args.step<=0 or args.window<=0 or args.workers<1:p.error("Parameters must be positive.")
    summary=json.loads((args.results/"summary.json").read_text())
    base=summary["best_grid_local"]
    config=dict(summary["configuration"])
    config.update(observation_step=.5,circle_directions=32,radius_tolerance=.005,mode="bound")
    center=(base["a_m"],base["b_m"])
    points=[]
    for ia in range(math.floor((center[0]-args.window)/args.step),math.ceil((center[0]+args.window)/args.step)+1):
        for ib in range(max(0,math.floor((center[1]-args.window)/args.step)),math.ceil((center[1]+args.window)/args.step)+1):
            a,b=ia*args.step,ib*args.step
            if heatmap.safe(a,b,math.radians(config["error_deg"])):
                points.append((len(points),a,b))
    out=args.results/f"refinement_{args.step:g}m"
    out.mkdir(exist_ok=True)
    runconfig={"geometry":config,"center":center,"window":args.window,"step":args.step}
    cp=out/"configuration.json"
    if cp.exists() and json.loads(cp.read_text())!=json.loads(json.dumps(runconfig)):
        raise SystemExit("Refinement directory has different settings; choose a different step/window directory.")
    cp.write_text(json.dumps(runconfig,indent=2))
    rows=heatmap.compute(heatmap.build_engine(),config,points,out/"points_positive_b.csv",args.workers)
    best=min(rows,key=lambda z:z["radius_upper_m"])
    th=math.radians(config["bearing"]);a,b=best["a_m"],best["b_m"]
    result={"meaning":"Local refined grid minimum, not a continuous global optimum.","step_m":args.step,
            "window_half_width_m":args.window,"points":len(rows),"best":best,
            "global_symmetric_pair":[[a*math.cos(th)-sg*b*math.sin(th),a*math.sin(th)+sg*b*math.cos(th)] for sg in [-1,1]]}
    (out/"summary.json").write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))

if __name__=="__main__":main()
