import trimesh,numpy as np
from sets import *
from scipy.spatial import cKDTree
def hexp(x,y,z0,z1,af=7.0):
    m=trimesh.creation.cylinder(af/3**.5,z1-z0,sections=6); m.apply_translation((x,y,(z0+z1)/2)); return m
def cyl(x,y,z0,z1,r):
    m=trimesh.creation.cylinder(r,z1-z0,sections=48); m.apply_translation((x,y,(z0+z1)/2)); return m
P={}
for e,x,y in (('front +12',151.8+0.1,12),('rear -12',-149.1,-12)):
    P[e]=trimesh.util.concatenate([hexp(x,y,189.8,215.3),cyl(x,y,221.6,223.8,3.8)])
for e,g in P.items():
    s=trimesh.sample.sample_surface(g,60000,seed=1)[0]; t=cKDTree(s); r=[]
    for n in N:
        if n in('deck1','module_endplates','so_deck1','screws_deck1','tnuts') or n.startswith(('body','lid','plate','panel','w_a','w_pe','pe_','tie','diff','led','cell_','inv','side','charger','deck')): continue
        m=trimesh.load(D+n+'.stl')
        if np.linalg.norm(np.maximum(0,np.maximum(m.bounds[0]-g.bounds[1],g.bounds[0]-m.bounds[1])))>25: continue
        q=np.vstack([trimesh.sample.sample_surface(m,60000,seed=1)[0],m.vertices]); r.append((round(float(t.query(q)[0].min()),1),n))
    print(e,sorted(r)[:12])
