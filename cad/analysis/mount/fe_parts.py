import fe, numpy as np, sys, json
import tower17 as t
g=9810.; MC=8*1.98e-3; W=MC*g    # tonne, N at 1 g
AL=(69e3,.33,2.70e-9); G10=(18.6e3,.15,1.85e-9)
which=sys.argv[1:] or ["deck","rail","tray","ep"]
def near(x,y,r,z=None):
    return lambda X:(np.hypot(X[...,0]-x,X[...,1]-y)<r)
def rep(n,m,u,s,yld,at=""):
    i=m["used"]; print(f"{n}: max |u| {np.abs(u[i]).max():.3f} mm, peak vM {s[i].max():.0f} MPa, 99.5 pct {np.percentile(s[i],99.5):.0f} MPa (yield {yld}) {at}",flush=True)
if "deck" in which:
    d=t.deck1(); m=fe.mesh(d,7.0)
    allSO=[(x,y) for x in t.ep_x for y in t.so_ys(x)]
    pt=lambda x,y:fe.nodes(m,near(x,y,4.2))
    masses=[]; 
    def add(pts,kg):
        for (x,y) in pts: masses.append((pt(x,y),kg*1e-3/len(pts)))
    add(t.CHG_SCREW_XY,1.3); add(t.BAY_SO_XY,2.1); add(t.D2_POST_XY,1.9); add([t.RELAY_SCREW_XY],.06)
    for nm,sup,mid in (("4 supports (D46)",allSO,[]),("6 supports (D47)",allSO,t.MID_SO)):
        fix=[(pt(x,y),(1,2,3)) for (x,y) in sup]; sp=[(pt(x,y),3,4700.) for (x,y) in mid]
        loads=[{n:np.array((0,0,-mt*g/len(ns))) for n in ns} for ns,mt in masses]
        u,s=fe.solve(m,*G10,fix,loads,body=(0,0,-g),springs=sp); i=m["used"]
        f=fe.solve(m,*G10,fix,modes=4,springs=sp,masses=masses)
        k=i[u[i,2].argmin()]
        print(f"deck 1, {nm}: 1 g sag {-u[i,2].min():.2f} mm at ({m['X'][k,0]:.0f},{m['X'][k,1]:.0f}); 5 g {-5*u[i,2].min():.1f} mm; peak vM at 5 g {5*s[i].max():.0f} MPa; f1-f3 {[round(x) for x in f[:3]]} Hz",flush=True)
if "rail" in which:
    r=t.top_rails()[0]; m=fe.mesh(r,3.0)
    fix=[]
    for x in t.ep_x:
        y=t.so_ys(x)[0]; fix.append((fe.nodes(m,near(x,y,4.0)),(1,2,3) if x>0 else (2,3)))
    zf=t.EP_TOP
    for nm,mid in (("",False),(" + deck tie",True)):
        sp=[]
        if mid:
            ns=fe.nodes(m,near(*t.MID_SO[0],3.6)); sp=[(ns,2,1500.),(ns,3,60.)]   # deck in-plane tie (one standoff in bending, 15 mm hex: ~1.5 kN/mm); vertical deck stiffness small
        for G in (5,33):
            up,_=fe.face_load(m,lambda X:(np.abs(X[...,2]-zf)<.02)&(np.abs(X[...,0])<147)&(X[...,1]<-51.9),(0,0,W*G/2))
            u,s=fe.solve(m,*AL,fix,[up],springs=sp); rep(f"rail up {G} g (half the cells){nm}",m,u,s,193)
            wf=-t.TWI
            la,_=fe.face_load(m,lambda X:(np.abs(X[...,1]-wf)<.02),(0,-W*G/2,0))
            u,s=fe.solve(m,*AL,fix,[la],springs=sp); rep(f"rail sideways {G} g (half){nm}",m,u,s,193)
if "tray" in which:
    tr=t.cell_tray(); m=fe.mesh(tr,5.0)
    fix=[]
    for (x0,x1,y) in t.hold_slots(): fix.append((fe.nodes(m,near((x0+x1)/2,y,6.5)),(1,2,3)))
    zb=t.Z_TRAY-t.TRAY_T
    fl=fe.nodes(m,lambda X:(np.abs(X[:,2]-zb)<.02)&(np.abs(X[:,1])<64))    # rests on the body floor
    for G in (5,33):
        la,_=fe.face_load(m,lambda X:(np.abs(X[...,1]-t.TWI)<.02),(0,W*G/2,0))
        u,s=fe.solve(m,*AL,fix+[(fl,(3,))],[la]); rep(f"tray web sideways {G} g (half the cells)",m,u,s,193)
if "ep" in which:
    e=t.module_endplates()[0].solids()[1]; m=fe.mesh(e,6.0)
    xin=t.STACK_L/2-t.EP_T; xo=t.STACK_L/2
    fix=[(fe.nodes(m,lambda X,y=y,z=z:(np.abs(X[:,0]-xo)<.02)&(np.hypot(X[:,1]-y,X[:,2]-z)<6.0)),(1,)) for y in (-t.ROD_Y,t.ROD_Y) for z in t.ROD_Z]
    c=fe.nodes(m,lambda X:(np.abs(X[:,1]+t.ROD_Y)<3.4)&(np.abs(X[:,2]-t.ROD_Z[0])<3.4)); fix.append((c,(2,3)))
    c2=fe.nodes(m,lambda X:(np.abs(X[:,1]-t.ROD_Y)<3.4)&(np.abs(X[:,2]-t.ROD_Z[0])<3.4)); fix.append((c2,(3,)))
    for F in (1000,2940,7000,30000):
        ld,a=fe.face_load(m,lambda X:(np.abs(X[...,0]-xin)<.02)&(np.abs(X[...,1])<65)&(X[...,2]>t.Z_CELL)&(X[...,2]<t.Z_CBODY),(F,0,0))
        u,s=fe.solve(m,*AL,fix,[ld]); ii=fe.nodes(m,lambda X:(np.abs(X[:,0]-xin)<.02)&(np.abs(X[:,1])<65)&(X[:,2]>t.Z_CELL))
        bow=u[ii,0].max()-u[ii,0].min()
        rep(f"end plate {F} N uniform over {a:.0f} mm2: bow over the cell face {bow:.3f} mm",m,u,s,276)
