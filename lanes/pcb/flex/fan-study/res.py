import pcbnew,collections,math
def scan(fn):
    b=pcbnew.LoadBoard(fn); R=collections.defaultdict(float); L=collections.defaultdict(float)
    for t in b.GetTracks():
        if t.GetClass()!="PCB_TRACK" or t.GetLayer()!=pcbnew.F_Cu: continue
        x=t.GetPosition().x/1e6-340; 
        if (t.GetStart().x+t.GetEnd().x)/2e6-340>-135: continue
        l=t.GetLength()/1e6; n=t.GetNetname(); w=t.GetWidth()/1e6
        if n=="GND": n="GND%.1f"%w
        L[n]+=l; R[n]+=1.72e-8*l*1e-3/(w*1e-3*35e-6)
    bb=b.GetBoardEdgesBoundingBox(); v=[t for t in b.GetTracks() if (t.GetClass()=="PCB_VIA" or t.GetLayer()==pcbnew.B_Cu) and t.GetPosition().x/1e6-340<-135]
    print(fn,bb.GetWidth()/1e6,bb.GetHeight()/1e6,"tail vias/B.Cu",len(v)); return L,R
a=scan("old/flex.kicad_pcb"); c=scan("flex.kicad_pcb")
for n in c[0]: print(n,"L",round(a[0][n],1),round(c[0][n],1),"tail R",round(a[1][n],3),round(c[1][n],3),"dR",round(c[1][n]-a[1][n],3),"dV@0.1A mV",round(100*(c[1][n]-a[1][n]),1))
