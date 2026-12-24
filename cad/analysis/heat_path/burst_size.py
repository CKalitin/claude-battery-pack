"""Budget reference = cap (140 A): the largest burst that keeps every metal part at or under 100 C, straight after a full 140 A discharge. Run: python burst_size.py"""
from burst300 import pk
from concurrent.futures import ProcessPoolExecutor
def bis(f,lo,hi,n=8):
    if f(lo)>100: return None
    for _ in range(n):
        m=(lo+hi)/2; lo,hi=(m,hi) if f(m)<=100 else (lo,m)
    return lo
def go(a):
    Tr,r=a; I=bis(lambda i:pk(140,Tr,r,i,30)[0],140,400); t=bis(lambda s:pk(140,Tr,r,300,max(1,round(s)))[0],1,60,6)
    return f"room {Tr} {'no airflow' if r==42 else 'fan'}: 30 s burst up to {I and round(I)} A; 300 A for up to {t and round(t)} s"
if __name__=="__main__":
    with ProcessPoolExecutor(2) as ex:
        for x in ex.map(go,[(25,42),(25,13),(40,42),(40,13)]): print(x)
