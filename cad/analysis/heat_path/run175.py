"""175 A from full, no airflow: hottest metal and warmest cell when the run stops at 30 min, 25 % (54 min), 20 % (58 min) or empty (71 min). Run: python run175.py"""
from net import *
from concurrent.futures import ProcessPoolExecutor
M=('fuse_top','strap','inbar','A1','sb')
def go(a):
    Tr,r=a; Ta=Tr+r; s=Net(); T=np.full(s.N,float(Ta)); T[list(s.cells)]=Tr; t0=0; o=[]
    for t in (1800,3240,3456,4234):
        T=s.run(T,175,t-t0,Ta,Tr,0,dt=10.); t0=t; d=s.summ(T); o.append(f"{t/60:.0f} min {max(d[k] for k in M):.1f} (cell {d['cell']:.0f})")
    return f"room {Tr}, air +{r}: "+', '.join(o)
if __name__=="__main__":
    with ProcessPoolExecutor(2) as ex:
        for x in ex.map(go,[(25,42),(40,42),(25,13)]): print(x)
