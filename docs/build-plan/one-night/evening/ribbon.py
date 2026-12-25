# fan in its final place against the guide pin and the L-keys; room for the ribbons down both walls; film over the studs
import trimesh,numpy as np,glob,os
D='/home/claude/agents/main-battery/cad/out_tower17/stl/'
S={}
def pts(n,k=60000):
    if n not in S: S[n]=trimesh.sample.sample_surface(trimesh.load(D+n+'.stl'),k,seed=1)[0]
    return S[n]
names=[os.path.basename(f)[:-4] for f in glob.glob(D+'*.stl')]
for n in names:
    if n.startswith(('fan','screws_fan','flex_ccs','plug_cn100','mylar','w_h6','relay_body','g10_key','deck2','deck1')):
        m=trimesh.load(D+n+'.stl'); print(n,m.bounds.round(1).tolist())
f=pts('fan_8015',150000)
for nm,x,y in(('rear pin',-149.1,48),('RR strip',-149.1,-55)):
    r=np.hypot(f[:,0]-x,f[:,1]-y); print(nm,'fan nearest to axis',r.min().round(1),'at z',f[r.argmin(),2].round(1),'; within key band z 236-240:',(r[(f[:,2]>235)&(f[:,2]<241)].min().round(1) if ((f[:,2]>235)&(f[:,2]<241)).any() else None))
skip=('body','plate_','pe_','w_pe','screws_front','screws_rear','lid','screws_lid','side_pads','pem')
for lab,x0,x1 in(('rear ribbon',-84,-59),('front ribbon',60,85)):
    for sg in(1,-1):
        W=[];P=[]
        for n in names:
            v=trimesh.load(D+n+'.stl').bounds
            if v[1][0]<x0 or v[0][0]>x1 or v[1][2]<213 or v[0][2]>330: continue
            q=pts(n); q=q[(q[:,0]>x0)&(q[:,0]<x1)&(q[:,2]>213)&(q[:,2]<326)&(q[:,1]*sg>40)]
            if not len(q): continue
            if n.startswith('body'): W.append((np.abs(q[:,1]).min().round(1),n))
            elif not n.startswith(skip): P.append((np.abs(q[:,1]).max().round(1),n,q[np.abs(q[:,1]).argmax(),2].round(0)))
        print(lab,'+y' if sg>0 else '-y','wall innermost',sorted(W)[:1],'parts outermost',sorted(P,reverse=True)[:6])
