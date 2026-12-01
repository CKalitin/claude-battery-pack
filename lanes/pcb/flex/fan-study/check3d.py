import json, math, glob, os, numpy as np, pyvista as pv
from shapely.geometry import Polygon, Point
from shapely import contains_xy
src=open('tail.py').read().split("doc = ezdxf.new")[0].replace("import ezdxf\n",""); ns={}; exec(src,ns)
U1,U2,U3,U4,RN,ZB,ZT,XV,XB=[ns[k] for k in("U1","U2","U3","U4","RN","ZB","ZT","XV","XB")]; h=ns["SLACK"]
def f(u,v,off=0.):      # off + = towards bend centres' side (+z bottom, +x vertical, -z top)
    u=np.asarray(u,float); x=np.zeros_like(u); z=np.zeros_like(u); r=RN-off
    a=(u<=U1); x[a]=-135-u[a]; z[a]=ZB+off
    b=(u>U1)&(u<=U2); t=(u[b]-U1)/RN; x[b]=XB-r*np.sin(t); z[b]=ZB+RN-r*np.cos(t)
    c=(u>U2)&(u<=U3); x[c]=XV+off; z[c]=ZB+RN+(u[c]-U2)*(ZT-ZB-2*RN)/(U3-U2)
    d=(u>U3)&(u<=U4); t=(u[d]-U3)/RN; x[d]=XB-r*np.cos(t); z[d]=ZT-RN+r*np.sin(t)
    e=u>U4; x[e]=XB+(u[e]-U4); z[e]=ZT-off
    return np.c_[x,np.broadcast_to(v,u.shape),z]
o=ns["outline"]; gu,gv=np.meshgrid(np.arange(0,200.6,.4),np.arange(-43.2,68,.2)); k=contains_xy(o.buffer(.02),gu,gv); gu,gv=gu[k],gv[k]
ed=np.array([o.exterior.interpolate(s).coords[0] for s in np.arange(0,o.exterior.length,.3)]); gu=np.r_[gu,ed[:,0]]; gv=np.r_[gv,ed[:,1]]; keep=gu>0.5; gu,gv=gu[keep],gv[keep]
pts=np.vstack([f(gu,gv,s*.15) for s in(-1,1)])
def boxd(b,p=pts): 
    lo,hi=np.array(b[::2]),np.array(b[1::2]); return np.linalg.norm(np.maximum(0,np.maximum(lo-p,p-hi)),axis=1)
fan=(-165.75,-150.75,-40,40,230,310); d=boxd(fan); i=d.argmin(); print("fan 80 mm box: min",round(d[i],2),"at",pts[i].round(1))
# lane bounds
m=(pts[:,2]>222)&(pts[:,2]<316); print("vertical x",pts[m,0].min().round(2),pts[m,0].max().round(2),"y",pts[m,1].min().round(2),pts[m,1].max().round(2))
# curvature / isometry: 3D centreline length vs flat
cl=ns["cl"]; s=np.linspace(0,cl.length,6000); c=np.array([cl.interpolate(q).coords[0] for q in s]); q=f(c[:,0],c[:,1]); print("flat",round(cl.length,2),"3D",round(np.linalg.norm(np.diff(q,axis=0),axis=1).sum(),2),"(difference = slack); tip",q[-1].round(2))
res=[]
for fn in sorted(glob.glob("/home/claude/agents/main-battery/cad/out_tower17/stl/*.stl")):
    n=os.path.basename(fn)[:-4]
    if n in("flex_ccs","fan_4020","screws_fan"): continue
    M=pv.read(fn); 
    if M.n_cells==0 or boxd(M.bounds).min()>15: continue
    tri=M.triangulate(); sub=pts[(boxd(M.bounds)<15)]
    cells,cp=tri.find_closest_cell(sub,return_closest_point=True); dd=np.linalg.norm(cp-sub,axis=1); j=dd.argmin()
    if dd[j]<12: res.append((round(float(dd[j]),2),n,sub[j].round(1).tolist()))
for r in sorted(res): print(r)
np.save("pts3d.npy",f(gu,gv))
