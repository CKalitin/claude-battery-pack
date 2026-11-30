import pcbnew,sys
p=sys.argv[1];b=pcbnew.LoadBoard(p);MM=pcbnew.FromMM;T=lambda v:round(v/1e6-100,2);V=lambda x,y:pcbnew.VECTOR2I(MM(100+x),MM(100+y))
def via(n,x,y,d=.6,h=.3):
  v=pcbnew.PCB_VIA(b);v.SetPosition(V(x,y));v.SetWidth(MM(d));v.SetDrill(MM(h));v.SetNet(b.FindNet(n));b.Add(v)
def trk(n,w,l,*pts):
  for a,c in zip(pts,pts[1:]):
    t=pcbnew.PCB_TRACK(b);t.SetStart(V(*a));t.SetEnd(V(*c));t.SetWidth(MM(w));t.SetLayer({'F':pcbnew.F_Cu,'B':pcbnew.B_Cu}[l]);t.SetNet(b.FindNet(n));b.Add(t)
for t in list(b.GetTracks()):
  n=t.GetNetname();e=[T(v) for v in(t.GetStart().x,t.GetStart().y,t.GetEnd().x,t.GetEnd().y)]
  if n=='/BQ_REG1' and e in([23.75,6.35,22.75,5.35],[23.75,6.35,23.75,6.35],[23.75,7.1,23.75,6.35],[27.9,11.25,23.75,7.1]): b.Delete(t);continue
  if n=='/BQ_MOSI':
    if t.GetClass()=='PCB_VIA' and e[:2]==[114.59,14.78]: t.SetPosition(V(114.46,14.775));t.SetWidth(MM(.5));t.SetDrill(MM(.2))
    elif t.GetClass()!='PCB_VIA':
      if e[:2]==[114.59,14.78]: t.SetStart(V(114.46,14.775))
      if e[2:]==[114.59,14.78]: t.SetEnd(V(114.46,14.775))
trk('/BQ_REG1',.2,'F',(22.4,5.0),(22.75,5.35),(24.3,5.35));via('/BQ_REG1',24.3,5.35);trk('/BQ_REG1',.2,'B',(24.3,5.35),(24.3,7.65),(27.9,11.25))
trk('/BQ_MOSI',.2,'F',(114.46,14.775),(115.2,14.775))
r=b.FindFootprintByReference('R510');r.SetPosition(V(113.45,15.6))
via('GND',104.1,46.2);trk('GND',.4,'F',(102.4,46.3),(104.1,46.2),(105.2,46.2))
for y0,y in((33.2,34.5),(37.4,38.7)): trk('GND',.8,'F',(202.7,y0),(202.7,y));trk('GND',.8,'F',(202.7,y),(203.4,y));via('GND',203.4,y,.8,.4)
trk('+BATT',.8,'F',(198.4,37.4),(198.6,39.1));via('+BATT',198.6,39.1,.8,.4)
via('/LOAD_P',198.0,34.9,.8,.4);trk('/LOAD_P',1.0,'F',(198.0,33.7),(198.0,34.9));trk('/LOAD_P',1.0,'B',(198.0,34.9),(196.8,34.9))
pcbnew.ZONE_FILLER(b).Fill(b.Zones());pcbnew.SaveBoard(p,b)
