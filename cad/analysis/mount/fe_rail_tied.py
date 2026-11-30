import fe, numpy as np, tower17 as t
from fe_rail_sweep_geo import L
g=9.81; W=8*1.98*g; AL=(69e3,.33,2.70e-9)
def run(tag,web,ties,lip=0,th=2.286,ri=.8128):
    r=L(th,ri,web,52.,True,lip)
    for tx in ties: r-=t.cyl_z(tx,-59.,-10,5,2.0)
    m=fe.mesh(r,3.0)
    fix=[(fe.nodes(m,lambda X,x=x:np.hypot(X[:,0]-x,X[:,1]+57)<4.0),(1,2,3) if x>0 else (2,3)) for x in t.ep_x]
    fix.append((fe.nodes(m,lambda X:(np.abs(X[:,0])>147.9)&(np.abs(X[:,1]+(t.TWI+th))<.02)&(X[:,2]<-6)),(2,)))
    sp=[]
    for tx in ties:
        ns=fe.nodes(m,lambda X,tx=tx:(np.hypot(X[:,0]-tx,X[:,1]+59)<3.5)&(X[:,2]>-.02)); sp+=[(ns,2,5000.),(ns,3,40.)]
    o=[]
    for pred,F in ((lambda X:(np.abs(X[...,2]+th)<.02)&(np.abs(X[...,0])<147)&(X[...,1]>-65),(0,0,W*.5)),
                   (lambda X:(np.abs(X[...,1]+t.TWI)<.02)&(np.abs(X[...,0])<147),(0,-W*.5,0)),
                   (lambda X:(np.abs(X[...,1]+t.TWI)<.02)&(X[...,2]>-12)&(np.abs(X[...,0])<147),(0,-W*.5,0))):
        ld,_=fe.face_load(m,pred,F); u,s=fe.solve(m,*AL,fix,[ld],springs=sp); i=m["used"]; o+=[np.abs(u[i]).max(),np.percentile(s[i],99.8)]
    print(f"{tag:40s} per 1 g: up {o[0]:.3f} mm {o[1]:5.1f} MPa | side web {o[2]:.3f} {o[3]:5.1f} | side top {o[4]:.3f} {o[5]:5.1f} | g to yield up {193/o[1]:.0f}, side {193/max(o[3],o[5]):.0f}",flush=True)
for web in (20,25,30,35):
    run(f"web {web}, tie at -70 and 45",web,(-70.,45.))
run("web 25, tie -70 only",25,(-70.,))
run("web 25, ties -132 -70 45",25,(-132.,-70.,45.))
run("web 25 + lip, tie -70",25,(-70.,),lip=12.5)
