import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]);MM=pcbnew.FromMM;b.BuildConnectivity()
LY=[(pcbnew.F_Cu,'F'),(pcbnew.In1_Cu,'In1'),(pcbnew.In2_Cu,'In2'),(pcbnew.B_Cu,'B')]
its=[]
for t in b.GetTracks():
    for l,n in LY:
        if t.IsOnLayer(l): its.append((t.GetNetname(),n,t.GetEffectiveShape(l),'trk/via',t.GetBoundingBox()))
for f in b.GetFootprints():
    for p in f.Pads():
        for l,n in LY:
            if p.FlashLayer(l): its.append((p.GetNetname(),n,p.GetEffectiveShape(l),f.GetReference()+'.'+p.GetNumber(),p.GetBoundingBox()))
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    for l,n in LY:
        if z.IsOnLayer(l) and z.HasFilledPolysForLayer(l): its.append((z.GetNetname(),n,z.GetEffectiveShape(l),'zone',z.GetBoundingBox()))
def mind(n1,n2,lim=1.6,zones=True):
    best=(99,'','','')
    A=[i for i in its if i[0]==n1];C=[i for i in its if (i[0]==n2 if n2 else True) and i[0]!=n1]
    for a in A:
        for c in C:
            if a[1]!=c[1] or not a[4].GetInflated(MM(lim)).Intersects(c[4]): continue
            if not a[2].Collide(c[2],MM(lim)): continue
            lo,hi=0,MM(lim)
            while hi-lo>1500:
                m=(lo+hi)//2
                if a[2].Collide(c[2],m): hi=m
                else: lo=m
            if hi/1e6<best[0]: best=(round(hi/1e6,3),a[1],a[3],c[3])
    return best
BI,LI='Net-(J203-Pin_2)','Net-(J203-Pin_4)'
for p in ((BI,LI),(BI,'+BATT'),(BI,'GND'),(LI,'+BATT'),(LI,'/LOAD_P'),(LI,'GND'),('+BATT','/LOAD_P'),('/GV14_X2','/PRE_PUMP'),('/GV14_X2','Net-(C903-Pad1)'),('/GV14_X2','Net-(D901-COM)'),('/GV14_X2','GND'),('/GV14_X2','/LOAD_P'),('/GV14_X2','+BATT'),('/AC_SENSE','/BQ_DDSG'),('/AC_SENSE','/BQ_REG2'),('/AC_SENSE','GND'),('/AC_SENSE','/FLEX_NTC4'),('/CHG_RLY_X','GND'),('/BQ_DDSG','/BQ_REG2')): print(p,mind(*p))
