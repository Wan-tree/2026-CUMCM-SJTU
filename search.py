import math, subprocess, json, concurrent.futures
EXE='/private/tmp/cumcm-second-opt-ZYJvtj/opt'
D=math.radians(1.005)
H=1500*math.sin(D)
def bcap(a): return math.sqrt(1000000-max(a,1500-a)**2)-H
def evaluate(q, mode=1, arc=.1, nang=24, step=.5):
    out=subprocess.check_output([EXE,str(mode),str(q[0]),str(q[1]),str(nang),str(arc),str(step)],text=True)
    return {k:float(v) for k,v in (item.split('=') for item in out.split())}
def boundary(a): return evaluate((a,bcap(a)-.00001))
if __name__=='__main__':
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(boundary,range(600,931,10)))
    print(json.dumps(rows,indent=2),flush=True)
    best=min((x for x in rows if x['cert']),key=lambda x:x['objective'])
    lo,hi=best['a']-10,best['a']+10
    gr=(math.sqrt(5)-1)/2
    c=hi-gr*(hi-lo);e=lo+gr*(hi-lo);fc=boundary(c);fe=boundary(e)
    for _ in range(26):
        if fc['objective']<fe['objective']:
            hi=e;e=c;fe=fc;c=hi-gr*(hi-lo);fc=boundary(c)
        else:
            lo=c;c=e;fc=fe;e=lo+gr*(hi-lo);fe=boundary(e)
    best=boundary((lo+hi)/2)
    print('BOUNDARY_OPT',json.dumps(best),flush=True)
    for frac in [.98,.95,.9,.85,.75,.6]:
        candidates=[(a,bcap(a)*frac) for a in range(600,931,10)]
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            rows=list(pool.map(evaluate,candidates))
        good=[x for x in rows if x['cert']]
        print('INWARD',frac,json.dumps(min(good,key=lambda x:x['objective'])),flush=True)
