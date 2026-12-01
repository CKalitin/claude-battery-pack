import pcbnew,math,sys
sys.path.insert(0,'.');import pr,soft
MM=pcbnew.FromMM;m=pcbnew.ToMM;F,B=pr.F,pr.B;b=pcbnew.LoadBoard('stepA.kicad_pcb');V=lambda x,y:pcbnew.VECTOR2I(MM(205+x),MM(100+y))
def trk(net,pts,w,l):
    for a,e in zip(pts,pts[1:]):
        t=pcbnew.PCB_TRACK(b);t.SetStart(V(*a));t.SetEnd(V(*e));t.SetWidth(MM(w));t.SetLayer(l);t.SetNet(b.FindNet(net));b.Add(t)
def via(net,x,y,d=.8,h=.4):
    v=pcbnew.PCB_VIA(b);v.SetPosition(V(x,y));v.SetWidth(MM(d));v.SetDrill(MM(h));v.SetNet(b.FindNet(net));b.Add(v)
def pads(ref,num): return [(m(p.GetPosition().x)-205,m(p.GetPosition().y)-100) for p in b.FindFootprintByReference(ref).Pads() if p.GetNumber()==num]
P=lambda r,n:[(*q,k) for q in pads(r,n) for k in(0,1)]
def lay(net,w,S,T,clr,vn=2,viacost=8,vd=(.8,.4),softgnd=None):
    pr.SOFT=soft.soft(b) if softgnd else set();pr.VR=(.4+(.45 if vn>1 else 0)) if vd[0]>.7 else vd[0]/2
    p=pr.route(b,net,w,S,T,clr,viacost=viacost)
    if p is None: print('NO PATH',net); return False
    s=pr.pull(pr.simp(p),pr.route.occ);L=0;new=[]
    for i,(a,c) in enumerate(zip(s,s[1:])):
        if a[1]==c[1]: trk(net,[a[0],c[0]],w,F if a[1]==0 else B);L+=math.dist(a[0],c[0]);new.append((a[0],c[0],w/2))
        else:
            q=s[i-1][0] if i else s[i+2][0];d=math.dist(q,a[0]) or 1;ux,uy=-(a[0][1]-q[1])/d,(a[0][0]-q[0])/d
            for o in ((-.45,.45) if vn>1 else (0,)): via(net,a[0][0]+ux*o,a[0][1]+uy*o,*vd);new.append(((a[0][0]+ux*o,a[0][1]+uy*o),)*2+(vd[0]/2,))
    if softgnd:
        rm=0
        for t in list(b.GetTracks()):
            if t.GetClass()=='PCB_VIA' and t.GetNetname()=='GND':
                x,y=m(t.GetPosition().x)-205,m(t.GetPosition().y)-100
                if (round(x,2),round(y,2)) not in pr.SOFT: continue
                for a,c,r in new:
                    dx,dy=c[0]-a[0],c[1]-a[1];L2=dx*dx+dy*dy or 1e-9;u=min(1,max(0,((x-a[0])*dx+(y-a[1])*dy)/L2))
                    if math.hypot(a[0]+u*dx-x,a[1]+u*dy-y)<r+m(t.GetWidth(F))/2+softgnd: b.Delete(t);rm+=1;break
        print('GND stitch vias removed',rm)
    print(net,'len',round(L,1),'changes',sum(a[1]!=c[1] for a,c in zip(s,s[1:])),[((round(q[0][0],1),round(q[0][1],1)),q[1]) for q in s]); return True
C=lambda **k:(lambda n:k.get('by',{}).get(n,k.get('d',.5)))
LOG={n:1.08 for n in('+5V','+3V3','/BQ_REG1','/BQ_REG2','/VBUS','Net-(U401-PACK)','/PRE_PUMP','/GV14_EN','Net-(D802-K)','/BQ_DDSG','/LED_5V_SW')}
for f in b.GetFootprints():
    for p in f.Pads():
        n=p.GetNetname()
        if n.endswith('VBUS') or n.endswith('/BQ_REG1') or n.endswith('/BQ_REG2'): LOG[n]=1.08
x2=C(d=.6,by={**LOG,'GND':1.3,'/LOAD_P':1.08,'Net-(J203-Pin_4)':1.08,'Net-(J203-Pin_2)':1.08,'+BATT':1.3})
j2=pads('J204','2')[0]
lay('/GV14_X2',2.0,[(76.2,24.9,0)],[(j2[0],j2[1],0),(j2[0],j2[1],1)],x2,vn=2,viacost=30,softgnd=1.28)
p4=C(d=.65,by={'+BATT':1.08,'Net-(J203-Pin_2)':1.08,'GND':.65,'/LOAD_P':.65,'/GV14_X2':1.08})
lay('Net-(J203-Pin_4)',1.5,P('J203','4'),P('F202','1'),p4,vn=1,viacost=20,softgnd=.65)
lp=C(d=.5,by={**LOG,'Net-(Q902-D)':1.08,'/GV14_X2':1.08,'/PRE_PUMP':.6,'+BATT':1.08,'Net-(J203-Pin_2)':1.08,'Net-(J203-Pin_4)':.65,'GND':.35})
lay('/LOAD_P',1.0,P('F202','2'),P('R911','2'),lp,vn=1,viacost=20,softgnd=.35)
lay('/LOAD_P',1.0,[(*pads('D902','1')[0],0)],P('F202','2'),lp,vn=1,viacost=20)
lay('/LOAD_P',.6,[(*pads('TP901','1')[0],0)],P('F202','2'),C(d=.35,by={**LOG,'+BATT':1.08,'/GV14_X2':1.08,'Net-(J203-Pin_2)':1.08,'Net-(J203-Pin_4)':.65,'Net-(U401-PACK)':.35,'/9. PRECHARGE/PRE_MID':1.05,'Net-(D901-COM)':1.05,'Net-(D901-K)':1.05,'Net-(C903-Pad1)':1.05}),vn=1,viacost=12)
lay('/LOAD_P',.6,[(*pads('TP901','1')[0],0)],[(*pads('R408','1')[0],0)],C(d=.3),vn=1,viacost=20)
lay('Net-(Q902-D)',.6,P('R911','1'),[(*pads('Q902','3')[0],0)],C(d=.35,by={'/GV14_X2':1.08,'+BATT':1.0,'Net-(J203-Pin_2)':1.08,'/BQ_REG2':.6}),vn=1,viacost=20)
lay('/LED_DATA_5V',.2,[(*pads('R1204','2')[0],0)],[(*pads('J205','2')[0],0),(*pads('J205','2')[0],1)],C(d=.25,by={'Net-(J203-Pin_2)':.68,'Net-(J203-Pin_4)':.68,'+BATT':.4,'+5V':.3,'/GV14_X2':.8,'/LOAD_P':.5,'Net-(U401-PACK)':.68,'+3V3':.45}),vn=1,viacost=6,vd=(.6,.3))
trk('Net-(J203-Pin_4)',[(*pads('F202','1')[0],) ,(*pads('F202','1')[1],)],1.5,B); trk('/LOAD_P',[(*pads('F202','2')[0],),(*pads('F202','2')[1],)],1.5,B)
trk('/GV14_X2',[(75.3,24.9),(77.1,24.9)],.8,F);trk('/GV14_X2',[(*pads('R807','1')[0],),(75.3,26.4),(75.3,24.9)],.5,F)

b.Save('stepB.kicad_pcb')
