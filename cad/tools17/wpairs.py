import sys,json,itertools; sys.path.insert(0,'.')
import numpy as np, wire_router as wr, harness17 as h
from scipy.spatial import cKDTree
P=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'harness17_paths.json')); Q={n:wr.resample(v['pts'],0.7) for n,v in P.items()}; b=0
for a,c in itertools.combinations(P,2):
    d,i=cKDTree(Q[c]).query(Q[a]); k=d.argmin(); g=d[k]-P[a]['r']-P[c]['r']
    if g<0.05: print(f"{a}/{c} {g:.2f} at {Q[a][k].round(0).astype(int).tolist()}", '(same bundle)' if h.same_group(a,c) else ''); b+=1
print(b,'pairs')
