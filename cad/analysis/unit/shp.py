import trimesh,math,re
from shapely.geometry import box as B,Polygon as PG,Point
from shapely.ops import unary_union as U
D='stl_new/'
def ex(g,z0,z1,n):
    import shapely,numpy as np
    V,F=[],[]
    def tri(*p):
        F.append([len(V),len(V)+1,len(V)+2]); V.extend(p)
    for q in (g.geoms if hasattr(g,'geoms') else [g]):
        for t in shapely.constrained_delaunay_triangles(q).geoms:
            a=list(t.exterior.coords)[:3]; tri(*[(x,y,z0) for x,y in a]); tri(*[(x,y,z1) for x,y in a])
        for r in [q.exterior,*q.interiors]:
            a=list(r.coords)
            for (x,y),(u,v) in zip(a,a[1:]): tri((x,y,z0),(u,v,z0),(u,v,z1)); tri((x,y,z0),(u,v,z1),(x,y,z1))
    trimesh.Trimesh(V,F,process=False).export(D+n+'.stl')
c=lambda x,y,r:Point(x,y).buffer(r); sl=lambda x0,x1,y,r:U([c(x0,y,r),c(x1,y,r),B(x0,y-r,x1,y+r)])
P0,P1=249.8,252.975; PL=246.625; CTx,CTy=125.3,-47.4; k=CTx+CTy+5*2**.5
ib=PG([(140,6),(140,-26),(126,-30),(126,k-126),(k+46,-46),(138,-46),(138,-50),(155.5,-50),(155.5,6)]).difference(U([c(CTx+9.44,CTy+9.44,4.3),c(146.5,-10,3.3)])); ex(ib,P0,P1,'bus_mod_in')
bp=trimesh.load('stl/g10_bay.stl'); s=bp.section([0,0,1],[0,0,248]); g=U([p for p in s.to_2D()[0].polygons_full]) if 0 else None
import numpy as np
from shapely.geometry import LineString
from shapely.ops import polygonize
seg=trimesh.intersections.mesh_plane(bp,[0,0,1],[0,0,248.2]); ls=[LineString([tuple(np.round(a[:2],3)),tuple(np.round(b[:2],3))]) for a,b in seg if np.linalg.norm(a-b)>1e-3]
fc=[f for f in polygonize(U(ls))]; big=max(fc,key=lambda f:f.area); bay=PG(big.exterior).difference(U([PG(i) for i in big.interiors]))
print('bay area',round(bay.area),'mesh',round(bp.volume/3.175)); hexp=c(143,-10,7)
bay=U([bay,B(135,-20,155.5,7),]).difference(PG([(146.5+10.5/3**.5*math.cos(math.radians(30+60*i)),-10+10.5/3**.5*math.sin(math.radians(30+60*i))) for i in range(6)])).difference(U([B(-104,-80,-96,-76),B(98,-80,106,-76)])); ex(bay,PL,P0,'g10_bay')
d=B(-156,-79,156,79).difference(U([B(-157,-80,-119,-77),B(-157,77,-123,80),B(131,77,157,80),B(-146,-73,-114,-47),B(105,-26.5,135.5,10),c(151.95,12,2.15),c(151.95,55,2.15),sl(-159.1,-148.7,-12,2.2),sl(-159.1,-148.7,48,2.2)]+[c(x,y,2.5) for x,y in [(-100,-72),(102,-72),(-145,71),(-133,71),(136,71),(148,71)]]+[B(-104,-80,-96,-76),B(98,-80,106,-76)])); ex(d,215.275,221.625,'deck1'); print('deck1 area',round(d.area),d.geom_type)
st=trimesh.util.concatenate([trimesh.creation.box(bounds=b) for b in ([[114,24,280.3],[155,41,283.5]],[[140,2.7,280.3],[155,41,283.5]],[[140,2.7,P1],[155,5.9,283.5]],[[140,-16.8,P1],[155,5.9,P1+3.175]])]); st.export(D+'strap_main.stl')
for n,(z0,z1,r) in {'bolt_foot':(245.8,269.8,5),'nut_foot':(258.2,265,6),'hw_foot_disc':(256.2,258.2,7)}.items():
    m=trimesh.creation.cylinder(r,z1-z0); m.apply_translation((146.5,-10,(z0+z1)/2)); m.export(D+n+'.stl')
# contactor to foot socket, strap past everything above it
f=trimesh.load('stl/contactor_gv141bax.stl'); q=trimesh.sample.sample_surface(f,400000,seed=1)[0]; q=q[q[:,2]>258]
for y in (-10,-9): print('foot nut axis (146.5,%g) to contactor'%y,np.hypot(q[:,0]-146.5,q[:,1]-y).min().round(2),'(socket radius 7.5)')
import glob,os
from sets import UNIT
foot=U([B(114,24,155,41),B(140,-16.8,155,41)])
for n in UNIT:
    m=trimesh.load('stl/'+n+'.stl')
    if m.bounds[1][2]<254 or m.bounds[1][0]<108 or n in('bus_mod_in','g10_bay','bolt_foot'): continue
    p=trimesh.sample.sample_surface(m,150000,seed=1)[0]; p=p[(p[:,2]>253.2)&(p[:,0]>105)]
    if len(p):
        import shapely; dd=shapely.distance(foot,shapely.points(p[:,:2])).min()
        if dd<4: print('strap straight down past',n,round(float(dd),2))
