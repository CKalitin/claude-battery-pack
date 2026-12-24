"""How fast the burst's extra heat leaves the fuse and strap, and what a budget that recovers at that rate would allow. Run: python recover.py"""
from net import *
from concurrent.futures import ProcessPoolExecutor
IC=175.; IB=300.; BMAX=(IB**2-IC**2)*30
def idx(s): f=[i for i,x in enumerate(s.n) if x['name']=='fuse_top'][0]; e=s.fuse; st=[i for i,x in enumerate(s.n) if x['name'].startswith('strap')]; return f,e,st
def hot(Ta,Tr,**k): s,T=case(Ta,Tr,Tr,IC,0,**k); return s,T.copy()
def trace(s,T,I,n,Ta,Tr):
    f,e,st=idx(s); o=[]
    for _ in range(n): T=s.run(T,max(I,1e-6),1,Ta,Tr,0,dt=1.); o.append((T[f],max(T[st]),T[e]))
    return np.array(o)
def cool(a):
    Ta,Tr,I=a; s,T0=hot(Ta,Tr); f,e,st=idx(s); base=np.array([T0[f],max(T0[st]),T0[e]])
    T=s.run(T0.copy(),IB,30,Ta,Tr,0,dt=1.); pk=np.array([T[f],max(T[st]),T[e]]); rise=pk-base
    y=trace(s,T,I,1500,Ta,Tr); x=y-base; ref=trace(s,T0.copy(),I,1500,Ta,Tr)   # against steady 175; against the same load without the burst
    t=lambda z,j,fr:next((k+1 for k in range(len(z)) if z[k,j]<=fr*rise[j]),None)
    return Tr,I,rise,[[t(x,j,q) for q in (.5,.25,.1)] for j in range(3)],[[t(y-ref,j,q) for q in (.5,.25,.1)] for j in range(3)],(y-ref)/rise
def pattern(a):
    """policy: 'ic2' = today's (I^2-ic^2 both ways); tau = budget also decays as exp(-t/tau), nothing gained below ic. Driver: 300 A until the budget is gone, then Ilow until it has fallen to x of full"""
    pol,x,lo,Ta,Tr,H=a; s,T=hot(Ta,Tr); f,e,st=idx(s); b=0.; on=True; pk=np.zeros(3); sq=0; n=0; q=0
    for _ in range(H):
        I=IB if on else lo; T=s.run(T,max(I,1e-6),1,Ta,Tr,0,dt=1.); pk=np.maximum(pk,[T[f],max(T[st]),T[e]]); sq+=I*I; q+=I/3600
        if pol=='ic2': b=max(0,b+I*I-IC*IC)
        else: b=max(0,b*np.exp(-1/pol)+max(0,I*I-IC*IC))
        if on and b>=BMAX*(1-1e-3)-(IB**2-IC**2 if pol!='ic2' else 0)*.5: on=False; n+=1
        elif not on and b<=x*BMAX+1: on=True
    return a,n,(sq/H)**.5,q,pk
if __name__=="__main__":
    with ProcessPoolExecutor(3) as ex:
        C=list(ex.map(cool,[(38,25,I) for I in (0,40,100,175)]+[(53,40,175)]))
        for Tr,I,r,a,b,_ in C: print(f"room {Tr} then {I:3d} A: rise fuse_top/strap/element {np.round(r,1)}; s to 50/25/10 % over steady-175 {a}; extra against same load without burst {b}")
        z=C[3][5]; t=np.arange(1,1501)
        for j,nm in enumerate(('fuse_top','strap','element')):
            best=None
            for t1 in range(5,120,3):
                for t2 in range(100,1500,20):
                    A=np.c_[np.exp(-t/t1),np.exp(-t/t2)]; c,*_=np.linalg.lstsq(A,z[:,j],rcond=None); er=np.abs(A@c-z[:,j]).max()
                    if best is None or er<best[0]: best=(er,t1,t2,c.round(2))
            t0=min(((np.abs(np.exp(-t/u)-z[:,j]).max(),u) for u in range(5,900,5)))
            print(nm,'two terms: max err %.3f tau %d %d shares %s'%best,'| one term: max err %.3f tau %d'%t0,'| left at 60,120,300,600,1200 s',z[[59,119,299,599,1199],j].round(3))
        J=[(p,x,lo,53,40,3600) for p,x,lo in [('ic2',0,0),('ic2',.9,0),('ic2',0,150),('ic2',.9,150),(60,0,174.9),(60,.9,174.9),(120,0,174.9),(120,.9,174.9),(300,0,174.9),(300,.9,174.9),(600,0,174.9),(600,.9,174.9),(1200,.9,174.9)]]
        for a,n,rms,q,pk in ex.map(pattern,J): print(f"policy {a[0]} refill to {1-a[1]:.0%}, {a[2]:.0f} A between: bursts {n}, rms {rms:.0f} A, {q:.0f} Ah, peak fuse_top {pk[0]:.0f} strap {pk[1]:.0f} element {pk[2]:.0f}")
