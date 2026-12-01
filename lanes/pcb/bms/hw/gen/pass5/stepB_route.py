import pcbnew,math,sys
sys.path.insert(0,'.');import pr
MM=pcbnew.FromMM;m=pcbnew.ToMM;F,B=pr.F,pr.B;b=pcbnew.LoadBoard('stepA.kicad_pcb');fr=pcbnew.LoadBoard('hw/bms.kicad_pcb');V=lambda x,y:pcbnew.VECTOR2I(MM(205+x),MM(100+y))
for t in fr.GetTracks():
    if t.GetNetname()=='/LED_DATA_5V':
        if t.GetClass()=='PCB_VIA': v=pcbnew.PCB_VIA(b);v.SetPosition(t.GetPosition());v.SetWidth(t.GetWidth(F));v.SetDrill(t.GetDrillValue())
        else: v=pcbnew.PCB_TRACK(b);v.SetStart(t.GetStart());v.SetEnd(t.GetEnd());v.SetWidth(t.GetWidth());v.SetLayer(t.GetLayer())
        v.SetNet(b.FindNet('/LED_DATA_5V'));b.Add(v)
def trk(net,pts,w,l):
    for a,e in zip(pts,pts[1:]):
        t=pcbnew.PCB_TRACK(b);t.SetStart(V(*a));t.SetEnd(V(*e));t.SetWidth(MM(w));t.SetLayer(l);t.SetNet(b.FindNet(net));b.Add(t)
def via(net,x,y,d=.8,h=.4):
    v=pcbnew.PCB_VIA(b);v.SetPosition(V(x,y));v.SetWidth(MM(d));v.SetDrill(MM(h));v.SetNet(b.FindNet(net));b.Add(v)
def pads(ref,num): return [(m(p.GetPosition().x)-205,m(p.GetPosition().y)-100) for p in b.FindFootprintByReference(ref).Pads() if p.GetNumber()==num]
def lay(net,w,S,T,clr,vn=2,viacost=8):
    p=pr.route(b,net,w,S,T,clr,viacost=viacost)
    if p is None: print('NO PATH',net); return False
    s=pr.pull(pr.simp(p),pr.route.occ);L=0
    for i,(a,c) in enumerate(zip(s,s[1:])):
        if a[1]==c[1]: trk(net,[a[0],c[0]],w,F if a[1]==0 else B);L+=math.dist(a[0],c[0])
        else:
            q=s[i-1][0] if i else s[i+2][0];d=math.dist(q,a[0]) or 1;ux,uy=-(a[0][1]-q[1])/d,(a[0][0]-q[0])/d
            for o in ((-.45,.45) if vn>1 else (0,)): via(net,a[0][0]+ux*o,a[0][1]+uy*o)
    print(net,'len',round(L,1),'layer changes',sum(a[1]!=c[1] for a,c in zip(s,s[1:])),[((round(q[0][0],1),round(q[0][1],1)),q[1]) for q in s]); return True
C=lambda **k:(lambda n:k.get('by',{}).get(n,k.get('d',.5)))
x2=C(d=.55,by={'/PRE_PUMP':1.05,'/LOAD_P':1.05,'/GV14_EN':.6,'Net-(J203-Pin_4)':1.05,'Net-(J203-Pin_2)':1.05})
j2=pads('J204','2')[0]
ok=lay('/GV14_X2',2.0,[(76.2,24.9,0)],[(j2[0],j2[1],0),(j2[0],j2[1],1)],x2,vn=2,viacost=30)
p4=C(d=.4,by={'+BATT':1.05,'Net-(J203-Pin_2)':1.05,'/LOAD_P':.4,'/GV14_X2':1.05})
lay('Net-(J203-Pin_4)',1.5,[(*pads('J203','4')[0],0),(*pads('J203','4')[0],1)],[(*q,k) for q in pads('F202','1') for k in(0,1)],p4,vn=1,viacost=20)
lp=C(d=.35,by={'/GV14_X2':1.05,'/PRE_PUMP':.5,'+BATT':1.05,'Net-(J203-Pin_2)':1.05,'Net-(J203-Pin_4)':.6})
P=lambda r,n:[(*q,k) for q in pads(r,n) for k in(0,1)]
lay('/LOAD_P',1.0,P('F202','2'),P('R911','2'),lp,vn=1,viacost=20)
lay('/LOAD_P',1.0,[(*pads('D902','1')[0],0)],P('F202','2'),lp,vn=1,viacost=20)
lay('/LOAD_P',.6,[(*pads('TP901','1')[0],0)],P('F202','2'),lp,vn=1,viacost=12)
lay('/LOAD_P',.6,[(*pads('TP901','1')[0],0)],[(*pads('R408','1')[0],0)],lp,vn=1,viacost=20)
lay('Net-(Q902-D)',.6,P('R911','1'),[(*pads('Q902','3')[0],0)],C(d=.3,by={'/GV14_X2':1.05}),vn=1,viacost=20)
trk('Net-(J203-Pin_4)',[(*pads('F202','1')[0],) ,(*pads('F202','1')[1],)],1.5,B); trk('/LOAD_P',[(*pads('F202','2')[0],),(*pads('F202','2')[1],)],1.5,B)
trk('/GV14_X2',[(75.3,24.9),(77.1,24.9)],.8,F);trk('/GV14_X2',[(*pads('R807','1')[0],),(75.3,26.4),(75.3,24.9)],.5,F)
b.Save('stepB.kicad_pcb')
