import numpy as np, math
NB=(-80.5,-59.0); z0=258.0       # lug plane (P2 256.2, P4 258.0)
B={'shunt_pcb':((-119.8,-76.5,256.2),(-94.8,-33.5,263.2)),'sb175_housing':((-59.8,-59.7,263.2),(-4.2,-34.3,341.9)),
   'sb175_contact_neg':((-51.8,-53.3,253),(-39,-40.7,263.2)),'deck2':((-148.5,-34,273.1),(121,79,276.3)),
   'nut_nodeA':((-142.5,-67.5,257),(-125.5,-50.5,265.1)),'wall(y<-84)':((-200,-200,0),(200,-84,400)),
   'chg_brackets':((-88.3,-39,221.6),(32,-17,241.1))}
Rs=4.2; Rb=17.4; rw=2.9       # sleeve radius ~ (PN10 sleeve OD unread, assume 8.4), bend radius 3xOD, wire radius
def pts(a):
    u=np.array([math.cos(a),math.sin(a)]); P=[]
    for r in np.linspace(9,30.7,12): P.append((*(np.array(NB)+r*u), z0+Rs, Rs))
    for t in np.linspace(0,math.pi/2,10):   # bend up after the sleeve
        r=30.7+Rb*math.sin(t); z=z0+Rs+Rb*(1-math.cos(t)); P.append((*(np.array(NB)+r*u), z, rw))
    for z in np.linspace(z0+Rs+Rb, 300, 6): P.append((*(np.array(NB)+(30.7+Rb)*u), z, rw))
    return P
def hit(p):
    x,y,z,r=p; out=[]
    for n,(lo,hi) in B.items():
        if lo[0]-r<x<hi[0]+r and lo[1]-r<y<hi[1]+r and lo[2]-r<z<hi[2]+r: out.append(n)
    return out
for d in range(0,360,15):
    h=set(); [h.update(hit(p)) for p in pts(math.radians(d))]
    print(f"{d:4d} deg: {'CLEAR' if not h else ', '.join(sorted(h))}")
