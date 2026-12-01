import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]);n=0
for t in b.GetTracks():
    if t.GetClass()!='PCB_VIA': continue
    for f in b.GetFootprints():
        for p in f.Pads():
            if p.GetAttribute()!=pcbnew.PAD_ATTRIB_SMD or p.GetNetname()!=t.GetNetname(): continue
            if p.IsOnLayer(0) and t.GetEffectiveShape(0).GetClearance(p.GetEffectiveShape(0))<=0: n+=1;print(f.GetReference(),p.GetNumber(),t.GetNetname(),round(pcbnew.ToMM(t.GetPosition().x)-205,2),round(pcbnew.ToMM(t.GetPosition().y)-100,2))
print('overlaps',n)
