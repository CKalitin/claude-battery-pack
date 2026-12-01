"""Shortest copper path J203.2 -> nearest F201.1 pad through the filled B+ pour (F.Cu and In2), grid 0.1 mm."""
import pcbnew,math,heapq,numpy as np
from matplotlib.path import Path
m=pcbnew.ToMM;b=pcbnew.LoadBoard('stepB.kicad_pcb');pcbnew.ZONE_FILLER(b).Fill(b.Zones());G=.1
P=lambda r,n:[(m(p.GetPosition().x)-205,m(p.GetPosition().y)-100) for p in b.FindFootprintByReference(r).Pads() if p.GetNumber()==n]
s=P('J203','2')[0];T=P('F201','1')
for z in b.Zones():
    if z.GetNetname()!='Net-(J203-Pin_2)': continue
    for l in z.GetLayerSet().Seq():
        p=z.GetFilledPolysList(l);X0,Y0=80,20;gx,gy=np.meshgrid(np.arange(X0,110,G),np.arange(Y0,60,G),indexing='ij');ins=np.zeros(gx.shape,bool)
        for i in range(p.OutlineCount()):
            o=p.Outline(i);ins|=Path([(m(o.CPoint(k).x)-205,m(o.CPoint(k).y)-100) for k in range(o.PointCount())]).contains_points(np.c_[gx.ravel(),gy.ravel()]).reshape(gx.shape)
        for q in [s]+T: ins|=np.hypot(gx-q[0],gy-q[1])<1.35
        ix=lambda q:(int(round((q[0]-X0)/G)),int(round((q[1]-Y0)/G)));S=ix(s);D={S:0};h=[(0,S)]
        while h:
            d,c=heapq.heappop(h)
            if d>D[c]: continue
            for di in(-2,-1,0,1,2):
                for dj in(-2,-1,0,1,2):
                    if math.gcd(di,dj)!=1: continue
                    n=(c[0]+di,c[1]+dj)
                    if 0<=n[0]<ins.shape[0] and 0<=n[1]<ins.shape[1] and ins[n] and d+math.hypot(di,dj)*G<D.get(n,1e9): D[n]=d+math.hypot(di,dj)*G;heapq.heappush(h,(D[n],n))
        print(b.GetLayerName(l),[round(D.get(ix(t),-1),1) for t in T])
