import trimesh, numpy as np, glob, os
D='/home/claude/agents/main-battery/cad/out_tower17/stl/'
M={os.path.basename(f)[:-4]:trimesh.load(f) for f in glob.glob(D+'*.stl') if 'plate_' not in f}
OFF=('body_','lid','pem_','panel_','ant_','feet','side_pads','pe_','w_pe','diffuser','ledboard','screws_front','screws_rear','screws_lid','screws_hold','screws_fan','fan_','plug_led','w_h4','w_a','w_h7','plug_cn500','tie_w_a','tie_w_h4','strap_main','nut_strap','nut_foot','hw_foot','ring_pos_bplus','w_ring_bplus','w_h2_bplus','tie_post','bs5191_','nut_5191','bolt_5191','g10_key','flex_ccs')
I={k:v for k,v in M.items() if not k.startswith(OFF)}
def near(x,y,z,r,skip=()):
    out=[]
    for k,m in I.items():
        if skip and k.startswith(skip): continue
        b=m.bounds
        if b[1,2]<z or b[0,0]>x+r or b[1,0]<x-r or b[0,1]>y+r or b[1,1]<y-r: continue
        t=m.triangles; f=t[t[:,:,2].max(1)>z][:,:,:2]
        if not len(f): continue
        # min plan distance point->triangle edges, 0 if inside
        P=np.array([x,y]); d=1e9
        for i in range(3):
            a=f[:,i]; e=f[:,(i+1)%3]-a; L=(e**2).sum(1); u=np.clip(((P-a)*e).sum(1)/np.where(L>0,L,1),0,1)
            d=min(d,np.linalg.norm(a+u[:,None]*e-P,axis=1).min())
        c=[(lambda e,g:e[:,0]*g[:,1]-e[:,1]*g[:,0])(f[:,(i+1)%3]-f[:,i],P-f[:,i]) for i in range(3)]
        if (((c[0]>1e-6)&(c[1]>1e-6)&(c[2]>1e-6))|((c[0]<-1e-6)&(c[1]<-1e-6)&(c[2]<-1e-6))).any(): d=0
        if d<r: out.append((round(float(d),2),k))
    return sorted(out)
def centers(n):
    return sorted({(round(float(q.bounds[:,0].mean()),1),round(float(q.bounds[:,1].mean()),1)) for q in M[n].split(only_watertight=False)})
print('bay top screws')
for c in centers('screws_bay_top'): print(' ',c, near(*c,M['screws_bay_top'].bounds[1,2]-.3,10,('screws_bay',)))
for n,r in(('nut_nodeA',12),('nut_5191_m10',14)):
    b=M[n].bounds; c=b.mean(0); print(n,c.round(1), near(c[0],c[1],b[0,2]+.5,r,(n,'bolt_nodeA','w_h2_gnd','ring_neg','w_ring_gnd')))
blk=[M[k] for k in M if k.startswith('bs5191_') and 'fuse' not in k]; b=trimesh.util.concatenate(blk).bounds
print('5191 plan box',b.round(1).tolist())
for k,m in I.items():
    if m.bounds[1,2]>b[0,2]+3 and not(m.bounds[0,0]>b[1,0]+3 or m.bounds[1,0]<b[0,0]-3 or m.bounds[0,1]>b[1,1]+3 or m.bounds[1,1]<b[0,1]-3): print('   near 5191 plan box:',k,m.bounds.round(1).tolist())
def hole(n,x,y,z):
    sec=M[n].section([0,0,1],[0,0,z])
    for e in sec.discrete:
        w=e.max(0)-e.min(0); c=(e.max(0)+e.min(0))/2
        if abs(c[0]-x)<6 and abs(c[1]-y)<6: print('  hole',n,'at',c.round(1)[:2],'size',w.round(2)[:2])
a=M['bolt_nodeA'].bounds.mean(0); hole('shunt_bar',a[0],a[1],float(M['shunt_bar'].bounds[:,2].mean()))
for c in centers('screws_bay_top'): hole('g10_bay',*c,248.2)
for c in centers('screws_deck1'): hole('deck1',*c,218)
for n in ('bus_pack_neg','bus_pack_pos'):
    sec=M[n].section([0,0,1],[0,0,float(M[n].bounds[0,2])+1.5]); print(n,[ (e.max(0)-e.min(0)).round(2)[:2].tolist() for e in sec.discrete])
