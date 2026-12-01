import pcbnew,math
m=pcbnew.ToMM
def soft(b):
    pads=[(m(p.GetPosition().x)-205,m(p.GetPosition().y)-100,max(m(p.GetSize().x),m(p.GetSize().y))/2) for f in b.GetFootprints() for p in f.Pads() if p.GetNetname()=='GND']
    tr=[t for t in b.GetTracks() if t.GetClass()=='PCB_TRACK' and t.GetNetname()=='GND'];out=set()
    for t in b.GetTracks():
        if t.GetClass()!='PCB_VIA' or t.GetNetname()!='GND': continue
        x,y=m(t.GetPosition().x)-205,m(t.GetPosition().y)-100
        if any(math.hypot(x-px,y-py)<r+1.2 for px,py,r in pads): continue
        if any(q.HitTest(t.GetPosition(),pcbnew.FromMM(.2)) for q in tr): continue
        out.add((round(x,2),round(y,2)))
    return out
