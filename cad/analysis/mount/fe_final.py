"""Final D47 parts as modelled (tower17): rail, tray, per 1 g of cell load, friction ignored; single-threaded CalculiX."""
import fe, numpy as np, tower17 as t
g=9.81; W=8*1.98*g; AL=(69e3,.33,2.70e-9); near=lambda x,y,r:(lambda X:(np.hypot(X[...,0]-x,X[...,1]-y)<r))
r=t.top_rails()[0]; m=fe.mesh(r,3.0); zu=t.EP_TOP; th=t.TRAY_T
fix=[(fe.nodes(m,near(x,t.so_ys(x)[0],4.2)),(1,2,3) if x>0 else (2,3)) for x in t.ep_x]
fix.append((fe.nodes(m,lambda X:(np.abs(X[:,0])>147.9)&(np.abs(X[:,1]+(t.TWI+th))<.02)&(X[:,2]<zu-6)),(2,)))
sp=[]
for (x,y) in t.MID_SO:
    if y<0:
        ns=fe.nodes(m,near(x,y,3.5)); sp+=[(ns,2,5000.),(ns,3,40.)]
def case(nm,pred,F,springs):
    ld,_=fe.face_load(m,pred,F); u,s=fe.solve(m,*AL,fix,[ld],springs=springs); i=m["used"]; p=np.percentile(s[i],99.8)
    print(f"rail {nm:34s} per g: {np.abs(u[i]).max():.3f} mm, {p:5.1f} MPa -> yield (193) at {193/p:4.1f} g; 5 g: {5*np.abs(u[i]).max():.2f} mm",flush=True)
up=lambda X:(np.abs(X[...,2]-zu)<.02)&(np.abs(X[...,0])<147)&(X[...,1]<-t.RAIL_IN+.1)
wb=lambda X:(np.abs(X[...,1]+t.TWI)<.02)&(np.abs(X[...,0])<147)
tp=lambda X:wb(X)&(X[...,2]>zu-10)
for nm,sps in (("(tied to deck 1)",sp),("(deck off)",[])):
    case("up "+nm,up,(0,0,W/2),sps); case("sideways, whole web "+nm,wb,(0,-W/2,0),sps); case("sideways, top 10 mm "+nm,tp,(0,-W/2,0),sps)
tr=t.cell_tray(); m=fe.mesh(tr,5.0); zb=t.Z_TRAY-t.TRAY_T
fix=[(fe.nodes(m,near((x0+x1)/2,y,6.5)),(1,2,3)) for (x0,x1,y) in t.hold_slots()]+[(fe.nodes(m,lambda X:(np.abs(X[:,2]-zb)<.02)&(np.abs(X[:,1])<64)),(3,))]
ld,_=fe.face_load(m,lambda X:(np.abs(X[...,1]-t.TWI)<.02),(0,W/2,0)); u,s=fe.solve(m,*AL,fix,[ld]); i=m["used"]; p=np.percentile(s[i],99.8); print(f"tray web sideways per g: {np.abs(u[i]).max():.4f} mm, {p:.2f} MPa -> yield at {193/p:.0f} g")
