"""1-D thermal network of the v17 main + path. Units SI, temperatures degC. Run: python net.py"""
import numpy as np, copy, sys
SIG=5.67e-8; K=388.; RHO20=1.724e-8; AL=0.00393; RC=8940*385.; T_=3.175e-3
BASE=dict(ib=15.5, st=15.0, st_n=1, Rj=10e-6, Rblk=40e-6, fuse=1.0, Rct=0.30e-3, hc=1.0, eps_tape=0.75, eps_bare=0.15, Rcell=1.0, Gbody=0.175, Rsb=50e-6, g10=1.0, Rcellint=0.7e-3)
class Net:
    def __init__(s,**kw):
        p=copy.deepcopy(BASE); p.update(kw); s.p=p; s.n=[]; s.G=[]; s.R=[]        # nodes, links (i,j,G), resistive links (i,j,R20,fraction of I)
        s.build()
    def node(s,name,C,A=0,L=0.015,eps=0.15,R20=0,frac=1.0,U=None,sleeve=0.0,fixed=False):
        s.n.append(dict(name=name,C=C,A=A,L=L,eps=eps,R20=R20,frac=frac,U=U,sleeve=sleeve)); return len(s.n)-1
    def bar(s,name,L,w,n,eps,L_char,sleeve=0.0,t=T_,frac=1.0,expo=1.0,mult=1):
        """n lumps of length L/n; exposure expo = share of the perimeter that sees air"""
        d=L/n; A=w*t*mult; ids=[]
        for k in range(n):
            ids.append(s.node(f"{name}{k}",RC*A*d,A=2*(w+t)*d*expo*(1 if mult==1 else 1.0+t*2/(2*(w+t))),L=L_char,eps=eps,R20=RHO20*d/A,frac=frac,sleeve=sleeve))
            if k: s.G.append((ids[-2],ids[-1],K*A/d))
        s.ends=(ids[0],ids[-1],K*A/(d/2)); return ids,K*A/(d/2)
    def join(s,a,ga,b,gb,Rj,A=2e-4,frac=1.0):
        """bolted joint: electrical Rj; thermal conductance from Rj by Wiedemann-Franz (metal spots, L T/R) plus the grease/air film ~ 1e4 W/m2K x area"""
        gj=2.44e-8*340/Rj+1e4*A; g=1/(1/ga+1/gb+1/gj); s.G.append((a,b,g)); s.R.append((a,b,Rj,frac))
    def build(s):
        p=s.p; Rj=p['Rj']; et,eb=p['eps_tape'],p['eps_bare']
        # cells 7 (x 129.5, under the riser) and 6 (36.6 mm back)
        c7=s.node('cell7',1980.,U=0); c6=s.node('cell6',1980.,U=0); c5=s.node('cell5',1980.,U=0); c4=s.node('cell4',1980.,U=0); s.cells=(c7,c6,c5,c4); s.G+=[(c7,c6,.5),(c6,c5,.5),(c5,c4,.5)]
        a,ga=s.bar('strip',.0366,.025,4,eb,.025,frac=.5,expo=.55)            # cell 6 to cell 7, underside shut in
        b,gb=s.bar('riser',.0125+.0526+.019,.024,12,eb,.05)                   # stud 7 -> 5191 bolt
        s.G.append((a[-1],b[0],1/(1/ga+1/gb)))
        for c,x,g in ((c7,b[0],gb),(c6,a[0],ga)):
            s.G.append((c,x,1/p['Rcell'])); s.R.append((x,x,30e-6,.5))
        # 5191 block strap, 34.4 mm, then the fuse as two half nodes (bottom ring, top ring) plus element
        blk=s.node('block5191',12.,A=2.0e-3,L=.03,eps=.8,R20=p['Rblk'],U=None)
        s.join(b[-1],gb,blk,4.0,Rj)
        fb=s.node('fuse_bottom',6.,A=3e-4,eps=.8); fe=s.node('fuse_element',5.,A=5e-4,eps=.8); ft=s.node('fuse_top',6.,A=3e-4,eps=.8); s.fuse=fe
        s.join(blk,2.0 if p['Rblk']>30e-6 else 4.0,fb,20.,Rj)
        s.G+= [(fb,fe,.6),(fe,ft,.6),(fb,ft,.1)]                              # element ends: half of 0.2 mOhm each -> WF 0.08 W/K; plus ceramic/rings ⚠️ body, see note
        # strap: 24.5 (17 wide) + 28 + 27.3 + 14
        w=p['st']*1e-3; m=p['st_n']
        st,gs=s.bar('strap',.094,w,16,.9,.02,sleeve=.0008,mult=m)
        s.join(ft,20.,st[0],gs,Rj)
        # in-bar: 20 mm at the narrow width, 11.5 mm at about 26 wide, plus tail behind foot (16 mm) and beyond T1 (12 mm) as fins
        w=p['ib']*1e-3
        f=1+.35*p['g10']; i1,g1=s.bar('inbar',.020,w,5,et,.016,expo=f); i2,g2=s.bar('inbarT',.0115,.026,2,et,.02,expo=f); s.G.append((i1[-1],i2[0],1/(1/g1+1/g2)))
        s.join(st[-1],gs,i1[0],g1,Rj,A=2.5e-4)
        tail,gt=s.bar('ibtail',.016,w,2,et,.016,frac=0); s.G.append((i1[0],tail[0],1/(1/g1+1/gt)))
        tl2,g3=s.bar('ibtail2',.012,.0175,2,et,.016,frac=0); s.G.append((i2[-1],tl2[0],1/(1/g2+1/g3)))
        # contactor: contacts node, body node
        t1=s.node('gv_A1',10.,A=2e-4,eps=.3); ct=s.node('gv_contacts',50.,U=0); t2=s.node('gv_A2',10.,A=2e-4,eps=.3); bd=s.node('gv_body',160.,A=0,U=p['Gbody']); s.ct,s.bd=ct,bd
        s.join(i2[-1],g2,t1,10.,Rj*1.5); s.G+= [(t1,ct,.78),(ct,t2,.78),(ct,bd,.3)]
        # + rail 135 mm, 20 wide; inverter leaves at 2151 (x 11), 30 mm before the SB175
        r1,h1=s.bar('rail',.105,.020,10,eb,.02,expo=1+.6*p['g10']); r2,h2=s.bar('railDC',.030,.020,3,eb,.02,frac='dc',expo=1+.6*p['g10']); s.G.append((r1[-1],r2[0],1/(1/h1+1/h2)))
        s.join(t2,10.,r1[0],h1,Rj*1.5)
        b2=s.node('block2151',30.,U=.10); s.G.append((r1[-1],b2,.5)); sb=s.node('sb175',25.,A=1.0e-3,eps=.9); s.join(r2[-1],h2,sb,5.,Rj*1.5,frac='dc'); s.sb=sb
        s.N=len(s.n)
    def fuseR(s,I,Tb):
        return s.p['fuse']*(0.20+0.08*min(1.5,(I/250.)**2))*1e-3*(1+AL*0.8*(Tb-60))
    def run(s,T,I,t,Tair,Troom,Iinv=0.,dt=2.0,rec=None,steady=False):
        p=s.p; n=s.N; f=lambda fr:(I-Iinv)/I if fr=='dc' and I>0 else (1.0 if fr=='dc' else fr)
        C=np.array([x['C'] for x in s.n]); steps=1 if steady else max(1,int(round(t/dt))); peak=T.copy()
        for k in range(60 if steady else steps):
            M=np.zeros((n,n)); q=np.zeros(n)
            for i,j,g in s.G: M[i,i]+=g; M[j,j]+=g; M[i,j]-=g; M[j,i]-=g
            for i,j,R,fr in s.R:
                h=R*(1+AL*(.5*(T[i]+T[j])-20))*(I*f(fr))**2/2; q[i]+=h; q[j]+=h
            for i,x in enumerate(s.n):
                if x['R20']: q[i]+=x['R20']*(1+AL*(T[i]-20))*(I*f(x['frac']))**2
                if x['U'] is not None: U=x['U']
                else:
                    d=max(abs(T[i]-Tair),1.); hh=p['hc']*1.35*(d/x['L'])**.25+4*SIG*x['eps']*(.5*(T[i]+Tair)+273)**3
                    U=x['A']*1/(1/hh+x['sleeve']/.2)
                M[i,i]+=U; q[i]+=U*Tair
            q[s.fuse]+=s.fuseR(I,.5*(T[s.fuse-1]+T[s.fuse+1]))*I*I
            q[s.ct]+=p['Rct']*(1+AL*(T[s.ct]-60)*.5)*I*I; q[s.bd]+=2.8
            q[s.sb]+=p['Rsb']*(I-Iinv)**2; g=.12; M[s.sb,s.sb]+=g; q[s.sb]+=g*(Troom+24*((I-Iinv)/175.)**2)      # external 1/0 cable
            for c in s.cells: q[c]+=p['Rcellint']*(I/2)**2
            if steady: Tn=np.linalg.solve(M,q)
            else: Tn=np.linalg.solve(M+np.diag(C/dt),q+C/dt*T)
            T=Tn if not steady else .5*T+.5*Tn
            peak=np.maximum(peak,T)
            if rec is not None: rec.append(s.summ(T))
        s.peak=peak; return T
    def summ(s,T):
        g=lambda pre:max(T[i] for i,x in enumerate(s.n) if x['name'].startswith(pre))
        return dict(cell=T[s.cells[0]],cellstud=g('riser0'),riser_top=T[[i for i,x in enumerate(s.n) if x['name']=='riser11'][0]],block=g('block'),fuse_bot=g('fuse_b'),fuse_top=g('fuse_t'),strap=g('strap'),inbar=g('inbar'),A1=g('gv_A1'),contact=g('gv_c'),body=g('gv_b'),A2=g('gv_A2'),rail=g('rail'),sb=g('sb'))
def case(Tair,Troom,Tcell0,I,Iinv,**kw):
    s=Net(**kw); T=np.full(s.N,float(Tair)); T[list(s.cells)]=Tcell0; t=210*3600/I*.98
    T=s.run(T,I,t,Tair,Troom,Iinv,dt=10.); return s,T
def show(tag,d): print(f"{tag:42s}"+" ".join(f"{d[k]:6.0f}" for k in d))
if __name__=="__main__":
    s=Net(); hdr=s.summ(np.zeros(s.N)); print(" "*42+" ".join(f"{k[:6]:>6s}" for k in hdr))
    for lab,Ta,Tr in (("room25",38,25),("room40",53,40)):
        for I,Ii in ((157,0),(175,0),(215,40),(250,0)):
            s,T=case(Ta,Tr,Tr,I,Ii); show(f"{lab} air{Ta} {I} A to empty",s.summ(T))
            if I==175:
                for I2,t2 in ((300,30),(250,56),(215,114)):
                    s.run(T.copy(),I2,t2,Ta,Tr,0,dt=1.); show(f"   then {I2} A {t2} s (peak)",s.summ(s.peak))
            if I==215: s.run(T.copy(),300,30,Ta,Tr,0,dt=1.); show("   then 300 A 30 s (peak)",s.summ(s.peak))
    for Ta,Tr in ((67,25),(70,40)):
        for I,Ii in ((175,0),(215,40)): s,T=case(Ta,Tr,Tr,I,Ii); show(f"fan failed, room{Tr} air{Ta} {I} A",s.summ(T))
