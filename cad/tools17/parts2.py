import sys; sys.path.insert(0,'.')
import time; t0=time.time()
import harness17 as h, bay17 as b
from build123d import export_stl, Box
h.tube=lambda *a,**k: Box(1,1,1)      # only lugs and nuts are exported here: skip the slow lead tubes
r=h.build(); p=dict(r[0] if isinstance(r,tuple) else r); j=b.joints(); p.update({k:j[k] for k in j if k.startswith('nut_2151')})
for k,v in p.items():
    if k.startswith(('lug_','ring_pos_load','w_ring_load','nut_2151')):
        export_stl(v,f'out_tower17/stl/{k}.stl',0.05,0.3); bb=v.bounding_box(); print(k,'valid' if v.is_valid else 'INVALID',[round(x,1) for x in (bb.min.X,bb.max.X,bb.min.Y,bb.max.Y,bb.min.Z,bb.max.Z)],flush=True)
print(round(time.time()-t0),'s')
