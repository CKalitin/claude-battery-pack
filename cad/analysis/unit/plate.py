# deck 1 as a Mindlin plate (Q4, reduced shear), plain supports push only. Check against the CalculiX result in docs/module-mounting.md: .250, 5 g: 0.50 mm
import numpy as np, scipy.sparse as sp, scipy.sparse.linalg as sl
from mass import G,M
E,NU,TH,RHO=18600.,.15,6.35,1.85e-6; h=3.0; g=9.81
xs=np.arange(-156,156+.1,h); ys=np.linspace(-79,79,54); hy=ys[1]-ys[0]; nx,ny=len(xs),len(ys); X,Y=np.meshgrid(xs,ys); X=X.ravel(); Y=Y.ravel(); nid=lambda i,j:j*nx+i
CUT=[(-144.6,-114,-73,-47),(105,135.5,-26.5,10)]
def Ke():
    D=E*TH**3/12/(1-NU**2); Db=D*np.array([[1,NU,0],[NU,1,0],[0,0,(1-NU)/2]]); Ds=5/6*E/2/(1+NU)*TH*np.eye(2); K=np.zeros((12,12))
    def B(s,t):
        N=.25*np.array([(1-s)*(1-t),(1+s)*(1-t),(1+s)*(1+t),(1-s)*(1+t)]); dx=.25*np.array([-(1-t),(1-t),(1+t),-(1+t)])*2/h; dy=.25*np.array([-(1-s),-(1+s),(1+s),(1-s)])*2/hy
        b=np.zeros((3,12)); q=np.zeros((2,12)); b[0,1::3]=dx; b[1,2::3]=dy; b[2,1::3]=dy; b[2,2::3]=dx; q[0,0::3]=dx; q[0,1::3]=-N; q[1,0::3]=dy; q[1,2::3]=-N; return b,q
    a=1/3**.5
    for s in(-a,a):
        for t in(-a,a): b,_=B(s,t); K+=b.T@Db@b*h*hy/4
    b0,q=B(0,0); return K+q.T@Ds@q*h*hy, Db@b0
K0,SB=Ke(); el=[]
for j in range(ny-1):
    for i in range(nx-1):
        cx,cy=xs[i]+h/2,ys[j]+hy/2
        if not any(a<cx<b and c<cy<d for a,b,c,d in CUT): el.append([nid(i,j),nid(i+1,j),nid(i+1,j+1),nid(i,j+1)])
el=np.array(el); dof=np.stack([3*el,3*el+1,3*el+2],2).reshape(len(el),12); I=np.repeat(dof,12,1).ravel(); J=np.tile(dof,(1,12)).ravel()
K=sp.csr_matrix((np.tile(K0.ravel(),len(el)),(I,J)),shape=(3*nx*ny,)*2); used=np.unique(el)
near=lambda x,y,r=4.2:(lambda q:q if len(q) else used[[np.hypot(X[used]-x,Y[used]-y).argmin()]])(used[np.hypot(X[used]-x,Y[used]-y)<r])
BAY=[(-135,-27),(-55,-72),(40,-72),(90,-73),(86,-25)]; D2=[(-132,-6),(-143,28),(-37,-28),(115,74)]; CH=[(-107,-9),(-107,71),(45.7,-9),(45.7,71)]; CHS=[(-77.4,-28),(32,-28)]
def spread(pts,F,c):       # rigid body on points: vertical loads that give force F (3) acting at c (z above deck mid plane)
    P=np.array(pts,float); A=np.vstack([np.ones(len(P)),P[:,0],P[:,1]]); z=c[2]
    # moments: vertical fz_i with sum=Fz, sum x fz = Fz*cx - Fx*z, sum y fz = Fz*cy - Fy*z   (tipping toward the push loads the far side)
    b=np.array([F[2],F[2]*c[0]-F[0]*z,F[2]*c[1]-F[1]*z]); return np.linalg.lstsq(A,b,rcond=None)[0]
def solve(screw,rest,a):   # a: acceleration felt, in g (x,y,z)
    f=np.zeros(3*nx*ny)
    for nm,pts in (('bay',BAY),('deck2',D2),('charger',CH)):
        m,c=G[nm]; cc=np.array([c[0],c[1],c[2]-218.4]); F=m*g*np.array(a)
        for p,v in zip(pts,spread(pts,F,cc)): q=near(*p); f[3*q]+=v/len(q)
    q=np.bincount(el.ravel(),minlength=nx*ny)*h*hy/4*TH*RHO*g*a[2]; f[0::3]+=q
    act=list(rest)
    for _ in range(12):
        fx=np.unique(np.concatenate([near(*p) for p in screw]+[near(*p) for p in act]))*3
        free=np.setdiff1d(np.concatenate([3*used,3*used+1,3*used+2]),fx); u=np.zeros(3*nx*ny); u[free]=sl.spsolve(K[free][:,free].tocsc(),f[free]); R=K@u-f
        rx={p:R[3*near(*p)].sum() for p in list(screw)+act}
        new=[p for p in rest if (p in act and rx[p]>0) or (p not in act and u[3*near(*p)].mean()<-1e-4)]
        if new==act: break
        act=new
    w=u[0::3]; Mx=(SB@u[dof].T).T; s=6/TH**2*np.sqrt(Mx[:,0]**2+Mx[:,1]**2-Mx[:,0]*Mx[:,1]+3*Mx[:,2]**2)
    return w,s,rx
OLD=([(151.8,-48),(151.8,55),(-149.1,-55),(-149.1,48)],[]); NEW=([(151.8,12),(151.8,55),(-149.1,-12),(-149.1,48)],[(151.8,-48),(-149.1,-55)])
if __name__=='__main__':
    print({k:(round(v[0],2),v[1].round(0).tolist()) for k,v in G.items()},'unit',round(M,2))
    for nm,a in (('1 g down',(0,0,-1)),('3 g down',(0,0,-3)),('3 g +y & 1 g down',(0,3,-1)),('3 g -y & 1 g down',(0,-3,-1)),('3 g +x & 1 g down',(3,0,-1)),('3 g -x & 1 g down',(-3,0,-1)),('3 g up (net)',(0,0,3))):
        for t,(sc,re) in (('now ',OLD),('unit',NEW)):
            w,s,rx=solve(sc,re,a); wa=w[near(-134,-47)].mean(); W=lambda x,y:w[near(x,y,6)].mean()
            print(f'{nm:18s} {t} max down {-w[used].min():.3f} up {w[used].max():.3f} mm, stress 99.5% {np.percentile(s,99.5):.1f} max {s.max():.1f} MPa; edge at node A {W(-134,-44):+.3f} at contactor {W(141,-47):+.3f} foot {W(143,-10):+.3f}; reactions',{(round(k[0]),round(k[1])):round(float(v),1) for k,v in rx.items()})
