"""Grid path search (F.Cu, B.Cu) for power nets at full width; 0.25 mm grid. pr.route(board, net, width, start(x,y,layer set), targets, clr(netname)->mm)"""
import pcbnew,math,heapq,numpy as np
VR=.4
CLIPS=[((82.95,89.3,24.28,30.72),'+BATT'),((99.3,105.65,24.28,30.72),'Net-(J203-Pin_2)'),((99.3,105.65,12.78,19.22),'Net-(J203-Pin_4)'),((82.95,89.3,12.78,19.22),'/LOAD_P')]   # brass fuse-clip bases: only mask under them
SOFT=set()   # (x,y) of GND stitching vias that may be deleted
m=pcbnew.ToMM;G=.25;X0,Y0=-106,-1;NX,NY=int(216/G),int(68/G)
F,B=pcbnew.F_Cu,pcbnew.B_Cu
def seg_mask(x1,y1,x2,y2,r):
    xs=(np.arange(NX)*G+X0)[:,None];ys=(np.arange(NY)*G+Y0)[None,:];dx,dy=x2-x1,y2-y1;L=dx*dx+dy*dy or 1e-9;u=np.clip(((xs-x1)*dx+(ys-y1)*dy)/L,0,1);return np.hypot(x1+u*dx-xs,y1+u*dy-ys)<r
def obstacles(b,net,w,clr,skip=()):
    occ=[np.zeros((NX,NY),bool),np.zeros((NX,NY),bool)]; vocc=np.zeros((NX,NY),bool)
    for t in b.GetTracks():
        n=t.GetNetname()
        if n==net or n in skip: continue
        s,e=t.GetStart(),t.GetEnd();x1,y1,x2,y2=m(s.x)-205,m(s.y)-100,m(e.x)-205,m(e.y)-100
        c=clr(n)
        if n=='GND' and t.GetClass()=='PCB_VIA' and (round(x1,2),round(y1,2)) in SOFT: continue
        if t.GetClass()=='PCB_VIA':
            r=m(t.GetWidth(F))/2
            for k in(0,1): occ[k]|=seg_mask(x1,y1,x1,y1,r+w/2+c)
            vocc|=seg_mask(x1,y1,x1,y1,r+VR+c)
        else:
            k=0 if t.GetLayer()==F else 1 if t.GetLayer()==B else None
            if k is None: continue
            occ[k]|=seg_mask(x1,y1,x2,y2,m(t.GetWidth())/2+w/2+c); vocc|=seg_mask(x1,y1,x2,y2,m(t.GetWidth())/2+VR+c)
    for f in b.GetFootprints():
        for p in f.Pads():
            n=p.GetNetname()
            if n==net and n:
                if p.GetAttribute()==pcbnew.PAD_ATTRIB_SMD:
                    bb=p.GetBoundingBox();px,py=m(p.GetPosition().x)-205,m(p.GetPosition().y)-100;vocc|=np.hypot(np.maximum(np.abs((np.arange(NX)*G+X0)[:,None]-px)-m(bb.GetWidth())/2,0),np.maximum(np.abs((np.arange(NY)*G+Y0)[None,:]-py)-m(bb.GetHeight())/2,0))<VR+.12
                continue
            bb=p.GetBoundingBox();x,y=m(p.GetPosition().x)-205,m(p.GetPosition().y)-100;hx,hy=m(bb.GetWidth())/2,m(bb.GetHeight())/2
            c=clr(n) if n else .35
            for k,l in((0,F),(1,B)):
                if p.IsOnLayer(l) or p.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH or p.GetDrillSize().x>0:
                    xs=(np.arange(NX)*G+X0)[:,None];ys=(np.arange(NY)*G+Y0)[None,:]
                    d=np.hypot(np.maximum(np.abs(xs-x)-hx,0),np.maximum(np.abs(ys-y)-hy,0));occ[k]|=d<w/2+c
                    if k==0: vocc|=d<VR+c
    for z in b.Zones():
        if z.GetIsRuleArea() and (z.GetDoNotAllowTracks()):
            o=z.Outline()
            for l,k in((F,0),(B,1)):
                if z.IsOnLayer(l):
                    bb=z.GetBoundingBox();xs=(np.arange(NX)*G+X0)[:,None];ys=(np.arange(NY)*G+Y0)[None,:]
                    x,y=(m(bb.GetLeft())+m(bb.GetRight()))/2-205,(m(bb.GetTop())+m(bb.GetBottom()))/2-100;hx,hy=m(bb.GetWidth())/2,m(bb.GetHeight())/2
                    occ[k]|=np.hypot(np.maximum(np.abs(xs-x)-hx,0),np.maximum(np.abs(ys-y)-hy,0))<w/2
        elif not z.GetIsRuleArea() and z.GetNetname() not in('GND','') and z.GetNetname()!=net:
            for l,k in((F,0),(B,1)):
                if z.IsOnLayer(l):
                    bb=z.GetBoundingBox();xs=(np.arange(NX)*G+X0)[:,None];ys=(np.arange(NY)*G+Y0)[None,:]
                    from matplotlib.path import Path
                    o=z.Outline().Outline(0);pts=[(m(o.CPoint(i).x)-205,m(o.CPoint(i).y)-100) for i in range(o.PointCount())]
                    gx,gy=np.meshgrid(np.arange(NX)*G+X0,np.arange(NY)*G+Y0,indexing='ij');ins=Path(pts).contains_points(np.c_[gx.ravel(),gy.ravel()]).reshape(NX,NY);from scipy.ndimage import binary_dilation
                    occ[k]|=binary_dilation(ins,iterations=int((w/2+clr(z.GetNetname()))/G))
    for (x0,x1,y0,y1),own in CLIPS:
        if own==net: continue
        xs=(np.arange(NX)*G+X0)[:,None];ys=(np.arange(NY)*G+Y0)[None,:]
        d=np.hypot(np.maximum(np.maximum(x0-xs,xs-x1),0),np.maximum(np.maximum(y0-ys,ys-y1),0));occ[0]|=d<w/2+1.05;vocc|=d<VR+1.05
    e=np.zeros((NX,NY),bool);xs=(np.arange(NX)*G+X0)[:,None];ys=(np.arange(NY)*G+Y0)[None,:];e|=(xs<-104.6+w/2)|(xs>107.9-w/2)|(ys<.6+w/2)|(ys>64.4-w/2)
    occ[0]|=e;occ[1]|=e;return occ,vocc
def route(b,net,w,S,T,clr,skip=(),viacost=8):
    occ,vocc=obstacles(b,net,w,clr,skip);ix=lambda x,y:(int(round((x-X0)/G)),int(round((y-Y0)/G)));TS={(ix(x,y),k) for x,y,k in T}
    q=[];best={};par={}
    for x,y,k in S: c=(ix(x,y),k);heapq.heappush(q,(0,0,c));best[c]=0
    tx=[a for a,_ in TS]
    h=lambda c:min(math.hypot(c[0][0]-a[0],c[0][1]-a[1]) for a in tx)*G
    while q:
        f,g,c=heapq.heappop(q)
        if g>best.get(c,1e9)+1e-9: continue
        if c in TS:
            p=[c]
            while p[-1] in par:p.append(par[p[-1]])
            route.occ=occ;return [((i*G+X0,j*G+Y0),k) for (i,j),k in p[::-1]]
        (i,j),k=c
        for di in(-1,0,1):
            for dj in(-1,0,1):
                if not(di or dj): continue
                a=i+di,j+dj
                if not(0<=a[0]<NX and 0<=a[1]<NY): continue
                n=(a,k)
                near=min((abs(a[0]-t[0])+abs(a[1]-t[1]) for t in tx),default=99)<3 or any(abs(a[0]-ix(x,y)[0])+abs(a[1]-ix(x,y)[1])<3 for x,y,_ in S)
                if occ[k][a] and not near: continue
                ng=g+math.hypot(di,dj)*G
                if ng<best.get(n,1e9)-1e-9: best[n]=ng;par[n]=c;heapq.heappush(q,(ng+h(n),ng,n))
        if not vocc[i,j] and not occ[1-k][i,j]:
            n=((i,j),1-k);ng=g+viacost
            if ng<best.get(n,1e9)-1e-9: best[n]=ng;par[n]=c;heapq.heappush(q,(ng+h(n),ng,n))
    return None
def pull(p,occ):
    out=[p[0]];i=0
    def free(a,c,k):
        n=int(math.dist(a,c)/.1)+1
        for t in range(n+1):
            x,y=a[0]+(c[0]-a[0])*t/n,a[1]+(c[1]-a[1])*t/n;i_,j_=int(round((x-X0)/G)),int(round((y-Y0)/G))
            if occ[k][i_,j_]: return False
        return True
    while i<len(p)-1:
        j=i+1
        if p[j][1]!=p[i][1]: out.append(p[j]);i=j;continue
        while j+1<len(p) and p[j+1][1]==p[i][1] and free(p[i][0],p[j+1][0],p[i][1]): j+=1
        out.append(p[j]);i=j
    return out
def simp(p):
    out=[]
    for k in range(len(p)):
        if 0<k<len(p)-1 and p[k][1]==p[k-1][1]==p[k+1][1]:
            (x0,y0),(x1,y1),(x2,y2)=p[k-1][0],p[k][0],p[k+1][0]
            if abs((x1-x0)*(y2-y1)-(y1-y0)*(x2-x1))<1e-9: continue
        out.append(p[k])
    return out
