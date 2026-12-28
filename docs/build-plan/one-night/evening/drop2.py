# Whole inner pack (module, both decks, bay, wired) lowered into the shell, plates parked 32.55 mm out. Height maps, 0.25 mm grid.
import trimesh, numpy as np, glob, os
from scipy.ndimage import distance_transform_edt as edt
D='/home/claude/agents/main-battery/cad/out_tower17/stl/'; G=0.25; X0,Y0=-215,-110; NX,NY=int(430/G),int(220/G)
M={os.path.basename(f)[:-4]:trimesh.load(f) for f in glob.glob(D+'*.stl')}
def pts(m,dens): 
    p,_=trimesh.sample.sample_surface(m,int(min(max(m.area*dens,4000),4e6)),seed=1); return np.vstack([p,m.vertices])
def ij(p): return np.clip(((p[:,0]-X0)/G).astype(int),0,NX-1),np.clip(((p[:,1]-Y0)/G).astype(int),0,NY-1)
def top(ps):
    h=np.full((NX,NY),-1e3)
    for p in ps: np.maximum.at(h,ij(p),p[:,2])
    return h
BODY=('body_half','side_pads','pem_body_lid','pem_bond_clinch','pe_nut_B','pe_nut_AR','pe_ring_B','pe_ring_AR','w_pe_brl_B','w_pe_brl_AR')
PF=('plate_front','pe_nut_F','pe_ring_F','w_pe_brl_F'); PR=('plate_rear','flex_strip','pe_nut_R','pe_ring_R','w_pe_brl_R'); LEDS=('ledboard','diffuser','panel_spacers')
SKIP=BODY+PF+PR+LEDS+('lid','pem_lid','panel_','ant_','feet','screws_front','screws_rear','screws_lid','screws_panel','screws_hold','screws_fan','fan_','plug_led','plug_cn500','plug_j8','w_h4','w_a','w_h7','w_h2b','w_pe','tie_w_a','tie_w_h4','flex_ccs','ring_chassis','w_ring_chassis','screws_h201')
sp=[]; tags=[]
for k,m in M.items():
    if k.startswith(BODY+PF+PR):
        p=pts(m,40 if m.area<2e4 else (14 if 'body' in k else 5))
        sh=32.55 if k.startswith(PF) else -32.55 if k.startswith(PR) else 0
        p=p+[sh,0,0]; p=p[p[:,2]>-20]; sp.append(p); tags.append(k)
maps={k:top([p]) for k,p in zip(tags,sp)}
S=np.max(np.stack(list(maps.values())),0)
inner={k:m for k,m in M.items() if not k.startswith(SKIP)}
print(len(inner),'inner parts,',len(tags),'shell parts')
def run(inner,S,maps,n):
    out=[]
    for k,m in inner.items():
        p=pts(m,40 if m.area<2e4 else 14); best=(99,)
        for a in np.arange(p[:,2].min(),p[:,2].max()+.01,8.0):
            q=p[(p[:,2]>=a)&(p[:,2]<=a+8)]
            if not len(q): continue
            b=S>a+ (8 if p[:,2].max()-p[:,2].min()>8 else 0)
            if not b.any(): continue
            i,j=ij(q); x0,x1,y0,y1=max(i.min()-40,0),i.max()+41,max(j.min()-40,0),j.max()+41
            sub=b[x0:x1,y0:y1]
            if not sub.any(): continue
            d,ix=edt(~sub,return_indices=True); dd=d[i-x0,j-y0]; t=dd.argmin()
            if dd[t]*G<best[0]:
                u,v=ix[0][i[t]-x0,j[t]-y0]+x0,ix[1][i[t]-x0,j[t]-y0]+y0
                best=(round(float(dd[t]*G),2),k,max(maps,key=lambda z:maps[z][u,v]),np.round(q[t],0).tolist())
        if best[0]<6: out.append(best)
    for o in sorted(out,key=lambda t:t[0])[:n]: print(' ',o)
print('--- inner pack into shell, least sideways gap (mm, grid 0.25)'); run(inner,S,maps,40)
print('--- then LED board + diffuser straight down, against inner pack + parked front plate + body')
im={k:top([pts(m,30)]) for k,m in inner.items() if m.bounds[1,0]>145}; im.update({k:v for k,v in maps.items()})
run({k:m for k,m in M.items() if k.startswith(LEDS)},np.max(np.stack(list(im.values())),0),im,8)
