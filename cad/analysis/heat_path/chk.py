from net import *
import math
for I,Ii in ((175,0),(215,40)):
    s,T=case(38,25,25,I,Ii); f=lambda fr:(I-Ii)/I if fr=='dc' else fr
    bars={}; 
    for i,x in enumerate(s.n):
        if x['R20']: k=x['name'].rstrip('0123456789'); bars[k]=bars.get(k,0)+x['R20']*(1+AL*(T[i]-20))*(I*f(x['frac']))**2
    j=sum(R*(1+AL*(.5*(T[a]+T[b])-20))*(I*f(fr))**2 for a,b,R,fr in s.R); fu=s.fuseR(I,.5*(T[s.fuse-1]+T[s.fuse+1]))*I*I; ct=s.p['Rct']*(1+AL*(T[s.ct]-60)*.5)*I*I
    print(I,'W: bars',{k:round(v,2) for k,v in bars.items()},'joints',round(j,1),'fuse',round(fu,1),'contacts',round(ct,1),'coil 2.8 total',round(sum(bars.values())+j+fu+ct+2.8,1))
    c7,c6=s.cells[:2]; r0=[i for i,x in enumerate(s.n) if x['name']=='riser0'][0]; st=[i for i,x in enumerate(s.n) if x['name']=='strip0'][0]
    print('   heat from bar into cells 7, 6:',round((T[r0]-T[c7])/s.p['Rcell'],1),round((T[st]-T[c6])/s.p['Rcell'],1),'W')
# no fuse/contactor heat, h=10 only: earlier estimate
for w in (15.5,18.7,15.0):
    A=w*1e-3*T_; P=2*(w*1e-3+T_); 
    for I in (175,250):
        dT=30
        for _ in range(50): dT=I*I*RHO20*(1+AL*(dT+25-20))/A/(10*P)
        print(w,I,'A, h=10, no ends:',round(dT),'K')
h=1.35*(30/.03)**.25+4*SIG*.4*323**3; print('Rittal 30x10 573 A 30 K: model',573**2*RHO20*(1+AL*45)/300e-6/(h*.08))
# GV14 chart: 350 A, 2/0 (67.4 mm2, OD 16 mm) long cables both sides in free air, 85 K terminal rise
def gv(I,Ac,OD,R):
    U=math.pi*OD*(1.35*(50/OD)**.25+6); r=I*I*RHO20*1.3/Ac/U; G=math.sqrt(U*K*Ac); return r,r+(R*I*I+2.8-.175*r)/(2*G+.175)
for R in (.05e-3,.1e-3,.13e-3,.2e-3,.3e-3,.4e-3): print('GV14 contact mOhm',R*1e3,'2/0 350 A cable, terminal rise',[round(v) for v in gv(350,67.4e-6,.016,R)],' 4/0 400 A',[round(v) for v in gv(400,107e-6,.0195,R)])
print('cal for 85 K')
# lower edge of the trip band, log interpolation 100% 360000 s, 135% 5 s (OptiFuse/Blue Sea lower curve)
for pct in (100,110,120,125,130,136): print(pct,'% min hold',round(10**(math.log10(3.6e5)+(math.log10(5)-math.log10(3.6e5))*(pct-100)/35),1),'s; upper edge no limit below 135%')
for f in (1,.75):
  for Ta,Tr in ((38,25),(53,40)):
    s,T=case(Ta,Tr,Tr,175,0,fuse=f); print('fan-ok',f,Ta,{k:round(v) for k,v in s.summ(T).items()})
