import pcbnew,sys,collections
m=pcbnew.ToMM;b=pcbnew.LoadBoard(sys.argv[1]);pcbnew.ZONE_FILLER(b).Fill(b.Zones())
IT=[]
for t in b.GetTracks():
    for l in(0,2):
        if t.IsOnLayer(l): IT.append((t.GetNetname(),l,t.GetEffectiveShape(l),'via' if t.GetClass()=='PCB_VIA' else 'trk',t.GetPosition()))
for f in b.GetFootprints():
    for p in f.Pads():
        for l in(0,2):
            if p.FlashLayer(l) and p.IsOnLayer(l): IT.append((p.GetNetname(),l,p.GetEffectiveShape(l),f.GetReference()+'.'+p.GetNumber(),p.GetPosition()))
for tgt in('/GV14_X2','/LOAD_P','Net-(J203-Pin_2)','Net-(J203-Pin_4)','Net-(Q902-D)','/LED_DATA_5V'):
    A=[i for i in IT if i[0]==tgt and (i[3]=='trk' or i[3]=='via' or True)]
    best={}
    for a in A:
        for o in IT:
            if o[0]==tgt or not o[0] or o[1]!=a[1]: continue
            d=a[2].GetClearance(o[2])/1e6
            if d<2.0 and d<best.get(o[0],(9,))[0]: best[o[0]]=(round(d,3),a[3],o[3],round(m(o[4].x)-205,1),round(m(o[4].y)-100,1))
    print(tgt,sorted(((k,)+v for k,v in best.items()),key=lambda t:t[1])[:9])
