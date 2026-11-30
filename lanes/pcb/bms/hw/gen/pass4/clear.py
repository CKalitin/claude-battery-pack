import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]);MM=pcbnew.FromMM;T=lambda v:v/1e6-100
def mind(n1,n2,tr=True):
  best=(99,)
  A=[t for t in b.GetTracks() if t.GetNetname()==n1]+([] if tr else [p for f in b.GetFootprints() for p in f.Pads() if p.GetNetname()==n1]);C=[t for t in b.GetTracks() if t.GetNetname()==n2]+[p for f in b.GetFootprints() for p in f.Pads() if p.GetNetname()==n2]
  for a in A:
    for c in C:
      for l in (pcbnew.F_Cu,pcbnew.B_Cu):
        if a.IsOnLayer(l) and c.IsOnLayer(l) and a.GetBoundingBox().GetInflated(MM(1.6)).Intersects(c.GetBoundingBox()):
          lo,hi=0,MM(1.6); sa,sc=a.GetEffectiveShape(l),c.GetEffectiveShape(l)
          if not sa.Collide(sc,hi): continue
          while hi-lo>2000:
            m=(lo+hi)//2
            if sa.Collide(sc,m): hi=m
            else: lo=m
          if hi/1e6<best[0]: best=(round(hi/1e6,3),b.GetLayerName(l),round(T(a.GetPosition().x),1),round(T(a.GetPosition().y),1))
  return best
for p in(('/BQ_REG1','+BATT'),('/BQ_RST_SHUT','/BQ_SCLK'),('/BQ_REG2','+5V'),('/BQ_REG2','+3V3'),('/BQ_REG2','/GV14_EN'),('/BQ_REG2','/5. MCU/EN'),('/BQ_REG2','/5. MCU/IO0'),('/GV14_EN','/5. MCU/IO0'),('/GV14_EN','+3V3'),('/BQ_DDSG','/GV14_EN'),('/BQ_DDSG','/BQ_REG2'),('/BQ_DCHG','/4. CELL MONITOR/TS1'),('/BQ_DDSG','/BQ_DCHG')): print(p,mind(*p))
for p in(('/GV14_X2','/LOAD_P'),('/GV14_X2','+BATT'),('/GV14_X2','GND')): print(p,mind(*p,tr=False))
