"""140 A continuous cap with 30 s bursts to 157 A, no airflow, 1 h of repeats after a full 140 A discharge. Run: python cap157.py"""
from net import *
from concurrent.futures import ProcessPoolExecutor
JO={'nominal':{},'bad joints':dict(Rj=25e-6,Rblk=70e-6)}
P={'no burst':[(140,60)],'one 157/30':None,'157 30 s / 140 30 s':[(157,30),(140,30)],'157 30 s / 140 300 s':[(157,30),(140,300)],'157 30 s / 120 s at 100 (rms under 140)':[(157,30),(100,120)],'157 non-stop':[(157,60)]}
K=('fuse_top','strap','inbar','A1','sb','block','cell')
def go(a):
    Tr,j,p=a; seq=P[p]; r=42.
    if seq is None: Im2=140**2; n=1; run=[(157,30)]
    else: c=sum(t for _,t in seq); Im2=sum(i*i*t for i,t in seq)/c; n=int(round(3600/c)); run=seq
    s,T=case(Tr+r*(140/175)**2,Tr,Tr,140,0,**JO[j]); T=T.copy(); Ta=Tr+r*Im2/175**2; pk=np.full(s.N,-99.)
    for _ in range(n):
        for I,t in run: T=s.run(T,I,t,Ta,Tr,0,dt=1.); pk=np.maximum(pk,s.peak)
    d=s.summ(pk); return f"room {Tr} {j:10s} {p:40s} rms {Im2**.5:3.0f} A  "+' '.join(f"{k}={d[k]:.0f}" for k in K)
if __name__=="__main__":
    with ProcessPoolExecutor(3) as ex:
        for x in ex.map(go,[(Tr,j,p) for Tr in (25,40) for j in JO for p in P]): print(x)
