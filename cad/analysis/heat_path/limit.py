"""Highest current without airflow that keeps every part under its limit, and a burst from rest. Run: python limit.py"""
from net import *
from concurrent.futures import ProcessPoolExecutor
LIM=dict(fuse_top=100,strap=100,inbar=100,A1=100,block=85,sb=100,cell=60)
JO={'nominal joints 10 uOhm':{},'good joints 5':dict(Rj=5e-6,Rblk=16e-6),'bad joints 25':dict(Rj=25e-6,Rblk=70e-6),'all bad':dict(Rct=.4e-3,fuse=1.15,hc=.7,Rj=25e-6,Rblk=70e-6,Rcell=2.)}
def st(I,Tr,r,kw): Ta=Tr+r*(I/175)**2; s,T=case(Ta,Tr,Tr,I,0,**kw); return s,T,s.summ(T),Ta
def lim(a):
    Tr,r,j=a; lo,hi=40.,260.
    for _ in range(8):
        m=(lo+hi)/2; d=st(m,Tr,r,JO[j])[2]
        if all(d[k]<=v for k,v in LIM.items()): lo=m
        else: hi=m
    d=st(hi,Tr,r,JO[j])[2]; w=max(LIM,key=lambda k:d[k]-LIM[k]); s,T,d0,Ta=st(140,Tr,r,JO[j]); s.run(T.copy(),300,30,Ta,Tr,0,dt=1.); b=s.summ(s.peak)
    s=Net(**JO[j]); s.run(np.full(s.N,float(Tr)),300,30,Tr,Tr,0,dt=1.); c=s.summ(s.peak)
    f=lambda d:' '.join(f"{k}={d[k]:.0f}" for k in LIM)
    return f"room {Tr} rise {r} {j:24s} max {lo:3.0f} A (first over: {w}) | 140 A: {f(d0)} | 300/30 after 140 A: {f(b)} | 300/30 from rest: {f(c)}"
if __name__=="__main__":
    with ProcessPoolExecutor(3) as ex:
        for x in ex.map(lim,[(Tr,r,j) for r in (42,30) for Tr in (25,40) for j in JO]): print(x)
    s=Net(); 
    P=sum(R*(1 if fr in(1.,'dc') else fr*fr) for _,_,R,fr in s.R)+sum(x['R20']*(1 if x['frac'] in (1.,'dc') else x['frac']**2) for x in s.n)+.3e-3+.22e-3+50e-6
    print('main path at 20 C, mOhm',P*1e3,' W at 140/175:',P*140**2,P*175**2,' cells W at 140/175:',8*.7e-3*70**2,8*.7e-3*87.5**2)
