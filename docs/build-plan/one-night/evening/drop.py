# One bench-built inner pack (module + deck 1 + bay + deck 2, all wired) lowered into the shell with both plates parked 32.55 mm out.
# Vertical insertion: an inner point at z meets every shell point above it in the same column. Reports least sideways gap per inner part.
import trimesh, numpy as np, glob, os
from scipy.spatial import cKDTree
D='/home/claude/agents/main-battery/cad/out_tower17/stl/'
M={os.path.basename(f)[:-4]:trimesh.load(f) for f in glob.glob(D+'*.stl')}
rng=np.random.default_rng(1)
def pts(m,dens=12):
    n=int(min(m.area*dens,2.5e6))+200
    p,_=trimesh.sample.sample_surface(m,n,seed=1); return np.vstack([p,m.vertices])
SH0=('body_half','side_pads','pem_body_lid','pem_bond_clinch','pe_nut_BF','pe_nut_BR','pe_nut_AR','pe_ring_BF','pe_ring_BR','pe_ring_AR','w_pe_brl_BF','w_pe_brl_BR','w_pe_brl_AR')
PF=('plate_front','pe_nut_F','pe_ring_F','w_pe_brl_F'); PR=('plate_rear','flex_strip','pe_nut_R','pe_ring_R','w_pe_brl_R')
LEDS=('ledboard','diffuser','panel_spacers','screws_panelmount')
LATE=PF+PR+SH0+LEDS+('lid','pem_lid','panel_in','panel_out','panel_push','ant_','feet','screws_front','screws_rear','screws_lid','screws_panel','screws_hold','screws_fan','fan_','plug_led','plug_cn500','plug_j8','plug_j1','w_h4','w_a1','w_a2','w_a3','w_h7','w_h2b','w_pe','tie_w_a','tie_w_h4','flex_ccs','ring_chassis','w_ring_chassis','screws_h201')
shell=[]
names=[]
for k,m in M.items():
    if k.startswith(SH0+PF+PR):
        p=pts(m,12 if not k.startswith('plate') else 4)
        if k.startswith(PF): p=p+[32.55,0,0]
        if k.startswith(PR): p=p-[32.55,0,0]
        shell.append(p); names+= [k]*len(p)
S=np.vstack(shell); N=np.array(names)
inner={k:m for k,m in M.items() if not k.startswith(LATE)}
print(len(inner),'inner parts')
def gaps(inner,S,N,lim=6):
    out=[]
    for k,m in inner.items():
        p=pts(m,10)
        # bands of inner z, so a low shell feature is not counted against a part above it
        best=(99,)
        z0=p[:,2].min(); 
        for a in np.arange(z0,p[:,2].max()+1e-6,4.0):
            q=p[(p[:,2]>=a)&(p[:,2]<a+4.0)]
            s=S[:,2]>a+4.0 if (p[:,2].max()-z0)>4 else S[:,2]>z0
            if not len(q) or not s.any(): continue
            xy=S[s][:,:2]; nn=N[s]
            lo=q[:,:2].min(0)-lim; hi=q[:,:2].max(0)+lim
            c=((xy>=lo)&(xy<=hi)).all(1)
            if not c.any(): continue
            d,i=cKDTree(xy[c]).query(q[:,:2],distance_upper_bound=lim)
            j=d.argmin()
            if d[j]<best[0]: best=(round(float(d[j]),2),k,nn[c][i[j]],np.round(q[j],0).tolist())
        if best[0]<lim: out.append(best)
    return sorted(out,key=lambda t:t[0])
print('--- inner pack into shell'); 
for g in gaps(inner,S,N)[:45]: print(g)
print('--- LED board + diffuser down afterwards, against inner pack')
ip=[];nn=[]
for k,m in inner.items():
    if m.bounds[1,0]>140: p=pts(m,10); ip.append(p); nn+=[k]*len(p)
led={k:m for k,m in M.items() if k.startswith(LEDS[:3])}
for g in gaps(led,np.vstack(ip),np.array(nn))[:12]: print(g)
