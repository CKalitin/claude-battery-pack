import pcbnew,math
MM=pcbnew.FromMM;m=pcbnew.ToMM;b=pcbnew.LoadBoard('base.kicad_pcb');V=lambda x,y:pcbnew.VECTOR2I(MM(205+x),MM(100+y));F,B,I1,I2=pcbnew.F_Cu,pcbnew.B_Cu,pcbnew.In1_Cu,pcbnew.In2_Cu
def fp(r): return b.FindFootprintByReference(r)
def mv(r,dx,dy): fp(r).Move(pcbnew.VECTOR2I(MM(dx),MM(dy)))
mv('J203',-23.5,0); mv('J204',3.35,0); mv('J205',84.75,0)
f=fp('F201');ps=[p.GetPosition() for p in f.Pads()];f.Rotate(pcbnew.VECTOR2I(sum(p.x for p in ps)//4,sum(p.y for p in ps)//4),pcbnew.EDA_ANGLE(180,pcbnew.DEGREES_T)); mv('F201',0,3.5)
mv('D902',0,-9.9)
f=fp('R911');ps=[p.GetPosition() for p in f.Pads()];c=pcbnew.VECTOR2I((ps[0].x+ps[1].x)//2,(ps[0].y+ps[1].y)//2);f.Rotate(c,pcbnew.EDA_ANGLE(90,pcbnew.DEGREES_T))
p1=[p for p in f.Pads() if p.GetNumber()=='1'][0]
if p1.GetPosition().y<c.y: f.Rotate(c,pcbnew.EDA_ANGLE(180,pcbnew.DEGREES_T))
f.Move(pcbnew.VECTOR2I(MM(205+43.0)-c.x,MM(100+27.0)-c.y))
RIP={'/LOAD_P','Net-(Q902-D)','/GV14_X2','/LED_DATA_5V','Net-(J203-Pin_2)','Net-(J203-Pin_4)'}
n=0
for t in list(b.GetTracks()):
    x1,x2=m(t.GetStart().x)-205,m(t.GetEnd().x)-205;net=t.GetNetname()
    if net in RIP or (net=='/LED_5V_SW' and max(x1,x2)>3.0): b.Delete(t);n+=1
    elif net=='GND' and t.GetClass()=='PCB_VIA' and abs(x1-82.4)<.1 and abs(m(t.GetStart().y)-100-45.9)<.1: b.Delete(t);n+=1
print('ripped',n)
# rule areas tied to F201 clips move with it
for z in b.Zones():
    if z.GetIsRuleArea():
        bb=z.GetBoundingBox();x0,y0=m(bb.GetLeft())-205,m(bb.GetTop())-100
        if 82<x0<83 and 23<y0<24: z.Move(pcbnew.VECTOR2I(0,MM(3.5)));print('rule area moved')
# B+ pours: new outline on F.Cu and In2.Cu
new=[(75.0,46.5),(75.0,56.0),(84.8,56.0),(91.6,40.0),(91.6,27.0),(81.0,27.0),(81.0,36.0),(84.2,44.6),(82.2,46.5)]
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
trk("/LED_5V_SW",[(.7,58.2),(.7,62.6),(103.4,62.6),(106.3,59.7),(106.3,52.0),(104.85,50.56)],3.0,B)
for t in list(b.GetTracks()):
    if t.GetNetname()=='GND' and t.GetClass()=='PCB_VIA':
        x,y=m(t.GetStart().x)-205,m(t.GetStart().y)-100
        if (abs(x-107.6)<.1 and abs(y-30.9)<.1): b.Delete(t)
# precharge parts that sit under J203's new courtyard: up by 0.9 / 1.0 / 0.5 mm, with short stubs from the old pad centres
for r,dy in(('Q902',-.9),('R910',-1.0),('C904',-.5)):
    f=fp(r)
    for p in f.Pads():
        if not p.GetNetname(): continue
        x,y=m(p.GetPosition().x)-205,m(p.GetPosition().y)-100
        if p.GetNetname() not in RIP: trk(p.GetNetname(),[(x,y),(x,y+dy)],.3,F)
    mv(r,0,dy)
b.Save('step1.kicad_pcb')
