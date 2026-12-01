import pcbnew,math
MM=pcbnew.FromMM;m=pcbnew.ToMM;b=pcbnew.LoadBoard('base.kicad_pcb');V=lambda x,y:pcbnew.VECTOR2I(MM(205+x),MM(100+y));F,B,I1,I2=pcbnew.F_Cu,pcbnew.B_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu
def fp(r): return b.FindFootprintByReference(r)
def mv(r,dx,dy): fp(r).Move(pcbnew.VECTOR2I(MM(dx),MM(dy)))
R911ROT=float(__import__('os').environ.get('R911ROT','180'))
mv('J203',-10.4,0); mv('J204',-69.45,0); mv('J205',84.95,0)
f=fp('R911');f.SetOrientationDegrees(R911ROT);_p={q.GetNumber():q.GetPosition() for q in f.Pads()};f.Move(pcbnew.VECTOR2I(MM(205+46.0)-(_p['1'].x+_p['2'].x)//2,MM(100+8.0)-(_p['1'].y+_p['2'].y)//2))
RIP={'/LOAD_P','Net-(Q902-D)','/GV14_X2','/LED_DATA_5V','Net-(J203-Pin_2)','Net-(J203-Pin_4)'}
n=0
for t in list(b.GetTracks()):
    x1,x2=m(t.GetStart().x)-205,m(t.GetEnd().x)-205;net=t.GetNetname()
    if net in RIP or (net=='/LED_5V_SW' and max(x1,x2)>3.0): b.Delete(t);n+=1
    elif net=='GND' and t.GetClass()=='PCB_VIA' and False: b.Delete(t);n+=1
print('ripped',n)
# B+ pours: new outline on F.Cu and In2.Cu
new=[(88.3,46.4),(88.3,56.0),(98.8,56.0),(98.8,43.6),(101.3,41.2),(101.3,34.2),(107.4,34.2),(107.4,23.8),(98.6,23.8),(98.6,39.9),(96.2,42.6),(96.2,46.4)]
for z in b.Zones():
    if z.GetNetname()=='Net-(J203-Pin_2)':
        o=z.Outline();o.RemoveAllContours();o.NewOutline();[o.Append(V(*p)) for p in new];z.SetNeedRefill(True)
def trk(net,pts,w,l):
    for a,e in zip(pts,pts[1:]):
        t=pcbnew.PCB_TRACK(b);t.SetStart(V(*a));t.SetEnd(V(*e));t.SetWidth(MM(w));t.SetLayer(l);t.SetNet(b.FindNet(net));b.Add(t)
def via(net,x,y,d=.6,h=.3):
    v=pcbnew.PCB_VIA(b);v.SetPosition(V(x,y));v.SetWidth(MM(d));v.SetDrill(MM(h));v.SetNet(b.FindNet(net));b.Add(v)
# LED 5 V: from the eFuse output (D1201.1 at 0.8,50.0) down to B.Cu, along the bottom edge, up to J205 pin 1 (104.85,50.56)
for x,y in((.1,57.2),(1.3,57.2),(.1,58.2),(1.3,58.2),(.1,59.2),(1.3,59.2)): via('/LED_5V_SW',x,y)
trk("/LED_5V_SW",[(.7,50.0),(.7,59.2)],2.0,F)
trk("/LED_5V_SW",[(.7,58.2),(.7,62.6),(103.6,62.6),(106.5,59.7),(106.5,52.0),(105.05,50.56)],3.0,B)
for t in list(b.GetTracks()):
    if t.GetNetname()=='GND' and t.GetClass()=='PCB_VIA':
        x,y=m(t.GetStart().x)-205,m(t.GetStart().y)-100
        if abs(x-89.4)<.1 and abs(y-52.9)<.1: b.Delete(t)
# coil supply: J204 pin 1 to the +BATT plane on In2 (plane starts at x 24.5)
trk('+BATT',[(18.05,50.56),(21.6,54.1),(21.6,56.0),(23.0,57.4),(26.4,57.4)],2.0,F)
for x,y in((25.6,56.9),(26.6,56.9),(25.6,57.9),(26.6,57.9)): via('+BATT',x,y,.8,.4)
# GND stitching vias that sit under the moved connectors' pads, pegs and holes
pp=[(m(p.GetPosition().x)-205,m(p.GetPosition().y)-100,m(max(p.GetSize().x,p.GetDrillSize().x))/2) for r in('J203','J204','J205','R911') for p in fp(r).Pads()]
for t in list(b.GetTracks()):
    if t.GetClass()=='PCB_VIA' and t.GetNetname()=='GND':
        x,y=m(t.GetStart().x)-205,m(t.GetStart().y)-100
        if any(math.hypot(x-px,y-py)<pr+.3+.55 for px,py,pr in pp): b.Delete(t)
for t in list(b.GetTracks()):
    if t.GetNetname()=='/LED_5V_SW' and t.GetClass()=='PCB_TRACK' and abs(m(t.GetStart().x)-205-2.7)<.1 and abs(m(t.GetStart().y)-100-48.1)<.1: b.Delete(t)
# silk
for d in list(b.GetDrawings()):
    if d.GetClass()=='PCB_TEXT':
        x,y=m(d.GetPosition().x)-205,m(d.GetPosition().y)-100;s=d.GetText()
        if s in('PACK','GND','B+','LD+') and x>90: d.Move(pcbnew.VECTOR2I(MM(-10.4),0))
        elif s=='GV14 COIL: OUT FIRST': d.SetText('GV14 COIL'); d.SetPosition(V(20.0,41.95))
        elif s=='LED BOARD': d.SetPosition(V(103.6,42.0))
[fp(r).Reference().SetTextAngle(pcbnew.EDA_ANGLE(0,pcbnew.DEGREES_T)) for r in('J203','J204','J205')]; fp('J204').Reference().SetPosition(V(24.6,43.4)); fp('J205').Reference().SetPosition(V(97.7,43.6)); fp('J203').Reference().SetPosition(V(89.8,40.3))
for t in list(b.GetTracks()):
    if t.GetClass()=='PCB_VIA' and t.GetNetname()=='GND' and abs(m(t.GetPosition().x)-205-94.95)<.1 and abs(m(t.GetPosition().y)-100-52.95)<.1: b.Delete(t)
for d in b.GetDrawings():
    if d.GetClass()=='PCB_TEXT' and d.GetText()=='LED BOARD': d.SetPosition(V(103.6,41.9))
z=pcbnew.ZONE(b);z.SetIsRuleArea(True);z.SetDoNotAllowZoneFills(True);z.SetDoNotAllowTracks(False);z.SetDoNotAllowVias(False);z.SetDoNotAllowPads(False);z.SetDoNotAllowFootprints(False);ls=pcbnew.LSET();ls.AddLayer(pcbnew.B_Cu);z.SetLayerSet(ls)
o=z.Outline();o.NewOutline()
for x,y in((1.0,64.15),(107.0,64.15),(107.0,65.2),(1.0,65.2)): o.Append(MM(205+x),MM(100+y))
b.Add(z)
for z in b.Zones():
    if z.GetIsRuleArea() and z.GetDoNotAllowZoneFills() and not z.GetDoNotAllowTracks():
        bb=z.GetBoundingBox();cx,cy=(m(bb.GetLeft())+m(bb.GetRight()))/2-205,(m(bb.GetTop())+m(bb.GetBottom()))/2-100
        for nm,x,y in(('clip_F201_2',86.1,27.5),('clip_F202_1',102.5,16.0),('clip_F202_2',86.1,16.0)):
            if abs(cx-x)<1 and abs(cy-y)<1: z.SetZoneName(nm)
z=pcbnew.ZONE(b);z.SetIsRuleArea(True);z.SetDoNotAllowZoneFills(False);z.SetDoNotAllowTracks(False);z.SetDoNotAllowVias(False);z.SetDoNotAllowPads(False);z.SetDoNotAllowFootprints(False);ls=pcbnew.LSET();ls.AddLayer(pcbnew.F_Cu);z.SetLayerSet(ls);z.SetZoneName('clip_F201_1')
o=z.Outline();o.NewOutline()
for x,y in((98.75,23.7),(106.2,23.7),(106.2,31.3),(98.75,31.3)): o.Append(MM(205+x),MM(100+y))
b.Add(z)
b.Save('stepA.kicad_pcb')
