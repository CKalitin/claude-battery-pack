import pcbnew,sys
p=sys.argv[1];b=pcbnew.LoadBoard(p);MM=pcbnew.FromMM;R=lambda v:round(v/1e6,2);V=lambda x,y:pcbnew.VECTOR2I(MM(x),MM(y))
MV={(298.4,130.8):(298.85,130.35),(295.8,130.8):(295.95,130.35),(294.2,132.4):(294.2,132.1)}
n=0
for t in b.GetTracks():
  if t.GetNetname()=='/GV14_X2' and t.GetClass()!='PCB_VIA':
    s,e=(R(t.GetStart().x),R(t.GetStart().y)),(R(t.GetEnd().x),R(t.GetEnd().y))
    if s in MV: t.SetStart(V(*MV[s]));n+=1
    if e in MV: t.SetEnd(V(*MV[e]));n+=1
    s,e=(R(t.GetStart().x),R(t.GetStart().y)),(R(t.GetEnd().x),R(t.GetEnd().y))
    K={(302.2,127.0),(298.85,130.35),(295.95,130.35),(294.2,132.1)}
    if s in K and e in K: t.SetWidth(MM(1.4));n+=1
  if t.GetNetname()=='/BQ_REG1' and t.GetClass()!='PCB_VIA':
    s,e=(R(t.GetStart().x),R(t.GetStart().y)),(R(t.GetEnd().x),R(t.GetEnd().y))
    for q,f in((s,t.SetStart),(e,t.SetEnd)):
      if q==(137.45,111.15): f(V(136.9,111.15));n+=1
print('edits',n)
for z in b.Zones():
  if not z.GetIsRuleArea() and z.GetNetname()=='GND' and z.GetLayerSet().Contains(pcbnew.F_Cu)|z.GetLayerSet().Contains(pcbnew.B_Cu):
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL);z.SetThermalReliefGap(MM(.3));z.SetThermalReliefSpokeWidth(MM(.5));z.SetMinThickness(MM(float(sys.argv[2])));print(z.GetLayerName(),z.GetPadConnection())
pcbnew.ZONE_FILLER(b).Fill(b.Zones());pcbnew.SaveBoard(p,b)
