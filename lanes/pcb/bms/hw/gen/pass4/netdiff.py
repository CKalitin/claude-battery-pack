import pcbnew,sys
def snap(p):
  b=pcbnew.LoadBoard(p);g={};
  for f in b.GetFootprints():
    for q in f.Pads():
      if q.GetNumber(): g[(f.GetReference(),q.GetNumber())]=q.GetNetname()
  v={f.GetReference():(f.GetValue(),f.GetPosition().x,f.GetPosition().y,f.GetOrientationDegrees()) for f in b.GetFootprints()}
  t={(x.GetNetname(),x.GetClass(),x.GetLayer() if x.GetClass()!='PCB_VIA' else -1,x.GetStart().x,x.GetStart().y,x.GetEnd().x,x.GetEnd().y,x.GetWidth(pcbnew.F_Cu) if x.GetClass()=='PCB_VIA' else x.GetWidth()) for x in b.GetTracks()}
  return g,v,t,b
a,b=snap(sys.argv[1]),snap(sys.argv[2])
print('pad nets changed',[k for k in set(a[0])|set(b[0]) if a[0].get(k)!=b[0].get(k)]); print('parts moved/changed',[k for k in set(a[1])|set(b[1]) if a[1].get(k)!=b[1].get(k)])
from collections import Counter
print('tracks removed',Counter(x[0] for x in a[2]-b[2]),'added',Counter(x[0] for x in b[2]-a[2]))
f=b[3].FindFootprintByReference('J203')
for q in f.Pads():
  if q.GetNumber()=='6': print('J203.6 local conn',q.GetLocalZoneConnection(),'spoke',q.GetLocalThermalSpokeWidthOverride())
for z in b[3].Zones():
  if not z.GetIsRuleArea() and z.GetNetname()=='GND': print([b[3].GetLayerName(l) for l in (0,2) if z.GetLayerSet().Contains(l)],z.GetPadConnection(),z.GetMinThickness()/1e6)
