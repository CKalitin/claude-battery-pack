import trimesh,numpy as np
D='/home/claude/agents/main-battery/cad/out_tower17/stl/'
def r(n,x,y,rad=8):
    v=trimesh.load(D+n+'.stl').vertices; d=np.linalg.norm(v[:,:2]-[x,y],axis=1); d=d[d<rad]; print(n,(x,y),'min vertex radius',d.min().round(2) if len(d) else None)
b=trimesh.load(D+'bolt_nodeA.stl'); top=b.vertices[b.vertices[:,2]>b.bounds[1,2]-1]; c=top.mean(0); print('bolt A',c.round(2),'r',np.linalg.norm(top[:,:2]-c[:2],axis=1).max().round(2))
r('shunt_bar',c[0],c[1]); r('bus_pack_neg',c[0],c[1])
b=trimesh.load(D+'bolt_5191.stl'); print('bolt 5191',b.bounds.round(1).tolist())
sd=trimesh.load(D+'screws_deck1.stl').bounds; print('deck1 screw head top',sd[1,2])
for x,y in((-149.1,-55),(-149.1,48),(151.9,-48),(151.9,55)):
    # height free above the deck in a 25 mm long, 8 mm wide lane from the screw outward (x direction), and the lowest part over it
    import glob,os
    sx=np.sign(x); lo=[]
    for f in glob.glob(D+'*.stl'):
        k=os.path.basename(f)[:-4]
        if k.startswith(('body_','plate_','lid','pem_','panel_','ant_','feet','side_pads','pe_','w_pe','diffuser','ledboard','screws_deck1','screws_front','screws_rear','screws_fan','screws_lid','screws_hold','screws_panel','fan_','plug_led','w_h4','w_a2','w_a3','w_h2b','so_deck1','deck1','tnuts','flex_')): continue
        m=trimesh.load(f); bb=m.bounds
        if bb[1,2]<224 or bb[0,2]>262 or bb[1,0]<min(x-5,x+sx*70) or bb[0,0]>max(x+sx*70,x-sx*-5) or bb[1,1]<y-5 or bb[0,1]>y+5: continue
        p,_=trimesh.sample.sample_surface(m,60000,seed=1); xr=(p[:,0]-x)*sx
        q=p[(xr>-3)&(xr<70)&(abs(p[:,1]-y)<5)&(p[:,2]>223.8)&(p[:,2]<262)]
        if len(q): lo.append((round(float(q[:,2].min()),1),k))
    print((x,y),'lowest things over the outward key lane:',sorted(lo)[:5])
