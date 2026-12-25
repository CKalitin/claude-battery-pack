# deck-1 screws: what blocks a vertical driver, and free height above each head for a side key (bench, no shell)
import trimesh, numpy as np, glob, os
D='/home/claude/agents/main-battery/cad/out_tower17/stl/'
M={os.path.basename(f)[:-4]:trimesh.load(f) for f in glob.glob(D+'*.stl')}
SHELL=('body_','plate_','lid','pem_','panel_in','panel_out','panel_push','ant_','feet','side_pads','pe_','w_pe','diffuser','ledboard','screws_front','screws_rear','screws_lid','screws_panel','screws_hold','screws_fan','fan_','panel_','plug_led','w_h4','w_a2','w_a3','w_h7','plug_cn500','tie_w_a2','tie_w_a3','tie_w_h4')
I={k:v for k,v in M.items() if not k.startswith(SHELL)}
for k in ('deck1','deck2','g10_bay','inverter_nts400p','charger_npb360','bms_pcb','module_endplates','bus_pack_pos','bus_pack_neg','so_deck1','posts_d2','bay_standoffs','bs5191_body'):
    print(k,np.round(M[k].bounds,1).tolist())
def dist_boxcol(m,x,y,z0,z1):
    # min horizontal distance from axis to mesh surface inside z band
    s=m.submesh([np.where((m.triangles[:,:,2].max(1)>z0)&(m.triangles[:,:,2].min(1)<z1))[0]],append=True) if ((m.triangles[:,:,2].max(1)>z0)&(m.triangles[:,:,2].min(1)<z1)).any() else None
    if s is None or len(s.faces)==0: return 1e9
    zs=np.linspace(z0,z1,max(2,int((z1-z0)/2)))
    p=np.c_[np.full(len(zs),x),np.full(len(zs),y),zs]
    return float(trimesh.proximity.closest_point(s,p)[1].min())
sc=M['screws_deck1'].split(only_watertight=False)
cs=sorted({(round(float(s.bounds[:,0].mean()),1),round(float(s.bounds[:,1].mean()),1)) for s in sc})
print('screws',cs, M['screws_deck1'].bounds.round(1).tolist())
top=M['screws_deck1'].bounds[1,2]
for x,y in cs:
    r=[]
    for k,m in I.items():
        if k in('screws_deck1',): continue
        b=m.bounds
        if b[1,2]<top or b[0,0]>x+40 or b[1,0]<x-40 or b[0,1]>y+40 or b[1,1]<y-40: continue
        for (a,c,n) in ((top+.3,top+20,'low20'),(top+20,top+52,'20-52'),(top+52,400,'above')):
            d=dist_boxcol(m,x,y,a,c)
            if d<14: r.append((round(d,1),k,n))
    print((x,y),sorted(r))
