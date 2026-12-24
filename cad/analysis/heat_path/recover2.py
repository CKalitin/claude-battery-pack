"""Budget rules compared: 'ic2' (today's), 'both' (today's plus decay exp(-t/300)). Pre-discharge at 175 A for `pre` s, then 1 h of the pattern. Run: python recover2.py"""
from recover import *
def pat(a):
    pol,tau,x,lo,pre,Ta,Tr,kw=a; s=Net(**kw); T=np.full(s.N,float(Ta)); T[list(s.cells)]=Tr; T=s.run(T,175,pre,Ta,Tr,0,dt=10.)
    f,e,st=idx(s); b=0.; on=True; pk=np.zeros(3); sq=q=0; n=0; left=205-175*pre/3600; tdead=None
    for k in range(3600):
        I=IB if on else lo
        if pol=='steady': I=175.
        T=s.run(T,max(I,1e-6),1,Ta,Tr,0,dt=1.); sq+=I*I; q+=I/3600
        if q>left and tdead is None: tdead=k; pkr=pk.copy()
        pk=np.maximum(pk,[T[f],max(T[st]),T[e]]); b=max(0,b*(np.exp(-1/tau) if tau else 1)+I*I-IC*IC)
        if on and b>=.999*BMAX: on=False; n+=1
        elif not on and b<=x*BMAX+1: on=True
    return a[:5]+(a[6],bool(kw)),n,(sq/3600)**.5,q,pk,(pkr if tdead else pk),tdead
if __name__=="__main__":
    FULL=205*3600/175; A=dict(Rct=.4e-3,fuse=1.15,hc=.7,Rj=25e-6,Rblk=70e-6,Rcell=2.)
    J=[('steady',0,0,0,FULL,53,40,{}),('ic2',0,0,0,FULL,53,40,{}),('ic2',0,0,0,1800,53,40,{}),('ic2',0,.5,100,1800,53,40,{}),('both',300,0,0,1800,53,40,{}),('both',300,0,100,1800,53,40,{}),('both',300,.25,174.9,1800,53,40,{}),('both',300,.5,174.9,1800,53,40,{}),('both',300,.75,174.9,1800,53,40,{}),('ic2',0,0,0,1800,38,25,A)]
    with ProcessPoolExecutor(3) as ex:
        for a,n,rms,q,pk,pr,td in ex.map(pat,J): print(a,f"bursts {n} rms {rms:.0f} {q:.0f} Ah | 1 h peak fuse {pk[0]:.0f} strap {pk[1]:.0f} element {pk[2]:.0f} | until empty ({td}) {pr[0]:.0f} {pr[1]:.0f}")
