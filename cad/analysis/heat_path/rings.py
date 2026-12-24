"""Temperatures under the other rings: 2151 studs (C02 orange, C11, C13) and node A / node B (C02 black, C12, C14). Steady. Run: python rings.py
Fuses: Littelfuse CF8, same style, 50 A: 100 mV at 50 A (2.0 mOhm hot, 1.2 cold); 30 A not listed, 3.0 mOhm assumed. Shunt 50 uOhm is on the safe side: about 20 measured (docs/tesla-shunt.md)."""
from net import *
KW=dict(rs=50e-6,Rj=10e-6,r50=2.0e-3,r30=3.0e-3,Gb=2.5,Gcer=.1,hc=1.0)
def solve(G,q,Gair,Tair,fix):
    n=len(q); M=np.zeros((n,n)); b=np.array(q,float)
    for i,j,g in G: M[i,i]+=g; M[j,j]+=g; M[i,j]-=g; M[j,i]-=g
    for i,g in enumerate(Gair): M[i,i]+=g; b[i]+=g*Tair
    for i,T in fix.items(): M[i,:]=0; M[i,i]=1; b[i]=T
    return np.linalg.solve(M,b)
def wire(I,n,Tair,awgA=5.26e-6,od=5.0e-3,h=13.):
    """n long wires on a stud: conductance to air as fins, and the heat they bring because they warm themselves"""
    p=np.pi*od*h; g=n*np.sqrt(K*awgA*p); i=I/n if n else 0; return g,g*(i*i*RHO20*1.3/awgA/p)
def dual(Trail,Tair,Iinv,Ichg,**k):
    """rail, foot, stud1 bus, stud2 bus, top1 (50 A), top2 (30 A)"""
    p=dict(KW); p.update(k); g1,q1=wire(Iinv,2,Tair); g2,q2=wire(Ichg,1,Tair); a=1.5e-3*14*p['hc']
    q=[0,0,.5*p['r50']*Iinv**2,.5*p['r30']*Ichg**2,.5*p['r50']*Iinv**2+q1,.5*p['r30']*Ichg**2+q2]
    G=[(0,1,p['Gb']),(1,2,.5),(2,3,.65),(2,4,p['Gcer']),(3,5,p['Gcer'])]
    T=solve(G,q,[0,.01,.01,.01,a+g1,a+g2],Tair,{0:Trail}); return T
def minus(I,Tair,Tcell,Iinv=0.,**k):
    """cell stud -> riser (8 lumps) -> node A -> shunt (3) -> node B -> - rail (6) -> SB175 (held at the + side's SB175 value by the caller through Tsb)"""
    p=dict(KW); p.update(k); Tsb=k.get('Tsb',Tair+15); w=.0225; A=w*T_; L=.084/8; n=0; G=[];q=[];ga=[]
    h=1.35*(20/.03)**.25*p['hc']
    def add(qq,g): q.append(qq); ga.append(g); return len(q)-1
    c=add(0,0); prev=c; gp=1.0; al=1+AL*50
    for i in range(8):
        x=add(I*I*RHO20*al*L/A,2*(w+T_)*L*(h+1.2)); G.append((prev,x,gp)); prev=x; gp=K*A/L
    q[1]+=I*I*30e-6/2
    gj=1/(1/(2.44e-8*340/p['Rj']+2.)+1/(K*A/.01)); a=add(I*I*p['Rj'],.0025*13); G.append((prev,a,gj))
    prev=a
    for i in range(3): x=add(I*I*p['rs']/3,.0016*13); G.append((prev,x,2.5)); prev=x
    b=add(I*I*p['Rj'],.0025*13); G.append((prev,b,2.5)); prev=b; w2=.020; A2=w2*T_; L2=.011
    for i in range(5): x=add((I-Iinv)**2*RHO20*al*L2/A2,2*(w2+T_)*L2*(h+1.2)); G.append((prev,x,K*A2/L2)); prev=x
    s=add((I-Iinv)**2*(p['Rj']+50e-6),0); G.append((prev,s,2.)); T=solve(G,q,ga,Tair,{0:Tcell,s:Tsb}); return T[a],T[b]
def row(tag,Ta,Tr,I,Ii,Ic=0,burst=False,**k):
    s,T=case(Ta,Tr,Tr,I,Ii)
    if burst: s.run(T.copy(),300,30,Ta,Tr,0,dt=1.); T=s.peak
    nm=[x['name'] for x in s.n]; rail=T[nm.index('rail9')]; d=s.summ(T); t=dual(rail,Ta,Ii,Ic,**k); a,b=minus(I if not burst else I,Ta,d['cell'],Ii,Tsb=d['sb'],**k)
    print(f"{tag:50s} rail at 2151 {rail:4.0f} | 50 A stud: C13, C02 orange {t[4]:4.0f} | 30 A stud: C11 {t[5]:4.0f} | node A: C02 black {a:4.0f} | node B: C12, C14 {b:4.0f}")
if __name__=="__main__":
    B=dict(rs=60e-6,Rj=25e-6,r50=2.4e-3,Gb=1.2,Gcer=.05,hc=.7)
    for lab,k in (('expected',{}),('bad end',B)):
        print(lab)
        for Tr,Ta in ((25,38),(40,53)): row(f"room {Tr} 175 A, 41 A of it inverter, fan on",Ta,Tr,175,41,**k); row(f"room {Tr} same, rail after 300 A 30 s",Ta,Tr,175,41,burst=True,**k)
        for I in (140,175): row(f"room 40 {I} A, inverter idle, no airflow",40+42*(I/175)**2,40,I,1e-3,**k)
        row("room 40 inverter alone 41 A, fan on",50,40,41,41,**k)
        row("room 40 charging 20 A (+ rail 20 A), no airflow",55,40,20,0,Ic=20,**k)
