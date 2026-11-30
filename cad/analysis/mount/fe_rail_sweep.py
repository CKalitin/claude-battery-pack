"""Rail sweep: thickness, web height, web captured in end-plate slots, stiffening outer lip; friction ignored."""
import fe, numpy as np, tower17 as t, math
from build123d import *
g=9.81; W=8*1.98*g; AL=(69e3,.33,2.70e-9); XE=t.STACK_L/2
def L(th,ri,web,fl_in,notch=True,lip=0):
    z1=0.; z0=-th; yi=t.TWI; yo=yi+th; ro=ri+th
    arc=t._arc
    prof=[(fl_in,z0)]+arc(yi-ri,z0-ri,ri,90,0)
    if lip:   # outward lip at the web bottom (Z section)
        zb=-web
        prof+= [(yi,zb+ro)]+arc(yo+ri,zb+ro,ro,180,270)+[(yi+lip,zb),(yi+lip,zb+th)]+arc(yo+ri,zb+ro,ri,270,180)
    else: prof+=[(yi,-web),(yo,-web)]
    prof+=arc(yo-ro,z1-ro,ro,0,90)+[(fl_in,z1)]
    p=[(y,z) for (y,z) in prof]
    r=t.bent([(-y,z) for y,z in p],-XE,XE)
    if notch: r-=t.box(-122.5,-80.5,-75,-40,-6,1)
    for x,y in ((t.ep_x[1],-t.so_ys(1)[0] if False else -55.0),(t.ep_x[0],-55.0)): r-=t.cyl_z(x,-57.0,-10,5,2.25)
    return r
def run(tag,th,ri,web,fl_in=52.,lip=0,size=3.0,notch=True):
    r=L(th,ri,web,fl_in,notch,lip); m=fe.mesh(r,size)
    X=m["X"]
    fix=[(fe.nodes(m,lambda X,x=x:np.hypot(X[:,0]-x,X[:,1]+57)<4.0),(1,2,3) if x>0 else (2,3)) for x in t.ep_x]
    web_end=fe.nodes(m,lambda X:(np.abs(X[:,0])>147.9)&(np.abs(X[:,1]+(t.TWI+th))<.02)&(X[:,2]<-6)); fix.append((web_end,(2,)))
    out=[]
    ld,_=fe.face_load(m,lambda X:(np.abs(X[...,2]+th)<.02)&(np.abs(X[...,0])<147)&(X[...,1]>-65),(0,0,W*.5))
    u,s=fe.solve(m,*AL,fix,[ld]); i=m["used"]; out+=[np.abs(u[i]).max(),np.percentile(s[i],99.8)]
    for zlo in (-web,-12.):
        ld,_=fe.face_load(m,lambda X:(np.abs(X[...,1]+t.TWI)<.02)&(X[...,2]>zlo-.01)&(np.abs(X[...,0])<147),(0,-W*.5,0))
        u,s=fe.solve(m,*AL,fix,[ld]); out+=[np.abs(u[i]).max(),np.percentile(s[i],99.8)]
    print(f"{tag:46s} per 1 g: up {out[0]:.3f} mm {out[1]:5.1f} MPa | side (whole web) {out[2]:.3f} mm {out[3]:5.1f} | side (top 12 mm) {out[4]:.3f} mm {out[5]:5.1f} | g to yield up/side {193/out[1]:.0f}/{193/out[3]:.0f}",flush=True)
R9,R12=.032*25.4,.125*25.4
for web in (15,20,25,35): run(f".090, web {web}, slotted ends",2.286,R9,web)
run(".090, web 25, no notch",2.286,R9,25,notch=False)
run(".090, web 35, no notch",2.286,R9,35,notch=False)
run(".125, web 25",3.175,R12,25)
run(".125, web 35",3.175,R12,35)
run(".090, Z: web 25 + 10 mm outward lip",2.286,R9,25,lip=12.5)
run(".125, web 35, no notch",3.175,R12,35,notch=False)
