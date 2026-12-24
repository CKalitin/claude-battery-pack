"""One hour of the fastest repeats a budget with a 140 A reference allows, after a full 140 A discharge. Air rise in the box: 42 K x (Irms/175)^2 without airflow, 13 K with the fan. Run: python hour140.py"""
from net import *
from concurrent.futures import ProcessPoolExecutor
R=140.; K=('fuse_top','strap','inbar','A1')
def go(a):
    Tr,r,ib,bad=a; rec=int(np.ceil((ib**2-R**2)*30/R**2)); kw=dict(Rj=25e-6,Rblk=70e-6) if bad else {}
    Ta=Tr+r*(R/175)**2; s,T=case(Ta,Tr,Tr,R,0,**kw); T=T.copy(); hi=[]
    for _ in range(int(3600/(30+rec))):
        T=s.run(T,ib,30,Ta,Tr,0,dt=1.); d=s.summ(s.peak); hi.append((max(d[k] for k in K),d['block'],d['cell'])); T=s.run(T,1e-6,rec,Ta,Tr,0,dt=1.)
    m=[max(x[i] for x in hi) for i in range(3)]
    return f"room {Tr} {'no airflow' if r==42 else 'fan       '} {'bad joints' if bad else 'nominal   '} {ib} A 30 s / 0 A {rec} s: first peak {hi[0][0]:.0f}, highest {m[0]:.0f}, last {hi[-1][0]:.0f} C; block {m[1]:.0f}; cell {m[2]:.0f}"
if __name__=="__main__":
    with ProcessPoolExecutor(2) as ex:
        for x in ex.map(go,[(Tr,r,ib,b) for ib in (300,157) for Tr in (25,40) for r in (42,13) for b in (0,1)]): print(x)
