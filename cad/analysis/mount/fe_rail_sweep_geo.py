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
