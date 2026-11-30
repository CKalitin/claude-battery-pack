"""Module-mount screening (D47): what actually resists cell motion in D46, and what each concept gives. Hand/beam models; N, mm, MPa.
Loads: 1 g, 5 g (handling drop, v14 rule), 33 g (UN 38.3 T4 large battery, sqrt(30000/m) with m = 27 kg -> 33 g, UNCONFIRMED formula), 40/40/20 g (Formula Student T 3.3)."""
g=9.81
MC=8*1.98; W=MC*g
E_G10=20e3; E_AL=70e3
mu=0.20; N=2940.0
print(f"cells {MC:.2f} kg, 1 g = {W:.0f} N; clamp friction (2 end faces, mu {mu}) {2*mu*N:.0f} N = {2*mu*N/W:.1f} g")
def udl(F,L,E,I): return 5*F*L**3/(384*E*I)
L=296.0
cases=[]
def row(n,frac,E,I,c,sy):
    r=[n]
    for G in (1,5,33):
        F=W*G*frac; d=udl(F,L,E,I); s=F*L/8*c/I; r.append((d,s))
    print(f"{n:62s} "+"  ".join(f"{G:>2d} g: {d:7.2f} mm {s:6.0f} MPa" for G,(d,s) in zip((1,5,33),r[1:]))+f"  (yield ~{sy})")
print("\nSideways (y), cell load carried as a beam between the end plates (friction ignored):")
row("D46 G10 frame side strip 7.7 x 4.75 (half the load at bottom)",.5,E_G10,4.75*7.7**3/12,3.85,300)
row("D46 tie rod M6 as a side stop (quarter each)",.25,193e3,3.1416*6**4/64,3.0,450)
tf=2.286
def Lsec(b,h,t):
    A1,A2=b*t,(h-t)*t; y1,y2=b/2,t/2          # y from web outer face; flange b wide, web h tall
    yc=(A1*y1+A2*y2)/(A1+A2); Iy=t*b**3/12+A1*(y1-yc)**2+(h-t)*t**3/12+A2*(y2-yc)**2
    z1,z2=t/2,t+(h-t)/2; zc=(A1*z1+A2*z2)/(A1+A2); Iz=b*t**3/12+A1*(z1-zc)**2+t*(h-t)**3/12+A2*(z2-zc)**2
    return Iy,max(yc,b-yc),Iz,max(zc,h-zc)
for b,h in ((18,30),(18,35),(20,40)):
    Iy,cy,Iz,cz=Lsec(b,h,tf)
    row(f"top rail L {b} x {h} x {tf}: sideways, alone",.5,E_AL,Iy,cy,193)
    row(f"top rail L {b} x {h} x {tf}: upward (half each)",.5,E_AL,Iz,cz,193)
print("\nTray web (cantilever from the floor, 35 tall, load centre 17 mm up):")
for G in (5,33,40):
    q=W*G*.5/L; m=q*17; print(f"  {G} g: {6*m/tf**2:.0f} MPa, tip {q*17**2*(3*35-17)/(6*E_AL*tf**3/12):.2f} mm")
print("\nUp: G10 sheets as the cell hold-down (span 304):")
for n,b,t in (("deck 1 3.175 x 158",158,3.175),("G10 .187 cap, 85 net",85,4.75)):
    I=b*t**3/12; print(f"  {n}: 5 g {udl(W*5,304,E_G10,I):.0f} mm")
print("\nDeck 1 carrying ~6 kg between the 4 end standoffs (E 20 GPa, uniform):")
I=158*3.175**3/12
for G in (1,5): print(f"  {G} g sag {udl(6*g*G,304,E_G10,I):.1f} mm (5.4 mm to the busbar screw heads)")
