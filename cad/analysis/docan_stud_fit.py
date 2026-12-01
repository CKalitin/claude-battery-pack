import numpy as np, itertools
from scipy.optimize import least_squares
Z=6.0; O=np.array([180,80])
q=lambda x,y: np.array([x,y])/Z+O            # zoomed crop px -> photo px
W,L=36.7,130.3
# top face corners (x across, y along: + pole at y=-33.5 near the camera, - pole at +33.5), z=0 at the can top
C3=np.array([[-W/2,L/2,0],[W/2,L/2,0],[-W/2,-L/2,0],[W/2,-L/2,0]])
C2=np.array([q(370,68),q(894,118),q(60,2012),q(906,2052)])
vent3,vent2=np.array([0,0,0.]),q(577,845)
def rot(r):
    t=np.linalg.norm(r); 
    if t<1e-9: return np.eye(3)
    k=r/t; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def proj(p,X,pp):
    f=np.exp(p[0]); R=rot(p[1:4]); Y=X@R.T+p[4:7]; return f*Y[:,:2]/Y[:,2:3]+pp
def fit(pp,fprior,C2=C2,vent2=vent2,usevent=True):
    best=None
    for a in (-2.4,-2.1,2.1,2.4,-2.8,2.8):
        x0=np.r_[np.log(fprior),a,0.02,0.02,0,0,400]
        fun=lambda p: np.r_[(proj(p,C3,pp)-C2).ravel(), ((proj(p,vent3[None],pp)-vent2).ravel()*0.5 if usevent else []), (p[0]-np.log(fprior))/0.35*1.0]
        r=least_squares(fun,x0,loss='soft_l1'); 
        if proj(r.x,C3,pp).shape and (best is None or r.cost<best.cost) and (C3@rot(r.x[1:4]).T+r.x[4:7])[:,2].min()>0: best=r
    return best
tips={'minus':(q(630,178),q(618,352),33.5,100/Z),'plus':(q(547,1180),q(540,1350),-33.5,116/Z)}
def height(p,pp,tip,y):
    return least_squares(lambda h: (proj(p,np.array([[0,y,h[0]]]),pp)-tip).ravel(),[15.]).x[0], least_squares(lambda h:(proj(p,np.array([[0,y,h[0]]]),pp)-tip).ravel(),[15.]).cost
res=[]
for pp in ((290,250),(270,230),(310,270),(290,290)):
    for f in (400,550,750):
        b=fit(np.array(pp,float),f)
        row=[pp,f,round(float(np.exp(b.x[0]))),round(float(np.sqrt(2*b.cost/10)),2)]
        for n,(tip,base,y,dia) in tips.items():
            h,c=height(b.x,np.array(pp,float),tip,y); hb,_=height(b.x,np.array(pp,float),base,y)
            X=np.array([[-3,y,h],[3,y,h]]); d=np.linalg.norm(np.diff(proj(b.x,X,np.array(pp,float)),axis=0)); row+= [n,'tip',round(h,1),'base',round(hb,1),'6mm should be px',round(float(d),1),'is',round(dia,1)]
        res.append(row); print(*row)
