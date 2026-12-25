# 1) side-key room at the 4 deck-1 screws with the wired unit in the shell, plates parked 32.55 out, LED board out
# 2) fan pre-fitted on the parked rear plate: slide home against the unit  3) charger plug: room in front of it  4) unit centre of mass
import trimesh,numpy as np,glob,os
D='/home/claude/agents/main-battery/cad/out_tower17/stl/'
M={os.path.basename(f)[:-4]:trimesh.load(f) for f in glob.glob(D+'*.stl')}
out=('lid','ant_','panel_','pem_lid','feet','screws_','ledboard','diffuser','plug_led','w_a','w_h4','w_h7','bs5191','nut_5191','g10_key','strap_main','nut_foot','nut_strap','hw_foot_disc','ring_pos_bplus','bolt_5191','tie_w_a','tie_w_h4','mylar','plate_front','plate_rear','pe_nut_F','pe_nut_R','pe_ring_F','pe_ring_R','w_pe_brl','fan','flex')
P=[];N=[]
def add(k,sh=0,n=40000):
    p=trimesh.sample.sample_surface(M[k],n,seed=1)[0]+[sh,0,0]; p=p[(p[:,2]>222)&(p[:,2]<330)]; P.append(p); N.extend([k]*len(p))
for k in M:
    if not k.startswith(out): add(k,0,160000 if 'body' in k else 40000)
add('plate_front',32.55,200000); add('plate_rear',-32.55,200000); add('fan_8015',-32.55)
P=np.vstack(P);N=np.array(N)
for n,x,y in(('RR strip',-149.1,-55),('RR conv',-149.1,48),('FR strip',151.9,-48),('FR conv',151.9,55)):
    d=P-[x,y,0]; r=np.hypot(d[:,0],d[:,1]); a=np.degrees(np.arctan2(d[:,1],d[:,0]))%360
    for R in(36,58):
        s=(r>7)&(r<R)&(P[:,2]>234)&(P[:,2]<243); blk={}
        for ang in range(0,360,5):
            t=np.radians(ang); u=d[s][:,0]*np.cos(t)+d[s][:,1]*np.sin(t); v=-d[s][:,0]*np.sin(t)+d[s][:,1]*np.cos(t)
            h=(u>7)&(abs(v)<2.5)
            if h.any(): blk[ang]=N[s][h][0]
        free=[q for q in range(0,360,5) if q not in blk]
        print(n,'key leg',R,'free angles',len(free)*5,'deg:',free, 'blockers',sorted(set(blk.values()))[:7])
    s=(r<16)&(P[:,2]>224)&(P[:,2]<325)
    print('   above/around <16 mm:',{k:round(float(P[s][N[s]==k][:,2].min())) for k in set(N[s])})
f=M['fan_8015'].bounds
print('fan',f.round(1).tolist()); 
for k,m in M.items():
    if k.startswith(out) : continue
    b=m.bounds
    if b[0,0]<-150.8 and b[1,2]>229 and b[0,2]<311 and b[1,1]>-41 and b[0,1]<41: print('  beside fan path:',k,b.round(1).tolist())
for k in('term_chg_c14','charger_npb360','w_a1_c13','inverter_nts400p','contactor_gv141bax','shunt_bar','sb175_housing','bms_pcb','posts_d2'):
    if k in M: print(k,M[k].bounds.round(1).tolist())
print([ (k,M[k].bounds.round(0).tolist()) for k in M if k.startswith(('w_a1','plug','w_a2'))])
