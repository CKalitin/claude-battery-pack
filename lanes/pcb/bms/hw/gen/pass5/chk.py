import pcbnew,sys
m=pcbnew.ToMM;o=pcbnew.LoadBoard('base.kicad_pcb');n=pcbnew.LoadBoard(sys.argv[1])
def nets(b): 
    return {(f.GetReference(),p.GetNumber()):p.GetNetname() for f in b.GetFootprints() for p in f.Pads() if p.GetNumber()}
a,c=nets(o),nets(n);print('pads',len(a),len(c),'net diffs',[(k,a.get(k),c.get(k)) for k in set(a)|set(c) if a.get(k)!=c.get(k)][:8])
pos=lambda b:{f.GetReference():(round(m(f.GetPosition().x)-205,2),round(m(f.GetPosition().y)-100,2),f.GetOrientationDegrees(),f.GetLayer(),f.GetValue(),f.GetFPIDAsString()) for f in b.GetFootprints()}
p,q=pos(o),pos(n);print('moved',[(r,p.get(r),q.get(r)) for r in sorted(set(p)|set(q)) if p.get(r)!=q.get(r)])
for b,l in((o,'base'),(n,'new')):
    w={}
    for t in b.GetTracks():
        if t.GetClass()=='PCB_TRACK' and t.GetNetname() in('/GV14_X2','Net-(J203-Pin_4)','/LOAD_P','Net-(Q902-D)','/LED_5V_SW','+BATT','/LED_DATA_5V'):
            k=(t.GetNetname(),round(m(t.GetWidth()),2));w[k]=round(w.get(k,0)+m(t.GetLength()),1)
    print(l,sorted(w.items()))
for r in('J203','J204','J205','AE1','J602','U501'):
    f=n.FindFootprintByReference(r)
    if f: print(r,f.GetFPIDAsString(),q[r][:3])
for f in n.GetFootprints():
    if 'U.FL' in f.GetFPIDAsString() or 'UFL' in f.GetFPIDAsString().upper(): print(f.GetReference(),q[f.GetReference()][:3])
vs=[(round(m(t.GetPosition().x)-205,2),round(m(t.GetPosition().y)-100,2)) for t in n.GetTracks() if t.GetClass()=='PCB_VIA' and t.GetNetname()=='/GV14_X2'];print('X2 vias',vs)
hit=[]
for t in n.GetTracks():
    if t.GetClass()=='PCB_VIA':
        for f in n.GetFootprints():
            for pd in f.Pads():
                if pd.GetAttribute()==pcbnew.PAD_ATTRIB_SMD and pd.HitTest(t.GetPosition()) : hit.append((f.GetReference(),pd.GetNumber(),t.GetNetname()))
print('via in pad',hit)
