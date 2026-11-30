import pcbnew,sys,math
p=sys.argv[1];b=pcbnew.LoadBoard(p);MM=pcbnew.FromMM;V=lambda x,y:pcbnew.VECTOR2I(MM(100+x),MM(100+y))
def trk(n,w,l,*pts):
  for a,c in zip(pts,pts[1:]):
    t=pcbnew.PCB_TRACK(b);t.SetStart(V(*a));t.SetEnd(V(*c));t.SetWidth(MM(w));t.SetLayer({'F':pcbnew.F_Cu,'B':pcbnew.B_Cu}[l]);t.SetNet(b.FindNet(n));t.SetLocked(True);b.Add(t)
def via(n,x,y,d=.6,h=.3):
  v=pcbnew.PCB_VIA(b);v.SetPosition(V(x,y));v.SetWidth(MM(d));v.SetDrill(MM(h));v.SetNet(b.FindNet(n));v.SetLocked(True);b.Add(v)
def zone(n,l,pts,clear=.2,prio=5):
  z=pcbnew.ZONE(b);z.SetLayer({'F':pcbnew.F_Cu,'B':pcbnew.B_Cu}[l]);z.SetNet(b.FindNet(n));z.SetAssignedPriority(prio);z.SetLocalClearance(MM(clear));z.SetMinThickness(MM(.25));z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
  o=z.Outline();o.NewOutline()
  for x,y in pts:o.Append(MM(100+x),MM(100+y))
  b.Add(z)
SW='Net-(U301-SW)'
trk(SW,.5,'F',(138.88,48.43),(138.71,48.59));trk(SW,.8,'F',(138.71,48.59),(138.43,49.2),(138.43,50.4));zone(SW,'F',[(137.75,49.75),(138.95,49.75),(138.95,51.2),(138.0,51.95),(138.0,53.6),(136.0,53.6),(136.0,51.95),(136.9,51.4),(137.75,50.6)])
for x,y in((141.0,46.3),(143.4,48.2)): pass
via('GND',143.3,47.4);trk('GND',.4,'F',(142.5,47.5),(143.3,47.4))
trk('+BATT',.4,'F',(33.2,6.51),(34.6,7.91),(34.6,10.3));via('+BATT',34.6,10.3)
via('+5V',41.1,25.4,.8,.4);trk('+5V',.5,'F',(39.64,26.05),(40.29,25.4),(41.1,25.4));via('+5V',42.94,37.83,.8,.4);trk('+5V',.5,'B',(42.94,37.83),(42.94,27.24),(41.1,25.4))

trk('/GV14_X2',.5,'F',(200.11,27.5),(201.4,27.5))
MID='/8. CONTACTOR/GV14_MID'
zone(MID,'F',[(201.0,20.95),(204.0,20.95),(204.0,23.35),(201.0,23.35)],.2,6)
trk('/GV14_EN',.2,'F',(118.29,36.45),(118.29,34.9),(121.9,31.29),(186.2,31.29),(187.4,30.09),(188.18,29.6))
pcbnew.ZONE_FILLER(b).Fill(b.Zones());pcbnew.SaveBoard(p,b)
