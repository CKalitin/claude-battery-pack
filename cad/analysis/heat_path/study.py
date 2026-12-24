from net import *
S=lambda **k:Net(**k)
def q(tag,Ta=38,Tr=25,I=175,Ii=0,burst=None,**k):
    s,T=case(Ta,Tr,Tr,I,Ii,**k); d=s.summ(T); o=[d['block'],d['fuse_top'],d['strap'],d['inbar'],d['A1'],d['rail'],d['body']]
    if burst: s.run(T.copy(),*burst,Ta,Tr,0,dt=1.); d=s.summ(s.peak); o+=[-1,d['fuse_top'],d['strap'],d['inbar'],d['A1']]
    print(f"{tag:46s}"+" ".join(f"{x:5.0f}" for x in o)); return d
print(" "*46+"block ftop strap inbar  A1  rail body | after 300 A 30 s: ftop strap inbar A1")
B=(300,30)
q("base 15.5 / strap 15",burst=B); q("in-bar 18.7",burst=B,ib=18.7); q("strap 18",burst=B,st=18.); q("strap 15 x2",burst=B,st_n=2); q("strap x2 + in-bar 18.7",burst=B,st_n=2,ib=18.7)
print('215 A'); q("base",I=215,Ii=40,burst=B); q("in-bar 18.7",I=215,Ii=40,burst=B,ib=18.7); q("strap 18",I=215,Ii=40,burst=B,st=18.); q("strap x2",I=215,Ii=40,burst=B,st_n=2)
print('sensitivity at 175 A')
for k,vs in dict(Rct=(.13e-3,.40e-3),fuse=(.85,1.15),hc=(.6,1.5),Rj=(5e-6,30e-6),Rblk=(16e-6,70e-6),Rcell=(.5,2.),eps_tape=(.15,.9),Gbody=(.1,.25),g10=(0,1.5),Rcellint=(.4e-3,1.2e-3)).items():
    for v in vs: q(f"{k}={v}",burst=B,**{k:v})
q("all favourable",burst=B,Rct=.13e-3,fuse=.9,hc=1.4,Rj=5e-6,Rblk=16e-6,Rcell=.6); q("all adverse",burst=B,Rct=.4e-3,fuse=1.15,hc=.7,Rj=25e-6,Rblk=70e-6,Rcell=2.)
q("chart-calibrated contactor .13",burst=B,Rct=.13e-3); q("  same 215 A",I=215,Ii=40,burst=B,Rct=.13e-3); q("300 A fuse (x0.75)",burst=B,fuse=.75); q("room 40",Ta=53,Tr=40,burst=B); q("room 40 Rct .13",Ta=53,Tr=40,burst=B,Rct=.13e-3); q("157 A room 25",I=157); q("135 A room 25",I=135)
# repeated duty from hot 175: 300 A 30 s / 0 A 58 s, and misuse 300 A 30 s / 5 s off (budget reset by reclosing)
for off in (58,5):
    s,T=case(38,25,25,175,0); T=T.copy(); pk=None
    n=int(3600*.5/(30+off))
    for c in range(n):
        T=s.run(T,300,30,38,25,0,dt=2.); pk=s.summ(s.peak) if c==n-1 else pk; T=s.run(T,1e-6,off,38,25,0,dt=1.)
    show(f"half hour of 300 A 30 s / {off} s off, last peak",pk)
s,T=case(38,25,25,175,0); 
for t in (56,114,300,600,1200,3000): s.run(T.copy(),250,t,38,25,0,dt=1. if t<700 else 5.); show(f"250 A for {t} s from hot 175",s.summ(s.peak))
# closed-form check: long fin / uniform bar with fixed U
L,w=.094,.015; A=w*T_; P=2*(w+T_); U=14.; I=175.; import math
m=math.sqrt(U*P/(K*A)); g=I*I*RHO20/A/(U*P)
print('closed form bar, ends held at 0 K: mid rise',g*(1-1/math.cosh(m*L/2)),' far from ends',g)
n=40; d=L/n; M=np.zeros((n,n)); q_=np.full(n,I*I*RHO20*d/A)
for i in range(n):
    M[i,i]+=U*P*d
    for j in (i-1,i+1):
        if 0<=j<n: M[i,i]+=K*A/d; M[i,j]-=K*A/d
        else: M[i,i]+=2*K*A/d
print('numeric mid',np.linalg.solve(M,q_)[n//2-1:n//2+1])
# DIN 43671 check 15x3 painted bar, 187 A for 30 K at 35 C air
dT=30.; h=1.35*(dT/.015)**.25+4*SIG*.9*(323)**3; print('DIN bar 15x3: model rise at 187 A',187**2*RHO20*(1+AL*45)/(45e-6)/(h*.036),'K, table 30 K')
