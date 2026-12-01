import numpy as np
from scipy.optimize import least_squares
exec(open('/home/claude/renders/stud_fit.py').read().split("tips=")[0])
th=np.linspace(0,2*np.pi,73)[:-1]
def ell(p,pp,xy,r,z):
    X=np.c_[xy[0]+r*np.cos(th),xy[1]+r*np.sin(th),np.full(72,z)]; Y=proj(p,X,pp); return Y
def box_(Y): return Y[:,0].min(),Y[:,0].max(),Y[:,1].min(),Y[:,1].max()
V=(q(415,845)[0],q(738,845)[0],q(577,713)[1],q(577,975)[1])        # vent ellipse extents (blue edge), photo px
def run(pp,wv,fp=550,wf=0.2):
    best=None
    for a in (-2.4,-2.1,2.1,2.4):
        x0=np.r_[np.log(fp),a,.02,.02,0,0,400,10.0]
        def fun(p):
            r=[(proj(p,C3,pp)-C2).ravel(),(proj(p,vent3[None],pp)-np.array([(V[0]+V[1])/2,(V[2]+V[3])/2])).ravel()*0]
            b=box_(ell(p,pp,(0,0),p[7],0.0)); r.append(np.array([b[0]-V[0],b[1]-V[1],b[2]-V[2],b[3]-V[3]])*wv); r.append([(p[0]-np.log(fp))/wf]); return np.concatenate(r)
        s=least_squares(fun,x0)
        if (C3@rot(s.x[1:4]).T+s.x[4:7])[:,2].min()>0 and (best is None or s.cost<best.cost): best=s
    return best
tips={'minus':(q(630,178),q(618,352),33.5,100/Z),'plus':(q(547,1180),q(540,1350),-33.5,116/Z)}
def h_at(p,pp,pt,y): 
    s=least_squares(lambda h:(proj(p,np.array([[0,y,h[0]]]),pp)-pt).ravel(),[15.]); return s.x[0],np.sqrt(2*s.cost)
for wv in (0.0,0.5,1.0,2.0):
    for pp in ((290,250),(252,231)):
        pp=np.array(pp,float); b=run(pp,wv); p=b.x
        e=box_(ell(p,pp,(0,0),p[7],0)); asp=(e[3]-e[2])/(e[1]-e[0])
        row=[f'wv {wv} pp {pp.astype(int)} f {np.exp(p[0]):.0f} corners rms {np.sqrt(np.mean((proj(p,C3,pp)-C2)**2)):.2f}px ventR {p[7]:.1f} asp {asp:.3f} (measured {(V[3]-V[2])/(V[1]-V[0]):.3f})']
        for n,(tip,base,y,dia) in tips.items():
            ht,et=h_at(p,pp,tip,y); hb,eb=h_at(p,pp,base,y); row.append(f'{n}: tip z {ht:.1f} (miss {et:.1f}px) base z {hb:.1f}; stud {ht-hb:.1f}')
            X=np.array([[-3,y,ht],[3,y,ht]]); d=np.linalg.norm(np.diff(proj(p,X,pp),axis=0)); row.append(f'6mm={d:.1f}px vs {dia:.1f}')
        print(' | '.join(row))
