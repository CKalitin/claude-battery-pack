import pcbnew,math,re
from shapely.geometry import LineString,Point
from shapely.ops import polygonize,unary_union
s=open('/home/claude/agents/pcb/cad/tower17.py').read()
N=8;P=36.954
cx=[(k-(N-1)/2)*P for k in range(N)];TO=67.0/2
b=pcbnew.LoadBoard('/home/claude/agents/pcb/lanes/pcb/flex/flex.kicad_pcb')
L=[LineString([(d.GetStart().x/1e6-340,100-d.GetStart().y/1e6),(d.GetEnd().x/1e6-340,100-d.GetEnd().y/1e6)]) for d in b.GetDrawings() if d.GetLayer()==pcbnew.Edge_Cuts]
o=max(polygonize(unary_union(L)),key=lambda q:q.area)
stiff=[]
for d in b.GetDrawings():
    if d.GetLayer() in (pcbnew.User_1,pcbnew.User_2): stiff.append(d)
print('N',N,'pitch',P,'cells x',[round(x,2) for x in cx])
worst=[]
for x in cx:
    for y in(-TO,TO):
        st=Point(x,y);d=o.distance(st);worst.append((round(d-5.77,2),round(x,1),y))
worst.sort();print('flex edge to M6 nut corner circle (r 5.77): min',worst[:4])
# ring pads
for f in b.GetFootprints():
    if f.GetValue()=='M3 ring':
        p=f.GetPosition();x,y=p.x/1e6-340,100-p.y/1e6;dm=min(math.hypot(x-a,y-c) for a in cx for c in(-TO,TO));print(f.GetReference(),round(x,2),round(y,2),'to nearest stud',round(dm,2))
