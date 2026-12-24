"""Repeated bursts within the firmware's budget, 30 min, from the end of a full 175 A discharge. Run: python duty.py"""
from net import *
def duty(tag,seq,Ta,Tr,**k):
    s,T=case(Ta,Tr,Tr,175,0,**k); T=T.copy(); c=sum(t for _,t in seq); n=int(round(1800/c)); pk=np.full(s.N,-99.); mean=sum(i*i*t for i,t in seq)/c
    for _ in range(n):
        for I,t in seq: T=s.run(T,max(I,1e-6),t,Ta,Tr,0,dt=1.); pk=np.maximum(pk,s.peak); last=s.peak
    d=s.summ(pk); print(f"{tag:44s} rms {mean**.5:4.0f} A "+" ".join(f"{k}={d[k]:.0f}" for k in ('block','fuse_top','strap','inbar','A1','sb','cell')),f"| charge used in 30 min {sum(i*t for i,t in seq)*n/3600:.0f} Ah")
if __name__=="__main__":
    ADV=dict(Rct=.4e-3,fuse=1.15,hc=.7,Rj=25e-6,Rblk=70e-6,Rcell=2.)
    for Ta,Tr in ((38,25),(53,40)):
        print('room',Tr,'air',Ta)
        duty('one 300/30 then 175',[(300,30),(175,1770)],Ta,Tr)
        duty('A: 300 A 30 s / 0 A 58 s',[(300,30),(0,58)],Ta,Tr)
        for lo in (170,150,100): 
            rec=(300**2-175**2)*30/(175**2-lo**2); duty(f'B: 300 A 30 s / {lo} A {rec:.0f} s (budget refilled)',[(300,30),(lo,round(rec))],Ta,Tr)
        duty('C: 300 A 30 s / 174 A 58 s (refill ignored)',[(300,30),(174,58)],Ta,Tr)
    print('bad joints, room 25'); duty('A bad joints',[(300,30),(0,58)],38,25,**ADV); duty('steady 175 bad joints',[(175,1800)],38,25,**ADV)
