import math, itertools, json

delta=math.radians(1)
def clip(p,n,b):
    if not p: return []
    out=[]
    for a,c in zip(p,p[1:]+p[:1]):
        va=sum(x*y for x,y in zip(n,a))-b
        vc=sum(x*y for x,y in zip(n,c))-b
        if va<=1e-10: out.append(a)
        if (va<0<vc) or (vc<0<va):
            t=va/(va-vc)
            out.append(tuple(x+t*(y-x) for x,y in zip(a,c)))
    return out
def wedge(p,q,theta,d=delta):
    for n in [(math.sin(theta-d),-math.cos(theta-d)),(-math.sin(theta+d),math.cos(theta+d))]:
        p=clip(p,n,sum(x*y for x,y in zip(n,q)))
    return p
def mec(p):
    cs=list(p)+[((a[0]+b[0])/2,(a[1]+b[1])/2) for a,b in itertools.combinations(p,2)]
    for a,b,c in itertools.combinations(p,3):
        ux,uy=b[0]-a[0],b[1]-a[1]; vx,vy=c[0]-a[0],c[1]-a[1]
        det=2*(ux*vy-uy*vx)
        if abs(det)<1e-9: continue
        U=ux*ux+uy*uy; V=vx*vx+vy*vy
        cs.append((a[0]+(U*vy-V*uy)/det,a[1]+(ux*V-vx*U)/det))
    return min((max(math.dist(c,pv) for pv in p),c) for c in cs)
def rectcover(p):
    axes=[math.radians(i*5) for i in range(36)]
    axes += [math.atan2(b[1]-a[1],b[0]-a[0]) for a,b in zip(p,p[1:]+p[:1]) if math.dist(a,b)>1e-8]
    best=None
    for t in axes:
        u=(math.cos(t),math.sin(t)); v=(-u[1],u[0])
        xs=[sum(a*b for a,b in zip(x,u)) for x in p]; ys=[sum(a*b for a,b in zip(x,v)) for x in p]
        L=max(xs)-min(xs); W=max(ys)-min(ys)
        value=min(math.hypot(L/4,W/2),math.hypot(L/2,W/4))
        row=(value,max(L,W),min(L,W))
        if best is None or row<best: best=row
    return best
def initial():
    # Tangential polygon of first 1500 m receiving disk; contains the true disk.
    p=[(-1600,-1600),(1600,-1600),(1600,1600),(-1600,1600)]
    for i in range(360):
        t=2*math.pi*i/360
        p=clip(p,(math.cos(t),math.sin(t)),1500)
    p=clip(p,(0,1),1500*math.sin(delta))
    p=clip(p,(0,-1),1500*math.sin(delta))
    return wedge(p,(0,0),0)
def third_certificate(p,q,step_deg=0.5):
    # Every observation in each closed bin is enclosed by the widened wedge.
    mid=(sum(x for x,y in p)/len(p),sum(y for x,y in p)/len(p))
    ref=math.atan2(mid[1]-q[1],mid[0]-q[0])
    def unwrap(t): return ref+(t-ref+math.pi)%(2*math.pi)-math.pi
    aa=[unwrap(math.atan2(y-q[1],x-q[0])) for x,y in p]
    lo=min(aa)-delta; hi=max(aa)+delta
    N=math.ceil((hi-lo)/math.radians(step_deg)); step=(hi-lo)/N
    worst=0
    for i in range(N):
        t=lo+(i+.5)*step
        pp=wedge(p,q,t,delta+step/2)
        if pp: worst=max(worst,rectcover(pp)[0])
    return worst,N

p0=initial(); s2=(750,250); rows=[]
for x in [300,750,1000,1200,1450]:
    theta=math.atan2(-250,x-750)
    p=wedge(p0,s2,theta)
    R,c=mec(p)
    A=max(math.dist(s2,z) for z in p)*math.sin(delta)
    n=(-math.sin(theta),math.cos(theta))
    qq=[(c[0]+s*2*R*n[0],c[1]+s*2*R*n[1]) for s in [-1,1]]
    q=min(qq,key=lambda z: math.dist(s2,z))
    upper3,N=third_certificate(p,q)
    rows.append(dict(source=[x,0],R2=R,strip_halfwidth=A,diameter=max(math.dist(a,b) for a in p for b in p),rectangle=rectcover(p),third=q,max_third_distance=max(math.dist(q,z) for z in p),third_two_circle_cert_upper=upper3,angle_bins=N))
print(json.dumps(rows,indent=2))
for deg in [1,1.005]:
    d=math.radians(deg); alpha=math.asin(.5)+d
    C=(750*math.sin(d)+15*math.sin(alpha))/math.cos(alpha)
    print('theorem',deg,'long side',2*C,'cover radius',math.hypot(C/2,15))
