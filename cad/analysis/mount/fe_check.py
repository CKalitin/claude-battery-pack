"""Validation: cantilever 100x10x10 steel, P=100 N -> d=PL3/3EI = 0.190 mm; f1 = 0.5596/L2*sqrt(EI/rhoA) = 835 Hz."""
import fe, numpy as np
from build123d import Box, Align
b=Box(100,10,10,align=(Align.MIN,Align.CENTER,Align.CENTER)); m=fe.mesh(b,4)
fx=fe.nodes(m,lambda X:X[:,0]<1e-3)
ld,_=fe.face_load(m,lambda X:X[...,0]>100-1e-3,(0,0,-100.))
u,s=fe.solve(m,210e3,.3,7.85e-9,[(fx,(1,2,3))],[ld]); print("tip",u[:,2].min(), "modes",fe.solve(m,210e3,.3,7.85e-9,[(fx,(1,2,3))],modes=2))
