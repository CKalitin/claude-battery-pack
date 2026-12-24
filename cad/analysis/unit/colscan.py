# free radius round a vertical tool axis, by height; UNIT+module parts, lid off
import trimesh,glob,os,sys,numpy as np
D='stl/'
SKIP=('lid','ant_','w_h7','panel_','pem_lid','screws_panel.','screws_lid','w_a1_pe','w_a1_ac_in','w_a2','w_a3','w_h4_btn','tie_w_a','tie_w_h4_btn','plug_cn500','plug_j8','fan_8015','screws_fan','w_h6','flex_','w_h2b','w_ring_chassis','ring_chassis','body_half')
P={}
def pts(n):
    if n not in P:
        m=trimesh.load(D+n+'.stl'); k=int(min(400000,max(4000,m.area/0.25)))
        P[n]=np.vstack([trimesh.sample.sample_surface(m,k,seed=1)[0],m.vertices])
    return P[n]
NAMES=[os.path.basename(f)[:-4] for f in sorted(glob.glob(D+'*.stl'))]
def scan(x,y,z0,own=(),extra=(),zs=None,cut=30,skip=SKIP):
    out={}
    for n in NAMES:
        if n.startswith(skip) or n.startswith(own) or n.startswith(extra): continue
        p=pts(n); p=p[p[:,2]>z0]
        if not len(p): continue
        r=np.hypot(p[:,0]-x,p[:,1]-y); q=r<cut
        if not q.any(): continue
        i=r.argmin(); out[n]=(round(float(r.min()),1),round(float(p[q][:,2].min())),round(float(p[q][:,2].max())))
    return sorted(out.items(),key=lambda t:t[1][0])
if __name__=='__main__':
    J={'front +12':(151.8,12,224),'front +55':(151.8,55,224),'rear -12':(-149.1,-12,224),'rear +48':(-149.1,48,224),
       'node A':(-134,-59,258),'5191 M10':(123,-2,256),'strap top':(123,32.4,285),'foot M6':(143,-10,259),'H201':(-100,-16.5,324)}
    for k,(x,y,z) in J.items():
        own={'node A':('nut_nodeA','bolt_nodeA','ring_neg','w_ring_gnd'),'5191 M10':('nut_5191','bolt_5191'),'strap top':('nut_strap','bs5191','ring_pos_bplus','w_ring_bplus'),'foot M6':('nut_foot','bolt_foot','hw_foot'),'H201':('screws_h201','screws_bms')}.get(k,())
        ex=() if k in('strap top','foot M6') else ('strap_main','nut_strap_top','nut_foot','hw_foot_disc','ring_pos_bplus','w_ring_bplus')+(('bs5191_','bolt_5191','nut_5191') if k.startswith(('front','rear')) else ())
        if k=='5191 M10': ex+=('bs5191_fuse',)
        print(k,(x,y)); 
        for n,v in scan(x,y,z,own,ex)[:14]: print('    ',n,v)
