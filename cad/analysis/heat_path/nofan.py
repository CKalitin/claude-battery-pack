"""No airflow: how much continuous current keeps every joint under 100 C. Box air rise scales with I^2 from the assumed 42 K at 175 A. Run: python nofan.py"""
from net import *
from concurrent.futures import ProcessPoolExecutor
def one(a):
    Tr,I,rise=a; Ta=Tr+rise*(I/175)**2; s,T=case(Ta,Tr,Tr,I,0); d=s.summ(T); return Tr,I,rise,Ta,d
if __name__=="__main__":
    J=[(Tr,I,r) for r in (42,30) for Tr in (25,40) for I in (100,120,130,140,150,157,175)]
    with ProcessPoolExecutor(2) as ex:
        for Tr,I,r,Ta,d in ex.map(one,J): print(f"rise175 {r} room {Tr} I {I:3d} air {Ta:3.0f} "+" ".join(f"{k}={d[k]:.0f}" for k in ('block','fuse_top','strap','inbar','A1','sb','cell')))
