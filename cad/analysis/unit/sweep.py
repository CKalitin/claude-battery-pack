# lowering path: vertical sweep of the whole unit through everything already in the shell. Exact for vertical travel at the pixel size.
import trimesh,numpy as np,sys
from scipy.ndimage import distance_transform_edt as edt
from sets import *
PX=0.3; X0,X1,Y0,Y1=-172,182,-96,96; W,H=int((X1-X0)/PX),int((Y1-Y0)/PX)
def smp(n,zmin=None):
    m=trimesh.load(D+n+'.stl'); k=int(min(1.2e6,max(3000,m.area/0.08)))
    p=trimesh.sample.sample_surface(m,k,seed=2)[0]
    e=m.edges_unique; a,b=m.vertices[e[:,0]],m.vertices[e[:,1]]; L=np.linalg.norm(b-a,axis=1); c=np.maximum(1,(L/0.25).astype(int))
    i=np.repeat(np.arange(len(e)),c); t=(np.arange(c.sum())-np.repeat(np.cumsum(c)-c,c))/np.repeat(c,c)
    return np.vstack([p,m.vertices,a[i]+(b-a)[i]*t[:,None]])
def flexed():   # flex: only its flat part and S; the tail is taped to the rear plate
    p=smp('flex_ccs'); return p[p[:,2]<215]
def run(unit,fix,tag,rot=None,shift=(0,0,0),show=12):
    Ub=np.full(W*H,1e9,np.float32); Ul=np.full(W*H,-1,np.int16); Ft=np.full(W*H,-1e9,np.float32); Fl=np.full(W*H,-1,np.int16)
    def put(p,i,top):
        ix=((p[:,0]-X0)/PX).astype(int); iy=((p[:,1]-Y0)/PX).astype(int); ok=(ix>=0)&(ix<W)&(iy>=0)&(iy<H); j=iy[ok]*W+ix[ok]; z=p[ok,2].astype(np.float32)
        A,L=(Ft,Fl) if top else (Ub,Ul); t=np.full(W*H,-1e9 if top else 1e9,np.float32); (np.maximum if top else np.minimum).at(t,j,z)
        q=t>A if top else t<A; A[q]=t[q]; L[q]=i
    for i,n in enumerate(unit):
        p=smp(n)
        if rot is not None: p=(p-[0,0,218])@rot.T+[0,0,218]
        put(p+np.array(shift),i,False)
    for i,n in enumerate(fix):
        put(flexed() if n=='flex_flat' else (TAPE[n] if n in TAPE else smp(n)),i,True)
    Ub=Ub.reshape(H,W); Ul=Ul.reshape(H,W); Ft=Ft.reshape(H,W); Fl=Fl.reshape(H,W)
    ov=(Ub<1e8)&(Ft>-1e8); g=(Ub-Ft)[ov]; best={}
    print(f'== {tag}: straight over each other: least height gap at rest {g.min():.2f} mm')
    col=ov&(Ub<Ft-0.02)
    for a,b in {(fix[f],unit[u]) for f,u in zip(Fl[col],Ul[col])}:
        m=col&(Fl==fix.index(a))&(Ul==unit.index(b)); print(f'   IN THE WAY: {a} / {b}: {m.sum()*PX*PX:.1f} mm2, {(Ft-Ub)[m].max():.2f} deep')
    lo=max(Ub.min(),100); 
    for L in np.arange(212.0,392,2.0):
        F=Ft>L; U=Ub<L
        if not F.any() or not U.any(): continue
        d,ix=edt(~U,return_indices=True); d=d*PX
        idx=np.nonzero(F&(d<16)); dd=d[idx]
        if not len(dd): continue
        fl=Fl[idx]; ul=Ul[ix[0][idx],ix[1][idx]]
        o=np.argsort(dd); key=fl[o].astype(int)*1000+ul[o]; _,fi=np.unique(key,return_index=True)
        for k in o[fi]:
            kk=(fix[fl[k]],unit[ul[k]])
            if kk not in best or dd[k]<best[kk][0]: best[kk]=(dd[k],round(X0+idx[1][k]*PX,1),round(Y0+idx[0][k]*PX,1),L)
    for k,v in sorted(best.items(),key=lambda t:t[1][0])[:show]: print(f'   side gap {v[0]:5.2f}  {k[0]} / {k[1]} at x {v[1]} y {v[2]} z {v[3]:.0f}')
    # nearest vertical pairs
    r={}
    for a,b in {(f,u) for f,u in zip(Fl[ov],Ul[ov])}:
        m=ov&(Fl==a)&(Ul==b); gg=(Ub-Ft)[m]; r[(fix[a],unit[b])]=float(gg.min())
    for k,v in sorted(r.items(),key=lambda t:t[1])[:14]: print(f'   height gap {v:5.2f}  {k[0]} / {k[1]}')
    return best
def slab(x0,x1,y0,y1,z0,z1):
    m=trimesh.creation.box(bounds=[[x0,y0,z0],[x1,y1,z1]]); return np.vstack([trimesh.sample.sample_surface(m,200000,seed=1)[0]])
TAPE={'tape_h2b':slab(-165.75,-162.6,-60,-54,150,318),'tape_pe_la':slab(-165.75,-162.6,-84,-52,255,304),'tape_pe_lb':slab(-165.75,-162.6,52,84,255,304),'tail_taped':slab(-165.75,-164.5,17,51,215,384)}
if __name__=='__main__':
    base=FIX+['flex_flat']+list(TAPE)
    rig=[n for n in UNIT if n.startswith(RIGID)]; wr=[n for n in UNIT if n not in rig]
    print('unit',len(UNIT)); 
    run(rig,base,'rigid parts, front plate off')
    run(wr,base,'leads in final routes')
    run(UNIT,FRONT,'against LED board + front plate, if they are on first')
