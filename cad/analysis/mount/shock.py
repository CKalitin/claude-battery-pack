"""Transient shock of the module in the shell (D47 vs D46), one axis at a time: base (shell) pulse -> cells through clamp friction
(Coulomb, regularised) and gapped stops. Two masses: m1 = end plates + rods + decks (bolted / keyed), m2 = cells.
Pulses: half-sine 11 ms, 33 g (UN 38.3 T4 for a 27 kg large battery, sqrt(30000/m) = 33 g, UNCONFIRMED) and a 0.10 m edge drop (1.4 m/s, 6 ms)."""
import numpy as np, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
g=9.81; mc=15.84; mo=6.4
def sim(Apk,T,kmod,gmod,mu_N,kstop,gap,fmod,zeta=.08,dt=2e-6,tend=.06):
    """kmod/gmod/fmod: module -> shell stiffness, gap, friction; mu_N friction cells -> module; kstop/gap cell stop."""
    n=int(tend/dt); x1=v1=x2=v2=xs=vs=0.; out=np.zeros((n,4)); c1=2*zeta*np.sqrt(kmod*(mo+mc)); c2=2*zeta*np.sqrt(max(kstop,1.)*mc); vr=2e-3
    for i in range(n):
        tt=i*dt; a=Apk*g*np.sin(np.pi*tt/T) if tt<T else 0.; vs+=a*dt; xs+=vs*dt
        d=x1-xs; dv=v1-vs; p=abs(d)-gmod; F1=-(fmod*np.tanh(dv/vr))
        if p>0: F1-=np.sign(d)*(kmod*p)+c1*dv
        d2=x2-x1; dv2=v2-v1; F2=-mu_N*np.tanh(dv2/vr); p2=abs(d2)-gap; Fs=0.
        if p2>0: Fs=np.sign(d2)*kstop*p2+c2*dv2; F2-=Fs
        v1+=(F1-F2)/mo*dt; v2+=F2/mc*dt; x1+=v1*dt; x2+=v2*dt; out[i]=(x1-xs,d2,F1,Fs)
    return out
def sim1(Apk,T,k,gap,f,zeta=.08,dt=2e-6,tend=.06):
    """Lengthways: cells clamped to the module, one mass; module -> shell: friction f, then a stop (k, gap)."""
    m=mo+mc; n=int(tend/dt); x=v=vs=xs=0.; out=np.zeros((n,4)); c=2*zeta*np.sqrt(k*m)
    for i in range(n):
        tt=i*dt; a=Apk*g*np.sin(np.pi*tt/T) if tt<T else 0.; vs+=a*dt; xs+=vs*dt; d=x-xs; dv=v-vs; p=abs(d)-gap
        F=-f*np.tanh(dv/2e-3); Fs=0.
        if p>0: Fs=np.sign(d)*k*p+c*dv; F-=Fs
        v+=F/m*dt; x+=v*dt; out[i]=(d,0,F,Fs)
    return out
if __name__=="__main__":
    pulses={"33 g, 11 ms half-sine":(33,.011),"0.10 m drop (37 g, 6 ms)":(1.4*np.pi/(2*.006)/g,.006),"10 g, 11 ms":(10,.011)}
    cfg={ # kmod N/m, gmod m, muN, kstop, gap, fmod
     "lengthways D46-before-feet (friction only, stop = cell face at 2 mm)":(4e6,2.0e-3,1e9,0,1,1200.),
     "lengthways D47 (feet in tray + body slots)":(20e6,.15e-3,1e9,0,1,600.),
     "up D46 (friction only)":(10e6,0,1176.,0,1,0),
     "up D47 (rails, 0.5 mm gap)":(10e6,0,1176.,2*155.4*.5/.00015/1e0*0+2*(155.4/2)/(.149e-3)*1.,.5e-3,0),
     "up D47, friction lost":(10e6,0,50.,2*(155.4/2)/(.149e-3),.5e-3,0),
     "sideways D46 (friction only: frame sags 36 mm / 5 g)":(10e6,.2e-3,1176.,155.4/2/7.26e-3,.3e-3,0),
     "sideways D47 (tray web + rail)":(10e6,.15e-3,1176.,155.4/2/.3e-3+155.4/2/.021e-3,.65e-3,0),
     "sideways D47, friction lost":(10e6,.15e-3,50.,155.4/2/.3e-3+155.4/2/.021e-3,.65e-3,0)}
    fig,ax=plt.subplots(len(pulses),1,figsize=(9,10),sharex=True)
    for k,(pn,(A,T)) in enumerate(pulses.items()):
        print(f"\n{pn} (peak {A:.0f} g)")
        for n,c in cfg.items():
            o=sim1(A,T,c[0],c[1],c[5]) if 'lengthways' in n else sim(A,T,*c); print(f"  {n:66s} module slip {abs(o[:,0]).max()*1e3:6.2f} mm, cell motion {abs(o[:,1]).max()*1e3:7.2f} mm, stop force {abs(o[:,3]).max():7.0f} N, module force {abs(o[:,2]).max()/1e3:5.1f} kN",flush=True)
            if not "lengthways" in n: ax[k].plot(np.arange(len(o))*2e-3,o[:,1]*1e3,label=n)
        ax[k].set_title(pn); ax[k].set_ylabel("cell motion in module, mm"); ax[k].set_ylim(-8,3)
    ax[-1].set_xlabel("ms"); ax[0].legend(fontsize=7); plt.tight_layout(); plt.savefig("../../../docs/img/mount_shock.png",dpi=90)
