import fe, numpy as np, tower17 as t
g=9810.; G10=(18.6e3,.15,1.85e-9)
near=lambda x,y,r: (lambda X:(np.hypot(X[...,0]-x,X[...,1]-y)<r))
d=t.deck1(); m=fe.mesh(d,7.0,curv=4); pt=lambda x,y:fe.nodes(m,near(x,y,4.2)); masses=[]
def add(pts,kg):
    for (x,y) in pts: masses.append((pt(x,y),kg*1e-3/len(pts)))
add(t.CHG_SCREW_XY,1.3); add(t.BAY_SO_XY,2.1); add(t.D2_POST_XY,1.9); add([t.RELAY_SCREW_XY],.06)
SO=[(x,y) for x in t.ep_x for y in t.so_ys(x)]
for nm,mid in (("4 corners",[]),("+1 -y (-70)",[(-70,-57.5)]),("+1 each side (-70 / 70)",[(-70,-57.5),(70,57.5)]),("+1 -y (45)",[(45,-57.5)]),("+45 -y and +70 +y",[(45,-57.5),(70,57.5)]),("+3 (as built)",[(-70,-57.5),(45,-57.5),(70,57.5)])):
    fix=[(pt(x,y),(1,2,3)) for (x,y) in SO]; sp=[(fe.nodes(m,near(x,y,5)),3,4700.) for (x,y) in mid]
    loads=[{n:np.array((0,0,-mt*g/len(ns))) for n in ns} for ns,mt in masses]
    u,s=fe.solve(m,*G10,fix,loads,body=(0,0,-g),springs=sp); i=m["used"]; f=fe.solve(m,*G10,fix,modes=3,springs=sp,masses=masses)
    print(f"{nm:26s} 1 g sag {-u[i,2].min():.2f} mm; 5 g stress {5*np.percentile(s[i],99.5):.0f} MPa; f {[round(x) for x in f]} Hz",flush=True)
