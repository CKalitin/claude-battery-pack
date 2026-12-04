import pcbnew,sys
from shapely.geometry import Polygon,Point,LineString
"""Rod-end gate, REV C: no B.Cu track, zone or pad within 7.0 mm of the four rod ends (main-battery 2026-12-01); via centres >= 6.3 mm, so via copper >= 6.0 mm
(main-battery 2026-12-04: corner vias may come to 6.3). led_rods.py [board]"""
m=lambda v:v/1e6;b=pcbnew.LoadBoard(sys.argv[1] if len(sys.argv)>1 else 'led.kicad_pcb');bad=[];mn=99
RODS=[(130+y,350.9-z) for y in(-72,72) for z in(51.3,142.3)]
def chk(g,what,r):
    global mn
    for c in RODS:
        d=g.distance(Point(c));mn=min(mn,d)
        if d<r-.005: bad.append((what,round(d,2),c))
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA': chk(Point(m(t.GetPosition().x),m(t.GetPosition().y)).buffer(m(t.GetWidth(pcbnew.B_Cu))/2),'via '+t.GetNetname(),6.0)
    elif t.GetLayer()==pcbnew.B_Cu: chk(LineString([(m(t.GetStart().x),m(t.GetStart().y)),(m(t.GetEnd().x),m(t.GetEnd().y))]).buffer(m(t.GetWidth())/2),'track '+t.GetNetname(),7.0)
for z in b.Zones():
    if z.GetIsRuleArea() or not z.IsOnLayer(pcbnew.B_Cu): continue
    p=z.GetFilledPolysList(pcbnew.B_Cu)
    for i in range(p.OutlineCount()):
        o=p.Outline(i); g=Polygon([(m(o.CPoint(k).x),m(o.CPoint(k).y)) for k in range(o.PointCount())]); g=g.buffer(0)
        for h in range(p.HoleCount(i)):
            q=p.Hole(i,h); g=g.difference(Polygon([(m(q.CPoint(k).x),m(q.CPoint(k).y)) for k in range(q.PointCount())]).buffer(0))
        chk(g,'zone '+z.GetNetname(),7.0)
for f in b.GetFootprints():
    for p in f.Pads():
        if p.IsOnLayer(pcbnew.B_Cu): chk(Point(m(p.GetPosition().x),m(p.GetPosition().y)).buffer(m(p.GetBoundingBox().GetWidth())/2),'pad '+f.GetReference(),7.0)
vm=[t for t in b.GetTracks() if t.GetClass()=='PCB_VIA' and min(Point(m(t.GetPosition().x),m(t.GetPosition().y)).distance(Point(c)) for c in RODS)<6.3-.005]
print('rod ends: B.Cu nearest %.2f mm, breaches'%mn,bad[:5],'via centres inside 6.3:',len(vm)); sys.exit(bool(bad or vm))
