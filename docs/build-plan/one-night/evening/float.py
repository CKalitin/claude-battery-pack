# Point 3: sideways room at home height between the wired bay and everything else, by direction. 0.25 mm cells, 1 mm slabs. Contacts present at zero shift are left out.
import trimesh,numpy as np,glob,os
D='/home/claude/agents/main-battery/cad/out_tower17/stl/'; G=.25; OFF=np.array([-215,-110]); N=(1720,880)
M={os.path.basename(f)[:-4]:trimesh.load(f) for f in glob.glob(D+'*.stl')}
bay=('g10_bay','shunt_bar','shunt_pcb','bus_mod','contactor','hw_ct','nut_ct','sb175_housing','hw_sb','bs2151_body','bolt_foot','bolt_nodeB','bolt_2151')
fix=('bus_pack','bolt_nodeA','bolt_5191','deck1','posts_d2','charger','chg_','deck2','inverter','bms_','plug_c13','body_half_A','screws_deck1','screws_chg','bay_standoffs')
def cells(k):
    p=np.vstack([trimesh.sample.sample_surface(M[k],int(min(max(M[k].area*25,3000),3e6)),seed=1)[0],M[k].vertices]); p=p[(p[:,2]>222)&(p[:,2]<345)]
    ij=np.floor((p[:,:2]-OFF)/G).astype(int); return np.unique(np.c_[ij,np.floor(p[:,2]-222).astype(int)],axis=0)
F={}; idx=np.full((*N,124),-1,np.int16); fn=[k for k in M if k.startswith(fix)]
for n,k in enumerate(fn):
    c=cells(k); idx[c[:,0],c[:,1],c[:,2]]=n
for lab,dx,dy in(('bay toward +y',0,1),('bay toward -y',0,-1)):
    out={}
    for a in [k for k in M if k.startswith(bay)]:
        c=cells(a); base=set(idx[c[:,0],c[:,1],c[:,2]].tolist())
        for s in range(1,17):
            h=idx[c[:,0]+dx*s,c[:,1]+dy*s,c[:,2]]
            for n in set(h.tolist())-base-{-1}: out.setdefault((a,fn[n]),s*G)
    print(lab,sorted((v,k) for k,v in out.items())[:8],flush=True)
