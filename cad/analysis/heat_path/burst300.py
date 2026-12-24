"""300 A 30 s after a full discharge at I0: hottest metal part at the peak, and the highest I0 that keeps it under 100 C. Air rise in the box: 42 K x (I/175)^2 without airflow, 13 K with the fan. Run: python burst300.py"""
from net import *
from concurrent.futures import ProcessPoolExecutor
K=('fuse_top','strap','inbar','A1')
def pk(I0,Tr,r,I=300,t=30):
    Ta=Tr+r*(I0/175)**2; s,T=case(Ta,Tr,Tr,I0,0); s.run(T.copy(),I,t,Ta,Tr,0,dt=1.); d=s.summ(s.peak); return max(d[k] for k in K),d['block']
def go(a):
    Tr,r=a; f=lambda I0:pk(I0,Tr,r)[0]; lo,hi=20.,175.
    for _ in range(7):
        m=(lo+hi)/2; lo,hi=(m,hi) if f(m)<=100 else (lo,m)
    return f"room {Tr} rise {r}: "+' '.join(f"after {i} A {f(i):.0f} C;" for i in (20,100,140,175))+f" 100 C is met up to {lo:.0f} A before the burst"
if __name__=="__main__":
    with ProcessPoolExecutor(2) as ex:
        for x in ex.map(go,[(25,42),(25,13),(40,42),(40,13)]): print(x)
