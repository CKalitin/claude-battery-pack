import json,sys,time
import numpy as np
from shapely.geometry import Polygon
from shapely import affinity as A
from scipy.signal import fftconvolve
from PIL import Image,ImageDraw
import random
P=Polygon(json.load(open('/home/claude/agents/pcb/cad/flex_outline17.json'))['outline']).buffer(0)
r=float(1); G=2.0   # 1 mm raster, 2 mm gap
def ras(p):
    p=A.translate(p,-p.bounds[0],-p.bounds[1]); w,h=p.bounds[2:]
    im=Image.new('1',(int(w)+2,int(h)+2)); ImageDraw.Draw(im).polygon([(x,y) for x,y in p.exterior.coords],fill=1); return np.array(im).astype(np.float32)
base=P; fat=P.buffer(G/2+0.35)
rots=[int(a) for a in sys.argv[2].split(',')]; seed=int(sys.argv[1]); random.seed(seed)
M={a:ras(A.rotate(fat,a,origin=(0,0))) for a in rots}
if __name__=='__main__':
    t0=time.time(); best=None
    while time.time()-t0<45:
        W=random.choice(range(465,760,8)); H0=520
        if W>H0+400: continue
        occ=np.zeros((H0,W),np.float32); ok=True; pl=[]; top=0
        for k in range(5):
            cand=[]
            for a in random.sample(rots,min(len(rots),2)):
                m=M[a]
                if m.shape[1]>W or m.shape[0]>H0: continue
                c=fftconvolve(occ,m[::-1,::-1],mode='valid')
                ys,xs=np.where(c<0.5)
                if len(ys)==0: continue
                bot=np.maximum(ys+m.shape[0],top)
                s=bot+ (0.02*xs if random.random()<.5 else 0.02*(W-xs))+0.05*ys
                i=np.argmin(s); cand.append((s[i],a,ys[i],xs[i]))
            if not cand: ok=False;break
            _,a,y,x=min(cand); m=M[a]; occ[y:y+m.shape[0],x:x+m.shape[1]]+=m; top=max(top,y+m.shape[0]); pl.append((a,int(x),int(y)))
        if not ok: continue
        ys,xs=np.where(occ>0); w=xs.max()-xs.min()+1; h=ys.max()-ys.min()+1
        if best is None or w*h<best[0]: best=(int(w*h),int(w),int(h),pl)
    print(rots,seed,best[:3],'x%.2f'%(5*460*110.7/best[0]),best[3])
    im=Image.new('RGB',(best[1]+60,best[2]+60),'white')
    cols=[(220,120,30),(40,120,200),(60,160,80),(170,70,170),(200,50,60)]
    A0=np.full((900,1200,3),255,np.uint8)
    for (a,x,y),c in zip(best[3],cols):
        m=M[a]>0; A0[y:y+m.shape[0],x:x+m.shape[1]][m]=c
    Image.fromarray(A0[:best[2]+20,:best[1]+80]).save(f'{sys.path[0]}/n_{seed}.png')
